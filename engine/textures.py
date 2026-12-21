"""Cached RGB surfaces for world geometry. Treat the returned arrays as read-only."""

import re
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

from .core import V, eye3
from .export import _font

SIZE = (1024, 512)
_DEVANAGARI = re.compile(r"([\u0900-\u097f\u200c\u200d₹−]+)")


@lru_cache(32)
def _typeface(size, hindi):
    if not hindi:
        return _font(size)
    if not features.check("raqm"):
        raise RuntimeError("Hindi signs need a Pillow build with libraqm for Devanagari shaping")
    path = Path(__file__).with_name("fonts") / "NotoSansDevanagari-Bold.ttf"
    return ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)


def _line(text, size):
    # Keep conjuncts and vowel marks together and align both scripts on one baseline.
    runs = []
    x = 0
    for i, part in enumerate(_DEVANAGARI.split(text)):
        if part:
            font = _typeface(size, bool(i % 2))
            runs.append((x, part, font))
            x += font.getlength(part)
    mask = Image.new("L", (int(x) + size * 2, size * 3))
    draw = ImageDraw.Draw(mask)
    for x, part, font in runs:
        draw.text((size + x, size * 2), part, font=font, anchor="ls", fill=255)
    return mask.crop(mask.getbbox())


@lru_cache(32)
def signboard_texture(text, background="#164550", foreground="#fff1bd", aspect=3.0, border=True):
    """Typeset one or more lines for a panel of the specified width/height ratio."""
    lines = text.splitlines()
    if aspect <= 0 or not lines or any(not line.strip() for line in lines):
        raise ValueError("Signs need nonempty lines and a positive aspect ratio")
    w, h = SIZE
    image = Image.new("RGB", SIZE, background)
    if border:
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((14, 14, w - 15, h - 15), 25, outline=foreground, width=5)
    for j, line in enumerate(lines):
        mask = _line(line, 256)
        width = min(0.88, 0.74 * mask.width / (aspect * mask.height * len(lines)))
        height = width * aspect * mask.height / mask.width
        mask = mask.resize((max(1, round(w * width)), max(1, round(h * height))), Image.Resampling.LANCZOS)
        y = h * (0.08 + 0.84 * (j + 0.5) / len(lines))
        image.paste(
            foreground,
            (
                (w - mask.width) // 2,
                round(y - mask.height / 2),
                (w + mask.width) // 2,
                round(y - mask.height / 2) + mask.height,
            ),
            mask,
        )
    return np.asarray(image)


@lru_cache(12)
def weathered_texture(kind="plaster", seed=0):
    """Faded limewash, fired red brick or patterned cement tiles in a 2:1 repeat."""
    rng = np.random.default_rng(seed)
    w, h = SIZE
    y, x = np.indices((h, w), dtype="f4")

    def noise(n):
        # Wrap the control grid so broad stains meet at the repeat seam.
        grid = rng.standard_normal((n, 2 * n), dtype="f4")
        return cv2.remap(grid, x * n / h, y * n / h, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

    wear = noise(6) + 0.52 * noise(23) + 0.31 * noise(92)
    grain = rng.standard_normal((h, w), dtype="f4")
    if kind == "plaster":
        chips = wear + 0.25 * grain
        rgb = np.where((chips > 1.5)[..., None], [176, 124, 82], [237, 181, 102])
        rgb = np.where((chips > 1.86)[..., None], [138, 93, 74], rgb)
        rgb = rgb + 7 * noise(48)[..., None]
    elif kind == "brick":
        row = (y // 64).astype(int)
        col = x + 64 * (row % 2)
        tones = rng.uniform(0.76, 1.18, (8, 8))
        rgb = tones[row, (col // 128).astype(int) % 8, None] * [187, 83, 53]
        edge = np.minimum(64 - abs(col % 128 - 64), 32 - abs(y % 64 - 32)) + 0.8 * wear + 0.5 * grain
        rgb[edge < 5] *= 0.68
        rgb[edge < 3] = [206, 173, 132]
    elif kind == "tile":
        u, v = abs(x % 128 - 64), abs(y % 128 - 64)
        radius = np.hypot(u, v)
        petals = radius < 26 + 14 * np.cos(4 * np.arctan2(v, u))
        rgb = np.where((u + v < 60)[..., None], [30, 112, 119], [239, 211, 157])
        rgb[petals] = [237, 198, 121]
        rgb[(radius < 10) | (u + v > 90)] = [166, 70, 42]
        rgb[np.maximum(u, v) > 62] = [91, 78, 63]
    else:
        raise ValueError("Choose plaster, brick or tile")
    rgb = rgb + (9 * grain - 12 * wear - 24 * np.maximum(wear - 1.2, 0))[..., None]
    result = np.clip(rgb, 0, 255).astype("u1")
    result.flags.writeable = False
    return result


def panel(m, center, size, texture, R=eye3, repeat=(1, 1)):
    """Place a textured rectangle facing local +Z. Rotate by -pi/2 about X for flooring."""
    if texture.shape != (SIZE[1], SIZE[0], 3) or texture.dtype != np.uint8:
        raise ValueError("Expected a 1024 × 512 RGB uint8 texture")
    for layer, existing in enumerate(m.textures):
        if texture is existing:
            break
    else:
        layer = len(m.textures)
        m.textures.append(texture)
    corners = np.array([[[-1, -1, 0], [1, -1, 0]], [[-1, 1, 0], [1, 1, 0]]])
    points = corners * V(*size, 0) * 0.5
    uv = (corners * V(1, -1, 0) + 1) * V(*repeat, 0) * 0.5
    m.add(points @ R.T + center, 1000, layer, n=R[:, 2], uv=uv)
