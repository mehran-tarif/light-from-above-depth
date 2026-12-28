"""Study 4 block selection, as in PREREGISTRATION_TRAINING.md section 2. Reads only STAC metadata and the central swissALTI3D tile.

Continues the seed-2027 order of Study 2 after its last tried candidate (rank 24). A candidate is complete if all 100 1-km
tiles exist as swissALTI3D 2 m assets. Accepted if the central tile (SW corner E0+5, N0+5) has a plane-detrended SD of at
least 20 m. The Study 2 blocks all have rank <= 24 and are excluded by construction (asserted). First 40 accepted: training;
next 5: validation. Stops at 45 accepted or at the end of the list.

usage:  python select_blocks.py <data folder> <study4 folder>
"""
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np
import rasterio
from rasterio.warp import transform

URL = "https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissalti3d/items"
DATA, OUT = sys.argv[1:3]
FIRST_RANK, NEED = 25, 45
STUDY2 = {(2700, 1210), (2780, 1190), (2690, 1250), (2690, 1160), (2770, 1150), (2560, 1100), (2640, 1210)}
os.makedirs(os.path.join(DATA, "center"), exist_ok=True)


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def tiles(e0, n0):
    """latest year per 1-km tile inside the block: {(E, N): (year, href)}"""
    xs, ys = transform("EPSG:2056", "EPSG:4326", [e0 * 1000 + 50, (e0 + 10) * 1000 - 50],
                       [n0 * 1000 + 50, (n0 + 10) * 1000 - 50])
    url, best = f"{URL}?bbox={min(xs):.6f},{min(ys):.6f},{max(xs):.6f},{max(ys):.6f}&limit=100", {}
    while url:
        d = json.loads(get(url))
        for f in d.get("features", []):
            m = re.search(r"_(\d{4})_(\d{4})-(\d{4})$", f["id"])
            if not m:
                continue
            y, e, n = map(int, m.groups())
            if not (e0 <= e < e0 + 10 and n0 <= n < n0 + 10):
                continue
            href = [a["href"] for k, a in f["assets"].items() if re.search(r"_2_2056_5728\.tif$", k)]
            if href and ((e, n) not in best or y > best[(e, n)][0]):
                best[(e, n)] = (y, href[0])
        url = next((l["href"] for l in d.get("links", []) if l.get("rel") == "next"), None)
    return best


def sd_of(href, path):
    if not os.path.exists(path):
        b = get(href)
        with open(path, "wb") as f:
            f.write(b)
    with rasterio.open(path) as r:
        a = r.read(1).astype(np.float64)
        if r.nodata is not None:
            a[a == r.nodata] = np.nan
    ok = np.isfinite(a)
    if not ok.any():
        return 0.0, 0.0
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    A = np.stack([np.ones(ok.sum()), x[ok], y[ok]], 1)
    c, *_ = np.linalg.lstsq(A, a[ok], rcond=None)
    return float((a[ok] - A @ c).std()), float(ok.mean())


cands = [(e, n) for e in range(2480, 2840, 10) for n in range(1070, 1300, 10)]
order = np.random.default_rng(2027).permutation(len(cands))
assert cands[order[24]] == (2640, 1210)            # last block of Study 2
assert STUDY2 <= {cands[i] for i in order[:FIRST_RANK]}
log = open(os.path.join(OUT, "select_log.tsv"), "w")
log.write("rank\tE0\tN0\talti_tiles\tcentral_sd_m\tvalid_frac\tdecision\n")
acc = []
for rank in range(FIRST_RANK, len(cands)):
    e0, n0 = cands[order[rank]]
    s = tiles(e0, n0)
    if len(s) < 100:
        log.write(f"{rank}\t{e0}\t{n0}\t{len(s)}\t\t\tincomplete\n"); log.flush()
        continue
    y, href = s[(e0 + 5, n0 + 5)]
    sd, vf = sd_of(href, os.path.join(DATA, "center", f"alti_{e0 + 5}-{n0 + 5}_{y}.tif"))
    ok = sd >= 20
    log.write(f"{rank}\t{e0}\t{n0}\t100\t{sd:.2f}\t{vf:.3f}\t{'accepted' if ok else 'rejected (sd<20 m)'}\n"); log.flush()
    if ok:
        acc.append(dict(rank=rank, E0=e0, N0=n0, central_sd_m=round(sd, 2),
                        year={f"{e}-{n}": v[0] for (e, n), v in sorted(s.items())},
                        href={f"{e}-{n}": v[1] for (e, n), v in sorted(s.items())}))
        print(f"accepted #{len(acc)}: E{e0} N{n0} rank {rank} SD {sd:.1f}", flush=True)
    if len(acc) == NEED:
        break
n_train = 40 if len(acc) == NEED else len(acc) - 5
sites = {(f"s{j + 1:02d}" if j < n_train else f"v{j - n_train + 1}"): b for j, b in enumerate(acc)}
json.dump(sites, open(os.path.join(OUT, "sites.json"), "w"), indent=1)
print(f"done: tried ranks {FIRST_RANK}-{rank}, accepted {len(acc)}, training {n_train}, validation {len(acc) - n_train}")
