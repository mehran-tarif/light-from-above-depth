"""Study 4 networks. Every network has the interface of pilot.Model: closeness(list of 512 x 512 x 3 uint8) -> list of
512 x 512 arrays, larger = closer. DA2-S and DPT-Hybrid use pilot.Model itself, so preprocessing and scoring are exactly
those of Studies 1-3; training calls the same forward pass with gradients."""
import os
import sys

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import pilot as P  # noqa: E402

ReleasedModel = P.Model                                    # kept before any test script replaces P.Model
R = 512
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


class UNet(nn.Module):
    """ResNet-18 encoder with random initial weights, U-Net decoder, one output channel"""

    def __init__(self):
        super().__init__()
        from torchvision.models import resnet18
        e = resnet18(weights=None)
        self.stem = nn.Sequential(e.conv1, e.bn1, e.relu)                              # 1/2, 64
        self.pool, self.l1, self.l2, self.l3, self.l4 = e.maxpool, e.layer1, e.layer2, e.layer3, e.layer4

        def block(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                                 nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True))
        self.d4, self.d3, self.d2 = block(512 + 256, 256), block(256 + 128, 128), block(128 + 64, 64)
        self.d1, self.d0 = block(64 + 64, 64), block(64, 32)
        self.out = nn.Conv2d(32, 1, 1)

    def forward(self, x):
        def up(a):
            return Fn.interpolate(a, scale_factor=2, mode="nearest")
        s = self.stem(x)
        a = self.l1(self.pool(s)); b = self.l2(a); c = self.l3(b); d = self.l4(c)
        y = self.d4(torch.cat([up(d), c], 1)); y = self.d3(torch.cat([up(y), b], 1))
        y = self.d2(torch.cat([up(y), a], 1)); y = self.d1(torch.cat([up(y), s], 1))
        return self.out(self.d0(up(y)))[:, 0]


class Net:
    """arch: da2s | dpt_hybrid | unet; weights: None = released checkpoint (random weights for unet)"""

    def __init__(self, arch, device, weights=None, seed=0):
        self.arch, self.dev = arch, device
        if arch == "unet":
            torch.manual_seed(seed)
            self.m, self.rel = UNet().to(device), None
        else:
            self.rel = ReleasedModel(arch, device)
            self.m = self.rel.m
        if weights is not None:
            self.m.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True)["model"])
        self.m.eval()

    def preprocess(self, imgs):
        if self.arch == "unet":
            x = torch.from_numpy(np.stack(imgs)).permute(0, 3, 1, 2).float() / 255
            return (x - torch.tensor(MEAN).view(1, 3, 1, 1)) / torch.tensor(STD).view(1, 3, 1, 1)
        return self.rel.proc(images=imgs, return_tensors="pt")["pixel_values"]

    def forward(self, x):
        """preprocessed batch -> closeness (B, 512, 512)"""
        if self.arch == "unet":
            return self.m(x)
        out = self.m(pixel_values=x).predicted_depth       # relative inverse depth (larger = closer)
        return Fn.interpolate(out[:, None], size=(R, R), mode="bilinear")[:, 0]

    @torch.no_grad()
    def closeness(self, imgs):
        if self.arch != "unet":
            return self.rel.closeness(imgs)
        return [o.float().cpu().numpy() for o in self.forward(self.preprocess(imgs).to(self.dev))]

    def groups(self):
        """optimizer groups with the learning rates of section 5"""
        if self.arch == "unet":
            return [dict(params=list(self.m.parameters()), lr=3e-4)]
        enc = self.m.backbone if self.arch == "da2s" else self.m.dpt
        ids = {id(p) for p in enc.parameters()}
        return [dict(params=list(enc.parameters()), lr=5e-6),
                dict(params=[p for p in self.m.parameters() if id(p) not in ids], lr=5e-5)]


class ReliefLoss(nn.Module):
    """mean squared error after removing the plane and standardising each image; equals 2 - 2 r for Pearson r"""

    def __init__(self, device):
        super().__init__()
        t = torch.linspace(-1, 1, R, device=device)
        y, x = torch.meshgrid(t, t, indexing="ij")
        b = torch.stack([torch.ones_like(x), x, y]).reshape(3, -1)            # orthogonal on a centred grid
        self.b = b / b.norm(dim=1, keepdim=True)

    def norm(self, a):
        a = a.reshape(a.shape[0], -1)
        a = a - a.mean(1, keepdim=True)                                      # first, for float32 precision
        a = a - (a @ self.b.T) @ self.b
        return a / (a.pow(2).mean(1, keepdim=True).sqrt() + 1e-6)

    def forward(self, pred, h):
        return (self.norm(pred) - self.norm(h)).pow(2).mean()
