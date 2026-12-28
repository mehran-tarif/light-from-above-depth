"""Study 4 code checks before the pilot. No optimizer step is taken and no accuracy, b or c is computed."""
import sys, time
import numpy as np, torch
import nets, stimuli, train
from stimuli import RT
TR = sys.argv[1]; PNG = sys.argv[2]
def main():
    z = np.load(TR); idx = np.random.default_rng(0).choice(len(z["dtm"]), 40, replace=False)
    dev, hdev = [], []
    for i in idx:
        s = {c: stimuli.sample(z["dtm"][i], 2.0, c, [77, int(i)]) for c in stimuli.CONDITIONS}
        assert all(np.array_equal(s["top"][1], s[c][1]) and s["top"][3] == s[c][3] for c in s)
        assert (s["top"][2] <= 60 or s["top"][2] >= 300) and 120 <= s["bottom"][2] <= 240
        for c, (im, h, az, _) in s.items():
            d = abs((RT.light_azimuth(im[..., 0].astype(float), h, 1.0)[0] - az + 180) % 360 - 180); dev.append(d)
    print(f"light fit against intended azimuth: median {np.median(dev):.1f} deg, 95th pct {np.percentile(dev, 95):.1f}, max {max(dev):.1f}")
    az = np.array([np.random.default_rng([0, 2, s, j]).uniform(size=2) for s in range(3000) for j in range(8)])
    print(f"terrain rotation and light draw over 24000 images: means {az.mean(0).round(3)}, correlation {np.corrcoef(az.T)[0,1]:+.3f}")
    for c in ("top", "bottom"):
        a = train.Batches(TR, c, 0, 8, 10, 0, lambda x: torch.from_numpy(np.stack(x))); b = train.Batches(TR, c, 0, 8, 10, 4, lambda x: torch.from_numpy(np.stack(x)))
        assert torch.equal(a[4][0], b[0][0]) and torch.equal(a[4][1], b[0][1])
    print("batches: the same step gives the same batch after a restart")
    order = [a.tile(k) for k in range(4000)]
    assert sorted(order[:2000]) == list(range(2000)) == sorted(order[2000:]); print("every tile is used once per epoch")
    x, h = train.Batches(TR, "all", 0, 8, 1, 0, list)[0]
    for arch in ("da2s", "dpt_hybrid", "unet"):
        n = nets.Net(arch, "mps"); L = nets.ReliefLoss("mps")
        p = n.closeness(x[:2]); q = n.forward(n.preprocess(x[:2]).to("mps")).detach().float().cpu().numpy()
        r = [nets.P.relief_corr(a.astype(float), RT.plane_resid(b.numpy().astype(float))) for a, b in zip(p, h[:2])]   # r against the detrended height, as in the loss
        l = float(L(torch.tensor(np.stack(p)).float().to("mps"), h[:2].to("mps")))
        print(f"{arch}: forward = closeness, max diff {np.abs(np.stack(p) - q).max():.1e}; loss - (2 - 2 mean r) = {l - (2 - 2 * np.mean(r)):+.1e}")
        n.m.train(arch == "unet"); t = time.time()
        L(n.forward(n.preprocess(x).to("mps")), h.to("mps")).backward()
        g = [(k, v.grad) for k, v in n.m.named_parameters()]
        none = [k for k, v in g if v is None]; ng = sum(len(q["params"]) for q in n.groups())
        assert all(torch.isfinite(v).all() for _, v in g if v is not None) and ng == len(g)
        print(f"  one backward pass, batch 8: gradients finite; {len(g)} tensors, without gradient {none}; MPS memory {torch.mps.driver_allocated_memory() / 1e9:.1f} GB")
        del n; torch.mps.empty_cache()

    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 4, figsize=(8, 8.3))
    for row, i in zip(ax, idx):
        s = {c: stimuli.sample(z["dtm"][i], 2.0, c, [77, int(i)]) for c in stimuli.CONDITIONS}
        row[0].imshow(RT.plane_resid(s["top"][1]), cmap="RdBu_r"); row[0].set_title("height", fontsize=8)
        for k, c in zip(row[1:], s): k.imshow(s[c][0]); k.set_title(f"{c}, light {s[c][2]:.0f} deg", fontsize=8)
        for k in row: k.axis("off")
    fig.savefig(PNG, dpi=90, bbox_inches="tight")
def loader():
    n = nets.Net("da2s", "cpu")
    d = train.Batches(TR, "top", 0, 8, 24, 0, train.Prep(n))
    a = [x for x, _ in torch.utils.data.DataLoader(d, batch_size=None, num_workers=8)]
    assert len(a) == 24 and torch.equal(a[5], d[5][0]); print("worker processes give the same batches as the main process")
if __name__ == "__main__":
    main(); loader()
