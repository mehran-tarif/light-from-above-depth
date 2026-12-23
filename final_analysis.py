"""Every number of the light-from-above study, from the result CSVs, in one run.

usage:  python final_analysis.py [--boot 5000] [--out results/final_summary.md]

Reads results/ first, then results_gpu/ (copies of the GPU-server CSVs), then results_vggt_omega/.  A model or dataset whose CSV is missing or
incomplete is reported as "—" and left out of every count, never guessed.  VGGT-Omega was added after all
pre-registrations, so it is reported in its own rows and is never part of any pre-registered count.

Metric (pre-registration 5, unchanged since): per tile take the rotation whose light azimuth is closest to 0 deg (light
from the top of the image) and the one closest to 180 deg; sign correct = Pearson corr(plane-detrended predicted
closeness, true height) > 0.  b = correct at top and wrong at bottom, c = the reverse; two-sided binomial test of b vs c.
"""
import argparse
import collections
import csv
import os

import numpy as np
from scipy.stats import binomtest, pearsonr, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
DIRS = [os.path.join(HERE, "results"), os.path.join(HERE, "results_gpu"),
        os.path.join(HERE, "results_vggt_omega")]  # release layout: VGGT-Omega CSVs kept apart (CC BY-NC 4.0)

# key, label, family, where it ran
MODELS = [("da2s", "DA2-S", "Depth Anything V2", "Mac"), ("da2b", "DA2-B", "Depth Anything V2", "Mac"),
          ("da2l", "DA2-L", "Depth Anything V2", "Mac"), ("da3s", "DA3-S", "Depth Anything 3", "Mac"),
          ("da3b", "DA3-B", "Depth Anything 3", "Mac"), ("da3l", "DA3-L", "Depth Anything 3", "Mac"),
          ("moge", "MoGe-2", "MoGe", "Mac"), ("moge3l", "MoGe-3 L", "MoGe", "GPU server"),
          ("moge3g", "MoGe-3 g", "MoGe", "GPU server"), ("dpt_hybrid", "DPT-Hybrid", "MiDaS", "Mac"),
          ("dpt_large", "DPT-Large", "MiDaS", "Mac"), ("depthpro", "Depth Pro", "Depth Pro", "Mac"),
          ("dp2s", "DP2-S", "Depth Pro 2", "Mac"), ("dp2b", "DP2-B", "Depth Pro 2", "Mac"),
          ("dp2l", "DP2-L", "Depth Pro 2", "Mac"), ("dp2h", "DP2-H", "Depth Pro 2", "Mac"),
          ("marigold", "Marigold v1 (LCM)", "Marigold", "Mac"), ("marigold2", "Marigold V2", "Marigold", "GPU server"),
          ("unid2s", "UniDepth V2 S", "UniDepth", "GPU server"), ("unid2b", "UniDepth V2 B", "UniDepth", "GPU server"),
          ("unid2l", "UniDepth V2 L", "UniDepth", "GPU server")]
EXTRA = [("vggto", "VGGT-Ω 1B-512 (added after pre-registration)", "VGGT", "Mac")]
SYN_FILE = {"depthpro": "depthpro_n100.csv"}          # Depth Pro 1: 100 synthetic images (pre-registered deviation)
SYN_N = {"depthpro": 100}
DATA = [("real_", "Mars old (3 sites, 170 tiles)", 3), ("real2_", "Mars new (6 sites, 300 tiles; pre-reg 5)", 6),
        ("real3_", "Moon (6 sites, 273 tiles; pre-reg 6)", 6)]
NTILES = {"real_": 170, "real2_": 300, "real3_": 273}
# pre-registration 7: sign predicted from the Mars-new centre coefficient (|t| >= 3), written before any run.
# Correction 1 (PREREGISTRATION.md): the registered Depth Pro sign (-1) came from its inverted output; the same rule on
# the corrected output gives +1 (coefficient +7.4 pts/SD, t = +4.3; centre_covariate.py). With -1 the count is 11 of 18.
PRED7 = {**{k: +1 for k in "da2s da2b da2l da3s da3b da3l moge moge3l moge3g dpt_hybrid dp2s dp2b dp2l dp2h depthpro".split()},
         **{k: -1 for k in "marigold unid2s unid2b".split()}}


def find(name):
    for d in DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p


def angd(a, b):
    return abs((a - b + 180) % 360 - 180)


def pbin(b, c):
    return binomtest(b, b + c, 0.5).pvalue if b + c else 1.0


