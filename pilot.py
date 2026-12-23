"""Pilot (pre-registration 4): do depth foundation models assume light from the top of
the image when shading is the only relief cue?
usage: python pilot.py --model da2s|da2b|da2l|marigold|moge [--n 500] [--device mps]
Writes results/<model>[_nN].csv with one row per (image, condition, azimuth): corr between predicted relief and truth."""
import argparse
import csv
import os
import time

import numpy as np
import torch
from scipy.ndimage import gaussian_filter, rotate

HERE = os.path.dirname(os.path.abspath(__file__))
R, EL, ALB, AMB = 512, np.deg2rad(45.0), 0.8, 0.1
AZS = list(range(0, 360, 30))
TYPES = ["bump", "dimple", "crater", "dome_moat", "mixed"]


def heightfield(kind, rng):
    y, x = np.mgrid[-1:1:R * 1j, -1:1:R * 1j]

    def g(cx, cy, s):
        return np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))

    cx, cy = rng.uniform(-0.4, 0.4, 2)
    s = rng.uniform(0.1, 0.25)
    A = rng.uniform(0.5, 1.2) * s * 1.65            # max slope ~ U(0.5, 1.2)
    if kind == "bump":
        return A * g(cx, cy, s)
    if kind == "dimple":
        return -A * g(cx, cy, s)
    if kind in ("crater", "dome_moat"):
        r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        Rr, w = 1.6 * s, 0.4 * s
        h = -A * g(cx, cy, s) + 0.6 * A * np.exp(-((r - Rr) ** 2) / (2 * w * w))
        return h if kind == "crater" else -h
    h = np.zeros((R, R))
    for _ in range(rng.integers(3, 7)):
        c = rng.uniform(-0.7, 0.7, 2); ss = rng.uniform(0.06, 0.18)
        h += rng.choice([-1, 1]) * rng.uniform(0.5, 1.2) * ss * 1.65 * g(c[0], c[1], ss)
    return h


