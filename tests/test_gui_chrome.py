# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Window chrome: the header band (brand row: mark, wordmark, tagline, command search, round buttons; menu row:
menu bar, window actions), the short toolbar of file commands, the sidebar (home button, project tree), the one tab
that names the page and the glass shell of the "Canlı" theme. The rule behind it: nothing is repeated on a screen,
so every page and every command has one visible home. Everything is built from theme tokens, never from a literal."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import re  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QEvent, QPoint, QSettings, Qt  # noqa: E402
from PySide6.QtGui import QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QApplication, QLabel, QMdiArea, QTabBar, QToolBar, QToolButton  # noqa: E402

from doe_gui import APP_NAME, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.i18n import tr  # noqa: E402
from doe_gui.mainwindow import FACTORS, PAGE_ICONS, START, MainWindow  # noqa: E402
from doe_gui.shell import BRAND_TAGLINE, clean_text  # noqa: E402
from doe_gui.texts import BAND_WARNINGS_NONE, SECTIONS  # noqa: E402
from gui_support import aurora_image, dispose  # noqa: E402

CHROME_TOKENS = ("chrome", "chrome_fg", "chrome_muted", "chrome_divider")
OWNED = ("mainwindow.py", "shell.py", "dashboard.py", "segmented.py", "art.py", "start_page.py")
LITERAL = re.compile(r"#[0-9a-fA-F]{3}\b|#[0-9a-fA-F]{6}\b|\brgba?\(|border-radius|box-shadow|qlineargradient|"
                     r"setBlurRadius|QGraphicsDropShadowEffect\(")
FLAT = tuple(n for n in theme.NAMES if theme.glass(n) is None)
GLASS = tuple(n for n in theme.NAMES if theme.glass(n) is not None)


@pytest.fixture(scope="module")
def app():
    return make_app()


def make(app, tmp_path, name, size=(1400, 900)):
    s = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    s.setValue("theme", name)
    w = MainWindow(settings=s, interactive=False)
    w.resize(*size)
    w.show()
    for _ in range(4):
        app.processEvents()
    return w


def settle(app, rounds=6):
    for _ in range(rounds):
        app.processEvents()


def at(w, widget) -> QPoint:
    """The widget's top left corner in window coordinates."""
    return widget.mapTo(w, QPoint(0, 0))


def inked(icon, size=24) -> set:
    img = icon.pixmap(size, size).toImage().convertToFormat(QImage.Format_ARGB32)
    return {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())
            if img.pixelColor(x, y).alpha() == 255}


def glyph_inks(icon, size) -> set:
    """The colours of a text glyph drawn into an icon (antialiased: every pixel that is at least half opaque)."""
    img = icon.pixmap(size, size).toImage().convertToFormat(QImage.Format_ARGB32)
    return {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())
            if img.pixelColor(x, y).alpha() >= 128}


def test_the_split_between_flat_and_glass_themes():
    """Only "Canlı" has a glass shell; the three older themes keep their flat, opaque one."""
    assert GLASS == ("vivid",) and set(FLAT) == {"studio", "dark", "light"}
    assert all(theme.glass_qss(n) == "" for n in FLAT) and theme.glass_qss("vivid")


@pytest.mark.parametrize("name", theme.NAMES)
def test_chrome_tokens_exist_and_the_stylesheet_uses_them(name):
    t = theme.THEMES[name]
    for token in CHROME_TOKENS:
        assert re.fullmatch(r"#[0-9a-f]{6}", t[token]), (name, token)
    css = theme.stylesheet(name)
    rule = css[css.index("#brandBand {"):].split("}", 1)[0]
    assert t["chrome"] in rule and t["chrome_divider"] in rule, name
    tab = css[css.index("QToolButton#pageTab {"):].split("}", 1)[0]
    assert f"border-top-left-radius: {theme.CHROME['tab_radius']}px" in tab, "the page tab is rounded at the top"
    assert "border-bottom: none" in tab and t["fg_strong"] in tab, "it opens into the panel below it"
    lit = css[css.index("QPushButton#navItem:checked {"):].split("}", 1)[0]
    assert t["primary"] in lit and t["primary_end"] in lit and t["primary_fg"] in lit, "the lit home button"
    seg = css[css.index("QStatusBar QLabel#statusSegment"):].split("}", 1)[0]
    assert t["chrome_divider"] in seg and "border-left" in seg, "status segments are split by a hairline"
    # what the redesign removed has no rule left behind
    for gone in ("moduleRibbon", "QMdiArea", "tabClose", "statusStep", "brandDivider"):
        assert gone not in css and gone not in theme.glass_qss(name), (name, gone)


