# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Phase 5 visual finish: the surface tokens (raised panels, pills, chips, recessed fields) exist in every
palette, are used by the stylesheet, and the start page is built from them (no colour literal of its own)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import re  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QLabel, QPushButton  # noqa: E402

from doe_gui import theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import START, MainWindow  # noqa: E402
from doe_gui.texts import (DASH_ANALYSIS_TITLE, DASH_DESIGN_CARDS, DASH_ITEMS_TITLE, DASH_RECENT_TITLE,  # noqa: E402
                           DASH_TEMPLATES_TITLE, DASH_TIP_CARD_TITLE, DASH_TIP_TEXT, DASH_TIP_TITLE, PAGE_HELP,
                           QUICKSTART_HTML, START_STEPS, TIPS_START)
from gui_support import dispose  # noqa: E402

SURFACE_TOKENS = ("panel", "panel_border", "panel_shadow", "field", "field_border", "pill_bg", "pill_fg",
                  "solid", "solid_hover", "solid_pressed", "solid_fg", "outline", "icon_tile")
SRC = Path(theme.__file__).with_name("start_page.py")


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.mark.parametrize("name", theme.NAMES)
def test_every_surface_token_exists_in_every_palette(name):
    t = theme.THEMES[name]
    for token in SURFACE_TOKENS:
        assert re.fullmatch(r"#[0-9a-f]{6}", t[token]), (name, token)
    assert t["panel"] == t["card"], "charts paint card-surface plots in `card`: the panel must match or a seam shows"


def test_stylesheet_uses_the_surface_tokens():
    for name in theme.NAMES:
        css = theme.stylesheet(name)
        t = theme.THEMES[name]
        for token in ("panel_border", "field_border", "pill_bg", "solid", "outline", "icon_tile"):
            assert t[token] in css, (name, token)
    assert 'QFrame[panel="true"]' in css and 'QPushButton[pill="solid"]' in css


def test_start_page_source_has_no_colour_literal():
    assert not re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|\brgba?\(", SRC.read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", theme.NAMES)
def test_start_page_widgets_use_the_surface_primitives(app, tmp_path, name):
    s = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    s.setValue("theme", name)
    w = MainWindow(settings=s, interactive=False)
    try:
        w.show()
        w.go_to(START)
        app.processEvents()
        page = w.pages[START]
        assert len(page.panels) >= 3
        for p in page.panels:
            assert p is page.tip or p.property("panel") == "true"
            fx = p.graphicsEffect()
            assert isinstance(fx, QGraphicsDropShadowEffect), "a raised panel carries the theme shadow"
            assert fx.color().name() == theme.THEMES[name]["panel_shadow"]
        kinds = {b.property("pill") for b in page.findChildren(QPushButton)}
        assert "outline" in kinds
        assert any(q.objectName() == "chip" for q in page.findChildren(QLabel))
        assert page.tiles and any(b.property("primary") == "true" for b in page.tiles.values())
    finally:
        dispose(w)


def test_the_quick_start_heading_appears_once_and_the_hero_takes_the_hero_tokens(app, tmp_path):
    """The panel's heading and the tip card inside it used to carry the same text ("Hızlı Başlangıç");
    the card now has its own. The hero banner paints ``hero`` / ``hero_end`` with ``hero_fg`` ink, and
    the header band keeps ``chrome``: in "Canlı" the two bands are different surfaces."""
    s = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    s.setValue("theme", "vivid")
    w = MainWindow(settings=s, interactive=False)
    try:
        w.show()
        w.go_to(START)
        app.processEvents()
        page = w.pages[START]
        texts = [q.text() for q in page.findChildren(QLabel)]
        assert texts.count(DASH_TIP_TITLE) == 1 and DASH_TIP_CARD_TITLE in texts
        assert DASH_TIP_TITLE != DASH_TIP_CARD_TITLE
        v = theme.THEMES["vivid"]
        qss = page.welcome.styleSheet()
        assert v["hero"] in qss and v["hero_end"] in qss and v["hero_fg"] in qss
        assert v["chrome"] not in qss and v["chrome_end"] not in qss   # not the header band any more
        assert v["chrome"] in w.band.styleSheet() or v["chrome"] in theme.stylesheet("vivid")
        assert not hasattr(page, "go_step")                            # the Stepper's last caller is gone
    finally:
        dispose(w)


def test_the_page_help_describes_the_page_as_it_is_now():
    """The '?' / F1 text is shipped UI: it must not name widgets the page no longer has (the six-step
    progress panel, its ring, the KPI tiles; since 2.9 the "Tümünü gör" pills, the wizard card, the in-place
    switch between the analysis views, the credits line) and must name the sections it does have."""
    help_text = PAGE_HELP["StartPage"]
    for gone in ("Proje İlerleyiş", "altı adım", "halka", "KPI", "Tümünü gör", "Diğer", "geçiş", "sekme",
                 "Sonraki adım", "Proje Panosu", "sütun", "Fırat", "@"):
        assert gone not in help_text, gone
    for here in (DASH_TIP_TITLE, DASH_TEMPLATES_TITLE, DASH_ANALYSIS_TITLE, DASH_RECENT_TITLE, DASH_ITEMS_TITLE,
                 "Nasıl çalışır?", "Hakkında", "yan yana", "üç kart", *(name for _, name, _ in DASH_DESIGN_CARDS)):
        assert here in help_text, here
    assert help_text.count("<p>") == help_text.count("</p>") == 4
    assert help_text.count("<b>") == help_text.count("</b>")


def test_the_start_texts_name_no_removed_control():
    """The tip, the "Nasıl çalışır?" steps, the tile tips and the quick-start help are shipped UI too."""
    for text in (DASH_TIP_TEXT, START_STEPS, QUICKSTART_HTML, *TIPS_START.values()):
        for gone in ("Tümünü gör", "Diğer / Sihirbaz", "Dosya &rarr; Rapor", "Geliştiren"):
            assert gone not in text, (gone, text[:40])
    assert "Rapor &rarr; Rapor oluştur" in QUICKSTART_HTML        # the menu that really holds the action
    assert "üst banttaki <b>?</b>" in QUICKSTART_HTML             # the one help button: the band's


def test_the_report_action_is_where_the_help_says_it_is(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat), interactive=False)
    try:
        menus = {a.text(): a.menu() for a in w.menuBar().actions() if a.menu()}
        assert w.report_action in menus["&Rapor"].actions() and w.report_action not in menus["&Dosya"].actions()
        assert w.report_action.text().startswith("Rapor oluştur") and w.report_action.shortcut().toString() == "Ctrl+R"
    finally:
        dispose(w)
