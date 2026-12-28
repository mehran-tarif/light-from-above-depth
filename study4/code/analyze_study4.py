"""Study 4: the pre-specified analysis of PREREG_STUDY4.md, sections 7-10. The flip test, bootstrap and tuning are those of
Studies 1-3 (final_analysis.py, analyze_study3.py, imported unchanged). Refuses to run until all 15 networks of the part and
the released checkpoint are scored on every set (section 13).

usage:  python analyze_study4.py --arch da2s --results <folder> --out <summary.md>
"""
import argparse
import collections
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "study3", "code")))
import analyze_study3 as A  # noqa: E402
F = A.F

CONDS, SEEDS, MARGIN = ["top", "bottom", "all"], range(5), 0.15
SETS = ["render_mars2", "image_mars2", "render_moon", "image_moon", "render_earth", "image_earth"]
N = {"mars2": 300, "moon": 273, "earth": 300}


def path(res, st, name):
    if st in ("image_mars2", "image_moon"):
        return os.path.join(res, st, "results", f"real2_{name}.csv")
    return os.path.join(res, st, name + ".csv")


def read(res, st, name):
    """-> flips {site: +1/-1/0 array}, accuracy with light from the top, from the bottom (%), tuning (peak, amplitude)"""
    n = N[st.split("_")[1]]
    if st.startswith("render"):
        t = A.load(path(res, st, name), n)
        fl = A.flips(t, "light")
        top, bot = ([v["sweep"][a] > 0 for v in t.values()] for a in (0, 180))
        th, y = zip(*((a, r > 0) for v in t.values() for a, r in v["sweep"].items()))
    else:
        old, F.find = F.find, lambda _: path(res, st, name)
        F.NTILES["study4"] = n
        try:
            fl = F.real_tiles("study4", name)[0]
        finally:
            F.find = old; del F.NTILES["study4"]
        g = collections.defaultdict(list)
        for r in csv.DictReader(open(path(res, st, name))):
            g[r["tile"]].append((float(r["light_az"]), float(r["corr"])))
        assert len(g) == n and all(len(v) == 12 for v in g.values()), (st, name)
        top, bot = ([min(v, key=lambda x: F.angd(x[0], a))[1] > 0 for v in g.values()] for a in (0, 180))
        th, y = zip(*((a, r > 0) for v in g.values() for a, r in v))
    th, y = np.deg2rad(th), np.array(y, float)
    _, c, s = np.linalg.lstsq(np.stack([np.ones_like(th), np.cos(th), np.sin(th)], 1), y, rcond=None)[0]
    return fl, 100 * np.mean(top), 100 * np.mean(bot), (np.degrees(np.arctan2(s, c)), 100 * np.hypot(c, s))


def verdict(fl):
    """section 7: up / down / near zero"""
    b = sum(int((x == 1).sum()) for x in fl.values())
    c = sum(int((x == -1).sum()) for x in fl.values())
    up_sites = sum((x == 1).sum() > (x == -1).sum() for x in fl.values())
    dn_sites = sum((x == -1).sum() > (x == 1).sum() for x in fl.values())
    p, n = F.pbin(b, c), sum(len(x) for x in fl.values())
    lo, hi = A.boot_net(list(fl.values()), 5000, np.random.default_rng(0))
    return dict(b=b, c=c, p=p, net=(b - c) / n, lo=lo, hi=hi, up_sites=up_sites, dn_sites=dn_sites,
                up=bool(p < 0.01 and b > c and up_sites >= 4), down=bool(p < 0.01 and c > b and dn_sites >= 4),
                zero=bool(lo >= -MARGIN and hi <= MARGIN))


