"""Study 3 (relighting control, PREREG_STUDY3.md): the terrain stays fixed in the image and only the light moves.

The real height model of each 03 / Study 2 confirmatory tile is rendered with the Lambertian shading of the 03
synthetic probe (pilot.py: elevation 45 deg, albedo 0.8, ambient 0.1, attached shadows only), at its true pixel
spacing. 13 images per tile:
  cond "sweep":  terrain as in rotation 0 of 03, light azimuth 0, 30, ..., 330 deg (clockwise from the image top)
  cond "geo180": terrain rotated by exactly 180 deg, light azimuth 0 (from the top): the bottom-lit render of the
                 same patch turned by 180 deg with np.rot90 (exact, same pixels)
Crop, upsampling, input conversion (1-99 percentile grey stretch) and scoring are those of 03 (real_test2.py and
pilot.py imported unchanged). The real images are not used.

usage:
  python relight_test.py --model da2s --tiles <tiles.npz> --out <csv> [--device mps] [--limit N]
  python relight_test.py --preview --tiles <tiles.npz> --out <png> [--limit N]     (pilot check, no model)
"""
import argparse
import csv
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.dont_write_bytecode = True
sys.path.insert(0, GH)
import real_test2 as RT  # noqa: E402  (rotated, to_u8, T, W)
import pilot as P  # noqa: E402  (EL, ALB, AMB: the renderer constants of the 03 synthetic probe)

AZ = list(range(0, 360, 30))
CONDS = [("sweep", 0, a) for a in AZ] + [("geo180", 180, 0)]


def render(h, px, az_deg):
    """Lambertian shading of height h (metres) with pixel spacing px (metres); az 0 = light from the image top."""
    hy, hx = np.gradient(h, px)                      # hy: d/d(row) = downward y
    n = np.stack([-hx, -hy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=0, keepdims=True)
    az = np.deg2rad(az_deg)
    l = np.array([np.cos(P.EL) * np.sin(az), -np.cos(P.EL) * np.cos(az), np.sin(P.EL)])
    return np.clip(P.ALB * np.clip(np.tensordot(l, n, 1), 0, None) + P.AMB, 0, 1)


def stimuli(dtm, px):
    """[(cond, geo_rot, light_az, model input uint8, true height 512x512)] for one 363x363 height window.
    geo180 is the bottom-lit render of the same patch turned by exactly 180 deg (np.rot90 twice, no interpolation):
    the terrain is rotated and the light, at the bottom before the turn, is at the top after it."""
    h0 = RT.rotated(dtm, 0)
    out, s180 = [], None
    for cond, geo, az in CONDS[:-1]:
        s = RT.rotated(render(dtm, px, az), 0)
        if az == 180:
            s180 = s
        out.append((cond, geo, az, RT.to_u8(s), h0))
    out.append(("geo180", 180, 0, RT.to_u8(np.rot90(s180, 2).copy()), np.rot90(h0, 2).copy()))
    return out


def run(model_name, tiles, out, device, limit):
    z = np.load(tiles)
    n = len(z["dtm"]) if limit is None else min(limit, len(z["dtm"]))
    done = set()
    if os.path.exists(out):
        done = {r["tile"] for r in csv.DictReader(open(out))}
    f = open(out, "a", newline="")
    w = csv.DictWriter(f, ["tile", "terrain", "cond", "geo_rot", "light_az", "corr"])
    if not done:
        w.writeheader()
    model = P.Model(model_name, device)
    t0 = time.time()
    for i in range(n):
        if str(i) in done:
            continue
        st = stimuli(z["dtm"][i].astype(np.float64), float(z["px"][i]))
        preds = model.closeness([s[3] for s in st])
        for (cond, geo, az, _, td), p in zip(st, preds):
            w.writerow(dict(tile=i, terrain=str(z["terrain"][i]), cond=cond, geo_rot=geo, light_az=az,
                            corr=P.relief_corr(p, td)))
        f.flush()
        if (i + 1) % 20 == 0:
            print(f"{model_name} {i + 1}/{n} {time.time() - t0:.0f}s", flush=True)
    f.close()
    print(f"{model_name} {n}/{n} {time.time() - t0:.0f}s done", flush=True)


def preview(tiles, out, limit):
    """pilot check: renders of a few tiles at light 0/90/180/270 and the geometry control, next to the height"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    z = np.load(tiles)
    idx = np.linspace(0, len(z["dtm"]) - 1, limit or 4).astype(int)
    fig, axs = plt.subplots(len(idx), 6, figsize=(9, 1.6 * len(idx)))
    for row, i in zip(np.atleast_2d(axs), idx):
        st = {(c, g, a): (im, h) for c, g, a, im, h in stimuli(z["dtm"][i].astype(np.float64), float(z["px"][i]))}
        h0 = st[("sweep", 0, 0)][1]
        row[0].imshow(RT.plane_resid(h0), cmap="RdBu_r"); row[0].set_title(f"height, tile {i}", fontsize=6)
        for ax, key, t in zip(row[1:], [("sweep", 0, 0), ("sweep", 0, 90), ("sweep", 0, 180), ("sweep", 0, 270),
                                        ("geo180", 180, 0)], ["light top", "right", "bottom", "left", "terrain 180, top"]):
            ax.imshow(st[key][0][..., 0], cmap="gray", vmin=0, vmax=255); ax.set_title(t, fontsize=6)
        for ax in row:
            ax.axis("off")
    fig.savefig(out, dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--tiles", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="mps")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    if a.preview:
        preview(a.tiles, a.out, a.limit)
    else:
        run(a.model, a.tiles, a.out, a.device, a.limit)
