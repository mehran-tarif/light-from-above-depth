"""Exploratory (PREREG_STUDY2.md section 8 and its log entry): the flip test in tiles with more vs less tall cover.

Tall cover = DSM (swissSURFACE3D, as in the tiles) minus the swissALTI3D 2 m bare-earth DTM > 3 m (trees and buildings).
Share per tile = fraction of tall-cover pixels in the central 256 x 256 px of the native window. Split at the median
share over the 300 tiles (ties -> more cover). Flip test as in 03 (NaN = wrong sign). Descriptive, no decision.

usage: python canopy.py   -> ../results/canopy_share.csv, ../results_canopy_study2.md
"""
import collections, csv, glob, os, re, sys

import numpy as np
from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import analyze_study2 as A          # noqa: E402

F, R = A.F, A.R
S2 = os.path.dirname(HERE)
BLOCKS = os.path.join(S2, "data", "blocks")
TILES = os.path.join(S2, "data", "tiles", "earth_e1-e6.npz")
W, T, THR = 363, 256, 3.0


def dtm_mosaic(name):
    """bare-earth DTM of a block at 2 m, north-up, laid out exactly as earth_test.mosaic lays out the DSM"""
    import rasterio
    tiles = {}
    for p in glob.glob(os.path.join(BLOCKS, name, "alti", "*.tif")):
        m = re.search(r"_(\d{4})-(\d{4})_", os.path.basename(p))
        tiles[(int(m.group(1)), int(m.group(2)))] = p
    dsm_keys = set()
    for p in glob.glob(os.path.join(BLOCKS, name, "dsm", "*.tif")):
        m = re.search(r"_(\d{4})-(\d{4})_", os.path.basename(p))
        dsm_keys.add((int(m.group(1)), int(m.group(2))))
    assert set(tiles) == dsm_keys, (name, len(tiles), len(dsm_keys))
    es, ns = sorted({e for e, _ in tiles}), sorted({n for _, n in tiles})
    out = np.full((500 * len(ns), 500 * len(es)), np.nan)
    for (e, n), p in tiles.items():
        r0, c0 = (ns[-1] - n) * 500, (e - es[0]) * 500
        with rasterio.open(p) as r:
            a = r.read(1).astype(np.float64)
            if r.nodata is not None:
                a[a == r.nodata] = np.nan
            assert a.shape == (500, 500), (p, a.shape)
            out[r0:r0 + 500, c0:c0 + 500] = a
    return out


def shares():
    z = np.load(TILES)
    m = (W - T) // 2
    rows, cache = [], {}
    for i in range(len(z["terrain"])):
        name, r0, c0 = str(z["terrain"][i]), int(z["r0"][i]), int(z["c0"][i])
        if name not in cache:
            cache[name] = dtm_mosaic(name)
        dtm = cache[name][r0:r0 + W, c0:c0 + W][m:m + T, m:m + T]
        dsm = z["dtm"][i].astype(np.float64)[m:m + T, m:m + T]
        h = dsm - dtm
        rows.append((i, name, float(np.mean(h > THR)), float(np.nanmedian(h)), float(np.mean(np.isfinite(dtm)))))
    return rows


def flip(prefix, key, keep):
    t, site = R.load(prefix, key)
    b = c = n = 0
    for k, v in t.items():
        if int(k) not in keep:
            continue
        a_ = v[min(v, key=lambda a: F.angd(v[a][0], 0))][1] > 0
        z_ = v[min(v, key=lambda a: F.angd(v[a][0], 180))][1] > 0
        b += a_ and not z_
        c += z_ and not a_
        n += 1
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    return b, c, n, p, (b - c) / n


def main():
    rows = shares()
    with open(os.path.join(S2, "results", "canopy_share.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tile", "terrain", "tall_cover_share", "median_dsm_minus_dtm_m", "dtm_valid"])
        w.writerows(rows)
    sh = np.array([r[2] for r in rows])
    med = float(np.median(sh))
    more = {r[0] for r in rows if r[2] >= med}
    less = {r[0] for r in rows if r[2] < med}
    L = ["# Study 2, exploratory: more vs less tall cover", "",
         f"Tall cover = DSM - swissALTI3D DTM > {THR:.0f} m. Share per tile over the central 256 x 256 px. "
         f"Median share {med:.2f}; more cover: {len(more)} tiles (mean share {sh[list(more)].mean():.2f}), "
         f"less cover: {len(less)} tiles (mean share {sh[list(less)].mean():.2f}). Min DTM coverage "
         f"{min(r[4] for r in rows):.3f}.", "",
         "Share by block: " + ", ".join(f"{b} {np.mean([r[2] for r in rows if r[1] == b]):.2f}"
                                        for b in sorted({r[1] for r in rows})), ""]
    summ = {}
    for inp in ("rgb", "grey"):
        L += [f"## Input: {inp}", "", "| model | less cover b/c (p) | net | more cover b/c (p) | net | higher in |",
              "|---|---|---|---|---|---|"]
        hi_less = ties = 0
        for k, lab in A.MODELS + [("vggto", "VGGT-Ω (separate)")]:
            bl, cl, nl, pl, el = flip(f"earth_{inp}_", k, less)
            bm, cm, nm, pm, em = flip(f"earth_{inp}_", k, more)
            if k != "vggto":
                hi_less += el > em
                ties += el == em
            L.append(f"| {lab} | {bl}/{cl} ({pl:.1e}) | {el:+.3f} | {bm}/{cm} ({pm:.1e}) | {em:+.3f} | "
                     f"{'less' if el > em else ('more' if em > el else 'equal')} |")
        n = 21 - ties                                    # sign test without ties
        p = binomtest(hi_less, n, 0.5).pvalue
        summ[inp] = (hi_less, p, n)
        L += ["", f"- net flip rate higher in the less-covered half for {hi_less} of {n} models with a difference "
              f"({ties} tied; two-sided sign test p = {p:.3f})", ""]
    open(os.path.join(S2, "results_canopy_study2.md"), "w").write("\n".join(L) + "\n")
    bl = {b: np.mean([r[2] for r in rows if r[1] == b]) for b in sorted({r[1] for r in rows})}
    fmtp = lambda p: f"{p:.2f}" if p >= 0.01 else (r"$<$0.001" if p < 0.001 else f"{p:.3f}")
    M = {"ECanMed": f"{100 * med:.0f}", "ECanMore": f"{100 * sh[list(more)].mean():.0f}",
         "ECanLess": f"{100 * sh[list(less)].mean():.0f}", "ECanLessRGB": summ["rgb"][0], "ECanNRGB": summ["rgb"][2], "ECanNGrey": summ["grey"][2],
         "ECanPRGBTie": fmtp(binomtest(summ["rgb"][0], 21, 0.5).pvalue),
         "ECanPRGB": fmtp(summ["rgb"][1]), "ECanLessGrey": summ["grey"][0], "ECanPGrey": fmtp(summ["grey"][1]),
         "ECanBlockMin": f"{100 * min(bl.values()):.0f}", "ECanBlockMax": f"{100 * max(bl.values()):.0f}"}
    out = os.path.join(S2, "..", "..", "latex", "generated", "study2_canopy.tex")
    open(out, "w").write("% generated by tmp/study2/code/canopy.py; do not edit\n" +
                         "\n".join(rf"\newcommand{{\{k}}}{{{v}\xspace}}" for k, v in M.items()) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
