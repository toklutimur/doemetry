# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Phase 5 finish of the content pages: the Factors / Responses cards are raised panels led by a lettered icon
tile, their row actions are icon-only, the coded axis is drawn as an axis, and the Experiment Sheet has KPI chips with
icons, banded rows and a run-type legend. Everything is read back from rendered pixels or widget state in all three
themes, so a card that loses its tile, its surface or an icon-only action goes red. Synthetic example project."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import re  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings, Qt  # noqa: E402
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QToolButton  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import engine, icons, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.cards import Badge, GlyphIcon, MetricChip, RangeStrip  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.factors_page import FactorsPage, ResponsesPage  # noqa: E402
from doe_gui.pages.worksheet_page import WorksheetPage  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


def _settle(app, n=20):
    for _ in range(n):
        app.processEvents()


@pytest.fixture(params=list(theme.NAMES))
def win(request, app, tmp_path):
    s = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    s.setValue("theme", request.param)
    w = MainWindow(settings=s, interactive=False)
    w.project = engine.example_project()
    engine.simulate_example_responses(w.project)
    w.refresh_all()
    w.resize(1400, 900)
    w.show()
    w.theme_under_test = request.param
    yield w
    dispose(w)


def _pixels(widget) -> set[str]:
    img = widget.grab().toImage()
    return {img.pixelColor(x, y).name() for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)}


def _cards(win, app):
    out = []
    for cls in (FactorsPage, ResponsesPage):
        page = win.page(cls)
        win.go_to(1 if cls is FactorsPage else 2)
        _settle(app)
        out += page.cards.cards
    assert out
    return out


# --- tokens ------------------------------------------------------------------------------------------
def test_band_token_and_card_sizes_exist_in_every_theme():
    for name in theme.NAMES:
        t = theme.THEMES[name]
        assert re.fullmatch(r"#[0-9a-f]{6}", t["band"]), name
        assert t["band"] != t["alt_row"] != t["view"], "the band must differ from the plain row and the old alt row"
        assert f"alternate-background-color: {t['band']}" in theme.stylesheet(name)
    assert {"tile", "action", "strip_h", "stop", "legend_h"} <= set(theme.CARD)


# --- cards ---------------------------------------------------------------------------------------------
def test_every_card_is_a_raised_panel_with_a_shadow_and_a_lettered_tile(win, app):
    name = win.theme_under_test
    t = theme.THEMES[name]
    for card in _cards(win, app):
        assert card.property("panel") == "true", "the card takes the panel surface token"
        fx = card.graphicsEffect()
        assert isinstance(fx, QGraphicsDropShadowEffect) and fx.color().name() == t["panel_shadow"]
        tile = card.badge
        assert isinstance(tile, Badge) and tile.width() == tile.height() == theme.CARD["tile"] and tile.text()
        px = _pixels(tile)
        assert t["icon_tile"] in px, "the lettered tile is drawn on the icon_tile token"
        assert t[tile.accent()] in px, "and its letter in the card's accent"
        assert card.name_edit.objectName() == "cardName", "the name is the heading, not a form field"
        # the panel fill reaches the pixels (QSS applied): a corner pixel just inside the radius
        img = card.grab().toImage()
        assert img.pixelColor(img.width() // 2, 2).name() in (t["panel"], t["panel_border"])


def test_row_actions_are_icon_only(win, app):
    for card in _cards(win, app):
        for btn in (card.dup_btn, card.del_btn):
            assert isinstance(btn, QToolButton)
            assert btn.text() == "" and btn.toolButtonStyle() == Qt.ToolButtonIconOnly
            assert not btn.icon().isNull(), "a glyph, not a label"
            assert btn.toolTip() and btn.accessibleName(), "the action is still named"
            assert btn.width() == btn.height() == theme.CARD["action"]
        # they sit at the right edge of the header, after the name
        assert card.dup_btn.geometry().left() > card.name_edit.geometry().right()
        assert card.del_btn.geometry().right() >= card.dup_btn.geometry().right()


def test_range_strip_draws_an_axis_with_coded_stops(app):
    t = theme.tokens()
    r = RangeStrip(accent="orange")
    r.resize(300, r.HEIGHT)
    r.set_range("40", "80", "°C")
    px = _pixels(r)
    assert t["orange"] in px, "the bar and its stops are in the accent"
    assert t["pill_bg"] in px, "the -1 / 0 / +1 pills are drawn above the stops"
    assert r.labels()[1] == ("0", "60 °C")
    assert r.height() >= theme.CARD["strip_h"]


def test_glyph_icon_and_kpi_chip_carry_an_icon_tile(app):
    t = theme.tokens()
    g = GlyphIcon("check", "green")
    assert t["icon_tile"] in _pixels(g) and t["green"] in _pixels(g)
    chip = MetricChip("Toplam", "17", icon="worksheet")
    assert chip.glyph is not None and chip.property("stack") == "true" and chip.value() == "17"


def test_new_row_action_icons_exist_and_are_drawn(app):
    for name in ("duplicate", "trash", "check", "clock", "warning"):
        assert name in icons.DRAW and not icons.pixmap(name, "#ffffff").isNull()


# --- Experiment Sheet ------------------------------------------------------------------------------------
def test_sheet_kpi_chips_have_icons_and_the_run_legend_counts_runs(win, app):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    _settle(app)
    for key in ("total", "completed", "partial", "pending", "factors", "responses", "design"):
        chip = ws.chips[key]
        assert isinstance(chip, MetricChip) and chip.glyph is not None, key
    want = {}
    for r in win.project.worksheet:
        want[r["run_type"]] = want.get(r["run_type"], 0) + 1
    assert ws.run_legend.counts == want and ws.run_legend.isVisibleTo(ws)
    t = theme.THEMES[win.theme_under_test]
    assert any(t[theme.RUN_TYPE_ACCENT[k]] in _pixels(ws.run_legend) for k in want)


def test_sheet_rows_are_banded_with_the_band_token(win, app):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    _settle(app)
    t = ws.table
    assert t.alternatingRowColors()
    img = t.viewport().grab().toImage()
    x = t.columnViewportPosition(2) + 3   # Calisma Sirasi: a plain cell (no heat, no derived tint)
    colours = [img.pixelColor(x, t.rowViewportPosition(r) + 10).name() for r in range(4)]
    band = theme.THEMES[win.theme_under_test]["band"]
    assert colours[1] == colours[3] == band and colours[0] == colours[2] != band


# --- source hygiene --------------------------------------------------------------------------------------
LITERAL = re.compile(r"#[0-9a-fA-F]{3}\b|#[0-9a-fA-F]{6}\b|\brgba?\(|border-radius|box-shadow|qlineargradient|"
                     r"setBlurRadius|QGraphicsDropShadowEffect\(")


def test_content_page_sources_have_no_colour_radius_or_shadow_literal():
    for f in ("cards.py", "grids.py", "tabular.py"):
        src = Path(theme.__file__).with_name(f).read_text(encoding="utf-8")
        assert not LITERAL.findall(src), f
