"""Study 3 (relighting control): the pre-registered analysis of PREREG_STUDY3.md, sections 4-5, plus the exploratory
items. Reuses the 03 code unchanged (../../../github/final_analysis.py and robustness.py: binomial test, two-stage
cluster bootstrap design, site sign-flip test, Holm, Spearman CI); only the reading of the Study 3 CSVs is new, because
their rows are (tile, terrain, cond, geo_rot, light_az, corr) instead of 12 image rotations.

usage: python analyze_study3.py            -> ../results_summary_study3.md
       python analyze_study3.py --test     -> runs the readers on the Mars-1 pilot file only (no Study 3 data)
"""
import collections, csv, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S3 = os.path.dirname(HERE)
ROOT = os.path.join(S3, "..")
GH = ROOT
sys.path.insert(0, GH)
sys.dont_write_bytecode = True
import final_analysis as F          # noqa: E402
import robustness as R              # noqa: E402

DIRS3 = [os.path.join(S3, "results"), os.path.join(ROOT, "results_vggt_omega")]
S2 = os.path.join(ROOT, "study2")
REAL_DIRS = F.DIRS + [os.path.join(S2, "results")]
NT = {"mars2": 300, "moon": 273, "earth": 300}
REAL_PREFIX = {"mars2": "real2_", "moon": "real3_", "earth": "earth_rgb_"}   # 03 / Study 2 primary inputs
SETNAME = {"mars2": "Mars-2 renders (primary)", "moon": "Moon renders (secondary)", "earth": "Earth renders (secondary)"}
MODELS = [(k, lab) for k, lab, *_ in F.MODELS]                                 # the 21 models, 03 order
LAB = dict(MODELS + [("vggto", "VGGT-Ω (reported separately)")])
MARS2_CONFIRMED = "da2s da2b da2l da3s da3b da3l moge moge3g dpt_hybrid dpt_large dp2l dp2h marigold marigold2 " \
                  "unid2s unid2b unid2l".split()      # 03, pre-registration 5 (17 of 21)
assert len(MARS2_CONFIRMED) == 17 and all(k in LAB for k in MARS2_CONFIRMED)


def find3(name):
    for d in DIRS3:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p


def load(path, ntiles=None):
    """{tile: {'site', 'sweep': {az: r}, 'geo180': r}}; NaN kept (counts as a wrong sign: r > 0 is False)"""
    t = collections.defaultdict(lambda: {"sweep": {}})
    for r in csv.DictReader(open(path)):
        d = t[r["tile"]]
        d["site"] = r["terrain"]
        if r["cond"] == "sweep":
            d["sweep"][int(r["light_az"])] = float(r["corr"])
        else:
            assert r["cond"] == "geo180" and int(r["geo_rot"]) == 180 and int(r["light_az"]) == 0
            d["geo180"] = float(r["corr"])
    t = {k: v for k, v in t.items() if len(v["sweep"]) == 12 and "geo180" in v}
    if ntiles is not None:
        assert len(t) == ntiles, (path, len(t))
    return t


def flips(t, kind):
    """{site: array of +1 / -1 / 0}. light: az 0 vs az 180, terrain fixed. geometry: light at top, terrain 0 vs 180."""
    out = collections.defaultdict(list)
    for v in t.values():
        a = v["sweep"][0] > 0
        z = (v["sweep"][180] if kind == "light" else v["geo180"]) > 0
        out[v["site"]].append(1 if a and not z else (-1 if z and not a else 0))
    return {s: np.array(x) for s, x in sorted(out.items())}


def test(fl):
    b = sum(int((x == 1).sum()) for x in fl.values())
    c = sum(int((x == -1).sum()) for x in fl.values())
    agree = sum((x == 1).sum() > (x == -1).sum() for x in fl.values())
    p = F.pbin(b, c)
    n = sum(len(x) for x in fl.values())
    per = [(int((x == 1).sum()), int((x == -1).sum()), len(x)) for x in fl.values()]
    return dict(b=b, c=c, n=n, p=p, agree=agree, nsites=len(fl), conf=bool(p < 0.01 and b > c and agree >= 4),
                net=(b - c) / n, site_p=R.site_perm(per),
                persite=" ".join(f"{s}:{int((x == 1).sum())}/{int((x == -1).sum())}" for s, x in fl.items()))


