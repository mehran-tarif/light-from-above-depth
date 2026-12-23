"""Study 2 site selection, exactly as in PREREG_STUDY2.md section 2. Reads only STAC metadata and the central DSM tile
of each candidate block; never an image.

Candidates: 10 km x 10 km blocks aligned to the LV95 10 km grid (SW corner E0, N0 in km), E0 in 2480..2830,
N0 in 1070..1290. A candidate is complete if all 100 1-km tiles exist in both SWISSIMAGE (2 m asset) and
swissSURFACE3D Raster. Order: shuffled with numpy default_rng(2027). Acceptance: plane-detrended SD of the central
1-km DSM tile (SW corner E0+5, N0+5), averaged to 2 m, >= 20 m. The first 6 accepted blocks are e1..e6, the 7th is e0.

usage:  python select_sites.py <output folder>      (writes sites.json and select_log.tsv there)
"""
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np

STAC = "https://data.geo.admin.ch/api/stac/v0.9/collections"
ORTHO, DSM = "ch.swisstopo.swissimage-dop10", "ch.swisstopo.swisssurface3d-raster"
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def to_wgs84(e0, n0):
    from rasterio.warp import transform
    xs, ys = transform("EPSG:2056", "EPSG:4326", [e0 * 1000 + 50, (e0 + 10) * 1000 - 50],
                       [n0 * 1000 + 50, (n0 + 10) * 1000 - 50])
    return min(xs), min(ys), max(xs), max(ys)


def tiles(collection, e0, n0, asset_pat):
    """latest year per 1-km tile inside the block: {(E, N): (year, asset href)}"""
    bb = ",".join(f"{v:.6f}" for v in to_wgs84(e0, n0))
    url, best = f"{STAC}/{collection}/items?bbox={bb}&limit=100", {}
    while url:
        d = json.loads(get(url))
        for f in d.get("features", []):
            m = re.search(r"_(\d{4})_(\d{4})-(\d{4})$", f["id"])
            if not m:
                continue
            y, e, n = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if not (e0 <= e < e0 + 10 and n0 <= n < n0 + 10):
                continue
            href = [a["href"] for k, a in f["assets"].items() if re.search(asset_pat, k)]
            if href and ((e, n) not in best or y > best[(e, n)][0]):
                best[(e, n)] = (y, href[0])
        url = next((l["href"] for l in d.get("links", []) if l.get("rel") == "next"), None)
    return best


def dsm_sd(href, path):
    import rasterio
    if not os.path.exists(path):
        open(path, "wb").write(get(href))
    with rasterio.open(path) as r:
        a = r.read(1).astype(np.float64)
        if r.nodata is not None:
            a[a == r.nodata] = np.nan
    h, w = (a.shape[0] // 4) * 4, (a.shape[1] // 4) * 4
    a = a[:h, :w].reshape(h // 4, 4, w // 4, 4).mean((1, 3))          # 0.5 m -> 2 m
    ok = np.isfinite(a)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    A = np.stack([np.ones(ok.sum()), x[ok], y[ok]], 1)
    c, *_ = np.linalg.lstsq(A, a[ok], rcond=None)
    return float((a[ok] - A @ c).std()), float(ok.mean())


cands = [(e, n) for e in range(2480, 2840, 10) for n in range(1070, 1300, 10)]
order = np.random.default_rng(2027).permutation(len(cands))
log = open(os.path.join(OUT, "select_log.tsv"), "w")
log.write("rank\tE0\tN0\tortho_tiles\tdsm_tiles\tcentral_dsm_sd_m\tvalid_frac\tdecision\n")
accepted = []
for rank, i in enumerate(order):
    e0, n0 = cands[i]
    o = tiles(ORTHO, e0, n0, r"_2_2056\.tif$")
    s = tiles(DSM, e0, n0, r"_0\.5_2056_5728\.tif$")
    if len(o) < 100 or len(s) < 100:
        log.write(f"{rank}\t{e0}\t{n0}\t{len(o)}\t{len(s)}\t\t\tincomplete\n"); log.flush()
        continue
    yc, href = s[(e0 + 5, n0 + 5)]
    sd, vf = dsm_sd(href, os.path.join(OUT, f"dsm_center_{e0 + 5}-{n0 + 5}_{yc}.tif"))
    dec = "accepted" if sd >= 20 else "rejected (sd<20 m)"
    log.write(f"{rank}\t{e0}\t{n0}\t{len(o)}\t{len(s)}\t{sd:.2f}\t{vf:.3f}\t{dec}\n"); log.flush()
    if sd >= 20:
        accepted.append(dict(rank=rank, E0=e0, N0=n0, central_dsm_sd_m=round(sd, 2),
                             ortho={f"{e}-{n}": y for (e, n), (y, _) in sorted(o.items())},
                             dsm={f"{e}-{n}": y for (e, n), (y, _) in sorted(s.items())},
                             ortho_href={f"{e}-{n}": h for (e, n), (_, h) in sorted(o.items())},
                             dsm_href={f"{e}-{n}": h for (e, n), (_, h) in sorted(s.items())}))
        print(f"accepted #{len(accepted)}: block E{e0} N{n0} (rank {rank}), central SD {sd:.1f} m", flush=True)
    if len(accepted) == 7:
        break
names = [f"e{j}" for j in range(1, 7)] + ["e0"]
json.dump({nm: b for nm, b in zip(names, accepted)}, open(os.path.join(OUT, "sites.json"), "w"), indent=1)
print("done:", {nm: (b["E0"], b["N0"]) for nm, b in zip(names, accepted)})