def test_owned_sources_have_no_colour_radius_or_shadow_literal():
    for f in OWNED:
        src = Path(theme.__file__).with_name(f).read_text(encoding="utf-8")
        assert not LITERAL.findall(src), f


@pytest.mark.parametrize("name", theme.NAMES)
def test_brand_band_is_a_brand_row_over_a_menu_row(app, tmp_path, name):
    w = make(app, tmp_path, name)
    try:
        band = w.band
        assert w.menuWidget() is band and band.isAncestorOf(w.menuBar())
        word = band.findChild(QLabel, "brandWordmark")
        tag = band.findChild(QLabel, "brandTagline")
        assert word.text() == APP_NAME and tag.text() == BRAND_TAGLINE == tr("Tasarla. Analiz et. Optimize et.")
        assert band.mark.pixmap() is not None and not band.mark.pixmap().isNull()
        assert band.mark.width() == theme.CHROME["brand_mark"]
        # row 1, left to right: mark, wordmark, tagline, the command search, the three round buttons
        first = [band.mark, word, tag, w.search, *band.icon_buttons]
        assert all(band.brand_row.isAncestorOf(x) for x in first)
        spans = [(at(w, x).x(), at(w, x).x() + x.width()) for x in first]
        assert all(b - a > 0 for a, b in spans)
        assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:])), spans
        # row 2, under it: the menu bar, then the two text actions at the right end
        second = [w.menuBar(), *band.buttons]
        assert all(band.menu_row.isAncestorOf(x) for x in second)
        spans = [(at(w, x).x(), at(w, x).x() + x.width()) for x in second]
        assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:])), spans
        assert at(w, band.brand_row).y() + band.brand_row.height() <= at(w, band.menu_row).y()
        assert band.height() == band.brand_row.height() + band.menu_row.height()
        # every menu is still there, with the same mnemonics
        assert [a.text() for a in w.menuBar().actions()][:2] == ["&Dosya", "Dü&zen"]
        # window actions are the menu's own actions, not copies
        assert [b.defaultAction() for b in band.buttons] == [w.undo_action, w.redo_action]
        assert [b.text() for b in band.buttons] == ["Geri al", "Yinele"]
        # the three round buttons on the right run actions that already live in a menu
        assert [b.defaultAction() for b in band.icon_buttons] == [w.warnings_action, w.page_help_action,
                                                                  w.preferences_action]
        assert all(b.width() == b.height() == theme.CHROME["band_button"] for b in band.icon_buttons)
        assert all(b.accessibleName() == clean_text(b.defaultAction().text()) and b.toolTip()
                   for b in band.icon_buttons)
    finally:
        dispose(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_exactly_one_page_tab_and_it_names_the_current_page(app, tmp_path, name):
    """One page at a time, under one tab-shaped label: no tab strip, no MDI area, nothing to close."""
    w = make(app, tmp_path, name)
    try:
        assert w.open_example()
        assert not w.findChildren(QMdiArea)
        assert not [b for b in w.findChildren(QTabBar) if not w.stack.isAncestorOf(b)], "no tab strip in the shell"
        for i in range(len(SECTIONS)):
            w.go_to(i)
            app.processEvents()
            tabs = w.findChildren(QToolButton, "pageTab")
            assert tabs == [w.page_tab] and w.page_tab.isVisible()
            assert w.page_tab.text() == SECTIONS[i]
            assert inked(w.page_tab.icon()) == {theme.icon_color(PAGE_ICONS[i], name)}
            assert w.current_index == i and w.stack.currentWidget() is w.pages[i]
            assert [p for p in w.pages if p is not None and p.isVisible()] == [w.pages[i]], "one page on screen"
            # the whole name is drawn (never elided) and the tab sits on top of the page panel, left of its end
            need = w.page_tab.fontMetrics().horizontalAdvance(SECTIONS[i]) + w.page_tab.iconSize().width()
            assert w.page_tab.width() >= need
            panel = w.stack.parentWidget()
            assert panel.objectName() == "pagePanel"
            assert at(w, w.page_tab).y() + w.page_tab.height() <= at(w, panel).y() + 1
            assert at(w, panel).x() <= at(w, w.page_tab).x() < at(w, panel).x() + panel.width()
        # a label in the shape of a tab: it takes neither the mouse nor the keyboard
        assert w.page_tab.testAttribute(Qt.WA_TransparentForMouseEvents) and w.page_tab.focusPolicy() == Qt.NoFocus
        w.go_to(FACTORS)
        QTest.mouseClick(w, Qt.LeftButton, Qt.NoModifier, at(w, w.page_tab) + w.page_tab.rect().center())
        assert w.current_index == FACTORS and w.stack.currentWidget() is w.pages[FACTORS]
    finally:
        dispose(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_every_page_is_reached_from_the_sidebar_and_from_nowhere_else_in_the_chrome(app, tmp_path, name):
    w = make(app, tmp_path, name)
    try:
        assert w.open_example()
        # the sidebar: the home button for the start page, one tree row per other page - by a real click
        assert w.tree_item(START) is None and [w.tree_item(i) is not None for i in w.TREE_PAGES] == [True] * 6
        assert sorted([START, *w.TREE_PAGES]) == list(range(len(SECTIONS)))
        for i in reversed(range(len(SECTIONS))):
            if i == START:
                QTest.mouseClick(w.nav_home, Qt.LeftButton)
            else:
                rect = w.tree.visualItemRect(w.tree_item(i))
                assert w.tree.viewport().rect().contains(rect), "every page row is in view without scrolling"
                QTest.mouseClick(w.tree.viewport(), Qt.LeftButton, Qt.NoModifier, rect.center())
            app.processEvents()
            assert w.current_index == i, SECTIONS[i]
            # the lit place follows: the home button on the start page, else that page's tree row
            assert w.nav_home.isChecked() is (i == START)
            assert w.tree.currentItem() is w.tree_item(i)
        # the home button stays lit when it is clicked again (it is a place, not a toggle)
        QTest.mouseClick(w.nav_home, Qt.LeftButton)
        assert w.nav_home.isChecked() and w.current_index == START
        # no other control of the chrome is named after a page or runs a page's action
        names = {clean_text(n).casefold() for n in SECTIONS}
        chrome = [b for b in w.findChildren(QAbstractButton)
                  if b.isVisible() and not w.stack.isAncestorOf(b) and b is not w.nav_home and b is not w.page_tab]
        assert len(chrome) >= 9   # 4 toolbar buttons, 2 band actions, 3 round buttons
        for b in chrome:
            label = clean_text(b.text() or b.accessibleName()).casefold()
            assert label not in names, label
            action = b.defaultAction() if isinstance(b, QToolButton) else None
            assert action not in w.window_actions, label
        # ... and the keyboard still reaches every page: the Görünüm menu lists them, in order
        assert [a for a in w.view_menu.actions() if a in w.window_actions] == w.window_actions
        assert [clean_text(a.text()) for a in w.window_actions] == SECTIONS
    finally:
        dispose(w)


def test_the_toolbar_holds_four_file_commands_and_no_page(app, tmp_path):
    w = make(app, tmp_path, "studio")
    try:
        assert isinstance(w.toolbar, QToolBar) and w.toolbar.objectName() == "mainToolbar"
        shown = [a for a in w.toolbar.actions() if not a.isSeparator() and a.text()]
        assert shown == w.toolbar_actions
        assert [a.text() for a in shown] == ["Yeni tasarım", "Aç", "Kaydet", "Rapor"]
        kinds = ["|" if a.isSeparator() else a.text() for a in w.toolbar.actions() if a.isSeparator() or a.text()]
        assert kinds == ["Yeni tasarım", "Aç", "Kaydet", "|", "Rapor"], "file commands | the report"
        assert all(a.toolTip() and a.toolTip() != a.text() and not a.icon().isNull() for a in shown)
        assert not set(shown) & set(w.window_actions)
        assert not {a.text() for a in shown} & set(SECTIONS)
        # the page actions the old toolbar carried are gone from the window, not just hidden
        for gone in ("ws_action", "analysis_action", "optimize_action", "ribbon", "ribbon_buttons", "mdi",
                     "subwindows", "status_step"):
            assert not hasattr(w, gone), gone
        # Rapor is a command: on an empty project it is refused with its reason, and no page opens
        w.new_project()
        assert not w.toolbar_report.isEnabled() and w.report_reason()
        assert w.open_example() and w.toolbar_report.isEnabled()
        # the toolbar sits under the band and above the sidebar and the page
        assert at(w, w.band).y() + w.band.height() <= w.toolbar.geometry().top()
        assert w.toolbar.geometry().bottom() <= at(w, w.tree_panel).y()
    finally:
        dispose(w)


def test_search_in_the_band_still_runs_the_menu_commands(app, tmp_path):
    w = make(app, tmp_path, "studio")
    try:
        assert w.band.brand_row.isAncestorOf(w.search)
        assert w.search.run("Faktörler") is True and w.current_index == FACTORS
        assert w.search_action.shortcut().toString() == "Ctrl+Q"
        assert w.search.styleSheet() == theme.band_search_qss("studio")
        w.set_theme_choice("vivid")
        assert w.search.styleSheet() == theme.band_search_qss("vivid") != theme.band_search_qss("studio")
    finally:
        dispose(w)
        theme.apply(app, theme.DEFAULT)


def test_the_bell_shows_the_model_warnings_and_lights_its_dot_only_with_one(app, tmp_path, monkeypatch):
    """The band's bell runs the Analiz menu's "Model uyarıları" over ``engine.model_warnings``; its dot
    is lit exactly while the open project has a warning."""
    w = make(app, tmp_path, "vivid")
    try:
        assert w.model_warnings() == [] and not w.band_warnings.dot.isVisible()
        shown = []
        monkeypatch.setattr("doe_gui.mainwindow.QMessageBox.exec", lambda self: shown.append(self.text()))
        w.band_warnings.defaultAction().trigger()
        assert shown == [BAND_WARNINGS_NONE]          # nothing fitted: the "no warnings" line
        monkeypatch.setattr(w, "model_warnings", lambda: ["bir uyarı", "ikinci uyarı"])
        w.update_next_steps()
        assert w.band_warnings.dot.isVisible()
        w.band_warnings.defaultAction().trigger()
        assert shown[-1] == "bir uyarı\n\nikinci uyarı"
        monkeypatch.setattr(w, "model_warnings", lambda: [])
        w.update_next_steps()
        assert not w.band_warnings.dot.isVisible()
    finally:
        dispose(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_a_round_band_button_keeps_its_glyph_readable_under_the_mouse(app, tmp_path, name):
    """At rest the glyph is the band's ink on the button's chip; under the mouse the chip turns into the solid
    fill and the glyph into that fill's ink (the band's dark ink on the solid fill was 2.1:1 in the light theme)."""
    w = make(app, tmp_path, name)
    try:
        t = theme.tokens(name)
        css = theme.band_button_qss(name)
        assert t["chrome_hover"] in css.split("}", 1)[0] and t["solid"] in css.split("QToolButton:hover", 1)[1]
        size = theme.CHROME["band_button"]
        for b in w.band.icon_buttons:
            rest = glyph_inks(b.icon(), size)
            assert rest and all(close_to(c, t["chrome_fg"]) for c in rest), rest
            assert theme.contrast_ratio(t["chrome_fg"], t["chrome_hover"]) >= 4.5
            QApplication.sendEvent(b, QEvent(QEvent.Enter))
            hot = glyph_inks(b.icon(), size)
            assert b.hot and hot and all(close_to(c, t["solid_fg"]) for c in hot), hot
            assert theme.contrast_ratio(t["solid_fg"], t["solid"]) >= 4.5
            QApplication.sendEvent(b, QEvent(QEvent.Leave))
            assert not b.hot and glyph_inks(b.icon(), size) == rest
    finally:
        dispose(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_only_a_graded_theme_floats_the_toolbar(app, tmp_path, name):
    """``theme.toolbar_card_qss`` rounds and insets the toolbar in a graded theme and is empty in the
    flat-band ones, so studio, dark and light keep the toolbar they had."""
    graded = theme.tokens(name)["chrome"] != theme.tokens(name)["chrome_end"]
    css = theme.toolbar_card_qss(name)
    assert bool(css) is graded, name
    if graded:
        assert f"border-radius: {theme.CHROME['toolbar_radius']}px" in css
        assert f"margin: 0 {theme.CHROME['toolbar_margin']}px" in css   # sides only: no page height is lost
    w = make(app, tmp_path, name)
    try:
        assert w.toolbar.styleSheet() == css
    finally:
        dispose(w)


# --- a low window ------------------------------------------------------------------------------
@pytest.mark.parametrize("name", theme.NAMES)
def test_a_low_window_gets_a_one_row_toolbar_and_the_page_gets_the_height(app, tmp_path, name):
    """Under ``SHELL["compact_h"]`` the toolbar's labels move beside smaller icons; the commands stay the same
    and the page gains what the toolbar gave up. Back above the threshold the tall toolbar returns."""
    w = make(app, tmp_path, name)
    try:
        tall, page_tall = w.toolbar.height(), w.stack.height()
        assert w.toolbar.toolButtonStyle() == Qt.ToolButtonTextUnderIcon
        assert w.toolbar.iconSize().width() == theme.SHELL["toolbar_icon"]
        texts = [w.toolbar.widgetForAction(a).text() for a in w.toolbar_actions]
        w.resize(1400, theme.SHELL["compact_h"] - 1)
        settle(app)
        assert w.toolbar.toolButtonStyle() == Qt.ToolButtonTextBesideIcon
        assert w.toolbar.iconSize().width() == theme.SHELL["toolbar_icon_compact"] < theme.SHELL["toolbar_icon"]
        low = w.toolbar.height()
        assert low <= tall - 20, (tall, low)
        assert [w.toolbar.widgetForAction(a).text() for a in w.toolbar_actions] == texts
        buttons = [w.toolbar.widgetForAction(a) for a in w.toolbar_actions]
        assert all(b.isVisible() and not b.icon().isNull() and b.width() >= b.sizeHint().width() for b in buttons)
        w.resize(1400, theme.SHELL["compact_h"])
        settle(app)
        assert w.toolbar.toolButtonStyle() == Qt.ToolButtonTextUnderIcon and w.toolbar.height() == tall
        assert w.stack.height() == page_tall - (900 - theme.SHELL["compact_h"])
        # 1024 x 700: the shell (band, toolbar, tab, status bar) leaves the page at least 500 px of the 700
        w.resize(1024, 700)
        settle(app)
        assert (w.width(), w.height()) == (1024, 700) and w.toolbar.height() == low
        assert w.stack.height() >= 500, w.stack.height()
    finally:
        dispose(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_the_sidebar_art_never_squeezes_the_tree_or_the_window(app, tmp_path, name):
    """The art is decoration: it is drawn only while the sidebar holds every tree row and the art's full height,
    and it adds nothing to the smallest size of the window (it used to push the window past 700 px)."""
    w = make(app, tmp_path, name)
    try:
        assert w.open_example()
        has_art = not w.art_sidebar.pixmap().isNull()
        assert has_art is (name == "vivid")

        def rows_in_view() -> bool:
            view = w.tree.viewport().rect()
            return all(view.contains(w.tree.visualItemRect(w.tree_item(i))) for i in w.TREE_PAGES)

        for height in (900, 700):
            w.resize(1024, height)
            settle(app)
            assert w.art_sidebar.isVisible() is has_art, height
            assert rows_in_view(), height
            if has_art:   # whole, inside the panel, under the tree
                assert w.art_sidebar.height() == round(w.art_sidebar.pixmap().height()
                                                       / w.art_sidebar.pixmap().devicePixelRatio())
                assert at(w, w.art_sidebar).y() >= at(w, w.tree).y() + w.tree.height()
                assert (at(w, w.art_sidebar).y() + w.art_sidebar.height()
                        <= at(w, w.tree_panel).y() + w.tree_panel.height())
        assert w.minimumSizeHint().height() <= 400, "no decoration in the window's smallest size"
        w.resize(1024, 460)
        settle(app)
        assert w.height() == 460
        assert not w.art_sidebar.isVisible() and rows_in_view()
        w.resize(1024, 900)
        settle(app)
        assert w.art_sidebar.isVisible() is has_art
    finally:
        dispose(w)


# --- flat shell and glass shell ----------------------------------------------------------------
def rendered(w) -> QImage:
    return w.grab().toImage().convertToFormat(QImage.Format_RGB32)


def close_to(a: str, b: str, tol: int = 2) -> bool:
    return all(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) <= tol for i in (1, 3, 5))


def bare_points(w) -> dict:
    """Window points where a shell surface shows with nothing drawn on it: the sidebar's left padding (three
    heights), the page panel's left margin (three heights) and the status bar's panel between two segments."""
    side, stack = at(w, w.tree_panel), at(w, w.stack)
    out = {"sidebar": [QPoint(side.x() + 4, side.y() + round(w.tree_panel.height() * f)) for f in (0.1, 0.35, 0.6)],
           "page": [QPoint(stack.x() + 5, stack.y() + round(w.stack.height() * f)) for f in (0.2, 0.5, 0.8)]}
    return out


@pytest.mark.parametrize("name", FLAT)
def test_a_flat_theme_has_an_opaque_flat_shell(app, tmp_path, name):
    w = make(app, tmp_path, name)
    try:
        assert theme.glass(name) is None and aurora_image(w) is None
        w.go_to(FACTORS)
        app.processEvents()
        img, t = rendered(w), theme.THEMES[name]
        points = bare_points(w)
        assert {img.pixelColor(p).name() for p in points["sidebar"]} == {t["sidebar"]}
        assert {img.pixelColor(p).name() for p in points["page"]} == {t["bg"]}
        # the band is one flat colour, the toolbar keeps its own band, and both differ from the page
        band_y = at(w, w.band.brand_row).y() + 2
        assert {img.pixelColor(x, band_y).name() for x in (w.width() // 3, w.width() // 2, w.width() - 200)} == {t["chrome"]}
        tool = img.pixelColor(w.width() - 20, w.toolbar.geometry().center().y()).name()
        for i in (1, 3, 5):
            lo, hi = sorted((int(t["toolbar"][i:i + 2], 16), int(t["toolbar_end"][i:i + 2], 16)))
            assert lo - 2 <= int(tool[i:i + 2], 16) <= hi + 2, (tool, t["toolbar"], t["toolbar_end"])
        assert t["chrome"] != t["bg"]
        status = at(w, w.status_label)
        assert img.pixelColor(status.x() + w.status_label.width() - 3, status.y() + 2).name() == t["status"]
    finally:
        dispose(w)


@pytest.mark.parametrize("size", [(1400, 900), (1024, 700)])
@pytest.mark.parametrize("name", GLASS)
def test_a_glass_theme_paints_an_aurora_and_its_panels_are_translucent(app, tmp_path, name, size):
    """The window background is not one colour, and a panel shows exactly its fill over the aurora pixel behind
    it (``theme.over``): the sidebar, the page panel and the deep band across the top."""
    w = make(app, tmp_path, name, size)
    try:
        g = theme.glass(name)
        w.go_to(FACTORS)
        app.processEvents()
        aurora, img = aurora_image(w), rendered(w)
        assert (aurora.width(), aurora.height()) == size
        body_y = at(w, w.tree_panel).y()
        colours = {aurora.pixelColor(x, y).name() for x in range(0, size[0], 16) for y in range(body_y, size[1], 16)}
        assert len(colours) > 200, "an aurora, not a flat fill"
        lums = sorted(theme.relative_luminance(c) for c in colours)
        assert lums[-1] - lums[0] > 0.15
        points = bare_points(w)
        for key, fill in (("sidebar", g["panel"]), ("page", g["panel_strong"])):
            behind = [aurora.pixelColor(p).name() for p in points[key]]
            assert len(set(behind)) == 3, "the three points see three aurora colours"
            for p, base in zip(points[key], behind):
                shown = img.pixelColor(p).name()
                assert close_to(shown, theme.over(fill, base)), (key, shown, base)
                assert not close_to(shown, base, 6), "and the panel does tint it"
        # the deep band behind the brand row: the band's gradient, left stop to right stop, nothing over it
        y = at(w, w.band.brand_row).y() + 2
        stops = [c for _stop, c in g["band"]]
        assert close_to(img.pixelColor(1, y).name(), stops[0], 3)
        assert close_to(img.pixelColor(size[0] - 2, y).name(), stops[-1], 3)
        assert theme.relative_luminance(img.pixelColor(size[0] // 2, y).name()) < 0.2 < lums[0]
        # the menu row and the toolbar lie on one painted panel; the toolbar card adds its own fill
        tool = QPoint(size[0] - 40, w.toolbar.geometry().center().y())
        want = theme.over(g["panel"], theme.over(g["fill"], aurora.pixelColor(tool).name()))
        assert close_to(img.pixelColor(tool).name(), want), (img.pixelColor(tool).name(), want)
    finally:
        dispose(w)


def backgrounds(w, aurora, widget, fills) -> set:
    """Every colour the text of ``widget`` can sit on: the aurora pixels behind its text line (the rows of one
    line of its font around its vertical centre; all rows of a taller widget such as the tree), each under the
    translucent ``fills`` stacked on it."""
    top = at(w, widget)
    line = widget.fontMetrics().height()
    y0 = top.y() + (max(0, (widget.height() - line) // 2) if widget.height() <= 3 * line else 0)
    y1 = top.y() + widget.height() if widget.height() > 3 * line else y0 + min(line, widget.height())
    out = set()
    for y in range(y0, y1, 2):
        for x in range(top.x(), top.x() + widget.width(), 2):
            colour = aurora.pixelColor(x, y).name()
            for fill in fills:
                colour = theme.over(fill, colour)
            out.add(colour)
    return out


@pytest.mark.parametrize("size", [(1400, 900), (1024, 700)])
@pytest.mark.parametrize("name", GLASS)
def test_text_on_the_glass_shell_keeps_its_contrast_over_the_aurora(app, tmp_path, name, size):
    """Every text and icon of the shell against what it really sits on: its panel's fill composited over each
    aurora pixel behind it, so the darkest and the lightest place both count. 4.5:1 for text, 3:1 for icons,
    disabled text and the focus ring."""
    w = make(app, tmp_path, name, size)
    try:
        assert w.open_example()
        w.go_to(FACTORS)
        app.processEvents()
        g, t = theme.glass(name), theme.tokens(name)
        aurora = aurora_image(w)
        head, card, side, page = [g["fill"]], [g["fill"], g["panel"]], [g["panel"]], [g["panel_strong"]]
        tool_buttons = [w.toolbar.widgetForAction(a) for a in w.toolbar_actions]
        cases = [("menu bar", w.menuBar(), head, "toolbar_fg", 4.5),
                 ("open menu title", w.menuBar(), head + [g["hover"]], "toolbar_fg", 4.5),
                 *[(f"band action {b.text()}", b, head, "toolbar_fg", 4.5) for b in w.band.buttons],
                 *[(f"band action {b.text()}, hover", b, head + [g["hover"]], "toolbar_fg", 4.5) for b in w.band.buttons],
                 *[(f"band action {b.text()}, disabled", b, head, "disabled_fg", 3.0) for b in w.band.buttons],
                 *[(f"toolbar {b.text()}", b, card, "toolbar_fg", 4.5) for b in tool_buttons],
                 *[(f"toolbar {b.text()}, hover", b, card + [g["hover"]], "toolbar_fg", 4.5) for b in tool_buttons],
                 *[(f"toolbar {b.text()}, disabled", b, card, "disabled_fg", 3.0) for b in tool_buttons],
                 *[(f"toolbar icon of {a.text()}", w.toolbar.widgetForAction(a), card,
                    theme.ICON_ACCENT[a.data()], 3.0) for a in w.toolbar_actions],
                 ("home button", w.nav_home, side, "fg", 4.5),
                 ("home button, hover", w.nav_home, side + [g["hover"]], "fg", 4.5),
                 ("home button icon", w.nav_home, side, theme.ICON_ACCENT["start"], 3.0),
                 ("sidebar title", w.tree_title, side, "muted", 4.5),
                 ("tree rows", w.tree, side, "fg", 4.5), ("tree rows, hover", w.tree, side + [g["hover"]], "fg", 4.5),
                 ("selected tree row", w.tree, side + [g["panel_strong"]], "fg_strong", 4.5),
                 *[(f"tree icon, {a}", w.tree, side, a, 3.0) for a in theme.ACCENTS],
                 *[(f"selected tree icon, {a}", w.tree, side + [g["panel_strong"]], a, 3.0) for a in theme.ACCENTS],
                 ("page tab", w.page_tab, page, "fg_strong", 4.5),
                 *[(f"page tab icon, {a}", w.page_tab, page, a, 3.0) for a in theme.ACCENTS],
                 ("page text", w.stack, page, "fg", 4.5), ("page hints", w.stack, page, "muted", 4.5),
                 ("page errors", w.stack, page, "error", 4.5),
                 ("disabled-reason text on the page", w.stack, page, "warning_fg", 4.5),
                 *[(f"status segment {n}", seg, head, "status_fg", 4.5) for n, seg in enumerate(
                     (w.status_project, w.status_save, w.status_design, w.status_runs, w.status_fit, w.status_label,
                      w.status_version))],
                 ("brand wordmark", w.band.wordmark, [], "chrome_fg", 4.5),
                 ("brand tagline", w.band.tagline, [], "chrome_muted", 4.5),
                 ("command search text", w.search, [g["search"]], "search_fg", 4.5),
                 ("command search placeholder", w.search, [g["search"]], "search_placeholder", 4.5),
                 *[(f"focus ring of band button {n}", b, [], "chrome_focus", 3.0)
                   for n, b in enumerate(w.band.icon_buttons)]]
        assert len(cases) > 60
        problems = []
        for what, widget, fills, token, need in cases:
            assert widget.isVisible() and widget.width() > 0, what
            behind = backgrounds(w, aurora, widget, fills)
            assert behind, what
            worst = min(behind, key=lambda c: theme.contrast_ratio(t[token], c))
            ratio = theme.contrast_ratio(t[token], worst)
            if ratio < need:
                problems.append((what, token, t[token], worst, round(ratio, 2), need))
        assert not problems, problems
        # the glass sheet really gives those surfaces these inks
        css = theme.glass_qss(name)
        assert f"#menuRow QMenuBar {{ color: {t['toolbar_fg']}; }}" in css
        assert f"QToolButton#bandAction:disabled {{ color: {t['disabled_fg']}; }}" in css
    finally:
        dispose(w)
