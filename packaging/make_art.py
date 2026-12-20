# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Draw the decorative art of the light violet ("vivid") theme with numpy + Pillow.

Everything here is drawn by this script from geometry and colour constants: it is original
work and no external image, photo or texture is read. Two RGBA PNGs are written:

* ``doe_gui/assets/art_sidebar.png`` (520 x 600): a retro sunset scene - striped sun, wireframe
  mountains, a neon perspective grid floor and a glowing conical laboratory flask. The top
  quarter fades to full transparency so the picture melts into the sidebar panel.
* ``doe_gui/assets/art_hero.png`` (1680 x 300): overlapping luminous wire-mesh "mountain wave"
  ridges on a transparent background, fading out to the left and at the top so the banner
  headline stays readable.

Usage: python packaging/make_art.py [--preview DIR]

The output is deterministic (no clock, fixed seeds), so a rerun rewrites both files byte for
byte. ``--preview DIR`` also writes each picture composited over its real background colour.
Each scene is drawn supersampled (``SS`` times larger), every neon line gets Gaussian-blurred
copies of itself underneath as its glow, and the result is reduced with a Lanczos filter.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "doe_gui" / "assets"

# --------------------------------------------------------------------------- colours
# Theme anchors
VIOLET = "#b9a8f5"
PINK = "#f5a6e6"
CYAN = "#7fd8ff"
DEEP_VIOLET = "#5b3fd6"
WHITE = "#ffffff"

# Sidebar scene
SKY_TOP = "#c3b6f9"
SKY_MID = "#c1abf6"
SKY_HORIZON = "#f0b9ee"
SUN_GLOW = "#ff9fe0"
SUN_TOP = "#ffc08a"
SUN_UPPER = "#ff9fb4"
SUN_LOWER = "#f77fd6"
SUN_BOTTOM = "#d85fe0"
FAR_RANGE = "#b5a3f4"
MOUNTAIN_TOP = "#6f5fe0"
MOUNTAIN_BASE = "#a08cf0"
MOUNTAIN_LINE = "#ffd9fb"
MOUNTAIN_LINE_COOL = "#c9ecff"
HAZE = "#ffe3fb"
FLOOR_FAR = "#a996f4"
FLOOR_NEAR = "#927deb"
FLOOR_PINK = "#e7a3ee"
GRID_LEFT = "#8fe3ff"
GRID_MID = "#f3c4ff"
GRID_RIGHT = "#ff9be6"
FLASK_GLOW_LEFT = "#62d6ff"
FLASK_GLOW_RIGHT = "#ff8fe6"
FLASK_GLASS = "#f4f0ff"
LIQUID_TOP = "#6fdcff"
LIQUID_MID = "#7f94ff"
LIQUID_BOTTOM = "#6a48e0"
LIQUID_SURFACE = "#e9fbff"
SPARKLE = "#ffffff"

# Hero ridges (each ridge: colour ramp along its length)
HERO_PINK = "#ff9be8"
HERO_ROSE = "#ffc4f2"
HERO_CYAN = "#7fe4ff"
HERO_ICE = "#d6f6ff"
HERO_LILAC = "#cdb8ff"
HERO_BLUE = "#8fb4ff"

# Preview backgrounds (not part of the art itself)
PREVIEW_SIDEBAR_BG = "#ece8fd"
PREVIEW_HERO_LEFT = "#7b5cf0"
PREVIEW_HERO_RIGHT = "#d9a6f2"

SEED = 20240613  # sparkle / star positions