# ---------------------------------------------------------------- real tiles
def real_tiles(prefix, key):
    """{site: array of +1 (b) / -1 (c) / 0 per tile}, top acc, mean acc over 12 rotations; None if incomplete."""
    p = find(f"{prefix}{key}.csv")
    if not p:
        return None
    t, site = collections.defaultdict(list), {}
    for r in csv.DictReader(open(p)):
        t[r["tile"]].append((float(r["light_az"]), float(r["corr"])))
        site[r["tile"]] = r["terrain"]
    t = {k: v for k, v in t.items() if len(v) == 12}
    if len(t) < NTILES[prefix]:
        return None
    flips, top, acc = collections.defaultdict(list), [], []
    for k, v in t.items():
        a = min(v, key=lambda x: angd(x[0], 0))[1] > 0
        z = min(v, key=lambda x: angd(x[0], 180))[1] > 0
        flips[site[k]].append(1 if a and not z else (-1 if z and not a else 0))
        top.append(a)
        acc += [x[1] > 0 for x in v]
    return {s: np.array(x) for s, x in sorted(flips.items())}, 100 * np.mean(top), 100 * np.mean(acc)


def real_stats(prefix, key, nsites):
    r = real_tiles(prefix, key)
    if r is None:
        return None
    flips, top, mean = r
    b = sum(int((x == 1).sum()) for x in flips.values())
    c = sum(int((x == -1).sum()) for x in flips.values())
    agree = sum((x == 1).sum() > (x == -1).sum() for x in flips.values())
    p = pbin(b, c)
    conf = p < 0.01 and b > c and agree >= 4 if nsites == 6 else None   # pre-reg 5/6 rule needs 6 sites
    return dict(n=sum(len(x) for x in flips.values()), b=b, c=c, p=p, agree=agree, nsites=len(flips), top=top,
                mean=mean, gain=top - mean, conf=conf, eff=(b - c) / sum(len(x) for x in flips.values()),
                per={s: (int((x == 1).sum()), int((x == -1).sum())) for s, x in flips.items()})


def boot(arrs, nb, rng):
    """two-stage cluster bootstrap (sites, then tiles within site): 95% CI of b/(b+c) and P(b <= c)."""
    sh, le = np.empty(nb), 0
    for i in range(nb):
        bb = cc = 0
        for j in rng.integers(0, len(arrs), len(arrs)):
            x = arrs[j][rng.integers(0, len(arrs[j]), len(arrs[j]))]
            bb += (x == 1).sum(); cc += (x == -1).sum()
        sh[i] = bb / (bb + cc) if bb + cc else 0.5
        le += bb <= cc
    lo, hi = np.percentile(sh, [2.5, 97.5])
    return lo, hi, le / nb


# ---------------------------------------------------------------- synthetic
def synthetic(key):
    p = find(SYN_FILE.get(key, f"{key}.csv"))
    if not p:
        return None
    S, T = collections.defaultdict(dict), collections.defaultdict(dict)
    for r in csv.DictReader(open(p)):
        (S if r["cond"] == "shaded" else T)[r["img"]][int(r["az"])] = float(r["corr"]) > 0
    S = [v for v in S.values() if len(v) == 12]
    T = [v for v in T.values() if len(v) == 12]
    if len(S) < SYN_N.get(key, 500) or len(T) < SYN_N.get(key, 500):
        return None
    b = sum(v[0] and not v[180] for v in S); c = sum((not v[0]) and v[180] for v in S)
    tb = sum(v[0] and not v[180] for v in T); tc = sum((not v[0]) and v[180] for v in T)
    return dict(n=len(S), top=100 * np.mean([v[0] for v in S]), bot=100 * np.mean([v[180] for v in S]), b=b, c=c,
                p=pbin(b, c), tb=tb, tc=tc, eff=(b - c) / len(S), teff=(tb - tc) / len(T))


# ---------------------------------------------------------------- centre test (pre-reg 7)
def centre(key):
    p = find(f"center_{key}.csv")
    if not p:
        return None
    rows = list(csv.DictReader(open(p)))
    noise = np.array([float(r["D"]) for r in rows if r["stim"] != "uniform"])
    uni = [float(r["D"]) for r in rows if r["stim"] == "uniform"]
    if len(noise) < 20:
        return None
    pos = int((noise > 0).sum())
    return dict(mean=noise.mean(), pos=pos, p=pbin(pos, len(noise) - pos), uni=uni[0] if uni else float("nan"))


