"""The exploratory analysis (19 Dec 2026, before pre-registration 7) that produced the predicted signs in
final_analysis.PRED7. Recovered from the session record and released for transparency; not pre-specified.

For each tile, two terrain descriptors are computed on the plane-detrended DTM of the central 256 x 256 window,
scaled to unit standard deviation:
  cr  = mean of the low-pass height (Gaussian, sigma 24 px) inside the central disk (radius 64 px) minus its mean in
        the ring 90-128 px: positive for a centred dome;
  sh  = skewness of the high-pass height (height minus the low-pass) inside radius 128 px: positive for isolated bumps.
The per-tile relief-sign accuracy over the 12 rotations is regressed (OLS) on z(cr) and z(sh). The "centre
coefficient" is the coefficient of z(cr), with its t value. Pre-registration 7 predicted, for the models with
|t| >= 3 on Mars-2, that the sign of D on structureless images equals the sign of this coefficient.

usage:  python centre_covariate.py <folder with hirise_new/tiles.npz>      (e.g. ../zenodo_planetary_dataset/data)
"""
import collections
import csv
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.stats import skew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import final_analysis as F  # noqa: E402

W, T = 363, 256
M = (W - T) // 2
yy, xx = np.mgrid[0:T, 0:T]
RR = np.hypot(yy - T / 2 + .5, xx - T / 2 + .5)
DISK, RIM = RR < T * 0.25, (RR >= T * 0.35) & (RR < T * 0.5)


def plane_resid(a):
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    A = np.stack([np.ones(a.size), x.ravel(), y.ravel()], 1)
    c, *_ = np.linalg.lstsq(A, a.ravel(), rcond=None)
    return (a.ravel() - A @ c).reshape(a.shape)


def feats(dtm):
    h = plane_resid(dtm[M:M + T, M:M + T].astype(np.float64))
    h /= h.std()
    lo = gaussian_filter(h, 24, mode="nearest")
    return lo[DISK].mean() - lo[RIM].mean(), skew((h - lo)[DISK | RIM].ravel())


def centre_coef(key, X):
    t = collections.defaultdict(list)
    for r in csv.DictReader(open(F.find(f"real2_{key}.csv"))):
        t[int(r["tile"])].append(float(r["corr"]))
    idx = sorted(t)
    acc = np.array([np.mean(np.array(t[i]) > 0) for i in idx])
    Z = (X[idx] - X[idx].mean(0)) / X[idx].std(0)
    A = np.column_stack([np.ones(len(idx)), Z])
    b, *_ = np.linalg.lstsq(A, acc, rcond=None)
    e = acc - A @ b
    se = np.sqrt(np.diag(e @ e / (len(acc) - 3) * np.linalg.inv(A.T @ A)))
    return b[1], b[1] / se[1]


if __name__ == "__main__":
    X = np.array([feats(d) for d in np.load(os.path.join(sys.argv[1], "hirise_new", "tiles.npz"))["dtm"]])
    agree = 0
    for k, lab, *_ in F.MODELS:
        b, t = centre_coef(k, X)
        pred = int(np.sign(b)) if abs(t) >= 3 else None
        same = pred == F.PRED7.get(k)
        agree += same
        print(f"{lab:20s} coef {100 * b:+6.1f} pts/SD  t {t:+6.1f}  predicted {pred}  in PRED7: {F.PRED7.get(k)}  "
              f"{'ok' if same else 'MISMATCH'}")
    print(f"{agree} of {len(F.MODELS)} models reproduce PRED7 (sign, or not eligible)")
