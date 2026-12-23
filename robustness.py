"""Exploratory robustness and sensitivity analyses, added after an internal review (20 Dec 2026). They use only the
released per-image CSVs and results/sun_azimuth_sites.csv; nothing here was pre-specified.

1. Light-direction tuning: relief-sign accuracy as a function of the light azimuth over all 12 rotations, fitted with
   acc(az) = a0 + a1 cos(az) + a2 sin(az); the preferred light azimuth is atan2(a2, a1) (0 = from the image top). Done
   with the DTM-fitted azimuth and with the metadata sun azimuth, pooled and per site.
2. Site-level inference: exact one-sided sign-flip permutation over sites of the per-site net flip rate (b - c) / n.
3. Bootstrap on the confirmatory Mars-2 set alone (sites, then tiles), same procedure as final_analysis.boot.
4. Confidently signed tiles (|r| > 0.2 at both the top and the bottom rotation) and a Wilcoxon test on r_top - r_bottom.
5. Sensitivity of the pre-specified decisions: Holm and Bonferroni over the 21 models, metadata light, the 11 models
   named before the Mars-2 test.
6. Absolute relief-sign accuracy: top-lit (fitted and metadata light), native orientation (rotation 0), mean over the
   12 rotations, bottom-lit.
7. Cross-model correlations with bootstrap CIs (resampling models).
8. Synthetic relief-sign accuracy per stimulus type (light from the top).

usage:  python robustness.py [--out results/robustness_summary.md]
"""
import argparse
import collections
import csv
import itertools
import os
import sys

import numpy as np
from scipy.stats import binomtest, spearmanr, wilcoxon

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_analysis as F  # noqa: E402

KEYS = [k for k, *_ in F.MODELS]
ALL = F.MODELS + F.EXTRA
ORIGINAL11 = "da2s da2b da2l da3s da3b da3l moge dpt_hybrid dpt_large depthpro marigold".split()   # named in pre-reg 5
SETS = {"real_": "Mars-1", "real2_": "Mars-2", "real3_": "Moon"}


def sun_sites():
    return {r["site"]: float(r["sun_azimuth_image"])
            for r in csv.DictReader(open(os.path.join(HERE, "results", "sun_azimuth_sites.csv")))}


SUN = sun_sites()


def load(prefix, key):
    """{tile: {rot: (fitted light az, corr)}}, {tile: site}"""
    t, site = collections.defaultdict(dict), {}
    for r in csv.DictReader(open(F.find(f"{prefix}{key}.csv"))):
        t[r["tile"]][int(r["rot"])] = (float(r["light_az"]), float(r["corr"]))
        site[r["tile"]] = r["terrain"]
    return t, site


def light(v, s, meta):
    return {a: ((SUN[s] - a) % 360 if meta else v[a][0]) for a in v}


def pairs(prefix, key, meta=False):
    """per tile: (site, r_top, r_bottom, r_native) with top/bottom chosen by fitted or metadata light"""
    t, site = load(prefix, key)
    out = []
    for k, v in t.items():
        az = light(v, site[k], meta)
        rt = min(v, key=lambda a: F.angd(az[a], 0))
        rb = min(v, key=lambda a: F.angd(az[a], 180))
        out.append((site[k], v[rt][1], v[rb][1], v[0][1]))
    return out


def counts(pr):
    per = collections.defaultdict(lambda: [0, 0, 0])
    for s, a, z, _ in pr:
        per[s][0] += a > 0 and z <= 0
        per[s][1] += z > 0 and a <= 0
        per[s][2] += 1
    return per


def decide(per):
    b, c = sum(x[0] for x in per.values()), sum(x[1] for x in per.values())
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    agree = sum(x[0] > x[1] for x in per.values())
    return b, c, p, agree, p < 0.01 and b > c and agree >= 4


# ---------------------------------------------------------------- 1. light-direction tuning
def tuning(prefix, key, meta=False, by_site=False):
    t, site = load(prefix, key)
    rows = collections.defaultdict(list)
    for k, v in t.items():
        az = light(v, site[k], meta)
        for a, (_, r) in v.items():
            rows[site[k] if by_site else "all"].append((np.deg2rad(az[a]), float(r > 0)))
    out = {}
    for g, xs in rows.items():
        th, y = np.array([x[0] for x in xs]), np.array([x[1] for x in xs])
        A = np.stack([np.ones_like(th), np.cos(th), np.sin(th)], 1)
        a0, a1, a2 = np.linalg.lstsq(A, y, rcond=None)[0]
        out[g] = (float(np.degrees(np.arctan2(a2, a1)) % 360), float(100 * np.hypot(a1, a2)))
    return out if by_site else out["all"]


