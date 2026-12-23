"""Download the swissALTI3D 2 m bare-earth DTM tiles of the confirmatory blocks e1-e6 (most recent year per 1 km tile),
for the exploratory canopy analysis (PREREG_STUDY2.md log). usage: python download_alti.py <sites.json> <out folder>"""
import json, os, re, sys, time, urllib.request
STAC = "https://data.geo.admin.ch/api/stac/v0.9/collections"


# get, to_wgs84 and tiles: copied unchanged from select_sites.py (which runs the selection on import)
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


sites, out = json.load(open(sys.argv[1])), sys.argv[2]
log = open(os.path.join(out, "alti_tiles.tsv"), "w")
for name in ["e1", "e2", "e3", "e4", "e5", "e6"]:
    e0, n0 = sites[name]["E0"], sites[name]["N0"]
    best = tiles("ch.swisstopo.swissalti3d", e0, n0, r"_2_2056_5728\.tif$")
    d = os.path.join(out, name, "alti"); os.makedirs(d, exist_ok=True)
    for (e, n), (y, href) in sorted(best.items()):
        p = os.path.join(d, os.path.basename(href))
        if not (os.path.exists(p) and os.path.getsize(p) > 0):
            for i in range(5):
                try:
                    urllib.request.urlretrieve(href, p + ".part"); os.replace(p + ".part", p); break
                except Exception:
                    time.sleep(5 * (i + 1))
            else:
                print("FAILED", name, e, n, flush=True)
        log.write(f"{name}\t{e}\t{n}\t{y}\t{href}\n")
    print(name, len(best), "tiles", flush=True)
