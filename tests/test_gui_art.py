# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The "Canlı" artwork (``doe_gui/art.py``): the files exist and ship, scaling is cached and
device-pixel-ratio aware, and art is bound to the vivid theme only - the other three themes get a
null pixmap and a hidden label, so their look is untouched. The two pictures the window places (the
hero strip and the sidebar scene) are drawn by ``packaging/make_art.py``; the tests below pin their
documented size, their transparent edges and that the script still reproduces the committed files."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from pathlib import Path  # noqa: E402

from PySide6.QtGui import QImage  # noqa: E402
from PySide6.QtWidgets import QWidget  # noqa: E402

from doe_gui import art, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def vivid(app):
    before = theme.current()
    theme.apply(app, "vivid")
    yield
    theme.apply(app, before)


def test_every_theme_has_an_entry_and_only_vivid_has_art():
    assert set(art.ART_SET) == set(theme.NAMES)
    assert [n for n in theme.NAMES if art.ART_SET[n]] == ["vivid"]


def test_every_role_has_a_file_that_the_frozen_build_ships():
    spec = (Path(art.__file__).parent.parent / "packaging" / "Doemetry.spec").read_text(encoding="utf-8")
    assert '"doe_gui" / "assets"' in spec, "the spec collects the assets folder, so the art ships"
    for role in art.ROLES:
        p = art.path(role)
        assert p.is_file() and p.stat().st_size > 1000, role
        assert p.parent.name == "assets"


ROOT = Path(art.__file__).parent.parent
DRAWN = {"sidebar": (520, 600), "hero": (1680, 300)}     # role -> (width, height) packaging/make_art.py documents


def _alpha(role: str):
    """(width, height, alpha(x, y)) of the committed file, read with Qt only."""
    img = QImage(str(art.path(role)))
    assert not img.isNull(), role
    return img.width(), img.height(), lambda x, y: img.pixelColor(x, y).alpha()


def test_the_placed_roles_are_the_script_drawn_ones():
    """Only ``hero`` and ``sidebar`` are placed in the window; both come from ``packaging/make_art.py``."""
    import re

    placed = set()
    for f in (ROOT / "doe_gui").rglob("*.py"):
        placed |= set(re.findall(r'art\.(?:ArtLabel|pixmap|path)\(\s*"(\w+)"', f.read_text(encoding="utf-8")))
    assert placed == set(DRAWN) and placed <= set(art.ROLES)
    script = (ROOT / "packaging" / "make_art.py").read_text(encoding="utf-8")
    for role, (w, h) in DRAWN.items():
        assert f"art_{role}.png`` ({w} x {h})" in script, role       # the documented size
    assert not re.search(r"Image\.open|urlopen|requests", script), "the script reads no external image"


@pytest.mark.parametrize("role", DRAWN)
def test_a_script_drawn_file_is_rgba_of_the_documented_size(app, role):
    img = QImage(str(art.path(role)))
    assert (img.width(), img.height()) == DRAWN[role]
    assert img.hasAlphaChannel() and img.format() in (QImage.Format_ARGB32, QImage.Format_RGBA8888,
                                                      QImage.Format_RGBA64)


def test_the_sidebar_scene_melts_into_the_panel_at_its_top(app):
    w, h, alpha = _alpha("sidebar")
    assert all(alpha(x, 0) == 0 for x in range(w))                       # the top row is fully transparent
    assert max(alpha(x, h // 20) for x in range(w)) < 32                 # still faint 5 % down
    assert all(alpha(x, h - 1) == 255 for x in range(w))                 # and opaque at the bottom edge


def test_the_hero_strip_is_empty_where_the_banner_text_stands(app):
    """``HeroBanner`` reserves ``DASH["hero_art_share"]`` of the strip for the drawing and lets the text run over
    the rest, so the file must be transparent there: the left ``1 - share`` of its width (more than a fifth) and
    its top row."""
    w, h, alpha = _alpha("hero")
    free = round(w * (1 - theme.DASH["hero_art_share"]))                 # the columns the text may stand on
    assert free >= w // 5
    assert all(alpha(x, y) == 0 for x in range(0, free, 2) for y in range(0, h, 2))
    assert all(alpha(x, 0) == 0 for x in range(w))
    right = sum(alpha(x, y) > 0 for x in range(w // 2, w, 8) for y in range(0, h, 4))
    assert right > 0.4 * len(range(w // 2, w, 8)) * len(range(0, h, 4))  # the drawing is on the right half


def test_make_art_reproduces_the_committed_files(app):
    """The script is the source of both files: a redraw gives the committed pixels (a channel may differ by a
    rounding step under another Pillow build, never more) - an edited PNG or an edited script shows up here."""
    pytest.importorskip("PIL")
    np = pytest.importorskip("numpy")
    import importlib.util

    from PIL import Image

    spec = importlib.util.spec_from_file_location("make_art", ROOT / "packaging" / "make_art.py")
    make_art = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make_art)
    assert make_art.ASSETS == art.path("hero").parent
    for role, draw in (("sidebar", make_art.draw_sidebar), ("hero", make_art.draw_hero)):
        drawn = draw()
        assert drawn.mode == "RGBA" and drawn.size == DRAWN[role]
        with Image.open(art.path(role)) as disk:
            assert disk.mode == "RGBA" and disk.size == drawn.size
            diff = np.abs(np.asarray(disk, dtype=np.int16) - np.asarray(drawn, dtype=np.int16))
        assert int(diff.max()) <= 2, (role, int(diff.max()))
        assert float((diff > 0).mean()) < 0.01, role


def test_pixmap_scales_to_the_asked_width_and_caches(app, vivid):
    px = art.pixmap("hero", 300)
    assert not px.isNull() and px.width() == 300 and px.devicePixelRatio() == 1.0
    assert art.pixmap("hero", 300).cacheKey() == px.cacheKey(), "the scaled pixmap comes from the cache"
    hi = art.pixmap("hero", 300, 2.0)
    assert hi.width() == 600 and hi.devicePixelRatio() == 2.0, "a 2x display gets twice the pixels"
    assert hi.width() / hi.devicePixelRatio() == 300                      # same logical size
    assert art.pixmap("nope", 300).isNull() and art.pixmap("hero", 0).isNull()


@pytest.mark.parametrize("name", [n for n in theme.NAMES if n != "vivid"])
def test_the_other_themes_get_no_art_at_all(app, name):
    theme.apply(app, name)
    try:
        assert not art.enabled() and art.pixmap("hero", 300).isNull()
        parent = QWidget()
        parent.resize(1400, 900)
        label = art.ArtLabel("hero", 400, parent=parent)
        assert label.pixmap().isNull() and not label.isVisibleTo(parent)
    finally:
        theme.apply(app, "studio")


def test_art_label_hides_in_a_narrow_window_and_comes_back(app, vivid):
    parent = QWidget()
    parent.resize(1400, 900)
    label = art.ArtLabel("hero", 400, parent=parent)
    label.resize(400, 200)
    label.refresh()
    assert not label.pixmap().isNull() and label.height() > 0
    parent.resize(800, 700)                      # below DASH["reflow_w"]: decoration goes first
    label.refresh()
    assert label.pixmap().isNull() and not label.isVisibleTo(parent)
    parent.resize(1400, 900)
    label.refresh()
    assert not label.pixmap().isNull() and label.isVisibleTo(parent)
