"""Post-hoc robustness analyses added after a review (23 Dec 2026). They use only stored per-tile CSVs and the
stored tiles; no model is run and nothing here was specified in advance.

  1. gross flip rate (b + c) / n next to the net rate (b - c) / n on the renders (light moved, terrain turned)
  2. leave-one-site-out: the per-model rule on the five remaining sites
  3. leave-one-family-out: the 70% transfer rule without one model family
  4. plain 180-degree rotation of the Earth tiles: accuracy and correlation with the true height
  5. synthetic shapes against renders of the true terrain as predictors of the real net flip rate (paired bootstrap)
  6. one-pixel crop shift between the 0- and 180-degree crops
  7. top and bottom rotations that are not exactly 180 degrees apart

usage: python posthoc.py      -> ../posthoc.json
"""
import collections, json, os, sys

import numpy as np
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.join(OUT, "..")
sys.path.insert(0, os.path.join(ROOT, "study3", "code"))
sys.dont_write_bytecode = True
import analyze_study3 as A          # noqa: E402

F, R = A.F, A.R
KEYS = [k for k, _ in A.MODELS]
LAB = dict(A.MODELS)
DEN = A.MARS2_CONFIRMED
SETS = ("mars2", "moon", "earth")
PRE = A.REAL_PREFIX
FAM = {k: fam for k, _, fam, _ in F.MODELS}
FAMS = list(dict.fromkeys(FAM[k] for k in KEYS))
assert len(FAMS) == 8
F.find = lambda n: next((os.path.join(d, n) for d in A.REAL_DIRS if os.path.exists(os.path.join(d, n))), None)
F.NTILES.update({"earth_rgb_": 300})
SEED, NBOOT = 0, 5000
J = {}

REAL = {(n, k): R.load(PRE[n], k) for n in SETS for k in KEYS}


def per_site(t, site, exact=False):
    """{site: [b, c, n]}; exact: the bottom view is the exact opposite of the chosen top view"""
    per = collections.defaultdict(lambda: [0, 0, 0])
    for k, v in t.items():
        rt = min(v, key=lambda a: F.angd(v[a][0], 0))
        rb = (rt + 180) % 360 if exact else min(v, key=lambda a: F.angd(v[a][0], 180))
        a, z = v[rt][1] > 0, v[rb][1] > 0            # NaN > 0 is False: a wrong sign, as in the paper
        p = per[site[k]]
        p[0] += a and not z; p[1] += z and not a; p[2] += 1
    return {s: tuple(int(x) for x in p) for s, p in sorted(per.items())}


def rule(per, need=4):
    b, c = sum(p[0] for p in per.values()), sum(p[1] for p in per.values())
    return bool(F.pbin(b, c) < 0.01 and b > c and sum(p[0] > p[1] for p in per.values()) >= need)


PER = {q: per_site(*REAL[q]) for q in REAL}
CONF = {n: [k for k in KEYS if rule(PER[n, k])] for n in SETS}
assert sorted(CONF["mars2"]) == sorted(DEN)
assert [len([k for k in DEN if k in CONF[n]]) for n in SETS] == [17, 14, 12]

# 1 ------------------------------------------------------------------ gross and net on the renders
G = {}
for n in SETS:
    for k in KEYS:
        t = A.load(A.find3(f"relight_{n}_{k}.csv"), A.NT[n])
        l, g = A.test(A.flips(t, "light")), A.test(A.flips(t, "geometry"))
        G[n, k] = dict(lb=l["b"], lc=l["c"], gb=g["b"], gc=g["c"], n=l["n"], lconf=l["conf"],
                       ln=100 * l["net"], gn=100 * g["net"],
                       lg=100 * (l["b"] + l["c"]) / l["n"], gg=100 * (g["b"] + g["c"]) / g["n"])
J["gross"] = {n: {q: float(np.median([G[n, k][q] for k in KEYS])) for q in ("ln", "gn", "lg", "gg")} for n in SETS}
J["gross_max"] = {n: max((G[n, k]["gg"], LAB[k]) for k in KEYS) for n in SETS}

# 2 ------------------------------------------------------------------ leave one site out
J["loso"] = {}
for n in SETS:
    pool = KEYS if n == "mars2" else DEN
    base = [k for k in pool if k in CONF[n]]
    J["loso"][n] = {}
    for s in PER[n, "da2s"]:
        row = {}
        for need in (4, 3):
            c = [k for k in pool if rule({q: v for q, v in PER[n, k].items() if q != s}, need)]
            row[need] = dict(count=len(c), lost=[LAB[k] for k in base if k not in c],
                             new=[LAB[k] for k in c if k not in base])
        J["loso"][n][s] = row

# 3 ------------------------------------------------------------------ leave one family out
J["lofo"] = {}
for f in FAMS:
    d = [k for k in DEN if FAM[k] != f]
    J["lofo"][f] = dict(den=len(d), moon=sum(k in CONF["moon"] for k in d), earth=sum(k in CONF["earth"] for k in d))

