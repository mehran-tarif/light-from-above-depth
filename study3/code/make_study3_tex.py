"""Numbers, table and figure of Study 3 (relighting control) for the paper, from the Study 3 CSVs only (no model is
run). Uses the readers and tests of analyze_study3.py (frozen) and the same bootstrap order and seed, so every interval
equals the one in ../results_summary_study3.md (checked below).

usage: python make_study3_tex.py
writes ../../../latex/generated/study3_numbers.tex, study3_table.tex, ../../../latex/figures/relight.pdf (+ preview)
"""
import os, re, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import analyze_study3 as A          # noqa: E402

F, R = A.F, A.R
TEX = os.path.join(HERE, "..")
OUT = os.path.join(TEX, "generated"); os.makedirs(OUT, exist_ok=True)
KEYS = [k for k, _ in A.MODELS]
ALL = KEYS + ["vggto"]
DEN = A.MARS2_CONFIRMED
SETS = ("mars2", "moon", "earth")

# ---------------------------------------------------------------- recompute, same order and seed as analyze_study3
rng = np.random.default_rng(0)
D, RES, GEO, CI, TUNE = {}, {}, {}, {}, {}
for n in SETS:
    for k in ALL:
        t = A.load(A.find3(f"relight_{n}_{k}.csv"), A.NT[n])
        D[n, k] = t
        RES[n, k] = A.test(A.flips(t, "light"))
        GEO[n, k] = A.test(A.flips(t, "geometry"))
    for k in ALL:
        CI[n, k] = (A.boot_net(list(A.flips(D[n, k], "light").values()), 5000, rng),
                    A.boot_net(list(A.flips(D[n, k], "geometry").values()), 5000, rng))
        TUNE[n, k] = A.tuning(D[n, k])
HOLM = {n: dict(zip(KEYS, R.holm([RES[n, k]["p"] for k in KEYS]))) for n in SETS}
CONF = {n: [k for k in DEN if RES[n, k]["conf"]] for n in SETS}

# cross-check against the logged single run
summ = open(os.path.join(A.S3, "results_summary_study3.md")).read()
for n, title in (("mars2", "Mars-2"), ("moon", "Moon"), ("earth", "Earth")):
    sec = summ.split(f"## {title} renders")[1].split("## ")[0]
    for k in ALL:
        row = next(l for l in sec.splitlines() if l.startswith(f"| {A.LAB[k]} |"))
        assert f"{RES[n, k]['b']} / {RES[n, k]['c']}" in row and A.fmt_ci(*CI[n, k][0]) in row \
            and A.fmt_ci(*CI[n, k][1]) in row, (n, k)
    assert f"{len(CONF[n])} of 17" in sec
REAL = {n: [A.real_net(A.REAL_PREFIX[n], k) for k in KEYS] for n in SETS}
RHO = {n: R.corr_ci([r[0] for r in REAL[n]], [RES[n, k]["net"] for k in KEYS]) for n in SETS}
for n, title in (("mars2", "Mars-2"), ("moon", "Moon"), ("earth", "Earth")):
    assert f"rho = {RHO[n][0]:+.2f}" in summ.split(f"## {title} renders")[1].split("## ")[0]


def fnum(x, d=2):
    return f"{x:+.{d}f}".replace("-", "$-$")


def ci(lo, hi, d=2):
    return f"[{fnum(lo, d)}, {fnum(hi, d)}]"


# ---------------------------------------------------------------- real-image decisions (03 / Study 2), for the misses
def real_conf(prefix, key):
    old = F.find, dict(F.NTILES)
    F.find = lambda n: next((os.path.join(d, n) for d in A.REAL_DIRS if os.path.exists(os.path.join(d, n))), None)
    F.NTILES.update({"earth_rgb_": 300})
    try:
        fl = F.real_tiles(prefix, key)[0]
    finally:
        F.find = old[0]; F.NTILES.clear(); F.NTILES.update(old[1])
    return A.test(fl)["conf"]


REALCONF = {n: {k: real_conf(A.REAL_PREFIX[n], k) for k in KEYS} for n in SETS}
MISS = {n: [k for k in KEYS if not REALCONF[n][k]] for n in SETS}                 # all 21
MISS_DEN = {n: [k for k in DEN if not REALCONF[n][k]] for n in SETS}              # among the 17
assert len([k for k in DEN if REALCONF["moon"][k]]) == 14 and len([k for k in DEN if REALCONF["earth"][k]]) == 12
SHORTN = {"marigold": "Marigold v1", "moge": "MoGe-2", "moge3g": "MoGe-3\\,g"}
print("real misses:", {n: MISS[n] for n in SETS}, {n: MISS_DEN[n] for n in SETS})

