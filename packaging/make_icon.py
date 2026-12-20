# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Draw the Doemetry icon with Pillow: "DoE" on a retro lilac tile ruled like graph paper, white letters over a
hard diagonal offset shadow (a 1980s print look). The "o" is a round-bottom flask half full of liquid, with three
bubbles rising from its neck: the laboratory the experiments are run in, on the paper their results are plotted on.

Usage: python packaging/make_icon.py
Writes packaging/doemetry.ico (16-256 px) and doe_gui/assets/doemetry.png (256 px).
Every colour comes from ``doe_gui.theme`` (``theme.ICON``, the one place for colours). The D and the E are glyphs
of the font in ``packaging/fonts`` (SIL Open Font License 1.1, its text beside the file); the font is read here
only, at packaging time, and never ships with the app.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from doe_gui import theme  # noqa: E402  (pure Python, no Qt import at module level)

FONT = ROOT / "packaging" / "fonts" / "Audiowide-Regular.ttf"
S = 1024  # draw large, downsample for smooth edges
# the wordmark on the S x S canvas: the widest it may be (shadow included), the shadow's offset, then the sizes
# before fitting: cap height, the flask's diameter, wall, neck width and lip overhang, the gap between letters
FIT_W, SHADOW = 790, 26
CAP, FLASK_D, WALL, NECK, LIP, GAP = 330, 240, 52, 84, 22, 34
GRID_STEP, GRID_W = 118, 6           # graph paper: line pitch and width
# bubbles over the neck: (dx from the flask's axis, height above the cap line, radius), and their line width
BUBBLES, BUBBLE_W = ((6, 62, 26), (-34, 128, 19), (30, 176, 13)), 11


def rgb(token: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = theme.ICON[token].lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha


def glyph(ch: str, height: int) -> Image.Image:
    """The mask of one capital, cropped to its ink and scaled to ``height``."""
    font = ImageFont.truetype(str(FONT), 800)
    m = Image.new("L", (1600, 1600), 0)
    ImageDraw.Draw(m).text((300, 300), ch, font=font, fill=255)
    m = m.crop(m.getbbox())
    return m.resize((max(1, round(m.width * height / m.height)), height), Image.LANCZOS)


def layout() -> dict:
    """The fitted sizes and positions: everything shrinks by one factor until the wordmark is ``FIT_W`` wide."""
    k = 1.0
    for _ in range(2):
        cap, od, gap = int(CAP * k), int(FLASK_D * k), int(GAP * k)
        gd, ge = glyph("D", cap), glyph("E", cap)
        total = gd.width + gap + od + gap + ge.width + SHADOW
        if total <= FIT_W:
            break
        k *= FIT_W / total
    x0 = (S - total) // 2
    top = (S - cap - SHADOW) // 2 + 20        # a little low: the bubbles need the room above
    return {"D": gd, "E": ge, "x0": x0, "top": top, "base": top + cap, "od": od, "gap": gap,
            "ox": x0 + gd.width + gap, "wall": int(WALL * k), "neck": int(NECK * k)}


def letters(g: dict) -> Image.Image:
    """The mask of "DoE": the two glyphs and, for the "o", a round-bottom flask (a ring on the baseline with a
    neck up to the cap height and a lip)."""
    ink = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(ink)
    ox, top, base, od, wall, neck = g["ox"], g["top"], g["base"], g["od"], g["wall"], g["neck"]
    cx = ox + od // 2
    ink.paste(g["D"], (g["x0"], top))
    d.ellipse([ox, base - od, ox + od, base], fill=255)
    d.rectangle([cx - neck // 2, top, cx + neck // 2, base - od + wall], fill=255)
    d.rounded_rectangle([cx - neck // 2 - LIP, top, cx + neck // 2 + LIP, top + 2 * LIP], radius=LIP, fill=255)
    d.ellipse([ox + wall, base - od + wall, ox + od - wall, base - wall], fill=0)
    ink.paste(g["E"], (ox + od + g["gap"], top))
    return ink


def draw() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # background: rounded square, diagonal gradient tile -> tile_end
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([40, 40, S - 40, S - 40], radius=210, fill=255)
    a, b = rgb("tile"), rgb("tile_end")
    grad = Image.new("RGBA", (S, S))
    px = grad.load()
    for y in range(S):
        for x in range(0, S, 4):
            t = (x + y) / (2 * (S - 1))
            c = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)
            for dx in range(4):
                px[x + dx, y] = c
    img.paste(grad, (0, 0), mask)
    # graph paper: translucent rules, clipped to the tile
    paper = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(paper)
    rule = rgb("grid", theme.ICON["grid_alpha"])
    for v in range(40, S, GRID_STEP):
        pd.line([(v, 0), (v, S)], fill=rule, width=GRID_W)
        pd.line([(0, v), (S, v)], fill=rule, width=GRID_W)
    paper.putalpha(Image.composite(paper.getchannel("A"), Image.new("L", (S, S), 0), mask))
    img.alpha_composite(paper)

    g = layout()
    ink = letters(g)
    # the hard offset shadow first (every step of the diagonal, so it reads as a solid extrusion), then the letters
    shadow = Image.new("RGBA", (S, S), rgb("shadow"))
    for k in range(SHADOW, 0, -2):
        img.paste(shadow, (k, k), ink)
    img.paste(Image.new("RGBA", (S, S), rgb("ink")), (0, 0), ink)
    # the liquid: the lower part of the flask's inside
    ox, top, base, od, wall = g["ox"], g["top"], g["base"], g["od"], g["wall"]
    box = [ox + wall + 14, base - od + wall + 14, ox + od - wall - 14, base - wall - 14]
    liquid = Image.new("L", (S, S), 0)
    ld = ImageDraw.Draw(liquid)
    ld.ellipse(box, fill=255)
    ld.rectangle([0, 0, S, (box[1] + box[3]) // 2 - 8], fill=0)
    img.paste(Image.new("RGBA", (S, S), rgb("liquid")), (0, 0), liquid)
    # the bubbles
    d = ImageDraw.Draw(img)
    cx = ox + od // 2
    for dx, up, r in BUBBLES:
        d.ellipse([cx + dx - r, top - up - r, cx + dx + r, top - up + r], outline=rgb("ink"), width=BUBBLE_W)
    return img


def main() -> int:
    big = draw()
    ico = ROOT / "packaging" / "doemetry.ico"
    png = ROOT / "doe_gui" / "assets" / "doemetry.png"
    png.parent.mkdir(parents=True, exist_ok=True)
    big.resize((256, 256), Image.LANCZOS).save(png)
    big.resize((256, 256), Image.LANCZOS).save(
        ico, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print(ico, png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