# --------------------------------------------------------------------------- helpers
def rgb(hex_colour: str) -> np.ndarray:
    h = hex_colour.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def smoothstep(a: float, b: float, x):
    t = np.clip((np.asarray(x, dtype=np.float32) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ramp(t: np.ndarray, stops: list[tuple[float, str]]) -> np.ndarray:
    """Piecewise-linear colour ramp: t array -> (..., 3) colour array."""
    pos = np.array([p for p, _ in stops], dtype=np.float32)
    cols = np.stack([rgb(c) for _, c in stops])
    t = np.clip(t, pos[0], pos[-1])
    return np.stack([np.interp(t, pos, cols[:, k]) for k in range(3)], axis=-1).astype(np.float32)


class Canvas:
    """Premultiplied float RGBA canvas, drawn SS times larger than the final picture.

    All coordinates passed to the methods are in final-picture pixels."""

    def __init__(self, width: int, height: int, ss: int):
        self.w, self.h, self.ss = width, height, ss
        self.W, self.H = width * ss, height * ss
        self.px = np.zeros((self.H, self.W, 4), dtype=np.float32)
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.X = (xs + 0.5) / ss  # pixel-centre coordinates in final-picture units
        self.Y = (ys + 0.5) / ss

    # -- masks ---------------------------------------------------------------
    def mask(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        img = Image.new("L", (self.W, self.H), 0)
        return img, ImageDraw.Draw(img)

    def pts(self, points) -> list[tuple[float, float]]:
        return [(x * self.ss, y * self.ss) for x, y in points]

    def line(self, draw: ImageDraw.ImageDraw, points, width: float, fill: int = 255) -> None:
        draw.line(self.pts(points), fill=fill, width=max(1, round(width * self.ss)), joint="curve")

    def polygon(self, draw: ImageDraw.ImageDraw, points, fill: int = 255) -> None:
        draw.polygon(self.pts(points), fill=fill)

    def disc(self, draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill: int = 255,
             outline_width: float = 0.0) -> None:
        box = [(cx - r) * self.ss, (cy - r) * self.ss, (cx + r) * self.ss, (cy + r) * self.ss]
        if outline_width:
            draw.ellipse(box, outline=fill, width=max(1, round(outline_width * self.ss)))
        else:
            draw.ellipse(box, fill=fill)

    def blur(self, mask, radius: float) -> np.ndarray:
        img = mask if isinstance(mask, Image.Image) else Image.fromarray(
            np.clip(mask * 255.0 + 0.5, 0, 255).astype(np.uint8))
        return self.arr(img.filter(ImageFilter.GaussianBlur(radius * self.ss)))

    @staticmethod
    def arr(mask: Image.Image) -> np.ndarray:
        return np.asarray(mask, dtype=np.float32) / 255.0

    # -- compositing ---------------------------------------------------------
    def over(self, colour, alpha: np.ndarray) -> None:
        """Source-over: paint ``colour`` ((3,) or (H, W, 3)) with coverage ``alpha`` (H, W)."""
        a = np.clip(alpha, 0.0, 1.0)[..., None]
        col = rgb(colour) if isinstance(colour, str) else colour
        self.px[..., :3] = col * a + self.px[..., :3] * (1.0 - a)
        self.px[..., 3:] = a + self.px[..., 3:] * (1.0 - a)

    def neon(self, mask: Image.Image, colour, core=WHITE, core_alpha: float = 1.0,
             glows: tuple[tuple[float, float], ...] = ((9.0, 2.2), (3.0, 1.4)),
             fade: np.ndarray | None = None) -> None:
        """A luminous line: blurred copies (radius, gain) in ``colour`` under a sharp ``core``."""
        f = 1.0 if fade is None else fade
        for radius, gain in glows:
            self.over(colour, self.blur(mask, radius) * gain * f)
        self.over(core, self.arr(mask) * core_alpha * f)

    def fade(self, alpha: np.ndarray) -> None:
        self.px *= np.clip(alpha, 0.0, 1.0)[..., None]

    # -- output --------------------------------------------------------------
    def image(self, colour_steps=((40, 16), (104, 8), (200, 4)), alpha_step: int = 1) -> Image.Image:
        """Lanczos-reduce the premultiplied planes, then un-premultiply to straight RGBA.

        ``colour_steps`` is a list of (alpha limit, colour step): pixels below that opacity get
        their colour rounded to that step. ``alpha_step`` rounds partial opacity the same way."""
        planes = [np.asarray(Image.fromarray(self.px[..., k], "F").resize((self.w, self.h), Image.LANCZOS))
                  for k in range(4)]
        a = np.clip(planes[3], 0.0, 1.0)
        out = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        safe = np.where(a > 1e-4, a, 1.0)
        for k in range(3):
            out[..., k] = np.clip(planes[k] / safe * 255.0 + 0.5, 0, 255).astype(np.uint8)
        out[..., 3] = np.clip(a * 255.0 + 0.5, 0, 255).astype(np.uint8)
        # Colour precision follows opacity: under a faint pixel a coarser colour is invisible and
        # the PNG compresses much better. Fully transparent pixels carry no colour at all.
        alpha = out[..., 3]
        for limit, step in colour_steps:
            sel = alpha < limit
            out[sel, :3] = np.minimum(255, (out[sel, :3].astype(np.uint16) + step // 2) // step * step)
            alpha = np.where(sel, 255, alpha)  # each pixel is quantised once, by its coarsest class
        if alpha_step > 1:
            a8 = out[..., 3].astype(np.uint16)
            part = (a8 > 0) & (a8 < 255)
            out[..., 3] = np.where(part, np.clip((a8 + alpha_step // 2) // alpha_step * alpha_step, 1, 255), a8)
        out[out[..., 3] == 0] = 0
        return Image.fromarray(out, "RGBA")


def rounded(points: list[tuple[float, float]], radii: list[float], steps: int = 10) -> list[tuple[float, float]]:
    """Closed polygon with corner i rounded by a quadratic arc that starts radii[i] before it."""
    out: list[tuple[float, float]] = []
    n = len(points)
    for i, (p, r) in enumerate(zip(points, radii)):
        if r <= 0:
            out.append(p)
            continue
        a, b = points[i - 1], points[(i + 1) % n]

        def toward(q):
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            return (p[0] + (q[0] - p[0]) * r / d, p[1] + (q[1] - p[1]) * r / d)

        s, e = toward(a), toward(b)
        for k in range(steps + 1):
            t = k / steps
            out.append(((1 - t) ** 2 * s[0] + 2 * t * (1 - t) * p[0] + t * t * e[0],
                        (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * p[1] + t * t * e[1]))
    return out


def star(cx: float, cy: float, r: float, waist: float = 0.16) -> list[tuple[float, float]]:
    """Four-pointed sparkle."""
    pts = []
    for k in range(8):
        rad = r if k % 2 == 0 else r * waist
        ang = math.pi / 4 * k
        pts.append((cx + rad * math.sin(ang), cy - rad * math.cos(ang)))
    return pts


# --------------------------------------------------------------------------- sidebar
SIDE_W, SIDE_H, SIDE_SS = 520, 600, 3
HORIZON = 384.0
SUN_C, SUN_R = (352.0, 250.0), 108.0
FLASK_CX, FLASK_BASE = 196.0, 478.0


def flask_paths() -> tuple[list, list]:
    """(body outline, lip outline) of the conical flask, closed point lists."""
    cx, base = FLASK_CX, FLASK_BASE
    lip_y, neck_top, shoulder = base - 246.0, base - 228.0, base - 140.0
    body = rounded(
        [(cx - 31, neck_top), (cx - 31, shoulder), (cx - 117, base), (cx + 117, base),
         (cx + 31, shoulder), (cx + 31, neck_top)],
        [0, 16, 30, 30, 16, 0], steps=14)
    lip = rounded([(cx - 46, lip_y), (cx + 46, lip_y), (cx + 46, neck_top), (cx - 46, neck_top)],
                  [8, 8, 8, 8], steps=6)
    return body, lip


def draw_sidebar() -> Image.Image:
    c = Canvas(SIDE_W, SIDE_H, SIDE_SS)
    X, Y = c.X, c.Y
    rng = np.random.default_rng(SEED)
    ones = np.ones_like(X)

    # Sky: vertical pastel gradient, warmer towards the horizon and around the sun.
    c.over(ramp(Y / HORIZON, [(0.0, SKY_TOP), (0.55, SKY_MID), (1.0, SKY_HORIZON)]), ones)
    d_sun = np.hypot(X - SUN_C[0], Y - SUN_C[1])
    c.over(SUN_GLOW, 0.55 * np.exp(-(d_sun / (SUN_R * 1.55)) ** 2))

    # A few faint stars in the upper sky.
    m, d = c.mask()
    for _ in range(26):
        sx, sy = rng.uniform(10, SIDE_W - 10), rng.uniform(120, 300)
        c.disc(d, sx, sy, rng.uniform(0.6, 1.3), fill=int(rng.uniform(110, 230)))
    c.neon(m, PINK, glows=((2.5, 1.2),), core_alpha=0.9)

    # Sun: gradient disc with slits that widen towards the bottom.
    m, d = c.mask()
    c.disc(d, *SUN_C, SUN_R)
    sun = c.arr(m)
    t = (Y - (SUN_C[1] - SUN_R)) / (2 * SUN_R)
    slits = np.zeros_like(X)
    y, gap, band = SUN_C[1] - SUN_R * 0.10, 4.0, 15.0
    while y < SUN_C[1] + SUN_R:
        slits = np.maximum(slits, smoothstep(y - 0.6, y + 0.6, Y) * (1 - smoothstep(y + gap - 0.6, y + gap + 0.6, Y)))
        y += gap + band
        gap, band = gap + 1.5, max(band - 1.2, 7.0)
    c.over(SUN_GLOW, c.blur(m, 16) * 0.55)
    c.over(ramp(t, [(0.0, SUN_TOP), (0.32, SUN_UPPER), (0.68, SUN_LOWER), (1.0, SUN_BOTTOM)]),
           sun * (1 - slits) * 0.97)
    rim, d = c.mask()
    c.disc(d, *SUN_C, SUN_R, outline_width=1.4)
    c.over(WHITE, c.arr(rim) * 0.55 * (1 - slits) * (1 - smoothstep(0.35, 0.9, t)))

    # Far range: a pale, soft silhouette.
    xs = np.linspace(-10, SIDE_W + 10, 80)
    far = [(x, HORIZON - 26 - 16 * math.sin(x / 47.0 + 1.0) - 11 * math.sin(x / 19.0 + 0.4)) for x in xs]
    m, d = c.mask()
    c.polygon(d, far + [(SIDE_W + 10, HORIZON + 4), (-10, HORIZON + 4)])
    c.over(FAR_RANGE, c.blur(m, 1.2) * 0.55)

    # Wireframe mountains: (ridge outline left -> right, index of the peak, fan feet on the base).
    mountains = [
        ([(228, HORIZON), (262, 360), (290, 366), (322, 338), (352, 356), (392, HORIZON)], 3,
         [258, 300, 330, 362]),
        ([(-12, HORIZON), (-12, 366), (26, 352), (52, 340), (94, 302), (128, 334), (150, 342), (186, 366),
          (226, HORIZON)], 4, [10, 48, 82, 112, 146, 182]),
        ([(300, HORIZON), (338, 356), (372, 344), (404, 306), (442, 256), (474, 292), (498, 300), (532, 330),
          (532, HORIZON)], 4, [336, 372, 408, 438, 462, 492, 520]),
    ]
    for outline, ipeak, feet in mountains:
        peak = outline[ipeak]
        m, d = c.mask()
        c.polygon(d, outline + [(outline[-1][0], HORIZON + 4), (outline[0][0], HORIZON + 4)])
        tm = (Y - peak[1]) / (HORIZON - peak[1])
        c.over(ramp(tm, [(0.0, MOUNTAIN_TOP), (1.0, MOUNTAIN_BASE)]), c.arr(m) * (0.95 - 0.18 * smoothstep(0.4, 1.0, tm)))
        # Lit right flank: a lighter facet between the peak and the right foot.
        fm, d = c.mask()
        c.polygon(d, [peak] + outline[ipeak + 1:] + [(feet[len(feet) // 2], HORIZON)])
        c.over(PINK, c.arr(fm) * 0.26 * (1 - smoothstep(0.2, 1.0, tm)))
        # Wire lines: fan from the peak, facets between neighbouring ridge points, the ridge itself.
        wm, d = c.mask()
        for fx in feet:
            c.line(d, [peak, (fx, HORIZON)], 0.9, fill=150)
        for k in range(1, len(outline) - 1):
            if k != ipeak:
                fx = min(feet, key=lambda f: abs(f - outline[k][0]))
                c.line(d, [outline[k], (fx, HORIZON)], 0.8, fill=95)
        line_col = ramp(X / SIDE_W, [(0.0, MOUNTAIN_LINE_COOL), (0.55, MOUNTAIN_LINE), (1.0, MOUNTAIN_LINE)])
        c.neon(wm, line_col, core=line_col, core_alpha=0.75, glows=((2.5, 0.8),))
        om, d = c.mask()
        c.line(d, outline, 1.5)
        c.neon(om, ramp(X / SIDE_W, [(0.0, GRID_LEFT), (0.5, GRID_MID), (1.0, GRID_RIGHT)]),
               glows=((7.0, 1.6), (2.2, 1.3)), core_alpha=0.95)

    # Floor: violet plane with a pink sheen under the sun, then the neon grid.
    floor = smoothstep(HORIZON - 0.5, HORIZON + 0.5, Y)
    tf = (Y - HORIZON) / (SIDE_H - HORIZON)
    c.over(ramp(tf, [(0.0, FLOOR_FAR), (1.0, FLOOR_NEAR)]), floor)
    c.over(FLOOR_PINK, floor * 0.55 * np.exp(-((X - 330) / 190.0) ** 2) * (0.35 + 0.65 * smoothstep(0.0, 1.0, tf)))
    grid, d = c.mask()
    depth = SIDE_H - HORIZON
    z = 1.0
    while True:  # horizontal lines, perspective spacing y = horizon + depth / z
        yy = HORIZON + depth * 1.04 / z
        if yy - HORIZON < 3.0:
            break
        c.line(d, [(-5, yy), (SIDE_W + 5, yy)], 0.75 + 1.0 * (yy - HORIZON) / depth)
        z *= 1.36
    vanish = (SIDE_W * 0.5, HORIZON - 2.0)
    for k in range(-16, 17):  # verticals converge on the vanishing point
        xb = vanish[0] + (k + 0.5) * 104.0
        y_end = SIDE_H + 6.0
        x_end = vanish[0] + (xb - vanish[0]) * (y_end - vanish[1]) / (SIDE_H - vanish[1])
        c.line(d, [(vanish[0] + (x_end - vanish[0]) * 0.012, HORIZON + 1.0), (x_end, y_end)], 1.15)
    grid_col = ramp(X / SIDE_W, [(0.0, GRID_LEFT), (0.45, GRID_MID), (1.0, GRID_RIGHT)])
    grid_fade = floor * (0.30 + 0.70 * smoothstep(0.0, 0.30, tf))
    c.neon(grid, grid_col, core=0.5 * grid_col + 0.5 * rgb(WHITE), core_alpha=0.95,
           glows=((8.0, 1.7), (2.4, 1.5)), fade=grid_fade)

    # Horizon: bright line and a soft haze band that swallows the mountain feet.
    c.over(HAZE, 0.42 * np.exp(-((Y - HORIZON) / 11.0) ** 2))
    hm, d = c.mask()
    c.line(d, [(-5, HORIZON), (SIDE_W + 5, HORIZON)], 1.4)
    c.neon(hm, grid_col, glows=((10.0, 2.2), (3.0, 1.5)))

    # ---- flask ------------------------------------------------------------------
    body, lip = flask_paths()
    cx, base = FLASK_CX, FLASK_BASE
    glow_col = ramp((X - (cx - 120)) / 240.0, [(0.0, FLASK_GLOW_LEFT), (0.5, VIOLET), (1.0, FLASK_GLOW_RIGHT)])

    # Light pool on the floor under the flask.
    c.over(glow_col, 0.60 * np.exp(-((X - cx) / 125.0) ** 2 - ((Y - (base + 5)) / 15.0) ** 2))

    bm, d = c.mask()
    c.polygon(d, body)
    body_fill = c.arr(bm)
    lm, d = c.mask()
    c.polygon(d, lip)
    inner = c.arr(bm.filter(ImageFilter.MinFilter(2 * (3 * c.ss) + 1)))  # body shrunk by 3 px

    # Glass: a translucent pale tint, brighter towards the walls.
    c.over(FLASK_GLASS, np.maximum(body_fill, c.arr(lm)) * 0.20)
    c.over(WHITE, (body_fill - c.blur(inner, 7.0) * body_fill) * 0.30)

    # Liquid: wavy surface, cyan at the top to deep violet at the bottom.
    level = base - 74.0
    surf = level + 3.2 * np.sin((X - cx) / 15.0) + 1.6 * np.sin((X - cx) / 6.5 + 1.2)
    liquid = inner * smoothstep(-0.6, 0.6, Y - surf)
    tl = (Y - level) / (base - level) + 0.22 * (X - cx) / 117.0
    c.over(ramp(tl, [(-0.1, LIQUID_TOP), (0.45, LIQUID_MID), (1.05, LIQUID_BOTTOM)]), liquid * 0.90)
    c.over(WHITE, liquid * 0.42 * np.exp(-((Y - surf - 3.0) / 6.0) ** 2))  # light just under the surface
    c.over(CYAN, liquid * 0.45 * np.exp(-((X - (cx - 62)) / 26.0) ** 2 - ((Y - (base - 30)) / 26.0) ** 2))
    sm = inner * np.exp(-((Y - surf) / 1.1) ** 2)  # the meniscus line
    c.over(LIQUID_SURFACE, np.clip(c.blur(sm, 2.0) * 1.3, 0, 1) * 0.8)
    c.over(WHITE, sm * 0.95)

    # Bubbles: rings in the liquid, a few rising through the neck.
    ring, d = c.mask()
    dots, d2 = c.mask()
    for bx, by, br in [(-44, -22, 6.0), (-18, -42, 4.2), (14, -18, 7.5), (42, -34, 5.0), (70, -16, 3.6),
                       (-74, -14, 3.4), (-2, -58, 3.0), (30, -56, 2.6), (6, -96, 3.6), (-8, -128, 2.8),
                       (10, -160, 2.2), (-4, -190, 1.8)]:
        c.disc(d, cx + bx, base + by, br, outline_width=1.2)
        c.disc(d2, cx + bx - br * 0.35, base + by - br * 0.35, max(0.9, br * 0.22))
    c.neon(ring, LIQUID_SURFACE, core_alpha=0.95, glows=((2.5, 1.0),))
    c.over(WHITE, c.arr(dots) * 0.9)

    # Reflections on the glass: a long streak down the left wall, a short one in the neck.
    refl, d = c.mask()
    c.line(d, [(cx - 20, base - 214), (cx - 20, base - 150)], 3.0)
    c.line(d, [(cx - 30, base - 118), (cx - 82, base - 26)], 3.4)
    c.line(d, [(cx + 21, base - 206), (cx + 21, base - 176)], 2.0, fill=150)
    c.over(WHITE, c.blur(refl, 1.2) * 0.50)

    # Neon outline: wide coloured glow, tight white glow, sharp white core.
    om, d = c.mask()
    c.line(d, body[:] + [body[0]], 3.6)
    c.line(d, lip[:] + [lip[0]], 3.6)
    c.neon(om, glow_col, glows=((22.0, 3.6), (9.0, 3.0), (3.5, 2.2)))
    c.over(WHITE, c.blur(om, 1.3) * 1.2)

    # Sparkles around the flask and over the scene.
    sp, d = c.mask()
    for sx, sy, sr in [(cx + 74, base - 214, 11), (cx - 78, base - 176, 7.5), (cx + 104, base - 128, 6),
                       (cx - 112, base - 96, 5), (cx + 18, base - 272, 6.5), (cx - 30, base - 44, 5),
                       (cx + 58, base - 52, 4), (64, 262, 5), (478, 214, 5.5), (452, 432, 5), (60, 520, 4.5)]:
        c.polygon(d, star(sx, sy, sr))
        c.disc(d, sx, sy, sr * 0.22)
    c.neon(sp, glow_col, glows=((6.0, 2.4), (2.0, 1.6)))

    # Soft pink / violet haze drifting over the floor, and a lighter veil over everything (airy look).
    c.over(PINK, 0.20 * np.exp(-((X - 420) / 160.0) ** 2 - ((Y - 540) / 60.0) ** 2))
    c.over(VIOLET, 0.16 * np.exp(-((X - 60) / 150.0) ** 2 - ((Y - 575) / 50.0) ** 2))

    # The top quarter dissolves into the panel.
    c.fade(smoothstep(SIDE_H * 0.015, SIDE_H * 0.27, Y))
    return c.image()


# --------------------------------------------------------------------------- hero
HERO_W, HERO_H, HERO_SS = 1680, 300, 2
HERO_BASE = 262.0

# Each ridge is a height field z(u, v) of Gaussian bumps over a strip (u along the banner, v into
# the picture), seen at a low angle: screen x = u + (v - 0.5) * shear, y = base + (0.5 - v) * tilt - z.
# Bumps: (u centre, v centre, u width, v width, height).
HERO_RIDGES = [
    dict(u=(520, 1760), base=HERO_BASE - 6, tilt=30, shear=120, nu=96, nv=13, gain=0.70,
         stops=[(0.0, HERO_LILAC), (0.45, HERO_PINK), (0.8, HERO_BLUE), (1.0, HERO_LILAC)],
         bumps=[(800, 0.5, 130, 0.34, 56), (1060, 0.58, 110, 0.32, 118), (1150, 0.42, 190, 0.40, 40),
                (1400, 0.45, 100, 0.32, 92), (1630, 0.5, 105, 0.34, 158), (1500, 0.6, 220, 0.4, 30)]),
    dict(u=(660, 1780), base=HERO_BASE - 2, tilt=38, shear=150, nu=100, nv=15, gain=0.95,
         stops=[(0.0, HERO_BLUE), (0.4, HERO_CYAN), (0.75, HERO_ICE), (1.0, HERO_CYAN)],
         bumps=[(940, 0.5, 120, 0.36, 78), (1100, 0.45, 200, 0.40, 36), (1255, 0.55, 105, 0.32, 150),
                (1300, 0.42, 190, 0.40, 52), (1545, 0.55, 95, 0.32, 104)]),
    dict(u=(600, 1560), base=HERO_BASE + 2, tilt=34, shear=140, nu=80, nv=13, gain=0.90,
         stops=[(0.0, HERO_PINK), (0.5, HERO_ROSE), (1.0, HERO_PINK)],
         bumps=[(790, 0.5, 100, 0.36, 46), (1015, 0.55, 95, 0.32, 92), (1100, 0.4, 210, 0.4, 28),
                (1310, 0.5, 100, 0.34, 54)]),
    dict(u=(1020, 1800), base=HERO_BASE + 6, tilt=40, shear=160, nu=72, nv=14, gain=1.0,
         stops=[(0.0, HERO_ROSE), (0.35, WHITE), (0.7, HERO_PINK), (1.0, HERO_ROSE)],
         bumps=[(1225, 0.5, 90, 0.36, 40), (1455, 0.56, 95, 0.32, 116), (1500, 0.42, 200, 0.4, 34),
                (1690, 0.5, 100, 0.36, 84)]),
]


def ridge_height(r: dict, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    z = np.zeros(np.broadcast(u, v).shape, dtype=np.float64)
    for uc, vc, su, sv, amp in r["bumps"]:
        z = z + amp * np.exp(-((u - uc) / su) ** 2 - ((v - vc) / sv) ** 2)
    u0, u1 = r["u"]
    taper = smoothstep(u0, u0 + 220, u) * (1 - smoothstep(u1 - 60, u1, u))
    return z * np.sin(np.pi * np.clip(v, 0, 1)) ** 0.9 * taper


def draw_hero() -> Image.Image:
    c = Canvas(HERO_W, HERO_H, HERO_SS)
    X, Y = c.X, c.Y

    # Soft light behind the ridges.
    for gx, gy, sx, sy, col, a in [(1260, 190, 230, 80, HERO_CYAN, 0.30), (1560, 200, 200, 75, HERO_PINK, 0.30),
                                   (1000, 225, 220, 50, HERO_PINK, 0.22), (1400, 240, 420, 34, WHITE, 0.22)]:
        c.over(col, a * np.exp(-((X - gx) / sx) ** 2 - ((Y - gy) / sy) ** 2))

    for r in HERO_RIDGES:
        u0, u1 = r["u"]
        zmax = max(b[4] for b in r["bumps"])
        strong, d_strong = c.mask()  # ridge-direction lines
        weak, d_weak = c.mask()      # cross lines

        def project(u, v):
            z = ridge_height(r, u, v)
            return u + (v - 0.5) * r["shear"], r["base"] + (0.5 - v) * r["tilt"] - z, z

        def stroke(draw, u, v, width, lo, hi):
            x, y, z = project(u, v)
            taper = smoothstep(u0, u0 + 260, u)
            inten = (lo + (hi - lo) * np.clip(z / zmax, 0, 1) ** 0.7) * taper
            for k in range(len(x) - 1):
                f = int(255 * 0.5 * (inten[k] + inten[k + 1]))
                if f > 2:
                    c.line(draw, [(x[k], y[k]), (x[k + 1], y[k + 1])], width, fill=f)

        us = np.linspace(u0, u1, 420)
        for v in np.linspace(0.0, 1.0, r["nv"]):
            stroke(d_strong, us, np.full_like(us, v), 1.2, 0.40, 1.0)
        vs = np.linspace(0.0, 1.0, 40)
        for u in np.linspace(u0, u1, r["nu"]):
            stroke(d_weak, np.full_like(vs, u), vs, 1.0, 0.22, 0.9)

        col = ramp((X - u0) / (u1 - u0), r["stops"])
        g = r["gain"]
        both = np.maximum(c.arr(strong), c.arr(weak))
        c.over(col, c.blur(both, 12.0) * 1.5 * g)
        c.over(col, c.blur(both, 3.0) * 1.1 * g)
        c.over(col, c.arr(weak) * 0.85 * g)
        c.over(0.45 * col + 0.55 * rgb(WHITE), c.arr(strong) * g)

    # A thin streak of light along the foot of the ridges.
    sm, d = c.mask()
    c.line(d, [(700, HERO_BASE + 8), (HERO_W + 10, HERO_BASE + 8)], 1.2)
    c.neon(sm, HERO_ROSE, glows=((10.0, 1.8), (3.0, 1.2)), core_alpha=0.8,
           fade=smoothstep(700, 1100, X))

    # Fade to nothing on the left ~35 %, at the very top and along the bottom edge.
    c.fade(smoothstep(HERO_W * 0.03, HERO_W * 0.40, X) * smoothstep(4, 58, Y) * (1 - smoothstep(HERO_H - 30, HERO_H - 3, Y)))
    # Mostly glow: coarser colour and opacity steps are invisible here and keep the file small.
    return c.image(colour_steps=((64, 16), (160, 8), (256, 4)), alpha_step=2)


# --------------------------------------------------------------------------- previews / main
def preview(img: Image.Image, left: str, right: str | None = None) -> Image.Image:
    """The picture over its real background (a flat colour or a left-to-right gradient)."""
    w, h = img.size
    t = np.broadcast_to(np.linspace(0, 1, w, dtype=np.float32)[None, :], (h, w))
    bg = ramp(t, [(0.0, left), (1.0, right or left)])
    a = np.asarray(img, dtype=np.float32) / 255.0
    out = a[..., :3] * a[..., 3:] + bg * (1 - a[..., 3:])
    return Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGB")


def main(argv: list[str]) -> int:
    preview_dir = Path(argv[argv.index("--preview") + 1]) if "--preview" in argv else None
    jobs = [("art_sidebar", draw_sidebar, (PREVIEW_SIDEBAR_BG, None)),
            ("art_hero", draw_hero, (PREVIEW_HERO_LEFT, PREVIEW_HERO_RIGHT))]
    for name, draw, background in jobs:
        img = draw()
        path = ASSETS / f"{name}.png"
        img.save(path, optimize=True)
        print(f"{path.relative_to(ROOT)}: {img.size[0]}x{img.size[1]}, {path.stat().st_size / 1024:.0f} KB")
        if preview_dir is not None:
            preview(img, *background).save(preview_dir / f"{name.replace('art_', 'art_preview_')}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
