"""Study 4 testing (PREREGISTRATION_TRAINING.md sections 6-8, 10). Always on the Mac. The test code of Studies 1-3 is imported unchanged
(real_test2.py, earth_test.py, relight_test.py); only the network is replaced.

usage:  python test_net.py --arch da2s --weights <net.pt> | --released   --set <set> --out <results folder> [--limit N]
sets:   render_mars2 render_moon render_earth image_mars2 image_moon image_earth val photos (needs --photos <folder>)
Rows go to <out>/<set>/..., one CSV per network, resumable.
"""
import argparse
import csv
import glob
import os
import sys

import numpy as np

import nets
import stimuli
from stimuli import RT
P = nets.P

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = D = os.path.abspath(os.path.join(HERE, "..", ".."))       # tiles: DATA.md and study4/README.md
for s in ("study2", "study3"):
    sys.path.insert(0, os.path.join(ROOT, s, "code"))
FOLDER = {"mars1": "data/hirise", "mars2": "data/hirise_new", "moon": "data/moon"}
TILES = {k: os.path.join(D, v, "tiles.npz") for k, v in FOLDER.items()}
TILES["earth"] = os.path.join(D, "study2", "data", "tiles", "earth_e1-e6.npz")
VAL = os.path.join(D, "study4", "data", "tiles_val.npz")


def validation(net, name, path):
    """one image per validation tile and light condition (same draws in the three conditions; key prefix 9 is not used in
    training): Pearson r and the SD of the plane-detrended output"""
    z = np.load(VAL)
    with open(path + ".tmp", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["tile", "terrain", "light", "az", "corr", "out_sd"])
        for i in range(len(z["dtm"])):
            st = [(c, *stimuli.sample(z["dtm"][i], float(z["px"][i]), c, [9, i])) for c in stimuli.CONDITIONS]
            for (c, _, h, az, _), p in zip(st, net.closeness([s[1] for s in st])):
                w.writerow([i, z["terrain"][i], c, f"{az:.1f}", P.relief_corr(p, h), float(RT.plane_resid(p).std())])
    os.replace(path + ".tmp", path)


def photos(net, released, folder, path):
    """agreement with the released checkpoint on ordinary photographs: Pearson r of the two outputs"""
    from PIL import Image
    ps = sorted(p for p in glob.glob(os.path.join(folder, "*")) if p.lower().endswith((".jpg", ".jpeg", ".png")))
    assert ps, folder
    with open(path + ".tmp", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["photo", "corr"])
        for p in ps:
            im = Image.open(p).convert("RGB"); s = min(im.size)
            l, t = (im.width - s) // 2, (im.height - s) // 2
            im = [np.asarray(im.crop((l, t, l + s, t + s)).resize((512, 512), Image.Resampling.BICUBIC))]
            a, b = net.closeness(im)[0], released.closeness(im)[0]
            w.writerow([os.path.basename(p), float(np.corrcoef(a.ravel(), b.ravel())[0, 1])])
    os.replace(path + ".tmp", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", required=True)
    ap.add_argument("--weights")
    ap.add_argument("--released", action="store_true")
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--photos")
    ap.add_argument("--device", default="mps")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    if a.released == bool(a.weights):
        ap.error("give either --weights or --released")
    name = a.arch + "_released" if a.released else os.path.splitext(os.path.basename(a.weights))[0]
    net = nets.Net(a.arch, a.device, a.weights)
    P.Model = lambda *_: net                                                    # the only change to the old test code
    folder = os.path.join(a.out, a.set)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name + ".csv")
    kind, _, where = a.set.partition("_")
    if a.set == "val":
        if not os.path.exists(path):
            validation(net, name, path)
    elif a.set == "photos":
        photos(net, nets.Net(a.arch, a.device), a.photos, path)
    elif kind == "render":
        import relight_test
        relight_test.run(name, TILES[where], path, a.device, a.limit)
    elif a.set == "image_earth":
        import earth_test
        earth_test.run(name, "rgb", TILES["earth"], path, a.device, a.limit)
    elif kind == "image":
        # real_test2.run writes to <HERE>/results/real2_<name>.csv; real_test3.py differs from it only in the folder
        RT.HERE, RT.HDIR = folder, os.path.dirname(TILES[where])
        os.makedirs(os.path.join(folder, "results"), exist_ok=True)
        RT.run(name, a.device, a.limit)
    else:
        ap.error("unknown set")
    print("done:", a.set, name, flush=True)


if __name__ == "__main__":
    main()
