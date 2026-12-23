"""Pre-registration 7: direct test of the image-centre prior.

Feeds structureless images (uniform grey, white noise, smooth noise) to a depth model and correlates its
plane-removed closeness map with a centred dome template (-r^2 inside the inscribed circle).
D > 0 means the model puts the image centre closer to the camera.
Output: results/center_<model>.csv with columns stim, seed, D.
"""
import argparse, csv, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
R = 512


def stimuli():
    out = [("uniform", 0, np.full((R, R), 128.0))]
    for s in range(10):
        out.append(("white", s, np.random.default_rng(s).normal(128, 20, (R, R))))
    for s in range(100, 110):
        n = gaussian_filter(np.random.default_rng(s).normal(0, 1, (R, R)), 4, mode="wrap")
        out.append(("smooth", s, 128 + 20 * n / n.std()))
    return [(k, s, np.repeat(np.clip(np.round(a), 0, 255).astype(np.uint8)[..., None], 3, 2)) for k, s, a in out]


y, x = np.mgrid[0:R, 0:R]
rr = np.hypot(y - R / 2 + .5, x - R / 2 + .5)
DISK = rr < R / 2
TEMPLATE = -(rr ** 2)


def dome_corr(pred):
    A = np.stack([np.ones(R * R), x.ravel(), y.ravel()], 1)
    coef, *_ = np.linalg.lstsq(A, pred.ravel(), rcond=None)
    r = (pred.ravel() - A @ coef).reshape(R, R)
    if r[DISK].std() < 1e-12:
        return float("nan")
    return float(np.corrcoef(r[DISK], TEMPLATE[DISK])[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--device", default="mps")
    a = ap.parse_args()
    sys.path.insert(0, HERE)
    from pilot import Model
    tag = "_export" if os.environ.get("DL_EXPORT") else ""
    out = os.path.join(HERE, "results", f"center_{a.model}{tag}.csv")
    model = Model(a.model, a.device)
    rows = []
    for k, s, im in stimuli():
        p = np.asarray(model.closeness([im])[0], dtype=np.float64)
        rows.append(dict(stim=k, seed=s, D=dome_corr(p)))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, ["stim", "seed", "D"])
        w.writeheader()
        w.writerows(rows)
    d = np.array([r["D"] for r in rows if r["stim"] != "uniform"])
    print(a.model, "mean D (noise) %+.3f, positive %d/%d, uniform %+.3f" % (np.nanmean(d), np.sum(d > 0), len(d), rows[0]["D"]))


if __name__ == "__main__":
    main()