# ---------------------------------------------------------------- macros
geo_conf = {n: [GEO[n, k]["net"] for k in CONF[n]] for n in SETS}
geo_ci_conf = {n: [CI[n, k][1] for k in CONF[n]] for n in SETS}
light_conf = {n: [RES[n, k]["net"] for k in CONF[n]] for n in SETS}
not_e = [k for k in DEN if k not in CONF["earth"]]
M = {
    "RNDen": len(DEN),
    "RNConfMars": len(CONF["mars2"]), "RNConfMoon": len(CONF["moon"]), "RNConfEarth": len(CONF["earth"]),
    "RShareEarth": round(100 * len(CONF["earth"]) / len(DEN)),
    "RNHolmMars": sum(1 for k in CONF["mars2"] if HOLM["mars2"][k]),
    "RNHolmEarth": sum(1 for k in CONF["earth"] if HOLM["earth"][k]),
    "RNSiteMars": sum(1 for k in CONF["mars2"] if RES["mars2", k]["site_p"] < 0.05),
    "RNConfAllMars": sum(1 for k in KEYS if RES["mars2", k]["conf"]),
    "RNConfAllMoon": sum(1 for k in KEYS if RES["moon", k]["conf"]),
    "RNLightGeo": sum(1 for n in SETS for k in CONF[n] if RES[n, k]["net"] > GEO[n, k]["net"]),
    "RNLightGeoAll": sum(len(CONF[n]) for n in SETS),
    "RNGeoCIZero": sum(1 for n in SETS for lo, hi in geo_ci_conf[n] if lo <= 0 <= hi),
    "RGeoMaxAbs": f"{np.ceil(100 * max(abs(x) for n in SETS for x in geo_conf[n])) / 100:.2f}",   # rounded up
    "RLightMinMars": f"{min(light_conf['mars2']):.2f}", "RLightMaxMars": f"{max(light_conf['mars2']):.2f}",
    "RLightMedMars": f"{np.median(light_conf['mars2']):.2f}",
    "RNTune": sum(len(CONF[n]) for n in SETS),
    "RNTuneWithin": sum(1 for n in SETS for k in CONF[n] if F.angd(TUNE[n, k][0], 0) <= 30),
    "RTuneMax": round(max(F.angd(TUNE[n, k][0], 0) for n in SETS for k in CONF[n])),
    "RTopEarthNotMin": round(min(A.top_acc(D["earth", k]) for k in not_e)),
    "RTopEarthNotMax": round(max(A.top_acc(D["earth", k]) for k in not_e)),
    "RNotEarth": ", ".join({"da2b": "DA2-B", "da2l": "DA2-L", "unid2l": "UniDepth V2 L"}.get(k, A.LAB[k])
                           for k in not_e),
    "RRhoMars": fnum(RHO["mars2"][0]), "RCIMars": ci(*RHO["mars2"][1:]),
    "RRhoMoon": fnum(RHO["moon"][0]), "RCIMoon": ci(*RHO["moon"][1:]),
    "RRhoEarth": fnum(RHO["earth"][0]), "RCIEarth": ci(*RHO["earth"][1:]),
    "RNTiles": sum(A.NT.values()),
    # real-image misses that are confirmed on the renders of the same set (03 / Study 2 primary inputs)
    "RNMarsMiss": len(MISS["mars2"]), "RNMarsMissConf": sum(1 for k in MISS["mars2"] if RES["mars2", k]["conf"]),
    "RNMoonMiss": len(MISS_DEN["moon"]),
    "RNMoonMissConf": sum(1 for k in MISS_DEN["moon"] if RES["moon", k]["conf"]),
    "RNEarthMiss": len(MISS_DEN["earth"]),
    "RNEarthMissConf": sum(1 for k in MISS_DEN["earth"] if RES["earth", k]["conf"]),
    "REarthMissConf": (lambda x: ", ".join(x[:-1]) + " and " + x[-1])(
        [SHORTN.get(k, A.LAB[k]) for k in MISS_DEN["earth"] if RES["earth", k]["conf"]]),
    "RbcDPMoon": f"{RES['moon', 'depthpro']['b']}/{RES['moon', 'depthpro']['c']}",
    "RbcMarigoldEarth": f"{RES['earth', 'marigold']['b']}/{RES['earth', 'marigold']['c']}",
}
assert M["RNLightGeo"] == M["RNLightGeoAll"] and M["RNTuneWithin"] == M["RNTune"]
L = ["% generated by tmp/study3/code/make_study3_tex.py -- do not edit"]
L += [rf"\newcommand{{\{k}}}{{{v}\xspace}}" for k, v in M.items()]
open(os.path.join(OUT, "study3_numbers.tex"), "w").write("\n".join(L) + "\n")

