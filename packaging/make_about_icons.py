# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Draw the four small logos of the About dialog (mail, GitHub, LinkedIn, YouTube) with Pillow.

Plain geometric marks drawn here, no external image is read and no font is needed, so the output is
deterministic: after changing this script rerun it and commit the PNGs. Output: ``doe_gui/assets/about_<key>.png``
(96 px square, shown at 20 px in the dialog so it stays sharp on a high-DPI screen).

    python packaging/make_about_icons.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "doe_gui" / "assets"
SIZE = 96
S = 8                                  # supersampling factor
W = SIZE * S
WHITE = (255, 255, 255, 255)


def _canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _p(v: float) -> float:             # a coordinate in 0..96 units -> supersampled pixels
    return v * S


def mail() -> Image.Image:
    img, d = _canvas()
    blue = (96, 108, 128, 255)
    d.rounded_rectangle([_p(6), _p(18), _p(90), _p(78)], radius=_p(10), fill=blue)
    d.line([(_p(10), _p(26)), (_p(48), _p(54)), (_p(86), _p(26))], fill=WHITE, width=int(_p(7)), joint="curve")
    return img


def github() -> Image.Image:
    img, d = _canvas()
    d.ellipse([_p(2), _p(2), _p(94), _p(94)], fill=(36, 41, 47, 255))
    d.ellipse([_p(22), _p(30), _p(74), _p(78)], fill=WHITE)                        # head
    d.polygon([(_p(24), _p(44)), (_p(24), _p(18)), (_p(46), _p(34))], fill=WHITE)   # ears
    d.polygon([(_p(72), _p(44)), (_p(72), _p(18)), (_p(50), _p(34))], fill=WHITE)
    d.ellipse([_p(35), _p(48), _p(43), _p(56)], fill=(36, 41, 47, 255))             # eyes
    d.ellipse([_p(53), _p(48), _p(61), _p(56)], fill=(36, 41, 47, 255))
    return img


def linkedin() -> Image.Image:
    img, d = _canvas()
    d.rounded_rectangle([_p(4), _p(4), _p(92), _p(92)], radius=_p(14), fill=(10, 102, 194, 255))
    d.ellipse([_p(18), _p(18), _p(32), _p(32)], fill=WHITE)                          # i: dot and stem
    d.rectangle([_p(19), _p(38), _p(31), _p(76)], fill=WHITE)
    d.rectangle([_p(40), _p(38), _p(52), _p(76)], fill=WHITE)                        # n: stem and arch
    d.pieslice([_p(40), _p(36), _p(78), _p(76)], 180, 360, fill=WHITE)
    d.rectangle([_p(66), _p(56), _p(78), _p(76)], fill=WHITE)
    d.pieslice([_p(52), _p(48), _p(66), _p(64)], 180, 360, fill=(10, 102, 194, 255))
    d.rectangle([_p(52), _p(56), _p(66), _p(76)], fill=(10, 102, 194, 255))
    return img


def youtube() -> Image.Image:
    img, d = _canvas()
    d.rounded_rectangle([_p(2), _p(18), _p(94), _p(78)], radius=_p(18), fill=(255, 0, 0, 255))
    d.polygon([(_p(38), _p(33)), (_p(38), _p(63)), (_p(64), _p(48))], fill=WHITE)
    return img


ICONS = {"mail": mail, "github": github, "linkedin": linkedin, "youtube": youtube}


def main() -> None:
    for key, draw in ICONS.items():
        draw().resize((SIZE, SIZE), Image.LANCZOS).save(OUT / f"about_{key}.png")


if __name__ == "__main__":
    main()
