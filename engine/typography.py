"""Shared FreeType faces and shaping for signs, labels and captions."""

import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features


def _font(size):
    font = ImageFont.truetype(str(Path(__file__).parent / "fonts" / "Fredoka.ttf"), size)
    font.set_variation_by_name("Bold")
    return font


_DEVANAGARI = re.compile(r"([\u0900-\u097f\u200c\u200d₹−]+)")


@lru_cache(32)
def _typeface(size, hindi):
    if not hindi:
        return _font(size)
    if not features.check("raqm"):
        raise RuntimeError("Hindi text needs a Pillow build with libraqm for Devanagari shaping")
    path = Path(__file__).with_name("fonts") / "NotoSansDevanagari-Bold.ttf"
    return ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)


def _line(text, size, stroke=0):
    # Keep conjuncts and vowel marks together and align both scripts on one baseline.
    runs = []
    x = 0
    for i, part in enumerate(_DEVANAGARI.split(text)):
        if part:
            font = _typeface(size, bool(i % 2))
            runs.append((x, part, font))
            x += font.getlength(part)
    mask = Image.new("RGBA" if stroke else "L", (int(x) + size * 2, size * 3))
    draw = ImageDraw.Draw(mask)
    for x, part, font in runs:
        draw.text(
            (size + x, size * 2),
            part,
            font=font,
            anchor="ls",
            fill="white",
            stroke_width=stroke,
            stroke_fill="#130d1c" if stroke else None,
        )
    return mask.crop(mask.getbbox())