def decide(v, entry):
    """section 9 for one test set; v[cond] = list of 5 verdicts; entry[cond] = number of networks that pass section 8"""
    ok = {c: entry[c] >= 4 for c in CONDS}
    up, down = sum(x["up"] for x in v["top"]), sum(x["down"] for x in v["bottom"])
    still, zero = sum(x["up"] for x in v["bottom"]), sum(x["zero"] for x in v["all"])
    if not (ok["top"] and ok["bottom"]):
        h4a = "NOT TESTABLE (entry condition)"
        if ok["bottom"] and still >= 4:
            h4a = "CONTRADICTED"
    elif up == 5 and down == 5:
        h4a = "HOLDS: the training light sets the direction"
    elif still >= 4:
        h4a = "CONTRADICTED"
    else:
        h4a = "NO CLAIM"
    h4b = "NOT TESTABLE (entry condition)" if not ok["all"] else (
        "HOLDS: varied light removes the prior" if zero >= 4 else "NO CLAIM")
    return (f"H4a {h4a} (Top up {up}/5, Bottom down {down}/5, Bottom still up {still}/5)",
            f"H4b {h4b} (All near zero {zero}/5)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", required=True, choices=["da2s", "dpt_hybrid", "unet"])
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    nets = {c: [f"{a.arch}_{c}_s{s}" for s in SEEDS] for c in CONDS}
    rel = [] if a.arch == "unet" else [a.arch + "_released"]
    every = rel + [n for c in CONDS for n in nets[c]]
    missing = [path(a.results, s, n) for s in SETS + ["val"] for n in every if not os.path.exists(path(a.results, s, n))]
    if missing:
        raise SystemExit(f"not run: {len(missing)} result files are missing, e.g. {missing[0]}")
    if os.path.exists(a.out):
        raise SystemExit("the single run was already made: " + a.out)

    L = [f"# Study 4 (training light), part {a.arch}: pre-specified analysis", "", "## Entry condition (section 8)", "",
         "| network | accuracy, light from top range | bottom range | all | own light >= 80% | output SD / released |",
         "|---|---|---|---|---|---|"]
    entry, sd0 = {c: 0 for c in CONDS}, None
    for n in every:
        g = collections.defaultdict(list)
        for r in csv.DictReader(open(path(a.results, "val", n))):
            g[r["light"]].append((float(r["corr"]) > 0, float(r["out_sd"])))
        acc = {c: 100 * np.mean([x[0] for x in g[c]]) for c in CONDS}
        sd = np.array([x[1] for c in CONDS for x in g[c]])
        sd0 = sd if n in rel else sd0
        own = next((c for c in CONDS if n in nets[c]), None)
        if own:
            entry[own] += acc[own] >= 80
        L.append(f"| {n} | {acc['top']:.0f}% | {acc['bottom']:.0f}% | {acc['all']:.0f}% | "
                 f"{'—' if own is None else 'yes' if acc[own] >= 80 else 'no'} | "
                 f"{'—' if sd0 is None else f'{np.median(sd / sd0):.2f}'} |")
    L.append("")
    for st in SETS:
        role = {"render_mars2": "PRIMARY decision", "image_mars2": "separate decision"}.get(st, "secondary, no decision")
        L += [f"## {st} ({role})", "", "| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light "
              "top / bottom | tuning peak (amp.) |", "|---|---|---|---|---|---|---|---|"]
        v = {}
        for n in every:
            fl, top, bot, (pk, amp) = read(a.results, st, n)
            r = v[n] = verdict(fl)
            tags = [k for k, x in (("up", r["up"]), ("down", r["down"]), ("near zero", r["zero"])) if x]
            L.append(f"| {n} | {r['b']} / {r['c']} | {r['p']:.1e} | {r['up_sites']} / {r['dn_sites']} | {r['net']:+.2f} "
                     f"{A.fmt_ci(r['lo'], r['hi'])} | {', '.join(tags) or '—'} | {top:.0f}% / {bot:.0f}% | {pk:+.0f} deg "
                     f"({amp:.0f} pts) |")
        ha, hb = decide({c: [v[n] for n in nets[c]] for c in CONDS}, entry)
        mark = "**" if st.endswith("mars2") else ""
        L += ["", f"- {mark}{ha}{mark}", f"- {mark}{hb}{mark}", ""]
    with open(a.out, "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
