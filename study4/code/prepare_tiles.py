"""Study 4: cut the training and validation height windows (PREREGISTRATION_TRAINING.md section 2).

Same rule as Study 2 (earth_test.prepare), heights only: non-overlapping 363 x 363 windows without missing data, relief SD
of the central 256 x 256 at or above the block's 60th percentile, at most 50 per block, one default_rng(0) per set over the
blocks in sorted order.

usage:  python prepare_tiles.py <data folder> <sites.json>      -> <data folder>/tiles_train.npz, tiles_val.npz
"""
import glob
import json
import os
import re
import sys

import numpy as np
import rasterio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import real_test2 as RT  # noqa: E402


def mosaic(folder, e0, n0):
    a = np.full((5000, 5000), np.nan)
    ps = glob.glob(os.path.join(folder, "*.tif"))
    assert len(ps) == 100, (folder, len(ps))
    for p in ps:
        e, n = map(int, re.match(r"(\d{4})-(\d{4})_", os.path.basename(p)).groups())
        with rasterio.open(p) as r:
            t = r.read(1).astype(np.float64)
            assert t.shape == (500, 500) and r.bounds.left == e * 1000 and r.bounds.bottom == n * 1000, p
            if r.nodata is not None:
                t[t == r.nodata] = np.nan
        r0, c0 = (n0 + 9 - n) * 500, (e - e0) * 500
        a[r0:r0 + 500, c0:c0 + 500] = t
    return a


def cut(data, sites, names, out):
    rng, W, T, rows = np.random.default_rng(0), RT.W, RT.T, []
    m = (W - T) // 2
    for name in sorted(names):
        h = mosaic(os.path.join(data, "blocks", name), sites[name]["E0"], sites[name]["N0"])
        c = []
        for r0 in range(0, h.shape[0] - W, W):
            for c0 in range(0, h.shape[1] - W, W):
                w = h[r0:r0 + W, c0:c0 + W]
                if np.isfinite(w).all():
                    c.append((r0, c0, float(RT.plane_resid(w[m:m + T, m:m + T]).std())))
        thr = np.percentile([x[2] for x in c], 60)
        keep = [x for x in c if x[2] >= thr]
        keep = [keep[i] for i in sorted(rng.choice(len(keep), min(50, len(keep)), replace=False))]
        rows += [(name, r0, c0, h[r0:r0 + W, c0:c0 + W]) for r0, c0, _ in keep]
        print(f"{name}: {len(c)} valid windows, kept {len(keep)} (relief SD >= {thr:.2f} m)", flush=True)
    np.savez_compressed(out, terrain=np.array([r[0] for r in rows]), r0=np.array([r[1] for r in rows]),
                        c0=np.array([r[2] for r in rows]), px=np.full(len(rows), 2.0),
                        dtm=np.stack([r[3] for r in rows]).astype(np.float32))
    print("tiles:", len(rows), "->", out)


if __name__ == "__main__":
    data, sites = sys.argv[1], json.load(open(sys.argv[2]))
    cut(data, sites, [k for k in sites if k[0] == "s"], os.path.join(data, "tiles_train.npz"))
    cut(data, sites, [k for k in sites if k[0] == "v"], os.path.join(data, "tiles_val.npz"))
