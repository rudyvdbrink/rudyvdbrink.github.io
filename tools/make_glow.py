"""Render the teal background glow as a dithered lossless WebP (static/images/glow-teal.webp).

A CSS gradient this faint spans only a few 8-bit color levels and is rounded
before the noise overlay is drawn, so it shows bands. This computes the glow
at full precision and adds dither noise before rounding.

Geometry must match .page-content::before in static/css/global.css: ellipse
centered at (84%, -8%), radii W by 0.657 W (W = --glow-w), fading to 0 at 90%.
The image holds the lower half (v 0..1) from u = -1 to u = 0.6.
Run from the repo root:  python tools/make_glow.py
"""
import numpy as np
from PIL import Image

W, H = 1764, 725          # about half the device pixels at W = 1400 css px, DPR 1.75
U = (-1.0, 0.6)
V = (0.0, 1.0)
DITHER = 3.0              # peak triangular dither, in alpha levels (of 255)

u = U[0] + (np.arange(W) + 0.5) / W * (U[1] - U[0])
v = V[0] + (np.arange(H) + 0.5) / H * (V[1] - V[0])
p = 90 * np.hypot(*np.meshgrid(u, v))       # percent of the gradient ray

# Straight fade 0.13 -> 0 at 70% until 50%, then a quadratic tail to 0 at 90%.
alpha = np.where(p <= 50, 0.13 * (1 - p / 70),
                 0.13 * (2 / 7) * np.clip((90 - p) / 40, 0, 1) ** 2) * 255

rng = np.random.default_rng(7)
amp = np.minimum(DITHER, alpha)              # never dither below 0
a = np.rint(alpha + (rng.random(alpha.shape) - rng.random(alpha.shape)) * amp)

img = np.zeros((H, W, 4), np.uint8)
img[..., :3] = (60, 136, 168)
img[..., 3] = np.clip(a, 0, 255)
Image.fromarray(img, "RGBA").save("static/images/glow-teal.webp", lossless=True, quality=100, method=6)
