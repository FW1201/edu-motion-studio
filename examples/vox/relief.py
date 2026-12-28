"""Draw an original, synthetic contour map, using a single scalar field for shade and isolines."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

width, height = 1440, 1080
y, x = np.mgrid[:height, :width] / width
y = y - 0.33 + 0.035 * np.sin(x * 9)
x = x - 0.35 - y * 0.21
a = np.where(x < 0, 0.16, 0.235)
h = 855 * np.exp(-((x / a) ** 2 + (y / 0.225) ** 2)) + 415 * np.exp(
    -(((x - 0.37) / 0.25) ** 2 + ((y - 0.125) / 0.22) ** 2)
)
for f in (13, 27, 53, 117, 213):
    h += 354 / f * (np.sin(f * x + 0.7) * np.cos(f * y) + np.sin(f * (x + y) * 1.21))
h = np.maximum(0, h + 68)
dy, dx = np.gradient(h)
shade = np.clip((dx + dy) * 0.12, -0.34, 0.24)
ramp = np.array(
    [
        [27, 81, 89],
        [64, 130, 131],
        [160, 192, 166],
        [235, 218, 166],
        [226, 154, 78],
        [206, 94, 55],
        [249, 223, 175],
        [253, 248, 226],
    ]
)
rgb = np.stack([np.interp(h, np.linspace(0, 990, len(ch)), ch) for ch in ramp.T], axis=-1)
distance = np.abs((h + 25) % 50 - 25) / np.maximum(0.01, np.hypot(dx, dy))
line = np.clip(1.9 + 1.1 * (np.round(h / 50) % 5 == 0) - distance, 0, 1)
rgb = (
    rgb * (1 + shade[:, :, None]) * (1 - line[:, :, None] * 0.85)
    + np.array([24, 44, 46]) * line[:, :, None]
)
rgb += np.random.default_rng(8).normal(0, 5, (height, width, 1))
im = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))
pen = ImageDraw.Draw(im, "RGBA")
for j in range(90, height, 180):
    for i in range(90, width, 180):
        pen.line((i - 9, j, i + 9, j), fill=(251, 249, 226, 164), width=2)
        pen.line((i, j - 9, i, j + 9), fill=(251, 249, 226, 164), width=2)
pen.ellipse((width - 152, 34, width - 34, 152), fill="#fffbeb")
pen.polygon([(width - 93, 40), (width - 59, 133), (width - 93, 114), (width - 127, 133)], fill="#192e37")
pen.polygon([(width - 93, 40), (width - 59, 133), (width - 93, 114)], fill="#c2410c")
im.save(Path(__file__).with_name("ridge.png"))
