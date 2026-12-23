"""Download the 2 m SWISSIMAGE and 0.5 m swissSURFACE3D tiles of the 7 selected blocks (sites.json). Files are
stored as delivered; nothing is read or displayed. usage: python download_blocks.py <sites.json> <out folder>"""
import json, os, sys, time, urllib.request
sites, out = json.load(open(sys.argv[1])), sys.argv[2]
for name, b in sites.items():
    for kind in ("ortho", "dsm"):
        d = os.path.join(out, name, kind); os.makedirs(d, exist_ok=True)
        for tile, href in b[f"{kind}_href"].items():
            p = os.path.join(d, os.path.basename(href))
            if os.path.exists(p) and os.path.getsize(p) > 0:
                continue
            for i in range(5):
                try:
                    urllib.request.urlretrieve(href, p + ".part"); os.replace(p + ".part", p); break
                except Exception as e:
                    time.sleep(5 * (i + 1))
            else:
                print("FAILED", name, kind, tile, flush=True)
    print(name, "done", flush=True)
