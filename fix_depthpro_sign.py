"""Correction 1 (2026-12-21): Depth Pro sign.

pilot.py negated the Hugging Face DepthPro output as if it were metric depth, but
DepthProForDepthEstimation.predicted_depth is canonical inverse depth (larger = closer; the library's own
post-processing returns depth = 1 / predicted_depth). Depth Pro's closeness map was therefore inverted.

Every score in our CSVs is linear in the closeness map (plane-detrended Pearson r for relief, centre-minus-surround
mean difference D for the centre test), so the corrected value is exactly the negated stored value; no model is
re-run. Light azimuths and all other columns are unchanged, and NaN stays NaN.

usage: python fix_depthpro_sign.py <results dir> [<results dir> ...]
The originals are moved to <results dir>/superseded_depthpro_sign/ (kept, not used), and the corrected files are
written in their place. Running it twice is refused.
"""
import csv, hashlib, math, os, shutil, sys

COLS = {"corr", "D"}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def neg(x):
    v = float(x)
    return x if math.isnan(v) else repr(-v)


for d in sys.argv[1:]:
    old = os.path.join(d, "superseded_depthpro_sign")
    names = sorted(f for f in os.listdir(d) if "depthpro" in f and f.endswith(".csv"))
    if os.path.exists(old):
        sys.exit(f"{old} exists: correction already applied")
    os.makedirs(old)
    for f in names:
        src, keep = os.path.join(d, f), os.path.join(old, f)
        shutil.move(src, keep)
        rows = list(csv.DictReader(open(keep)))
        cols = [c for c in rows[0] if c in COLS]
        assert len(cols) == 1, (f, list(rows[0]))
        for r in rows:
            r[cols[0]] = neg(r[cols[0]])
        with open(src, "w", newline="") as fh:
            w = csv.DictWriter(fh, list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"{f}: {len(rows)} rows, column {cols[0]} negated; original {sha(keep)[:12]} -> corrected {sha(src)[:12]}")
