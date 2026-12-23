"""Real-terrain test on HiRISE (Mars): orthoimage tiles + co-registered DTM, rotated in 12 steps.
For every rotated tile we record the light azimuth in the image (least-squares Lambertian fit of the image to the
DTM normals; 0 = light from the top of the image) and the correlation between predicted relief and the DTM.
usage: python real_test.py --prepare            (cut tiles -> data/hirise/tiles.npz)
       python real_test.py --model da2l         (-> results/real_<model>.csv)"""
import argparse
import csv
import glob
import os
import time

import numpy as np
from scipy.ndimage import rotate

HERE = os.path.dirname(os.path.abspath(__file__))
HDIR = os.path.join(HERE, "data", "moon")   # pre-registration 6: six lunar sites (LROC NAC DTM + ortho)
T, W = 256, 363                       # tile (DTM pixels) and window cut before rotation (>= T*sqrt(2)); tiles are upsampled x2 to 512 for the models
PER_TERRAIN, MIN_RELIEF_STD = 50, None  # relief threshold set per terrain as its 60th percentile of tile std
ROTS = list(range(0, 360, 30))


def load_pair(tdir):
    import rasterio
    from rasterio.warp import Resampling, reproject
    dtm_p = [p for p in glob.glob(os.path.join(tdir, "NAC_DTM_*.IMG")) if not p.endswith("CM.IMG")][0]
    ort_p = glob.glob(os.path.join(tdir, "NAC_DTM_*_M*CM.IMG"))[0]
    with rasterio.open(dtm_p) as d:
        dtm = d.read(1).astype(np.float64)
        dtm[dtm < -1e30] = np.nan
        if d.nodata is not None:
            dtm[dtm == d.nodata] = np.nan
        img = np.full(dtm.shape, np.nan)
        with rasterio.open(ort_p) as o:
            src = o.read(1).astype(np.float64)
            src[src == 0] = np.nan
            reproject(src, img, src_transform=o.transform, src_crs=d.crs, dst_transform=d.transform,  # same map projection; datum labels differ
                      dst_crs=d.crs, resampling=Resampling.bilinear, src_nodata=np.nan, dst_nodata=np.nan)
        px = abs(d.transform.a)
    return img, dtm, px


def plane_resid(a):
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    A = np.stack([np.ones(a.size), x.ravel(), y.ravel()], 1)
    coef, *_ = np.linalg.lstsq(A, a.ravel(), rcond=None)
    return (a.ravel() - A @ coef).reshape(a.shape)


def light_azimuth(img, dtm, px):
    """fit I ~ c + n.v ; return azimuth (deg) of light in image coords, 0 = from top, clockwise."""
    hy, hx = np.gradient(dtm, px)
    n = np.stack([-hx, -hy, np.ones_like(dtm)])
    n /= np.linalg.norm(n, axis=0, keepdims=True)
    ok = np.isfinite(img) & np.all(np.isfinite(n), 0)
    A = np.stack([np.ones(ok.sum()), n[0][ok], n[1][ok], n[2][ok]], 1)
    coef, *_ = np.linalg.lstsq(A, img[ok], rcond=None)
    vx, vy = coef[1], coef[2]
    return float(np.degrees(np.arctan2(vx, -vy)) % 360), float(np.hypot(vx, vy))


def to_u8(a):
    lo, hi = np.nanpercentile(a, [1, 99])
    a = np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
    return np.repeat((np.nan_to_num(a) * 255).astype(np.uint8)[..., None], 3, 2)


def prepare():
    rng = np.random.default_rng(0)
    out = []
    for tdir in sorted(d for d in glob.glob(os.path.join(HDIR, "m*")) if os.path.isdir(d)):
        img, dtm, px = load_pair(tdir)
        cands = []
        for r0 in range(0, img.shape[0] - W, W):
            for c0 in range(0, img.shape[1] - W, W):
                wi, wd = img[r0:r0 + W, c0:c0 + W], dtm[r0:r0 + W, c0:c0 + W]
                if np.isfinite(wi).all() and np.isfinite(wd).all():
                    m = (W - T) // 2
                    cands.append((r0, c0, float(plane_resid(wd[m:m + T, m:m + T]).std())))
        if not cands:
            continue
        thr = np.percentile([c[2] for c in cands], 60)
        keep = [c for c in cands if c[2] >= thr]
        keep = [keep[i] for i in sorted(rng.choice(len(keep), min(PER_TERRAIN, len(keep)), replace=False))]
        for r0, c0, s in keep:
            out.append((os.path.basename(tdir), r0, c0, px, img[r0:r0 + W, c0:c0 + W], dtm[r0:r0 + W, c0:c0 + W]))
        print(f"{os.path.basename(tdir)}: {len(cands)} valid windows, kept {len(keep)} (relief std >= {thr:.2f} m)",
              flush=True)
    np.savez_compressed(os.path.join(HDIR, "tiles.npz"),
                        terrain=np.array([o[0] for o in out]), r0=np.array([o[1] for o in out]),
                        c0=np.array([o[2] for o in out]), px=np.array([o[3] for o in out]),
                        img=np.stack([o[4] for o in out]).astype(np.float32),
                        dtm=np.stack([o[5] for o in out]).astype(np.float32))
    print("tiles:", len(out))


def rotated(a, ang):
    from scipy.ndimage import zoom
    m = (W - T) // 2
    r = rotate(a, ang, reshape=False, order=1, mode="nearest")[m:m + T, m:m + T]
    return zoom(r, 512 / T, order=1)


def run(model_name, device, limit):
    import sys
    sys.path.insert(0, HERE)
    from pilot import Model, relief_corr
    z = np.load(os.path.join(HDIR, "tiles.npz"))
    n = len(z["img"]) if limit is None else min(limit, len(z["img"]))
    out = os.path.join(HERE, "results", f"real3_{model_name}{'' if limit is None else f'_n{limit}'}.csv")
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
        img, dtm, px = z["img"][i].astype(np.float64), z["dtm"][i].astype(np.float64), float(z["px"][i])
        tiles = [(rotated(img, a), rotated(dtm, a)) for a in ROTS]
        preds = []
        for s in range(0, len(tiles), 12):
            preds += model.closeness([to_u8(t[0]) for t in tiles[s:s + 12]])
        for a, (ti, td), p in zip(ROTS, tiles, preds):
            az, st = light_azimuth(ti, td, px * T / 512)
            w.writerow(dict(tile=i, terrain=str(z["terrain"][i]), rot=a, light_az=round(az, 1),
                            light_strength=round(st, 2), corr=relief_corr(p, td)))
        f.flush()
        if (i + 1) % 20 == 0:
            print(f"{model_name} {i + 1}/{n} {time.time() - t0:.0f}s", flush=True)
    f.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--model")
    ap.add_argument("--device", default="mps")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    if a.prepare:
        prepare()
    else:
        run(a.model, a.device, a.limit)
