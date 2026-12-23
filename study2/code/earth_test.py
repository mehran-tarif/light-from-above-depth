"""Study 2 (Earth): the paper-03 real-terrain test on swisstopo blocks (PREREG_STUDY2.md).

Same windows, relief filter, rotations, crop, upsampling, light fit, models and scoring as 03 (real_test2.py and
pilot.py are imported unchanged from ../../../github). Differences, all pre-registered:
  - image: SWISSIMAGE 2 m RGB; true height: swissSURFACE3D 0.5 m DSM averaged to 2 m (4 x 4 mean);
  - primary input: native RGB uint8 (rotated, cropped, upsampled, no stretch); secondary input ("grey"): the 03
    pipeline on luminance (1-99 percentile stretch, grey repeated in 3 channels);
  - light fit on luminance Y = 0.299 R + 0.587 G + 0.114 B.
Tile sampling: one numpy default_rng(0) per call over the blocks in sorted order, as in 03. The pilot block e0 is
prepared in its own call, so the confirmatory sample (e1..e6) does not depend on it.

usage:
  python earth_test.py --prepare --set confirm|pilot --blocks <blocks folder> --out <npz>
  python earth_test.py --model da2s --input rgb|grey --tiles <npz> --out <csv> [--device mps] [--limit N]
"""
import argparse
import csv
import glob
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, GH)
import real_test2 as RT  # noqa: E402  (plane_resid, light_azimuth, to_u8, rotated, T, W, ROTS)

SETS = {"confirm": ["e1", "e2", "e3", "e4", "e5", "e6"], "pilot": ["e0"]}
PX = 2.0


def mosaic(block_dir):
    """block mosaic north-up: RGB (H, W, 3) float and DSM (H, W) float at 2 m; NaN where missing"""
    import rasterio
    tiles = {}
    for kind in ("ortho", "dsm"):
        for p in glob.glob(os.path.join(block_dir, kind, "*.tif")):
            m = re.search(r"_(\d{4})-(\d{4})_", os.path.basename(p))
            tiles.setdefault((int(m.group(1)), int(m.group(2))), {})[kind] = p
    es, ns = sorted({e for e, _ in tiles}), sorted({n for _, n in tiles})
    H, Wd = 500 * len(ns), 500 * len(es)
    img, dsm = np.full((H, Wd, 3), np.nan), np.full((H, Wd), np.nan)
    for (e, n), d in tiles.items():
        r0, c0 = (ns[-1] - n) * 500, (e - es[0]) * 500
        with rasterio.open(d["ortho"]) as r:
            a = r.read().astype(np.float64)[:3]
            assert a.shape[1:] == (500, 500), (d["ortho"], a.shape)
            img[r0:r0 + 500, c0:c0 + 500] = np.moveaxis(a, 0, -1)
        with rasterio.open(d["dsm"]) as r:
            a = r.read(1).astype(np.float64)
            if r.nodata is not None:
                a[a == r.nodata] = np.nan
            assert a.shape == (2000, 2000), (d["dsm"], a.shape)
            dsm[r0:r0 + 500, c0:c0 + 500] = a.reshape(500, 4, 500, 4).mean((1, 3))
    return img, dsm


def prepare(blocks, names, out, per_block=50):
    rng = np.random.default_rng(0)
    W, T = RT.W, RT.T
    rows = []
    for name in sorted(names):
        img, dsm = mosaic(os.path.join(blocks, name))
        cands = []
        for r0 in range(0, img.shape[0] - W, W):
            for c0 in range(0, img.shape[1] - W, W):
                wi, wd = img[r0:r0 + W, c0:c0 + W], dsm[r0:r0 + W, c0:c0 + W]
                if np.isfinite(wi).all() and np.isfinite(wd).all():
                    m = (W - T) // 2
                    cands.append((r0, c0, float(RT.plane_resid(wd[m:m + T, m:m + T]).std())))
        thr = np.percentile([c[2] for c in cands], 60)
        keep = [c for c in cands if c[2] >= thr]
        keep = [keep[i] for i in sorted(rng.choice(len(keep), min(per_block, len(keep)), replace=False))]
        for r0, c0, _ in keep:
            rows.append((name, r0, c0, img[r0:r0 + W, c0:c0 + W], dsm[r0:r0 + W, c0:c0 + W]))
        print(f"{name}: {len(cands)} valid windows, kept {len(keep)} (relief SD >= {thr:.2f} m)", flush=True)
    np.savez_compressed(out, terrain=np.array([r[0] for r in rows]), r0=np.array([r[1] for r in rows]),
                        c0=np.array([r[2] for r in rows]), px=np.full(len(rows), PX),
                        img=np.stack([r[3] for r in rows]).astype(np.uint8), dtm=np.stack([r[4] for r in rows]).astype(np.float32))
    print("tiles:", len(rows), "->", out)


def luminance(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def rotated_rgb(a, ang):
    return np.stack([RT.rotated(a[..., ch], ang) for ch in range(3)], -1)


def run(model_name, inp, tiles, out, device, limit):
    from pilot import Model, relief_corr
    z = np.load(tiles)
    n = len(z["img"]) if limit is None else min(limit, len(z["img"]))
    done = set()
    if os.path.exists(out):
        done = {r["tile"] for r in csv.DictReader(open(out))}
    f = open(out, "a", newline="")
    w = csv.DictWriter(f, ["tile", "terrain", "rot", "light_az", "light_strength", "corr"])
    if not done:
        w.writeheader()
    model = Model(model_name, device)
    t0 = time.time()
    for i in range(n):
        if str(i) in done:
            continue
        rgb, dtm = z["img"][i].astype(np.float64), z["dtm"][i].astype(np.float64)
        px = float(z["px"][i])
        rots = [(rotated_rgb(rgb, a), RT.rotated(dtm, a)) for a in RT.ROTS]
        if inp == "rgb":
            ims = [np.clip(np.rint(ti), 0, 255).astype(np.uint8) for ti, _ in rots]
        else:
            ims = [RT.to_u8(luminance(ti)) for ti, _ in rots]
        preds = model.closeness(ims)
        for a, (ti, td), p in zip(RT.ROTS, rots, preds):
            az, st = RT.light_azimuth(luminance(ti), td, px * RT.T / 512)
            w.writerow(dict(tile=i, terrain=str(z["terrain"][i]), rot=a, light_az=round(az, 1),
                            light_strength=round(st, 2), corr=relief_corr(p, td)))
        f.flush()
        if (i + 1) % 20 == 0:
            print(f"{model_name} {inp} {i + 1}/{n} {time.time() - t0:.0f}s", flush=True)
    f.close()
    print(f"{model_name} {inp} {n}/{n} {time.time() - t0:.0f}s done", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--set", choices=list(SETS))
    ap.add_argument("--blocks")
    ap.add_argument("--model")
    ap.add_argument("--input", choices=["rgb", "grey"], default="rgb")
    ap.add_argument("--tiles")
    ap.add_argument("--out")
    ap.add_argument("--device", default="mps")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.prepare:
        prepare(a.blocks, SETS[a.set], a.out)
    else:
        run(a.model, a.input, a.tiles, a.out, a.device, a.limit)