# 4 ------------------------------------------------------------------ plain 180-degree rotation, Earth RGB
J["rot180"] = {}
D180 = {}
for k in KEYS:
    t, site = REAL["earth", k]
    ids = sorted(t, key=int)
    r0 = np.array([t[i][0][1] for i in ids]); r1 = np.array([t[i][180][1] for i in ids])
    assert len(ids) == 300 and np.isfinite(r0).all() and np.isfinite(r1).all()
    d = r1 - r0
    s = np.array([site[i] for i in ids])
    big = (abs(r0) > 0.2) & (abs(r1) > 0.2)
    D180[k] = (r0, r1, s)
    J["rot180"][k] = dict(nat=100 * np.mean(r0 > 0), rot=100 * np.mean(r1 > 0),
                          gain=100 * (np.mean(r1 > 0) - np.mean(r0 > 0)), mean=float(d.mean()),
                          median=float(np.median(d)), better=int((d > 0).sum()),
                          blocks=int(sum(d[s == q].mean() > 0 for q in sorted(set(s)))),
                          r0=float(r0.mean()), r1=float(r1.mean()),
                          up=int((big & (r0 < 0) & (r1 > 0)).sum()), down=int((big & (r0 > 0) & (r1 < 0)).sum()))

# 5 ------------------------------------------------------------------ synthetic probe against true-terrain renders
syn = np.array([F.synthetic(k)["eff"] for k in KEYS])
fam = np.array([FAMS.index(FAM[k]) for k in KEYS])
rho = lambda a, b: spearmanr(a, b)[0]
J["probe"] = {}
for n in SETS:
    real = np.array([(sum(p[0] for p in PER[n, k].values()) - sum(p[1] for p in PER[n, k].values())) / A.NT[n]
                     for k in KEYS])
    ren = np.array([G[n, k]["ln"] for k in KEYS])
    rng = np.random.default_rng(SEED)
    bm, bf = [], []
    while len(bm) < NBOOT:
        i = rng.integers(0, 21, 21)
        v = rho(ren[i], real[i]) - rho(syn[i], real[i])
        if np.isfinite(v):
            bm.append(v)
    while len(bf) < NBOOT:
        i = np.concatenate([np.flatnonzero(fam == f) for f in rng.integers(0, 8, 8)])
        v = rho(ren[i], real[i]) - rho(syn[i], real[i])
        if np.isfinite(v):
            bf.append(v)
    J["probe"][n] = dict(syn=float(rho(syn, real)), ren=float(rho(ren, real)),
                         diff=float(rho(ren, real) - rho(syn, real)),
                         ci=[float(x) for x in np.percentile(bm, [2.5, 97.5])],
                         cif=[float(x) for x in np.percentile(bf, [2.5, 97.5])])

# 6 ------------------------------------------------------------------ one-pixel crop shift
from scipy.ndimage import rotate  # noqa: E402
NPZ = {"mars2": "data/hirise_new/tiles.npz", "moon": "data/moon/tiles.npz", "earth": "study2/data/tiles/earth_e1-e6.npz"}
J["crop"], CR = {}, {}
W, T = 363, 256
m = (W - T) // 2
PATHS = {n: os.path.join(ROOT, NPZ[n]) for n in SETS}
HAVE = all(os.path.exists(p) for p in PATHS.values())
for n in SETS if HAVE else ():
    z = np.load(PATHS[n])
    h = z["dtm"]
    c = []
    for x in h:
        x = x.astype(np.float64)
        a = x[m:m + T, m:m + T]
        b = np.rot90(rotate(x, 180, reshape=False, order=1, mode="nearest")[m:m + T, m:m + T], 2)
        c.append(np.corrcoef(a.ravel(), b.ravel())[0, 1])
    CR[n] = np.array(c)
    J["crop"][n] = dict(n=len(c), median=float(np.median(c)), min=float(np.min(c)), below=int((CR[n] < 0.99).sum()))
if HAVE:
    ok = CR["earth"] >= 0.99
    g = {k: 100 * (np.mean(D180[k][1][ok] > 0) - np.mean(D180[k][0][ok] > 0)) for k in KEYS}
    J["crop"]["kept"] = int(ok.sum())
    J["crop"]["gain_pos"] = sum(v > 0 for v in g.values())
    J["crop"]["dp2l"] = [g["dp2l"], float((D180["dp2l"][1] - D180["dp2l"][0])[ok].mean())]
else:
    print("tiles not found: the crop check (6) is skipped and its stored values are kept")
    J["crop"] = json.load(open(os.path.join(OUT, "posthoc.json")))["crop"]

# 7 ------------------------------------------------------------------ exact opposites
J["exact"] = {}
for n in SETS:
    t, _ = REAL[n, "da2s"]
    off = sum(F.angd(min(v, key=lambda a: F.angd(v[a][0], 0)), min(v, key=lambda a: F.angd(v[a][0], 180))) != 180
              for v in t.values())
    c = [k for k in KEYS if rule(per_site(*REAL[n, k], exact=True))]
    J["exact"][n] = dict(off=off, same=sorted(c) == sorted(CONF[n]))

if __name__ == "__main__":
    json.dump(J, open(os.path.join(OUT, "posthoc.json"), "w"), indent=1, default=lambda o: o.item())
    pass
