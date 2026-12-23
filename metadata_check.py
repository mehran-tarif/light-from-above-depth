"""Exploratory robustness check (added after the main analysis, 20 Dec 2026): repeat the paired flip test and the fix
gain with the light direction taken from acquisition metadata (results/sun_azimuth_sites.csv, see sun_geometry.py)
instead of the least-squares fit to the DTM. Nothing else changes: same tiles, same rotations, same per-image CSVs.

For each tile, the light azimuth at rotation a is (sun_azimuth_image - a) mod 360; rotating a tile by +a degrees
turns its light azimuth by -a (checked against the fitted azimuths, see the printout). "Top" and "bottom" are the
rotations closest to 0 and 180 degrees.

usage:  python metadata_check.py [--out results/metadata_summary.md]
"""
import argparse
import collections
import csv
import os
import sys

import numpy as np
from scipy.stats import binomtest, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_analysis as F  # noqa: E402
SETS = [("real2_", "Mars-2 (6 sites; pre-reg 5 rule)"), ("real3_", "Moon (6 sites; pre-reg 6 rule)")]


def sun_sites():
    return {r["site"]: float(r["sun_azimuth_image"])
            for r in csv.DictReader(open(os.path.join(HERE, "results", "sun_azimuth_sites.csv")))}


def stats(prefix, key, sun=None):
    """paired flips and fix gain; light direction from the DTM fit (sun=None) or from metadata (sun = dict)"""
    t, site = collections.defaultdict(dict), {}
    for r in csv.DictReader(open(F.find(f"{prefix}{key}.csv"))):
        t[r["tile"]][int(r["rot"])] = (float(r["light_az"]), float(r["corr"]))
        site[r["tile"]] = r["terrain"]
    per = collections.defaultdict(lambda: [0, 0])
    top, acc = [], []
    for k, v in t.items():
        az = {a: ((sun[site[k]] - a) % 360 if sun else v[a][0]) for a in v}
        rt = min(v, key=lambda a: F.angd(az[a], 0))
        rb = min(v, key=lambda a: F.angd(az[a], 180))
        up, dn = v[rt][1] > 0, v[rb][1] > 0
        per[site[k]][0] += up and not dn
        per[site[k]][1] += dn and not up
        top.append(up)
        acc += [x[1] > 0 for x in v.values()]
    b, c = sum(x for x, _ in per.values()), sum(y for _, y in per.values())
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    agree = sum(x > y for x, y in per.values())
    return dict(b=b, c=c, p=p, agree=agree, conf=p < 0.01 and b > c and agree >= 4, n=len(t),
                gain=100 * np.mean(top) - 100 * np.mean(acc), eff=(b - c) / len(t))


def fit_vs_meta(sun):
    """per site: circular mean of the DTM-fitted light azimuth at rotation 0, and its difference from the metadata"""
    out = {}
    for prefix in ("real_", "real2_", "real3_"):
        az = collections.defaultdict(list)
        for r in csv.DictReader(open(F.find(f"{prefix}da2s.csv"))):
            if r["rot"] == "0":
                az[r["terrain"]].append(np.deg2rad(float(r["light_az"])))
        for s, a in az.items():
            m = float(np.degrees(np.arctan2(np.mean(np.sin(a)), np.mean(np.cos(a)))) % 360)
            out[s] = (m, F.angd(m, sun[s]))
    return out


def rotation_sign_check():
    d = []
    for r in csv.DictReader(open(F.find("real2_da2s.csv"))):
        d.append((r["tile"], int(r["rot"]), float(r["light_az"])))
    az = {(t, a): x for t, a, x in d}
    return float(np.median([F.angd(az[(t, 30)], (az[(t, 0)] - 30) % 360) for t, a, _ in d if a == 0]))


def run():
    sun = sun_sites()
    keys = [k for k, *_ in F.MODELS]
    allm = F.MODELS + F.EXTRA
    R = {(p, k, m): stats(p, k, sun if m == "meta" else None) for p, _ in SETS for k, *_ in allm for m in ("fit", "meta")}
    dec = {}
    for m in ("fit", "meta"):
        mars = [k for k in keys if R[("real2_", k, m)]["conf"]]
        moon = [k for k in mars if R[("real3_", k, m)]["conf"]]
        dec[m] = (mars, moon)
    g = {m: [R[(p, k, m)]["gain"] for p, _ in SETS for k in keys] for m in ("fit", "meta")}
    return sun, R, dec, g, fit_vs_meta(sun)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "results", "metadata_summary.md"))
    a = ap.parse_args()
    sun, R, dec, g, fvm = run()
    L = ["# Robustness: light direction from acquisition metadata instead of the DTM fit (exploratory)", "",
         f"rotation sign check: median |fit(rot 30) - (fit(rot 0) - 30)| = {rotation_sign_check():.1f} deg", "",
         "## Sun azimuth per site (image frame, clockwise from top): metadata vs circular mean of the DTM fit at rotation 0",
         "", "| site | metadata | DTM fit | difference |", "|---|---|---|---|"]
    L += [f"| {s} | {sun[s]:.1f} | {m:.1f} | {d:.1f} |" for s, (m, d) in sorted(fvm.items())]
    for p, title in SETS:
        L += ["", f"## {title}", "", "| model | b / c (fit) | confirmed | gain | b / c (metadata) | confirmed | gain |",
              "|---|---|---|---|---|---|---|"]
        for k, lab, *_ in F.MODELS + F.EXTRA:
            f, m = R[(p, k, "fit")], R[(p, k, "meta")]
            L.append(f"| {lab} | {f['b']} / {f['c']} | {'yes' if f['conf'] else 'no'} | {f['gain']:+.1f} | "
                     f"{m['b']} / {m['c']} | {'yes' if m['conf'] else 'no'} | {m['gain']:+.1f} |")
    L += ["", "## Pre-registered decisions with each light source (21 models)", ""]
    for m in ("fit", "meta"):
        mars, moon = dec[m]
        L.append(f"- {m}: Mars-2 confirmed {len(mars)} of 21; Moon {len(moon)} of {len(mars)} "
                 f"= {100 * len(moon) / len(mars):.0f}% (rule >= 70%)")
    L.append(f"- same Mars-2 set: {set(dec['fit'][0]) == set(dec['meta'][0])}; Moon lost with metadata: "
             f"{sorted(set(dec['fit'][1]) - set(dec['meta'][1]))}; gained: {sorted(set(dec['meta'][1]) - set(dec['fit'][1]))}")
    L.append(f"- fix gain, 21 models x 2 sets: Spearman(fit, metadata) = {spearmanr(g['fit'], g['meta'])[0]:+.2f}; "
             f"max fit {max(g['fit']):+.1f}, max metadata {max(g['meta']):+.1f}")
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
