"""
Pixel measures for the papaya batch previews (20 Dec 2026): the face-up half's cut face at f40.
  Blender -b --factory-startup --python scripts/pv_metrics.py -- <dir>
For every pv_*_f0040.png: share of near-white pixels (all channels > 0.85, sRGB), and over the warm flesh pixels
(saturation > 0.35, hue 0-50 degrees) their mean hue (degrees, lower = redder), saturation and value.
"""
import colorsys
import glob
import os
import sys

import bpy
import numpy as np

d = sys.argv[sys.argv.index("--") + 1]
REGION = (0.47, 0.37, 0.85, 0.585)           # face-up half's cut face at f40, shares of the frame (x0, y0, x1, y1)
print(f"{'variant':12s} {'white%':>7s} {'hue':>5s} {'sat':>5s} {'val':>5s} {'warm%':>6s}")
for p in sorted(glob.glob(os.path.join(d, "pv_*_f0040.png"))):
    img = bpy.data.images.load(p)
    w, h = img.size
    a = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]
    x0, y0, x1, y1 = REGION
    a = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3)
    white = (a.min(1) > 0.85).mean() * 100
    mx, mn = a.max(1), a.min(1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in a[::7]])
    hue = hsv[:, 0] * 360
    warm = (hsv[:, 1] > 0.35) & (hue < 50) & (hsv[:, 2] > 0.25)
    name = os.path.basename(p)[3:-10]
    if warm.any():
        print(f"{name:12s} {white:7.2f} {hue[warm].mean():5.1f} {hsv[warm, 1].mean():5.2f} {hsv[warm, 2].mean():5.2f} "
              f"{warm.mean() * 100:6.1f}")
    else:
        print(f"{name:12s} {white:7.2f}   (no warm flesh pixels)")
