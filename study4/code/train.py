"""Study 4 training (PREREGISTRATION_TRAINING.md sections 3-5). One network per call; resumable; the last step is the result.

usage:  python train.py --arch da2s --cond top|bottom|all --seed 0 --tiles <tiles_train.npz> --out <folder> [--device mps]
        python train.py ... --steps 300 --tag pilot            (pilot only, seed 100)
Writes <out>/<arch>_<cond>_s<seed>[_<tag>].pt and .csv (step, loss, seconds). An unfinished run leaves .state and is resumed.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import time

import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset

import nets
import stimuli

DEFAULT = {"da2s": (8, 3000), "dpt_hybrid": (8, 3000), "unet": (16, 20000)}         # batch, steps
SAVE_EVERY = 250


class Batches(Dataset):
    """item = one full batch; a pure function of (seed, step), identical in every condition except the light azimuth"""

    def __init__(self, tiles, cond, seed, batch, steps, start, prep):
        z = np.load(tiles)
        self.dtm, self.px = z["dtm"], z["px"]
        self.cond, self.seed, self.batch, self.steps, self.start, self.prep = cond, seed, batch, steps, start, prep

    def __len__(self):
        return self.steps - self.start

    def tile(self, k):
        n = len(self.dtm)
        return int(np.random.default_rng([self.seed, 1, k // n]).permutation(n)[k % n])

    def __getitem__(self, i):
        step, ims, hs = self.start + i, [], []
        for j in range(self.batch):
            t = self.tile(step * self.batch + j)
            im, h, _, _ = stimuli.sample(self.dtm[t], float(self.px[t]), self.cond, [self.seed, 2, step, j])
            ims.append(im); hs.append(h - h.mean())
        return self.prep(ims), torch.from_numpy(np.stack(hs)).float()


class Prep:
    """picklable preprocessing for the worker processes (the model itself stays in the main process)"""

    def __init__(self, net):
        self.arch, self.rel = net.arch, None
        if net.rel is not None:
            self.rel = net.rel.proc

    def __call__(self, ims):
        if self.rel is not None:
            return self.rel(images=ims, return_tensors="pt")["pixel_values"]
        return nets.Net.preprocess(self, ims)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", required=True, choices=list(DEFAULT))
    ap.add_argument("--cond", required=True, choices=list(stimuli.CONDITIONS))
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--tiles", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="mps")
    ap.add_argument("--batch", type=int)
    ap.add_argument("--steps", type=int)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    batch, steps = a.batch or DEFAULT[a.arch][0], a.steps or DEFAULT[a.arch][1]
    if a.tag == "" and (a.seed not in range(5) or (batch, steps) != DEFAULT[a.arch]):
        ap.error("confirmatory runs use seeds 0-4 and the default batch and steps; use --tag for anything else")
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, f"{a.arch}_{a.cond}_s{a.seed}" + (f"_{a.tag}" if a.tag else ""))
    if os.path.exists(base + ".pt"):
        print("already trained:", base); return
    cfg = dict(arch=a.arch, cond=a.cond, seed=a.seed, batch=batch, steps=steps, device=a.device, torch=torch.__version__,
               tiles_sha256=hashlib.sha256(open(a.tiles, "rb").read()).hexdigest())

    torch.manual_seed(a.seed)
    net = nets.Net(a.arch, a.device, seed=a.seed)
    net.m.train(a.arch == "unet")                    # the released networks keep dropout off and norm statistics fixed
    for p in net.m.parameters():
        p.requires_grad_(True)
    opt = torch.optim.AdamW(net.groups(), weight_decay=0.01)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: 0.5 * (1 + math.cos(math.pi * s / steps)))
    loss_fn, start = nets.ReliefLoss(a.device), 0
    if os.path.exists(base + ".state"):
        st = torch.load(base + ".state", map_location="cpu", weights_only=True)
        assert st["cfg"] == json.dumps(cfg, sort_keys=True), "the unfinished run used other settings"
        net.m.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        start = st["step"]
        rows = [r for r in csv.reader(open(base + ".csv"))][:start + 1]
        with open(base + ".csv", "w", newline="") as f:
            csv.writer(f).writerows(rows)
        print("resumed at step", start, flush=True)
    else:
        with open(base + ".csv", "w", newline="") as f:
            csv.writer(f).writerow(["step", "loss", "seconds"])

    def save(path, **kw):
        torch.save(dict(model=net.m.state_dict(), cfg=json.dumps(cfg, sort_keys=True), **kw), path + ".tmp")
        os.replace(path + ".tmp", path)

    data = Batches(a.tiles, a.cond, a.seed, batch, steps, start, Prep(net))
    dl = DataLoader(data, batch_size=None, shuffle=False, num_workers=a.workers,
                    prefetch_factor=4 if a.workers else None)
    buf, t0 = [], time.time()
    for step, (x, h) in enumerate(dl, start + 1):
        loss = loss_fn(net.forward(x.to(a.device)), h.to(a.device))
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step(); sched.step()
        v = loss.item()
        if not math.isfinite(v):
            raise SystemExit(f"non-finite loss at step {step}")
        buf.append((step, f"{v:.5f}", f"{time.time() - t0:.1f}"))
        if step % SAVE_EVERY == 0 or step == steps:
            with open(base + ".csv", "a", newline="") as f:
                csv.writer(f).writerows(buf)
            print(f"{os.path.basename(base)} {step}/{steps} loss {np.mean([float(b[1]) for b in buf]):.3f} "
                  f"{time.time() - t0:.0f}s", flush=True)
            buf = []
            if step < steps:
                save(base + ".state", opt=opt.state_dict(), sched=sched.state_dict(), step=step)
    save(base + ".pt")
    if os.path.exists(base + ".state"):
        os.remove(base + ".state")
    print("done:", base + ".pt", flush=True)


if __name__ == "__main__":
    main()
