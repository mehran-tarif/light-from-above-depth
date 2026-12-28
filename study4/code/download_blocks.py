"""Download the 4500 swissALTI3D 2 m tiles of sites.json (resumable; every file is opened and checked).

usage:  python download_blocks.py <data folder> <sites.json>
"""
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import rasterio

DATA, SITES = sys.argv[1:3]


def good(p):
    try:
        with rasterio.open(p) as r:
            return r.read(1).shape == (500, 500)
    except Exception:
        return False


def fetch(job):
    href, path = job
    if os.path.exists(path) and good(path):
        return None
    for i in range(6):
        try:
            with urllib.request.urlopen(href, timeout=60) as r:
                b = r.read()
            with open(path + ".part", "wb") as f:
                f.write(b)
            if good(path + ".part"):
                os.replace(path + ".part", path)
                return None
        except Exception:
            pass
        time.sleep(3 * (i + 1))
    return href


jobs = []
for name, b in json.load(open(SITES)).items():
    d = os.path.join(DATA, "blocks", name)
    os.makedirs(d, exist_ok=True)
    jobs += [(h, os.path.join(d, f"{k}_{b['year'][k]}.tif")) for k, h in b["href"].items()]
bad, t0 = [], time.time()
with ThreadPoolExecutor(6) as ex:
    for i, r in enumerate(ex.map(fetch, jobs), 1):
        if r:
            bad.append(r)
        if i % 250 == 0:
            print(f"{i}/{len(jobs)} {time.time() - t0:.0f}s failed {len(bad)}", flush=True)
print("done:", len(jobs) - len(bad), "ok;", len(bad), "failed", *bad, sep="\n  ")
sys.exit(bool(bad))
