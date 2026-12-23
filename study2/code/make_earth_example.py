"""Example figure for the Earth study: a north-up tile (Sun near the bottom) and the same tile rotated by 180 degrees.

Rule for choosing the tile (an illustration, not a result): among tiles whose fitted light at rotation 0 is within
30 degrees of the bottom (180), take the one with the largest min(r_180, -r_0) for the model, from the Study 2 CSVs
(native RGB). Rows: DA2-S and DP2-L (the model with the largest gain from rotation). The script re-runs the model on
the chosen tile (Mac, MPS) and checks that the correlations match the CSV rows.

usage: python make_earth_example.py   -> ../../../latex/generated/earth_example.pdf (+ _preview.png)
Imagery: SWISSIMAGE and swissSURFACE3D, (c) swisstopo.
"""
import csv, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import earth_test as E               # noqa: E402  (rotated_rgb; imports real_test2 as RT from ../../../github)
from pilot import Model, relief_corr  # noqa: E402

RT = E.RT
S2 = os.path.dirname(HERE)
TILES = os.path.join(S2, "data", "tiles", "earth_e1-e6.npz")
OUT = os.path.join(S2, "generated")

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
DIV = LinearSegmentedColormap.from_list("div", ["#257de0", "#efefef", "#ec4647"])
INK = "#191919"
LAB = {"da2s": "DA2-S", "dp2l": "DP2-L"}


def angd(a, b):
    return abs((a - b + 180) % 360 - 180)


def pick(key):
    rows = {}
    for r in csv.DictReader(open(os.path.join(S2, "results", f"earth_rgb_{key}.csv"))):
        rows[(int(r["tile"]), int(r["rot"]))] = (float(r["light_az"]), float(r["corr"]))
    best = None
    for t in {k[0] for k in rows}:
        az0, r0 = rows[(t, 0)]
        _, r180 = rows[(t, 180)]
        if angd(az0, 180) > 30 or not np.isfinite(r0 + r180):
            continue
        sc = min(r180, -r0)
        if best is None or sc > best[0]:
            best = (sc, t, az0, r0, rows[(t, 180)][0], r180)
    return best


z = np.load(TILES)
fig, ax = plt.subplots(2, 5, figsize=(7.0, 3.35), gridspec_kw=dict(wspace=0.06, hspace=0.30))
for i, key in enumerate(("da2s", "dp2l")):
    _, k, az0, r0c, az1, r1c = pick(key)
    rgb, dsm = z["img"][k].astype(np.float64), z["dtm"][k].astype(np.float64)
    model = Model(key, "mps")
    out = []
    for rot, rc in ((0, r0c), (180, r1c)):
        im = np.clip(np.rint(E.rotated_rgb(rgb, rot)), 0, 255).astype(np.uint8)
        td = RT.rotated(dsm, rot)
        p = model.closeness([im])[0]
        r = relief_corr(p, td)
        assert abs(r - rc) < 0.02, (key, k, rot, r, rc)
        out.append((im, p, td, r))
    del model
    (im0, p0, td0, r0), (im1, p1, td1, r1) = out
    assert np.corrcoef(np.rot90(td1, 2).ravel(), td0.ravel())[0, 1] > 0.99
    panels = [(im0, None, f"north up, Sun near bottom\n({az0:.0f}°)"),
              (RT.plane_resid(p0), DIV, f"{LAB[key]}\n$r={r0:+.2f}$"),
              (im1, None, f"rotated 180°, Sun near top\n({az1:.0f}°)"),
              (RT.plane_resid(np.rot90(p1, 2)), DIV, f"{LAB[key]}, $r={r1:+.2f}$\n(rotated back)"),
              (RT.plane_resid(td0), DIV, "true surface\n(DSM)")]
    for j, (a, cm, title) in enumerate(panels):
        if cm is None:
            ax[i, j].imshow(a)
        else:
            v = np.nanpercentile(np.abs(a), 99)
            ax[i, j].imshow(a, cmap=cm, vmin=-v, vmax=v)
        ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
        for s in ax[i, j].spines.values():
            s.set_visible(False)
        ax[i, j].set_title(title, fontsize=6.5, color=INK, pad=2, linespacing=1.1)
    ax[i, 0].set_ylabel(f"{str(z['terrain'][k])}, tile {k}", fontsize=7, color=INK)
    print(key, "tile", k, str(z["terrain"][k]), "az0", az0, "r0", round(r0, 3), "r180", round(r1, 3))
fig.savefig(os.path.join(OUT, "earth_example.pdf"), bbox_inches="tight", pad_inches=0.02, dpi=200)
fig.savefig(os.path.join(OUT, "earth_example_preview.png"), dpi=160, bbox_inches="tight", pad_inches=0.02)
