"""Study 4 training images (PREREGISTRATION_TRAINING.md section 3).

One image is a pure function of (heights, condition, key). All random draws come from default_rng(key) in a fixed order
and the condition only maps one uniform number u to the light azimuth, so with the same key the three conditions share the
terrain, its rotation, elevation, ambient, albedo and noise and differ only in the light azimuth.
"""
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, rotate, zoom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import real_test2 as RT  # noqa: E402

W, T, M = RT.W, RT.T, (RT.W - RT.T) // 2
CONDITIONS = {"top": lambda u: -60 + 120 * u, "bottom": lambda u: 120 + 120 * u, "all": lambda u: 360 * u}


def normals(h, px):
    hy, hx = np.gradient(h, px)                      # hy: d/d(row) = downward y
    n = np.stack([-hx, -hy, np.ones_like(h)])
    return n / np.linalg.norm(n, axis=0, keepdims=True)


def light(az_deg, el_deg):
    az, el = np.deg2rad(az_deg), np.deg2rad(el_deg)
    return np.array([np.cos(el) * np.sin(az), -np.cos(el) * np.cos(az), np.sin(el)])   # az 0 = from the image top


def sample(dtm, px, condition, key):
    """-> model input (512 x 512 x 3 uint8), true height (512 x 512), light azimuth (deg), terrain rotation (deg)"""
    rng = np.random.default_rng(key)
    ang, u = rng.uniform(0, 360), rng.uniform()
    el, amb, sd, sig = rng.uniform(20, 70), rng.uniform(0.05, 0.3), rng.uniform(0, 0.03), rng.uniform(8, 40)
    alb = gaussian_filter(rng.standard_normal((W, W)), sig)
    alb = 0.5 + 0.5 * (alb - alb.min()) / (alb.max() - alb.min())
    noise = sd * rng.standard_normal((W, W))
    az = CONDITIONS[condition](u) % 360
    h = rotate(np.asarray(dtm, np.float64), ang, reshape=False, order=3, mode="nearest")
    s = np.clip(np.tensordot(light(az, el), normals(h, px), 1), 0, None)          # attached shadows only
    s = np.clip(alb * s + amb + noise, 0, 1)
    c = slice(M, M + T)
    return RT.to_u8(zoom(s[c, c], 512 / T, order=1)), zoom(h[c, c], 512 / T, order=1), az, ang