def boot_net(arrs, nb, rng):
    """two-stage cluster bootstrap (sites, then tiles within site; as F.boot) of the net flip rate (b - c) / n"""
    v = np.empty(nb)
    for i in range(nb):
        s = n = 0
        for j in rng.integers(0, len(arrs), len(arrs)):
            x = arrs[j][rng.integers(0, len(arrs[j]), len(arrs[j]))]
            s += x.sum(); n += len(x)
        v[i] = s / n
    return tuple(np.percentile(v, [2.5, 97.5]))


def tuning(t):
    """cosine fit of accuracy against the exact light azimuth (12 per tile, terrain fixed); as robustness.tuning"""
    th, y = [], []
    for v in t.values():
        for a, r in v["sweep"].items():
            th.append(np.deg2rad(a)); y.append(float(r > 0))
    th, y = np.array(th), np.array(y)
    A = np.stack([np.ones_like(th), np.cos(th), np.sin(th)], 1)
    a0, a1, a2 = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(np.degrees(np.arctan2(a2, a1)) % 360), float(100 * np.hypot(a1, a2))


def top_acc(t):
    return 100 * np.mean([v["sweep"][0] > 0 for v in t.values()])


def real_net(prefix, key):
    """net flip rate and top accuracy on the real images of 03 / Study 2 (F.real_tiles, unchanged)"""
    old = F.find, dict(F.NTILES)
    F.find = lambda n: next((os.path.join(d, n) for d in REAL_DIRS if os.path.exists(os.path.join(d, n))), None)
    F.NTILES.update({"earth_rgb_": 300})
    try:
        r = F.real_tiles(prefix, key)
    finally:
        F.find = old[0]; F.NTILES.clear(); F.NTILES.update(old[1])
    if r is None:
        return None
    fl, top, _ = r
    n = sum(len(x) for x in fl.values())
    return sum(int(x.sum()) for x in fl.values()) / n, top


def fmt_ci(lo, hi):
    return f"[{lo:+.2f}, {hi:+.2f}]"