def shade(h, az_deg):
    d = 2.0 / (R - 1)
    hy, hx = np.gradient(h, d)                       # hy: d/d(row) = downward y
    n = np.stack([-hx, -hy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=0, keepdims=True)
    az = np.deg2rad(az_deg)
    l = np.array([np.cos(EL) * np.sin(az), -np.cos(EL) * np.cos(az), np.sin(EL)])  # az 0 = light from image top
    return np.clip(ALB * np.clip(np.tensordot(l, n, 1), 0, None) + AMB, 0, 1)


def texture(rng, az_deg):
    t = gaussian_filter(rng.standard_normal((R, R)), 4)
    t = (t - t.min()) / (t.max() - t.min())
    return np.clip(rotate(t, az_deg, reshape=False, mode="reflect"), 0, 1)


def to_rgb(img):
    return np.repeat((img * 255).astype(np.uint8)[..., None], 3, 2)


class Model:
    def __init__(self, name, device):
        self.name, self.dev = name, device
        if name.startswith("da2"):
            from transformers import AutoImageProcessor, AutoModelForDepthEstimation
            rid = {"da2s": "Small", "da2b": "Base", "da2l": "Large"}[name]
            rid = f"depth-anything/Depth-Anything-V2-{rid}-hf"
            self.proc = AutoImageProcessor.from_pretrained(rid)
            self.m = AutoModelForDepthEstimation.from_pretrained(rid).to(device).eval()
        elif name == "marigold":
            from diffusers import MarigoldDepthPipeline
            self.m = MarigoldDepthPipeline.from_pretrained("prs-eth/marigold-depth-lcm-v1-0",
                                                           torch_dtype=torch.float32).to(device)
            self.m.set_progress_bar_config(disable=True)
        elif name == "moge":
            from moge.model.v2 import MoGeModel
            self.m = MoGeModel.from_pretrained("microsoft/moge-2-vitl-normal").to(device).eval()
        elif name.startswith("moge3"):
            # MoGe-3 (Microsoft, 2026), CUDA only (FlexGEMM needs Triton); same infer call as MoGe-2
            from moge.model.v3 import MoGeModel
            self.m = MoGeModel.from_pretrained({"moge3l": "microsoft/moge-3-vitl",
                                                "moge3g": "microsoft/moge-3-vitg"}[name]).to(device).eval()
        elif name.startswith("unid2"):
            # UniDepth V2 (ETH, 2025), metric depth; CUDA only (xformers)
            from unidepth.models import UniDepthV2
            self.m = UniDepthV2.from_pretrained("lpiccinelli/unidepth-v2-vit%s14" % name[-1]).to(device).eval()
        elif name.startswith("marigold2"):
            # Marigold V2 (2026) runs only through the authors' batch script (scripts/infer.py, one model load).
            # Pass 1, name "marigold2_export": every input image is saved as <sha1>.png in $DL_EXPORT (dummy output).
            # Pass 2: the authors' script predicts all PNGs.  Pass 3, name "marigold2": predictions are read by sha1
            # from $DL_PRED, so pass 3 walks exactly the same images, in the same loops, as every other model.
            self.export, self.pred = os.environ.get("DL_EXPORT"), os.environ.get("DL_PRED")
        elif name.startswith("dp2"):
            # Depth Pro 2 (Apple, Nov 2026), code commit aa389cb; float32 on MPS; focal from its estimator
            from depth_pro_2 import DepthPro2
            from depth_pro_2.network.fov import FOVEstimator
            from huggingface_hub import hf_hub_download
            from safetensors.torch import load_file
            rid = {"dp2s": "S", "dp2b": "B", "dp2l": "L", "dp2h": "H"}[name]
            self.m = DepthPro2.from_pretrained(f"apple/DepthPro2-{rid}", precision=torch.float32)
            self.m.fov = FOVEstimator(torch.float32)
            self.m.fov.load_state_dict(load_file(hf_hub_download("apple/DepthPro2-focal", "model.safetensors")))
            self.m = self.m.to(device).eval()
        elif name == "vggto":
            # VGGT-Omega 1B-512 (Meta/Oxford, CVPR 2026; FAIR Noncommercial Research License - weights never redistributed),
            # code facebookresearch/vggt-omega commit 48b23c8; float32 (autocast off: its autocast is CUDA-only), one frame per call
            from vggt_omega.models import VGGTOmega
            from huggingface_hub import hf_hub_download
            self.m = VGGTOmega(autocast=False)
            self.m.load_state_dict(torch.load(hf_hub_download("facebook/VGGT-Omega", "vggt_omega_1b_512.pt"),
                                              map_location="cpu"))
            self.m = self.m.to(device).eval()
        elif name in ("dpt_large", "dpt_hybrid", "depthpro"):
            from transformers import AutoImageProcessor, AutoModelForDepthEstimation
            rid = {"dpt_large": "Intel/dpt-large", "dpt_hybrid": "Intel/dpt-hybrid-midas",
                   "depthpro": "apple/DepthPro-hf"}[name]
            self.proc = AutoImageProcessor.from_pretrained(rid)
            self.m = AutoModelForDepthEstimation.from_pretrained(rid).to(device).eval()
        elif name.startswith("da3"):
            from depth_anything_3.api import DepthAnything3
            rid = {"da3s": "SMALL", "da3b": "BASE", "da3l": "LARGE"}[name]
            self.m = DepthAnything3.from_pretrained(f"depth-anything/DA3-{rid}").to(device).eval()

    @torch.no_grad()
    def closeness(self, imgs):
        """list of HxWx3 uint8 -> list of HxW arrays where larger = closer to the camera."""
        if self.name in ("dpt_large", "dpt_hybrid", "depthpro"):
            res = []
            for im in imgs:
                inp = self.proc(images=im, return_tensors="pt").to(self.dev)
                out = self.m(**inp).predicted_depth
                out = torch.nn.functional.interpolate(out.reshape(1, 1, *out.shape[-2:]), size=(R, R),
                                                      mode="bilinear")[0, 0].float().cpu().numpy()
                # DPT/MiDaS: relative inverse depth (larger = closer). Depth Pro (HF): predicted_depth is canonical inverse
                # depth, also larger = closer (the HF post-processing returns depth = 1 / predicted_depth). Until
                # 2026-12-21 this line negated Depth Pro as if it were metric depth; see PREREGISTRATION.md, correction 1.
                res.append(out)
            return res
        if self.name.startswith("unid2"):
            res = []
            for im in imgs:
                d = self.m.infer(torch.from_numpy(im).permute(2, 0, 1).to(self.dev))["depth"]   # metres, larger = farther
                d = torch.nn.functional.interpolate(d.float().reshape(1, 1, *d.shape[-2:]), size=(R, R),
                                                    mode="bilinear")[0, 0].cpu().numpy()
                res.append(-d)
            return res
        if self.name.startswith("marigold2"):
            import hashlib
            from PIL import Image
            res = []
            for im in imgs:
                key = hashlib.sha1(np.ascontiguousarray(im).tobytes()).hexdigest()
                if self.name == "marigold2_export":
                    fn = os.path.join(self.export, key + ".png")
                    if not os.path.exists(fn):
                        Image.fromarray(im).save(fn)               # lossless: the model sees the same uint8 image
                    res.append(np.zeros((R, R)))
                else:
                    d = np.load(os.path.join(self.pred, key + ".npy")).astype(np.float64).squeeze()  # log depth, larger = farther
                    d = torch.nn.functional.interpolate(torch.from_numpy(d)[None, None], size=(R, R),
                                                        mode="bilinear")[0, 0].numpy()
                    res.append(-d)
            return res
        if self.name == "vggto":
            from PIL import Image
            from torchvision import transforms as TF
            from vggt_omega.utils.load_fn import _balanced_target_shape, _crop_to_supported_aspect_ratio
            res = []
            for im in imgs:                                          # one frame per call = single-view
                # same steps as the authors' load_and_preprocess_images(mode="balanced", image_resolution=512), minus the file read
                pim = _crop_to_supported_aspect_ratio(Image.fromarray(im).convert("RGB"))
                w, h = pim.size
                th, tw = _balanced_target_shape(h / max(w, 1), 512, 16)
                x = TF.ToTensor()(pim.resize((tw, th), Image.Resampling.BICUBIC))[None].to(self.dev)
                d = self.m(x)["depth"].float().reshape(1, 1, th, tw)  # depth, larger = farther
                d = torch.nn.functional.interpolate(d, size=(R, R), mode="bilinear")[0, 0].cpu().numpy()
                res.append(-d)
            return res
        if self.name.startswith("dp2"):
            from depth_pro_2.model import to_normalized_tensor
            res = []
            for im in imgs:                                          # one image per call (not a clip)
                d = self.m.infer(to_normalized_tensor(im, torch.device(self.dev)))["depth"]  # metres, larger = farther
                d = torch.nn.functional.interpolate(d.float()[None, None], size=(R, R),
                                                    mode="bilinear")[0, 0].cpu().numpy()
                res.append(-d)
            return res
        if self.name.startswith("da3"):
            res = []
            for im in imgs:                                          # one image per call = single-view
                d = np.asarray(self.m.inference([im]).depth)[0].astype(np.float32)   # depth, larger = farther
                d = torch.nn.functional.interpolate(torch.from_numpy(d)[None, None], size=(R, R),
                                                    mode="bilinear")[0, 0].numpy()
                res.append(-d)
            return res
        if self.name.startswith("da2"):
            inp = self.proc(images=imgs, return_tensors="pt").to(self.dev)
            out = self.m(**inp).predicted_depth                     # relative inverse depth (larger = closer)
            out = torch.nn.functional.interpolate(out[:, None], size=(R, R), mode="bilinear")[:, 0]
            return [o.float().cpu().numpy() for o in out]
        if self.name == "marigold":
            from PIL import Image
            res = []
            for im in imgs:
                d = self.m(Image.fromarray(im), num_inference_steps=1, ensemble_size=1,
                           generator=torch.Generator().manual_seed(0)).prediction   # affine-invariant depth, larger = farther
                res.append(-np.asarray(d).reshape(R, R).astype(np.float64))
            return res
        res = []
        for im in imgs:
            t = torch.from_numpy(im).permute(2, 0, 1).float().div(255).to(self.dev)
            dep = self.m.infer(t, use_fp16=False, apply_mask=False)["depth"].float().cpu().numpy()      # metric depth, larger = farther
            dep = np.nan_to_num(dep, nan=np.nanmedian(dep), posinf=np.nanmedian(dep))
            res.append(-dep)
        return res


def relief_corr(pred, h):
    y, x = np.mgrid[0:R, 0:R]
    A = np.stack([np.ones(R * R), x.ravel(), y.ravel()], 1)
    coef, *_ = np.linalg.lstsq(A, pred.ravel(), rcond=None)
    r = pred.ravel() - A @ coef
    return float(np.corrcoef(r, h.ravel())[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--device", default="mps")
    ap.add_argument("--batch", type=int, default=12)
    args = ap.parse_args()
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out = os.path.join(HERE, "results", f"{args.model}{'' if args.n == 500 else f'_n{args.n}'}.csv")
    done = set()
    if os.path.exists(out):
        done = {(r["img"], r["cond"]) for r in csv.DictReader(open(out))}
    f = open(out, "a", newline="")
    w = csv.DictWriter(f, ["img", "type", "cond", "az", "corr"])
    if not done:
        w.writeheader()
    model = Model(args.model, args.device)
    t0 = time.time()
    for i in range(args.n):
        kind = TYPES[i % len(TYPES)]
        h = heightfield(kind, np.random.default_rng(i))
        for cond in ("shaded", "texture"):
            if (str(i), cond) in done:
                continue
            imgs = [to_rgb(shade(h, az) if cond == "shaded" else texture(np.random.default_rng(10_000 + i), az))
                    for az in AZS]
            preds = []
            for s in range(0, len(imgs), args.batch):
                preds += model.closeness(imgs[s:s + args.batch])
            for az, p in zip(AZS, preds):
                w.writerow(dict(img=i, type=kind, cond=cond, az=az, corr=relief_corr(p, h)))
            f.flush()
        if (i + 1) % 25 == 0:
            print(f"{args.model} {i + 1}/{args.n} {time.time() - t0:.0f}s", flush=True)
    f.close()


if __name__ == "__main__":
    main()