# ---------------------------------------------------------------- report
def f_p(p):
    return f"{p:.0e}" if p < 1e-3 else f"{p:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=5000, help="bootstrap replicates (0 = skip)")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "final_summary.md"))
    a = ap.parse_args()
    L = ["# Light-from-above prior: final numbers (generated by final_analysis.py)", ""]
    allm = MODELS + EXTRA
    R = {(pre, k): real_stats(pre, k, ns) for pre, _, ns in DATA for k, *_ in allm}

    for pre, title, ns in DATA:
        L += [f"## {title}", "", "| model | tiles | b / c | p | sites b>c | top acc | mean acc (12 rot.) | fix gain | "
              "confirmed |", "|---|---|---|---|---|---|---|---|---|"]
        for k, lab, *_ in allm:
            s = R[(pre, k)]
            if s is None:
                L.append(f"| {lab} | — | | | | | | | |"); continue
            cf = "—" if s["conf"] is None else ("yes" if s["conf"] else "no")
            L.append(f"| {lab} | {s['n']} | {s['b']} / {s['c']} | {f_p(s['p'])} | {s['agree']}/{s['nsites']} | "
                     f"{s['top']:.0f}% | {s['mean']:.0f}% | {s['gain']:+.0f} | {cf} |")
        if ns == 6:
            L += ["", "per site b/c: " + "; ".join(
                f"{lab}: " + " ".join(f"{st}:{x}/{y}" for st, (x, y) in R[(pre, k)]["per"].items())
                for k, lab, *_ in allm if R[(pre, k)])]
        L.append("")

    # pre-registered decisions (the 21 models only)
    mars = [k for k, *_ in MODELS if R[("real2_", k)] and R[("real2_", k)]["conf"]]
    done5 = [k for k, *_ in MODELS if R[("real2_", k)]]
    den = [k for k in mars if R[("real3_", k)]]
    num = [k for k in den if R[("real3_", k)]["conf"]]
    L += ["## Pre-registered decisions (21 models; VGGT-Ω excluded)", "",
          f"- Pre-reg 5, Mars new: confirmed {len(mars)} of {len(done5)} models finished: " + ", ".join(mars),
          f"- Pre-reg 6, Moon: confirmed on the Moon {len(num)} of {len(den)} Mars-confirmed models = "
          f"{100 * len(num) / max(len(den), 1):.0f}% (rule >= 70%) -> "
          f"{'REPLICATED' if den and len(num) / len(den) >= 0.7 else 'not replicated'}"
          + (f"; Mars-confirmed models not yet finished on the Moon: {', '.join(set(mars) - set(den))}"
             if set(mars) - set(den) else ""),
          "- Moon-confirmed but outside the denominator (not confirmed on Mars new): "
          + (", ".join(k for k, *_ in MODELS if R[("real3_", k)] and R[("real3_", k)]["conf"] and k not in mars)
             or "none"), ""]

    # cluster bootstrap and site-level sign test
    if a.boot:
        rng = np.random.default_rng(0)
        L += [f"## Cluster bootstrap (sites, then tiles; {a.boot} replicates, seed 0) and site sign test", "",
              "| model | data | sites | b / c | share b/(b+c) [95% CI] | P(b <= c) | sites b>c / non-tied | one-sided "
              "site sign p |", "|---|---|---|---|---|---|---|---|"]
        for k, lab, *_ in allm:
            for name, pres in [("Mars, 9 sites", ["real_", "real2_"]), ("Moon, 6 sites", ["real3_"])]:
                rs = [real_tiles(pre, k) for pre in pres]
                if any(r is None for r in rs):
                    continue
                arrs = [x for r in rs for x in r[0].values()]
                b = sum(int((x == 1).sum()) for x in arrs); c = sum(int((x == -1).sum()) for x in arrs)
                win = sum((x == 1).sum() > (x == -1).sum() for x in arrs)
                nt = sum((x == 1).sum() != (x == -1).sum() for x in arrs)
                ps = binomtest(win, nt, 0.5, alternative="greater").pvalue if nt else 1.0
                lo, hi, ple = boot(arrs, a.boot, rng)
                L.append(f"| {lab} | {name} | {len(arrs)} | {b} / {c} | {b / max(b + c, 1):.2f} [{lo:.2f}, {hi:.2f}]"
                         f" | {ple:.4f} | {win}/{nt} | {ps:.3f} |")
        L.append("")

    # synthetic
    SY = {k: synthetic(k) for k, *_ in allm}
    L += ["## Synthetic heightfields (500 images, 12 light azimuths; pre-reg 4 stimuli)", "",
          "| model | images | correct, light top | correct, light bottom | b / c shaded | p | b / c texture control |",
          "|---|---|---|---|---|---|---|"]
    for k, lab, *_ in allm:
        s = SY[k]
        L.append(f"| {lab} | — | | | | | |" if s is None else
                 f"| {lab} | {s['n']} | {s['top']:.0f}% | {s['bot']:.0f}% | {s['b']} / {s['c']} | {f_p(s['p'])} | "
                 f"{s['tb']} / {s['tc']} |")
    L.append("")

    # exploratory: does the synthetic effect predict the real one?  (not pre-registered)
    def corr_block(keys, tag):
        keys = [k for k in keys if SY[k] and all(R[(pre, k)] for pre, *_ in DATA)]
        if len(keys) < 5:
            return [f"- {tag}: too few models"]
        rng = np.random.default_rng(0)
        x = np.array([SY[k]["eff"] for k in keys]); xt = np.array([SY[k]["teff"] for k in keys])
        out = [f"- {tag}: {len(keys)} models"]

        def perm(u, v):
            r0 = spearmanr(u, v)[0]
            return np.mean([abs(spearmanr(u, rng.permutation(v))[0]) >= abs(r0) for _ in range(20000)])
        Y = {pre: np.array([R[(pre, k)]["eff"] for k in keys]) for pre, *_ in DATA}
        for pre, title, _ in DATA:
            out.append(f"  - synthetic vs {title.split(' (')[0]}: Spearman {spearmanr(x, Y[pre])[0]:+.2f} "
                       f"(permutation p={perm(x, Y[pre]):.3f}), Pearson {pearsonr(x, Y[pre])[0]:+.2f}")
        ym = np.mean([Y[pre] for pre, *_ in DATA], 0)
        out.append(f"  - synthetic vs mean of the three real sets: Spearman {spearmanr(x, ym)[0]:+.2f} "
                   f"(permutation p={perm(x, ym):.3f}); texture control vs real: {spearmanr(xt, ym)[0]:+.2f}")
        out.append(f"  - real vs real: Mars old~Mars new {spearmanr(Y['real_'], Y['real2_'])[0]:+.2f}, Mars new~Moon "
                   f"{spearmanr(Y['real2_'], Y['real3_'])[0]:+.2f}, Mars old~Moon "
                   f"{spearmanr(Y['real_'], Y['real3_'])[0]:+.2f}")
        return out
    L += ["## Exploratory (not pre-registered): synthetic effect vs real effect across models",
          "effect = (b - c) / n, the net paired flip rate", ""]
    L += corr_block([k for k, *_ in MODELS], "21 models")
    L += corr_block([k for k, *_ in allm], "with VGGT-Ω")
    L.append("")

    # pre-registration 7
    C = {k: centre(k) for k, *_ in allm}
    L += ["## Pre-reg 7: centre prior on structureless images (D > 0 = image centre predicted nearer)", "",
          "| model | predicted sign | mean D (20 noise images) | D > 0 | sign-test p | uniform grey D | agrees |",
          "|---|---|---|---|---|---|---|"]
    agree = elig = 0
    for k, lab, *_ in allm:
        s, pr = C[k], PRED7.get(k)
        if s is None:
            L.append(f"| {lab} | {'+' if pr == 1 else '−' if pr == -1 else 'not eligible'} | — | | | | |"); continue
        ag = "—" if pr is None else ("yes" if np.sign(s["mean"]) == pr else "no")
        if pr is not None:
            elig += 1; agree += ag == "yes"
        L.append(f"| {lab} | {'+' if pr == 1 else '−' if pr == -1 else 'not eligible'} | {s['mean']:+.2f} | "
                 f"{s['pos']}/20 | {f_p(s['p'])} | {s['uni']:+.2f} | {ag} |")
    L += ["", f"- agreeing: {agree} of {elig} eligible models finished (rule: >= 15 of 18) -> "
          + ("CONFIRMED" if agree >= 15 else "not confirmed" if agree + (18 - elig) < 15 else "open"),
          "- VGGT-Ω is not eligible (no pre-registered prediction).", ""]

    txt = "\n".join(L)
    open(a.out, "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