def tuning_curve(prefix, key, meta=False, width=30):
    """accuracy in light-azimuth bins centred on 0, 30, ..., 330 (for the figure)"""
    t, site = load(prefix, key)
    bins = collections.defaultdict(list)
    for k, v in t.items():
        az = light(v, site[k], meta)
        for a, (_, r) in v.items():
            bins[int(((az[a] + width / 2) % 360) // width) * width].append(r > 0)
    return {b: 100 * np.mean(x) for b, x in sorted(bins.items())}


# ---------------------------------------------------------------- 2. site-level sign-flip permutation
def site_perm(per_list):
    """exact one-sided sign-flip test of mean per-site net flip rate (all 2^n sign patterns)"""
    e = np.array([(b - c) / n for b, c, n in per_list])
    obs = e.mean()
    stats = [np.mean(e * np.array(sg)) for sg in itertools.product((1, -1), repeat=len(e))]
    return float(np.mean([s >= obs - 1e-12 for s in stats]))


# ---------------------------------------------------------------- 3. Mars-2-only bootstrap
def boot_mars2(nb=5000):
    """two-stage cluster bootstrap on each confirmatory set alone (Mars-2, then Moon, per model; seed 0)"""
    rng = np.random.default_rng(0)
    out = {}
    for k, *_ in ALL:
        for p in ("real2_", "real3_"):
            fl = F.real_tiles(p, k)[0]
            arrs = list(fl.values())
            b = sum(int((x == 1).sum()) for x in arrs); c = sum(int((x == -1).sum()) for x in arrs)
            lo, hi, _ = F.boot(arrs, nb, rng)
            out[(k, p)] = (b / (b + c), lo, hi)
    return out


def holm(ps, alpha=0.01):
    o, m = np.argsort(ps), len(ps)
    rej = np.zeros(m, bool)
    for i, j in enumerate(o):
        if ps[j] > alpha / (m - i):
            break
        rej[j] = True
    return rej


def corr_ci(x, y, nb=10000, seed=0):
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x), np.asarray(y)
    bs = []
    for _ in range(nb):
        i = rng.integers(0, len(x), len(x))
        if np.ptp(x[i]) and np.ptp(y[i]):
            bs.append(spearmanr(x[i], y[i])[0])
    return float(spearmanr(x, y)[0]), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def run():
    res = dict(tune={}, tune_site={}, perm={}, conf={}, wil={}, acc={}, dec={}, boot2=boot_mars2())
    for p in ("real_", "real2_", "real3_"):
        for k, *_ in ALL:
            res["tune"][(p, k, "fit")] = tuning(p, k)
            res["tune"][(p, k, "meta")] = tuning(p, k, meta=True)
            res["tune_site"][(p, k)] = tuning(p, k, meta=True, by_site=True)
            pf, pm = pairs(p, k), pairs(p, k, meta=True)
            t, _ = load(p, k)
            allc = [r > 0 for v in t.values() for _, r in v.values()]
            res["acc"][(p, k)] = dict(top=100 * np.mean([a > 0 for _, a, _, _ in pf]),
                                      top_meta=100 * np.mean([a > 0 for _, a, _, _ in pm]),
                                      native=100 * np.mean([n > 0 for *_, n in pf]),
                                      mean=100 * np.mean(allc),
                                      bottom=100 * np.mean([z > 0 for _, _, z, _ in pf]),
                                      bottom_meta=100 * np.mean([z > 0 for _, _, z, _ in pm]))
            cf = [(a, z) for _, a, z, _ in pf if abs(a) > 0.2 and abs(z) > 0.2]
            res["conf"][(p, k)] = (sum(a > 0 > z for a, z in cf), sum(z > 0 > a for a, z in cf), len(cf))
            d = np.array([a - z for _, a, z, _ in pf])
            res["wil"][(p, k)] = (float(np.median(d)), float(wilcoxon(d).pvalue))
            res["dec"][(p, k, "fit")] = decide(counts(pf))
            res["dec"][(p, k, "meta")] = decide(counts(pm))
    for k, *_ in ALL:
        per = [tuple(x) for p in ("real2_", "real3_") for x in counts(pairs(p, k)).values()]
        res["perm"][(k, "both")] = site_perm(per)
        for p in ("real2_", "real3_"):
            res["perm"][(k, p)] = site_perm([tuple(x) for x in counts(pairs(p, k)).values()])
    # sensitivity of the pre-specified decisions
    sens = {}
    for name, ok2, ok3, models in [
            ("pre-specified (fitted light, no correction)", None, None, KEYS),
            ("Holm over 21 models (family-wise 0.01)", "holm", "holm", KEYS),
            ("Bonferroni over 21 models (0.01/21)", "bonf", "bonf", KEYS),
            ("metadata light instead of fitted light", "meta", "meta", KEYS),
            ("only the 11 models named before the Mars-2 test", None, None, ORIGINAL11)]:
        sel = {}
        for p, ok in (("real2_", ok2), ("real3_", ok3)):
            m = "meta" if ok == "meta" else "fit"
            ps = np.array([res["dec"][(p, k, m)][2] for k in KEYS])
            h = dict(zip(KEYS, holm(ps)))
            sel[p] = [k for k in models if res["dec"][(p, k, m)][4]
                      and (ok != "holm" or h[k]) and (ok != "bonf" or res["dec"][(p, k, m)][2] < 0.01 / len(KEYS))]
        moon = [k for k in sel["real2_"] if k in sel["real3_"]]
        sens[name] = (len(sel["real2_"]), len(models), len(moon), 100 * len(moon) / max(len(sel["real2_"]), 1))
    res["sens"] = sens
    # cross-model correlations with CIs (21 models)
    SY = {k: F.synthetic(k) for k in KEYS}
    eff = {p: [F.real_stats(p, k, 3 if p == "real_" else 6)["eff"] for k in KEYS] for p in SETS}
    ym = np.mean([eff[p] for p in SETS], 0)
    res["corr"] = {"syn_vs_realmean": corr_ci([SY[k]["eff"] for k in KEYS], ym),
                   "syn_vs_moon": corr_ci([SY[k]["eff"] for k in KEYS], eff["real3_"]),
                   "mars2_vs_moon": corr_ci(eff["real2_"], eff["real3_"]),
                   "mars1_vs_mars2": corr_ci(eff["real_"], eff["real2_"])}
    # synthetic per-type accuracy with light from the top
    pt = {}
    for k, *_ in ALL:
        acc = collections.defaultdict(list)
        for r in csv.DictReader(open(F.find(F.SYN_FILE.get(k, f"{k}.csv")))):
            if r["cond"] == "shaded" and r["az"] == "0":
                acc[r["type"]].append(float(r["corr"]) > 0)
        pt[k] = {t: 100 * np.mean(v) for t, v in acc.items()}
    res["types"] = pt
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "results", "robustness_summary.md"))
    a = ap.parse_args()
    R = run()
    lab = {k: lb for k, lb, *_ in ALL}
    L = ["# Robustness and sensitivity analyses (exploratory; generated by robustness.py)", ""]
    L += ["## Light-direction tuning: preferred light azimuth (deg, 0 = image top) and modulation (points)", "",
          "| model | Mars-2 fit | Mars-2 metadata | Moon fit | Moon metadata | Mars-1 fit |", "|---|---|---|---|---|---|"]
    for k, *_ in ALL:
        c = [R["tune"][(p, k, m)] for p, m in (("real2_", "fit"), ("real2_", "meta"), ("real3_", "fit"),
                                                ("real3_", "meta"), ("real_", "fit"))]
        L.append(f"| {lab[k]} | " + " | ".join(f"{phi:.0f} ({amp:.1f})" for phi, amp in c) + " |")
    L += ["", "## Site-level exact sign-flip test (one-sided), and confident tiles / Wilcoxon on Mars-2 and the Moon", "",
          "| model | p 12 sites | p Mars-2 | p Moon | confident b/c (n) Mars-2 | Moon | median r_top-r_bot, p (Mars-2) | (Moon) |",
          "|---|---|---|---|---|---|---|---|"]
    for k, *_ in ALL:
        cf = [R["conf"][(p, k)] for p in ("real2_", "real3_")]
        w = [R["wil"][(p, k)] for p in ("real2_", "real3_")]
        L.append(f"| {lab[k]} | {R['perm'][(k, 'both')]:.4f} | {R['perm'][(k, 'real2_')]:.3f} | "
                 f"{R['perm'][(k, 'real3_')]:.3f} | {cf[0][0]}/{cf[0][1]} ({cf[0][2]}) | {cf[1][0]}/{cf[1][1]} ({cf[1][2]}) | "
                 f"{w[0][0]:+.3f}, {w[0][1]:.0e} | {w[1][0]:+.3f}, {w[1][1]:.0e} |")
    L += ["", "## Cluster bootstrap of b/(b+c) on each confirmatory set alone (95% CI)", "",
          "| model | Mars-2 | Moon |", "|---|---|---|"]
    L += [f"| {lab[k]} | " + " | ".join("{:.2f} [{:.2f}, {:.2f}]".format(*R["boot2"][(k, p)]) for p in ("real2_", "real3_"))
          + " |" for k, *_ in ALL]
    L += ["", "## Sensitivity of the pre-specified decisions", "", "| variant | Mars-2 confirmed | Moon transfer |",
          "|---|---|---|"]
    L += [f"| {n} | {a}/{b} | {c}/{a} = {pc:.0f}% |" for n, (a, b, c, pc) in R["sens"].items()]
    L += ["", "## Absolute relief-sign accuracy (%): top (fitted / metadata light), native rotation 0, mean, bottom", "",
          "| model | Mars-2 | Moon |", "|---|---|---|"]
    for k, *_ in ALL:
        L.append(f"| {lab[k]} | " + " | ".join(
            "{top:.0f} / {top_meta:.0f}, {native:.0f}, {mean:.0f}, {bottom:.0f}".format(**R["acc"][(p, k)])
            for p in ("real2_", "real3_")) + " |")
    L += ["", "## Cross-model Spearman correlations of the net flip rate (95% bootstrap CI over models)", ""]
    L += [f"- {n}: {r:+.2f} [{lo:+.2f}, {hi:+.2f}]" for n, (r, lo, hi) in R["corr"].items()]
    L += ["", "## Synthetic accuracy (%) per stimulus type, light from the top", ""]
    L += [f"- {lab[k]}: " + ", ".join(f"{t} {v:.0f}" for t, v in R["types"][k].items()) for k, *_ in ALL]
    open(a.out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