def analyse_set(name, L, rng):
    keys = [k for k, _ in MODELS] + ["vggto"]
    data = {k: load(find3(f"relight_{name}_{k}.csv"), NT[name]) for k in keys}
    res = {k: test(flips(data[k], "light")) for k in keys}
    geo = {k: test(flips(data[k], "geometry")) for k in keys}
    hz = dict(zip([k for k, _ in MODELS], R.holm([res[k]["p"] for k, _ in MODELS])))
    L += [f"## {SETNAME[name]}", "",
          "| model | light b / c | p | sites b>c | site sign-flip p | confirmed | Holm (0.01) | net light [95% CI] | "
          "geometry b_g / c_g | net geometry [95% CI] | top acc | tuning peak (amp.) | in 03 denominator |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    cis = {}
    for k in keys:
        s, g = res[k], geo[k]
        cl = boot_net(list(flips(data[k], "light").values()), 5000, rng)
        cg = boot_net(list(flips(data[k], "geometry").values()), 5000, rng)
        cis[k] = (cl, cg)
        pk, amp = tuning(data[k])
        h = ("yes" if hz[k] and s["conf"] else "no") if k in hz else "—"
        L.append(f"| {LAB[k]} | {s['b']} / {s['c']} | {s['p']:.1e} | {s['agree']}/{s['nsites']} | {s['site_p']:.3f} | "
                 f"{'yes' if s['conf'] else 'no'} | {h} | {s['net']:+.2f} {fmt_ci(*cl)} | {g['b']} / {g['c']} | "
                 f"{g['net']:+.2f} {fmt_ci(*cg)} | {top_acc(data[k]):.0f}% | {((pk + 180) % 360) - 180:+.0f} deg "
                 f"({amp:.0f} pts) | {'*' if k in MARS2_CONFIRMED else ''} |")
    conf = [k for k in MARS2_CONFIRMED if res[k]["conf"]]
    hconf = [k for k in MARS2_CONFIRMED if res[k]["conf"] and hz[k]]
    sconf = [k for k in MARS2_CONFIRMED if res[k]["conf"] and res[k]["site_p"] < 0.05]
    share = 100 * len(conf) / 17
    if name == "mars2":
        verdict = "H3 HOLDS: the prior is a light prior" if len(conf) >= 12 else "H3 NOT MET (rule: at least 12 of 17)"
    else:
        verdict = "secondary set, same rule, no decision"
    lg = [k for k in conf if res[k]["net"] > geo[k]["net"]]
    within = [k for k in conf if F.angd(tuning(data[k])[0], 0) <= 30]
    L += ["", "- per site light b/c: " + "; ".join(f"{LAB[k]}: {res[k]['persite']}" for k in keys), "",
          f"- **Rule (>= 70% of the 17 Mars-2-confirmed models, i.e. >= 12): {len(conf)} of 17 = {share:.0f}% -> "
          f"{verdict}**",
          f"- confirmed: {', '.join(LAB[k] for k in conf) or 'none'}",
          f"- not confirmed: {', '.join(LAB[k] for k in MARS2_CONFIRMED if k not in conf) or 'none'}",
          f"- confirmed outside the denominator: "
          f"{', '.join(LAB[k] for k, _ in MODELS if res[k]['conf'] and k not in MARS2_CONFIRMED) or 'none'}",
          f"- with Holm over 21 models: {len(hconf)} of 17",
          f"- confirmed and site sign-flip p < 0.05: {len(sconf)} of 17",
          f"- geometry control: among the {len(conf)} confirmed models, net light rate > net geometry rate in "
          f"{len(lg)} ({', '.join(LAB[k] for k in lg) or 'none'})",
          f"- light tuning: peak within 30 deg of the top in {len(within)} of {len(conf)} confirmed models"]
    for k, _ in MODELS:
        nan = sum(np.isnan(v["sweep"][0]) or np.isnan(v["sweep"][180]) or np.isnan(v["geo180"])
                  for v in data[k].values())
        if nan:
            keep = {t: v for t, v in data[k].items()
                    if not (np.isnan(v["sweep"][0]) or np.isnan(v["sweep"][180]) or np.isnan(v["geo180"]))}
            s = test(flips(keep, "light"))
            L.append(f"- NaN check, {LAB[k]}: {nan} tiles with an undefined correlation in a tested image; dropped -> "
                     f"{s['b']} / {s['c']}, p = {s['p']:.1e}, {s['agree']}/{s['nsites']} sites, confirmed "
                     f"{'yes' if s['conf'] else 'no'} (with the NaN rule: {'yes' if res[k]['conf'] else 'no'})")
    # exploratory: renders vs real images, same set, over the 21 models
    rn, rr, ta, tr = [], [], [], []
    for k, _ in MODELS:
        real = real_net(REAL_PREFIX[name], k)
        if real is None:
            continue
        rn.append(res[k]["net"]); rr.append(real[0]); ta.append(top_acc(data[k])); tr.append(real[1])
    if len(rn) == len(MODELS):
        rho, lo, hi = R.corr_ci(rr, rn)
        L += [f"- exploratory: Spearman over the 21 models between real net flip rate and render net light-flip rate: "
              f"rho = {rho:+.2f}, 95% CI [{lo:+.2f}, {hi:+.2f}]",
              f"- exploratory: top accuracy, renders vs real images (median over 21 models): {np.median(ta):.0f}% vs "
              f"{np.median(tr):.0f}%"]
    else:
        L.append(f"- exploratory comparison with real images skipped: real results found for {len(rn)} of 21 models")
    L.append("")
    return len(conf), share


def selftest():
    p = os.path.join(S3, "pilot", "pilot_mars1_da2s_n20.csv")
    t = load(p, 20)
    print("pilot readers OK:", len(t), "tiles;", {s: len(x) for s, x in flips(t, "light").items()},
          {s: len(x) for s, x in flips(t, "geometry").items()}, "(no statistic printed)")


def main():
    if "--test" in sys.argv:
        return selftest()
    L = ["# Study 3 (relighting control): pre-registered analysis", "",
         "Generated by code/analyze_study3.py from results/ and ../results_vggt_omega/. Rules: PREREGISTRATION_RELIGHT.md, "
         "sections 4-5. Bootstrap: two-stage cluster (sites, then tiles), 5000 resamples, one generator with seed 0 "
         "used in table order. VGGT-Ω is shown but never counted.", ""]
    rng = np.random.default_rng(0)
    summ = {n: analyse_set(n, L, rng) for n in ("mars2", "moon", "earth")}
    L += ["## Summary", ""] + [f"- {SETNAME[n]}: {c} of 17 = {s:.0f}%" + (" (decision set, rule >= 12)"
                                                                          if n == "mars2" else "")
                               for n, (c, s) in summ.items()] + [""]
    out = os.path.join(S3, "results_summary_study3.md")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