# ---------------------------------------------------------------- supplementary table
LAB = {k: lab for k, lab in A.MODELS}
LAB["vggto"] = r"VGGT-$\Omega$ 1B$^\dagger$"
T = [r"\begin{tabular}{@{}l" + "rcc" * 3 + r"@{}}", r"\toprule",
     r" & \multicolumn{3}{c}{Mars-2 renders (primary)} & \multicolumn{3}{c}{Moon renders} & "
     r"\multicolumn{3}{c}{Earth renders} \\",
     r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(l){8-10}",
     r"Model & $b/c$ & conf. & $b_g/c_g$ & $b/c$ & conf. & $b_g/c_g$ & $b/c$ & conf. & $b_g/c_g$ \\", r"\midrule"]
for k in ALL:
    if k == "vggto":
        T.append(r"\midrule")
    cells = []
    for n in SETS:
        s, g = RES[n, k], GEO[n, k]
        cells += [f"{s['b']}/{s['c']}", ("yes" if s["conf"] else "no") + ("" if k in DEN else "$^*$"),
                  f"{g['b']}/{g['c']}"]
    T.append(f"{LAB[k]} & " + " & ".join(cells) + r" \\")
T += [r"\bottomrule", r"\end{tabular}"]
open(os.path.join(OUT, "study3_table.tex"), "w").write("\n".join(T) + "\n")

# ---------------------------------------------------------------- figure: net flip rate, light moved vs terrain turned
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
plt.rcParams.update({"font.size": 7, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6})
SET = [("mars2", "Mars-2 (6 sites)", BLUE, "o", -0.24), ("moon", "Moon (6 sites)", ORANGE, "s", 0.0),
       ("earth", "Earth (6 blocks)", GREEN, "^", 0.24)]
SHORT = {"marigold": "Marigold v1", "marigold2": "Marigold V2", "unid2s": "UniDepth S", "unid2b": "UniDepth B",
         "unid2l": "UniDepth L", "vggto": r"VGGT-$\Omega$ 1B$^\dagger$"}
fig, ax = plt.subplots(figsize=(6.9, 1.38))
xs = {k: i + (0.6 if k == "vggto" else 0.0) for i, k in enumerate(ALL)}
for k in ALL:
    for n, _l, col, mk, dx in SET:
        (llo, lhi), (glo, ghi) = CI[n, k]
        x = xs[k] + dx
        ax.plot([x, x], [glo, ghi], color=INK2, lw=0.9, solid_capstyle="round", zorder=2)
        ax.plot([x], [GEO[n, k]["net"]], marker=mk, ms=3.0, mfc="white", mec=INK2, mew=0.7, ls="", zorder=3)
        ax.plot([x, x], [llo, lhi], color=col, lw=1.3, solid_capstyle="round", zorder=2)
        ax.plot([x], [RES[n, k]["net"]], marker=mk, ms=3.4, color=col, mec="white", mew=0.5, ls="", zorder=4)
ax.axhline(0, color=INK2, lw=0.7, ls=(0, (3, 2)), zorder=1)
ax.set_xticks([xs[k] for k in ALL])
ax.set_xticklabels([SHORT.get(k, LAB[k]) for k in ALL], rotation=40, ha="right", rotation_mode="anchor")
ax.set_xlim(-0.6, max(xs.values()) + 0.6)
ax.set_ylim(-0.2, 0.82)
ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8])
ax.set_ylabel("net flip rate\n$(b-c)/n$")
ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
for n, lab, col, mk, _d in SET:
    ax.plot([], [], marker=mk, ms=3.4, color=col, lw=1.3, label=lab)
ax.plot([], [], marker="o", ms=3.0, mfc="white", mec=INK2, color=INK2, lw=0.9,
        label="terrain turned $180^\\circ$, light fixed (open)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, frameon=False, handlelength=1.6,
          borderaxespad=0.1)
fig.savefig(os.path.join(OUT, "relight.pdf"), bbox_inches="tight", pad_inches=0.02)
fig.savefig(os.path.join(OUT, "relight_preview.png"), dpi=170, bbox_inches="tight", pad_inches=0.02)
print("\n".join(L))
print("table rows:", len(ALL))
