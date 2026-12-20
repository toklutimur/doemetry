# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Theme tests: contrast of every text/background pair (WCAG 2.x), no empty or unreadable
buttons, visible form labels, inputs in theme colours, and the same look under a dark OS
palette (the 1.1 bug: under Windows dark mode the buttons were white text on white).

Readability is checked on rendered pixels, not only on the configured colours: a widget is
grabbed, its most frequent colour is the background and the colour with the highest contrast
against it is the text. A label on the glass shell of "Canlı" has no flat background (the window's
aurora shows through its panel): there the background is what the window shows behind the label.
"""

import copy
import os
import re

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QPoint, QRect, QSettings, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPalette  # noqa: E402
from PySide6.QtWidgets import (QCheckBox, QFormLayout, QGraphicsOpacityEffect, QLabel, QLineEdit, QListWidget,  # noqa: E402
                               QPlainTextEdit, QPushButton, QToolButton, QTreeWidget)

from doe_gui import theme  # noqa: E402
from gui_support import aurora_image, dispose, flush_deletes  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.texts import SECTIONS  # noqa: E402

WIDGET_CLASSES = ["QPushButton", "QLineEdit", "QTextEdit", "QPlainTextEdit", "QComboBox", "QSpinBox",
                  "QDoubleSpinBox", "QCheckBox", "QRadioButton", "QTableView", "QTableWidget", "QHeaderView",
                  "QListWidget", "QTreeView", "QTabWidget", "QTabBar", "QGroupBox", "QScrollBar", "QToolTip",
                  "QMenu", "QMenuBar", "QMessageBox", "QDialog", "QSplitter", "QProgressBar", "QStatusBar",
                  "QToolButton", "QComboBox QAbstractItemView"]


def _flush_deleted():
    """Really delete closed windows (deleteLater needs an event loop): every theme switch
    re-polishes all live widgets, so leftovers from earlier tests make it slow."""
    flush_deletes()


@pytest.fixture(scope="module")
def app():
    a = make_app()
    _flush_deleted()
    yield a
    theme.apply(a, theme.DEFAULT)


def _window(tmp_path, name):
    settings = QSettings(str(tmp_path / f"settings-{name}.ini"), QSettings.IniFormat)
    settings.setValue("theme", name)
    w = MainWindow(settings=settings, interactive=False)
    w.resize(1400, 900)
    w.show()
    return w


def _close(w):
    dispose(w)


def _image(widget) -> np.ndarray:
    img = widget.grab().toImage().convertToFormat(QImage.Format_RGB32)
    w, h = img.width(), img.height()
    arr = np.frombuffer(img.constBits(), dtype=np.uint32, count=img.bytesPerLine() * h // 4)
    return arr.reshape(h, img.bytesPerLine() // 4)[:, :w] & 0xFFFFFF


_shots: dict = {}


def _pixels(widget, margin=0) -> np.ndarray:
    """The widget as it appears in its window (transparent widgets show their parent's
    background), cropped by ``margin`` pixels. One window grab per window state."""
    win = widget.window()
    key = id(win)
    if key not in _shots:
        _shots[key] = (_image(win), win.devicePixelRatioF())
    full, dpr = _shots[key]
    top_left = widget.mapTo(win, widget.rect().topLeft())
    x0, y0 = int(top_left.x() * dpr), int(top_left.y() * dpr)
    arr = full[y0:y0 + int(widget.height() * dpr), x0:x0 + int(widget.width() * dpr)]
    h, w = arr.shape
    if margin and h > 2 * margin and w > 2 * margin:
        arr = arr[margin:h - margin, margin:w - margin]
    return arr


def _fresh():
    _shots.clear()


def _settle(app, page, rounds: int = 8):
    """Let a page finish its layout: a reflowing grid changes its column count in a resize event,
    which makes the page taller one event cycle later. Process events until the scroll range of the
    page stops moving, so what follows measures the layout the user ends up with."""
    last = None
    for _ in range(rounds):
        app.processEvents()
        now = (page.scroll.verticalScrollBar().maximum(), page.scroll.widget().height())
        if now == last:
            break
        last = now
    _fresh()
    return page


def _on_screen(w, widget) -> bool:
    """Visible in this window: part of the shell, or of the one page the page stack shows."""
    if not widget.isVisibleTo(w) or widget.window() is not w:
        return False
    return not w.stack.isAncestorOf(widget) or w.stack.currentWidget().isAncestorOf(widget)


def _hex(v) -> str:
    return f"#{int(v):06x}"


def _close_to(a: str, b: str, tol: int = 2) -> bool:
    return all(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) <= tol for i in (1, 3, 5))


def _glass_under(w, widget, fill, step=3) -> set:
    """Every colour a glass panel's ``fill`` takes behind ``widget``: the fill over each aurora pixel there."""
    aurora = aurora_image(w)
    top = widget.mapTo(w, QPoint(0, 0))
    return {theme.over(fill, aurora.pixelColor(x, y).name())
            for y in range(top.y(), top.y() + widget.height(), step)
            for x in range(top.x(), top.x() + widget.width(), step)}


def _on_glass(w, widget, fill, ink: str, margin=0) -> tuple[float, str, bool, float]:
    """A widget that paints a translucent glass ``fill`` of its own (the page tab): the aurora shows through, so
    its background shifts a level or two from pixel to pixel, no colour dominates and ``rendered_contrast`` would
    take a text pixel for the background. Measured composited instead: (ratio of ``ink`` on the worst colour the
    fill takes behind the widget, that colour, whether the rendered widget really shows that fill - its commonest
    pixel is one of them - and the best ratio a rendered pixel reaches on that colour, i.e. the ink is drawn)."""
    under = _glass_under(w, widget, fill)
    bg = min(under, key=lambda c: theme.contrast_ratio(ink, c))
    values, counts = np.unique(_pixels(widget, margin), return_counts=True)
    common = _hex(values[np.argmax(counts)])
    drawn = max(theme.contrast_ratio(_hex(v), bg) for v in values)
    return theme.contrast_ratio(ink, bg), bg, any(_close_to(common, c) for c in under), drawn


def _behind(widget, margin=0) -> np.ndarray:
    """What the window shows behind ``widget``: its rectangle grabbed while the widget draws nothing (an opacity
    effect of 0 for the length of the grab), cropped like ``_pixels``."""
    win = widget.window()
    assert widget.graphicsEffect() is None
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    try:
        img = win.grab(QRect(widget.mapTo(win, QPoint(0, 0)), widget.size())).toImage()
    finally:
        widget.setGraphicsEffect(None)
    img = img.convertToFormat(QImage.Format_RGB32)
    w, h = img.width(), img.height()
    arr = np.frombuffer(img.constBits(), dtype=np.uint32, count=img.bytesPerLine() * h // 4)
    arr = arr.reshape(h, img.bytesPerLine() // 4)[:, :w] & 0xFFFFFF
    if margin and h > 2 * margin and w > 2 * margin:
        arr = arr[margin:h - margin, margin:w - margin]
    return arr


def rendered_contrast(widget, margin=0) -> tuple[float, str, str]:
    """(ratio, background, text colour) of the rendered widget.

    A flat widget: the most frequent colour is the background. A gradient (2.0's primary
    buttons) has no dominant colour (every column differs, so the text would win the count):
    then the background is every colour of the top and bottom pixel rows (above and below the
    text) and the result is the worst of them, so the text must be readable on each end.
    A label without a dominant colour draws no background of its own (2.9: text on the glass
    page panel, where the aurora shows through, and on the hero's gradient): its background is
    every colour the window shows behind it (``_behind``), and the result is again the worst."""
    px = _pixels(widget, margin)
    values, counts = np.unique(px, return_counts=True)
    candidates = [_hex(v) for v, n in zip(values, counts) if n >= 3]
    if counts.max() >= 0.3 * px.size:
        bg = _hex(values[np.argmax(counts)])
        fg = max(candidates, key=lambda c: theme.contrast_ratio(c, bg))
        return theme.contrast_ratio(fg, bg), bg, fg
    if isinstance(widget, QLabel) and widget.graphicsEffect() is None:
        behind = sorted({_hex(v) for v in np.unique(_behind(widget, margin))}, key=theme.relative_luminance)
        fg = max(candidates, key=lambda c: theme.contrast_ratio(c, behind[len(behind) // 2]))
        bg = min(behind, key=lambda c: theme.contrast_ratio(fg, c))
        return theme.contrast_ratio(fg, bg), bg, fg
    edge = {_hex(v) for v in np.concatenate([px[0], px[-1]])}
    mid = sorted(edge, key=theme.relative_luminance)[len(edge) // 2]
    fg = max(candidates, key=lambda c: theme.contrast_ratio(c, mid))
    bg = min(edge, key=lambda c: theme.contrast_ratio(fg, c))
    return theme.contrast_ratio(fg, bg), bg, fg


def readable(widget, role, need: float, margin=0, ink: str | None = None) -> tuple[bool, tuple]:
    """The widget's resolved text colour against its rendered background must reach ``need``,
    and the rendered pixels themselves at least 3:1 (the text is really drawn in that colour;
    thin antialiased glyphs such as '10' never reach the full ink colour on every pixel).
    ``ink`` names the text colour where the palette cannot: a style sheet rule for a state
    (``:checked``) colours the text without entering the widget's palette."""
    pixel_ratio, bg, fg = rendered_contrast(widget, margin)
    text = ink or widget.palette().color(role).name()
    ratio = theme.contrast_ratio(text, bg)
    return ratio >= need and pixel_ratio >= min(3.0, need), (round(ratio, 2), round(pixel_ratio, 2), text, fg, bg)


def _dark_os_palette() -> QPalette:
    """What Windows in dark mode hands to Qt (as in the user's screenshot)."""
    p = QPalette()
    for role, c in ((QPalette.Window, "#202020"), (QPalette.WindowText, "#ffffff"), (QPalette.Base, "#2b2b2b"),
                    (QPalette.AlternateBase, "#333333"), (QPalette.Text, "#ffffff"),
                    (QPalette.Button, "#3a3a3a"), (QPalette.ButtonText, "#ffffff"),
                    (QPalette.ToolTipBase, "#2b2b2b"), (QPalette.ToolTipText, "#ffffff"),
                    (QPalette.Highlight, "#0078d4"), (QPalette.HighlightedText, "#ffffff"),
                    (QPalette.PlaceholderText, "#a0a0a0")):
        p.setColor(role, QColor(c))
    return p


# --- configured colours ----------------------------------------------------------------
def test_contrast_ratio_matches_published_values():
    # WCAG 2.x reference values: black/white 21:1, #777 on white 4.48:1, #767676 on white 4.54:1
    assert theme.contrast_ratio("#000000", "#ffffff") == pytest.approx(21.0)
    assert theme.contrast_ratio("#777777", "#ffffff") == pytest.approx(4.48, abs=0.01)
    assert theme.contrast_ratio("#767676", "#ffffff") == pytest.approx(4.54, abs=0.01)
    assert theme.contrast_ratio("#ffffff", "#ffffff") == pytest.approx(1.0)


@pytest.mark.parametrize("name", theme.NAMES)
def test_every_text_pair_meets_wcag_aa(name):
    t = theme.tokens(name)
    failing = [(what, t[fg], t[bg], round(theme.contrast_ratio(t[fg], t[bg]), 2), minimum)
               for what, fg, bg, minimum in theme.contrast_pairs(name)
               if theme.contrast_ratio(t[fg], t[bg]) < minimum]
    assert not failing


@pytest.mark.parametrize("name", theme.NAMES)
def test_stylesheet_uses_only_theme_colours_and_covers_every_widget_class(name):
    qss = theme.stylesheet(name)
    literals = set(re.findall(r"#[0-9a-fA-F]{6}\b", qss))
    assert literals <= set(theme.tokens(name).values())
    for cls in WIDGET_CLASSES:
        rule = re.search(re.escape(cls) + r"[^{}]*\{([^}]*)\}", qss)
        assert rule, cls
    rules = [([sel.strip() for sel in sels.split(",")], body) for sels, body in re.findall(r"([^{}]+)\{([^}]*)\}",
                                                                                        re.sub(r"/\*.*?\*/", "", qss))]
    for cls in ("QPushButton", "QLineEdit", "QPlainTextEdit", "QTextEdit", "QComboBox", "QSpinBox", "QListWidget",
                "QTableWidget", "QGroupBox", "QStatusBar", "QMenu", "QMenuBar", "QToolTip", "QHeaderView::section",
                "QTabBar::tab", "QComboBox QAbstractItemView", "QProgressBar"):
        body = " ".join(b for sels, b in rules if cls in sels)
        assert re.search(r"(^|[\s;])color:", body) and "background" in body, cls


def test_report_charts_are_printed_on_white(app):
    """Whatever the app shows, the report's charts use the "print" style: white paper, dark text.
    Checked with a dark theme applied, where the screen paper is nothing like the printed one (the
    default "Canlı" draws on white cards itself, so it cannot tell the two styles apart)."""
    from doe_gui import charts, engine

    fits = engine.fit_all(engine.example_project())
    assert theme.CHARTS["print"]["bg"] != theme.CHARTS["studio"]["bg"] != theme.CHARTS["dark"]["bg"]
    for name in ("studio", theme.DEFAULT):
        theme.apply(app, name)
        img = QImage.fromData(charts.figure_png(charts.summary_of_fit, fits),
                              "PNG").convertToFormat(QImage.Format_RGB32)
        assert img.pixelColor(1, 1).name() == theme.CHARTS["print"]["bg"] == "#ffffff", name


def test_report_colours_are_tokens_and_readable():
    from doe_gui import report

    assert set(re.findall(r"#[0-9a-fA-F]{6}\b", report.CSS)) <= set(theme.REPORT.values())
    r = theme.REPORT
    failing = [(what, round(theme.contrast_ratio(r[fg], r[bg]), 2)) for what, fg, bg, minimum in theme.report_pairs()
               if theme.contrast_ratio(r[fg], r[bg]) < minimum]
    assert not failing


@pytest.mark.parametrize("style", sorted(theme.CHARTS))
def test_chart_series_are_visible_and_distinguishable(style):
    """Every series colour reaches 3:1 against the chart background (WCAG 1.4.11, graphical
    objects) and the four summary-of-fit bars differ from each other in hue or lightness."""
    import colorsys

    st = theme.CHARTS[style]
    series = [st["point"], st["ref"], st["star"], *st["sof"].values()]
    assert not [c for c in series if theme.contrast_ratio(c, st["bg"]) < 3.0]
    sof = list(st["sof"].values())
    hls = [colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))) for c in sof]
    for a in range(len(sof)):
        for b in range(a + 1, len(sof)):
            dh = min(abs(hls[a][0] - hls[b][0]), 1 - abs(hls[a][0] - hls[b][0]))
            assert dh >= 0.08 or abs(hls[a][1] - hls[b][1]) >= 0.2, (sof[a], sof[b])
    assert st["cmap"] == "plasma"
    assert theme.contrast_ratio(st["contour_line"], "#0d0887") >= 3.0   # plasma's darkest colour
    series = st["series"]   # the categorical palette: 6 distinct hues, each 3:1 on the background
    assert len(set(series)) == 6 and all(theme.contrast_ratio(c, st["bg"]) >= 3.0 for c in series)
    hues = sorted(colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0] for c in series)
    assert min(min(b - a for a, b in zip(hues, hues[1:])), 1 - hues[-1] + hues[0]) >= 0.04


@pytest.mark.parametrize("name", theme.NAMES)
def test_canli_tokens_leave_the_old_themes_flat(name):
    """chrome_end equals chrome, so the header band is a gradient of one colour (the look it had)."""
    t = theme.THEMES[name]
    rule = re.search(r"#brandBand \{([^}]*)\}", theme.stylesheet(name)).group(1)
    stops = re.findall(r"stop: \d (#[0-9a-fA-F]{6})", rule)
    assert "qlineargradient" in rule and len(stops) == 2
    if name == "vivid":   # the one graded band: violet -> deep violet
        assert stops == [t["chrome"], t["chrome_end"]] and stops[0] != stops[1]
    else:
        assert t["chrome_end"] == t["chrome"] and stops[0] == stops[1] == t["chrome"]


def test_over_composites_a_translucent_fill_and_reads_every_glass_fill():
    """``theme.over``: source-over of one colour, the arithmetic every glass contrast check rests on."""
    assert theme.over("rgba(255, 255, 255, 0.5)", "#000000") == "#808080"
    assert theme.over((0, 0, 0, 0.25), "#ffffff") == "#bfbfbf"
    assert theme.over("rgba(10, 20, 30, 0.0)", "#a1b2c3") == "#a1b2c3"      # nothing of the fill
    assert theme.over("rgba(10, 20, 30, 1.0)", "#a1b2c3") == "#0a141e"      # nothing of the base
    assert theme.over((255, 0, 0, 0.2), "#0000ff") == "#3300cc"
    for name in theme.NAMES:
        g = theme.glass(name)
        assert (g is None) is (name != "vivid")
        assert (theme.glass_qss(name) == "") is (g is None)
    g = theme.GLASS["vivid"]
    for key in ("panel", "panel_strong", "edge", "hover", "line", "search", "search_edge", "fill", "stroke"):
        r, gr, b, a = theme._rgba(g[key])
        assert all(0 <= c <= 255 for c in (r, gr, b)) and 0.0 < a < 1.0, key   # translucent, never opaque
    # every text fill of the sheet is one of the spec's entries (no stray rgba in the glass rules)
    css = theme.glass_qss("vivid")
    assert set(re.findall(r"rgba\([^)]*\)", css)) <= {g[k] for k in g if isinstance(g[k], str)}
    # the page panel is the strongest fill (text sits on it), the sidebar / toolbar fill is lighter
    assert theme._rgba(g["panel_strong"])[3] > theme._rgba(g["panel"])[3] >= 0.5


def test_every_theme_defines_every_token():
    """Four themes (studio, dark, light and vivid, the default): all define every token (a token missing
    in one theme would be a KeyError at paint time) and every chart key."""
    assert theme.NAMES == ("studio", "dark", "light", "vivid")
    assert set(theme.THEMES) == {"studio", "dark", "light", "vivid"}
    assert theme.DEFAULT == "vivid"
    assert set(theme.THEMES["light"]) == set(theme.THEMES["dark"]) == set(theme.THEMES["studio"]) == set(theme.THEMES["vivid"])
    assert set(theme.CHARTS) == {"studio", "dark", "light", "vivid", "print"}
    assert set(theme.CHARTS["light"]) == set(theme.CHARTS["dark"]) == set(theme.CHARTS["studio"]) == set(theme.CHARTS["vivid"])
    assert theme.stylesheet("vivid") not in {theme.stylesheet(n) for n in ("studio", "dark", "light")}
    assert theme.stylesheet("light") != theme.stylesheet("dark") != theme.stylesheet("studio")
    assert theme.stylesheet("studio") != theme.stylesheet("light")


def test_dark_and_light_have_opposite_polarity():
    """2.1: the light theme really is light: off-white surfaces, dark ink."""
    dark, light = theme.THEMES["dark"], theme.THEMES["light"]
    for surface in ("bg", "card", "sidebar", "view", "input", "header", "menu", "toolbar", "status"):
        assert theme.relative_luminance(light[surface]) > 0.8 > 0.05 > theme.relative_luminance(dark[surface]), surface
    for ink in ("fg", "fg_strong", "header_fg", "menu_fg", "button_fg"):
        assert theme.relative_luminance(light[ink]) < 0.05 and theme.relative_luminance(dark[ink]) > 0.5, ink
    # cool off-white: blue above red on the page surface
    assert int(light["bg"][5:7], 16) > int(light["bg"][1:3], 16)
    # charts follow: light chart paper, dark axis text
    assert theme.relative_luminance(theme.CHARTS["light"]["bg"]) > 0.8
    assert theme.contrast_ratio(theme.CHARTS["light"]["fg"], theme.CHARTS["light"]["bg"]) >= 4.5


def test_studio_is_dark_warm_and_bronze():
    """studio: dark polarity like ``dark``, but warm (red above blue on every surface), soft ivory ink, a
    bronze / amber brand band and no violet or indigo anywhere."""
    import colorsys

    studio = theme.THEMES["studio"]
    for surface in ("bg", "card", "sidebar", "view", "input", "header", "menu", "toolbar", "status"):
        assert theme.relative_luminance(studio[surface]) < 0.05, surface
    for ink in ("fg", "fg_strong", "header_fg", "menu_fg", "button_fg"):
        assert theme.relative_luminance(studio[ink]) > 0.5, ink
    for surface in ("bg", "card", "sidebar", "view", "input", "header", "menu", "status", "tile"):
        assert int(studio[surface][1:3], 16) > int(studio[surface][5:7], 16), surface
    assert "#ffffff" not in (studio["fg"], studio["fg_strong"])   # soft ivory, not pure white
    hls = {k: colorsys.rgb_to_hls(*(int(v[i:i + 2], 16) / 255 for i in (1, 3, 5))) for k, v in studio.items()}
    assert not [k for k, (h, _, s) in hls.items() if 225 / 360 <= h <= 285 / 360 and s > 0.15]   # no violet / indigo
    for key in ("toolbar", "toolbar_end", "primary", "primary_end", "accent", "search_border"):
        assert 15 / 360 <= hls[key][0] <= 45 / 360, key   # bronze / amber
    paper = theme.CHARTS["studio"]["bg"]   # charts: warm paper (the card colour), readable ink
    assert paper == studio["card"] and int(paper[1:3], 16) > int(paper[5:7], 16)
    assert theme.contrast_ratio(theme.CHARTS["studio"]["fg"], paper) >= 4.5


def test_vivid_is_a_light_violet_theme():
    """vivid ("Canlı"): a lavender page under white cards, violet accents, a graded violet header band."""
    import colorsys

    vivid = theme.THEMES["vivid"]
    assert vivid["bg"] == "#f3f0ff" and theme.relative_luminance(vivid["bg"]) > 0.85
    for surface in ("bg", "sidebar"):
        assert int(vivid[surface][5:7], 16) > int(vivid[surface][1:3], 16), surface   # blue above red
    # the card is white (== panel, which test_gui_start_page requires so charts show no seam): blue >= red
    assert int(vivid["card"][5:7], 16) >= int(vivid["card"][1:3], 16) and vivid["card"] == vivid["panel"]
    assert vivid["panel"] == "#ffffff"
    for key in ("accent", "primary", "solid"):
        hue = colorsys.rgb_to_hls(*(int(vivid[key][i:i + 2], 16) / 255 for i in (1, 3, 5)))[0] * 360
        assert 255 <= hue <= 275, (key, hue)
    assert theme.CHARTS["vivid"]["bg"] == vivid["card"]
    assert theme.contrast_ratio(vivid["chrome_fg"], vivid["chrome_end"]) >= 4.5
    assert vivid["chrome"] != vivid["chrome_end"]   # the only graded band
    # the band is a DEEP, MUTED indigo-violet (reference mockup: ~#463d84 -> #62569a), not the first-cut #6d3bf0
    sat = lambda h: colorsys.rgb_to_hls(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))[2]
    assert theme.relative_luminance(vivid["chrome"]) < 0.08 and theme.relative_luminance(vivid["chrome_end"]) < 0.13
    assert sat(vivid["chrome"]) < sat("#6d3bf0") - 0.25 and sat(vivid["chrome_end"]) < sat("#4f2bc8") - 0.15
    assert theme.relative_luminance(vivid["chrome"]) < theme.relative_luminance(vivid["chrome_end"])   # dark -> lighter
    assert vivid["chrome_fg"] == "#ffffff"
    # the selected tile is a pale pink-lilac with dark ink and a violet frame, not a violet block
    assert theme.relative_luminance(vivid["tile_sel"]) > 0.8 and theme.relative_luminance(vivid["tile_sel_end"]) > 0.8
    assert theme.contrast_ratio(vivid["tile_sel_fg"], vivid["tile_sel"]) >= 7.0
    # the toolbar is a lavender -> cyan-tinted card (blue gains on red toward the right), dark ink on both ends
    assert vivid["toolbar"] != vivid["toolbar_end"] != "#ffffff" and vivid["toolbar"] != "#ffffff"
    tb, te = (tuple(int(vivid[k][i:i + 2], 16) for i in (1, 3, 5)) for k in ("toolbar", "toolbar_end"))
    assert te[0] < tb[0] and te[2] - te[0] > tb[2] - tb[0] and te[1] >= tb[1] - 10
    assert theme.contrast_ratio(vivid["toolbar_fg"], vivid["toolbar"]) >= 7.0
    assert theme.contrast_ratio(vivid["toolbar_fg"], vivid["toolbar_end"]) >= 7.0


def test_the_hero_banner_is_the_band_in_three_themes_and_deep_violet_in_vivid():
    """The start page's hero banner has its own four tokens. studio / dark / light have no art set and
    keep the header band's gradient there, so their ``hero*`` mirror ``chrome*`` and ``hero_qss`` is
    byte-identical to what it was. "Canlı" paints the mockup's hero: a deep violet band with white ink,
    a brighter, more saturated surface than its muted header band and far darker than the pale page;
    the violet is deep enough that the white title and the sub-line keep 4.5:1 on both stops."""
    import colorsys

    for name in ("studio", "dark", "light"):
        t = theme.THEMES[name]
        assert (t["hero"], t["hero_end"], t["hero_fg"], t["hero_muted"]) == (
            t["chrome"], t["chrome_end"], t["chrome_fg"], t["chrome_muted"]), name
        qss = theme.hero_qss(name)
        assert "stop:0 %s" % t["chrome"] in qss and "stop:1 %s" % t["chrome_end"] in qss, name
    v = theme.THEMES["vivid"]
    assert theme.hero_qss("vivid") != theme.hero_qss("studio")
    assert "stop:0 %s" % v["hero"] in theme.hero_qss("vivid") and "stop:1 %s" % v["hero_end"] in theme.hero_qss("vivid")
    # deep: both stops are dark surfaces, the near one darker than the far one, with white ink
    assert theme.relative_luminance(v["hero"]) < theme.relative_luminance(v["hero_end"]) < 0.18
    assert v["hero_fg"] == "#ffffff" and theme.relative_luminance(v["hero_muted"]) > 0.8
    # ... a different surface from the header band (its own tokens) and a strong step from the pale page
    assert (v["hero"], v["hero_end"]) != (v["chrome"], v["chrome_end"])
    assert theme.contrast_ratio(v["hero_end"], v["bg"]) > 4.5
    for k in ("hero", "hero_end"):                      # violet: hue 245..265, blue above red, saturated
        hue, _l, sat = colorsys.rgb_to_hls(*(int(v[k][i:i + 2], 16) / 255 for i in (1, 3, 5)))
        assert 245 <= hue * 360 <= 265 and sat > 0.55 and int(v[k][5:7], 16) > int(v[k][1:3], 16), k
    # the measured ratios of the title and the sub-line, worst (far) stop last
    assert [round(theme.contrast_ratio(v["hero_fg"], v[k]), 2) for k in ("hero", "hero_end")] == [6.87, 5.4]
    assert [round(theme.contrast_ratio(v["hero_muted"], v[k]), 2) for k in ("hero", "hero_end")] == [5.95, 4.67]
    # and they are gated as pairs, not only here
    names = {p[0] for p in theme.contrast_pairs("vivid")}
    assert {"start page hero title", "start page hero title, gradient end",
            "start page hero text", "start page hero text, gradient end"} <= names


def test_theme_names_choices_and_legacy_settings():
    """Stored settings: ``system``/``light``/``dark``/``studio``/``vivid`` as such; 1.2-1.6's ``classic``
    (a light theme) opens light; empty or unknown values follow the system. ``resolve`` turns a choice
    into a theme; the offscreen platform reports no OS scheme, so ``system`` is the default (vivid,
    "Canlı")."""
    assert theme.CHOICES == ("system", "light", "dark", "studio", "vivid") and theme.DEFAULT_CHOICE == "system"
    for stored, choice in (("system", "system"), ("light", "light"), ("dark", "dark"), ("studio", "studio"),
                           ("vivid", "vivid"), ("classic", "light"), ("", "system"), (None, "system"), ("nonsense", "system")):
        assert theme.normalize_choice(stored) == choice, stored
    for name, resolved in (("studio", "studio"), ("dark", "dark"), ("light", "light"), ("vivid", "vivid"),
                           ("classic", "light"), ("", "vivid"), (None, "vivid"), ("nonsense", "vivid"),
                           ("system", "vivid")):
        assert theme.normalize(name) == resolved, name
    assert theme.tokens("light") is theme.THEMES["light"] and theme.tokens("classic") is theme.THEMES["light"]
    assert theme.resolve("light") == "light" and theme.resolve("dark") == "dark" and theme.resolve("studio") == "studio"
    assert theme.resolve("vivid") == "vivid"


def test_design_tokens_drive_the_stylesheet():
    """Type scale, 8 px spacing, radii and the card style are tokens: changing one changes the
    stylesheet (the user re-skins the app in theme.py only)."""
    assert list(theme.TYPE_PT) == ["display", "title", "subtitle", "body", "caption"]
    sizes = list(theme.TYPE_PT.values())
    assert sizes == sorted(sizes, reverse=True)
    assert all(v % 8 == 0 or v == 4 for v in theme.SPACE.values())
    assert theme.RADIUS["small"] < theme.RADIUS["medium"] < theme.RADIUS["large"]
    qss = theme.stylesheet("light")
    assert 'QFrame[card="true"]' in qss and f"border-radius: {theme.RADIUS['large']}px" in qss
    assert f"font-size: {theme.TYPE_PT['display']}pt" in qss
    saved = dict(theme.RADIUS), dict(theme.TYPE_PT)
    try:
        theme.RADIUS["large"] = 13
        theme.TYPE_PT["display"] = 31
        qss2 = theme.stylesheet("light")
        assert "border-radius: 13px" in qss2 and "font-size: 31pt" in qss2
    finally:
        theme.RADIUS.update(saved[0])
        theme.TYPE_PT.update(saved[1])


def test_stage_accents_follow_the_page_accents():
    """plan / runs / analysis / optimisation / report take the accent of their page or icon, so
    the workflow colours cannot drift from PAGE_ACCENT; a staged card has a top edge in it."""
    assert theme.STAGE_ACCENT == {"plan": theme.PAGE_ACCENT["factors"], "runs": theme.PAGE_ACCENT["worksheet"],
                                  "analysis": theme.PAGE_ACCENT["analysis"],
                                  "optimize": theme.PAGE_ACCENT["optimize"], "report": theme.ICON_ACCENT["report"]}
    assert len(set(theme.STAGE_ACCENT.values())) == 5
    for name in theme.NAMES:
        qss = theme.stylesheet(name)
        for stage, accent in theme.STAGE_ACCENT.items():
            colour = theme.tokens(name)[accent]
            assert theme.stage_accent(stage, name) == colour
            assert f'QFrame[card="true"][stage="{stage}"] {{ border-top: 3px solid {colour}; }}' in qss


def test_no_colour_literal_outside_the_theme_module():
    """Every colour of the GUI is a token of doe_gui/theme.py."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "doe_gui"
    pattern = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|Qt\.(white|black|red|green|blue|gray|darkGray|lightGray)\b"
                         r"|colou?rs?=['\"][a-z]+['\"]|(face|edge)color=['\"][a-z]+['\"]")
    hits = [f"{f.relative_to(root)}:{n}" for f in root.rglob("*.py") if f.name != "theme.py"
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if pattern.search(line)]
    assert not hits, hits


@pytest.mark.parametrize("chart", ["residual_normal_plot", "coefficient_plot"])
def test_y_labels_are_not_clipped_in_a_low_pane(app, chart):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    from doe_gui import charts, engine

    fr = engine.fit_all(engine.example_project())["Yield"]
    fig = Figure(figsize=(6, 1.7), dpi=100, layout="constrained")  # a low chart pane
    FigureCanvasAgg(fig)
    getattr(charts, chart)(fig, fr, "Yield (%)")
    fig.canvas.draw()
    box, page = fig.axes[0].yaxis.label.get_window_extent(), fig.bbox
    assert box.y0 >= page.y0 and box.y1 <= page.y1 and box.x0 >= page.x0


def test_icons_are_distinct(app):
    from doe_gui import icons

    images = [icons.pixmap(name, "#ffffff").toImage() for name in icons.DRAW]
    assert all(not im.isNull() for im in images)
    assert len({bytes(im.constBits()) for im in images}) == len(icons.DRAW)


ICON_NAMES = {"start", "wizard", "open", "save", "factors", "responses", "worksheet", "analysis",
              "optimize", "report", "notes", "example", "screening", "characterization", "rsm", "robustness",
              "demo_cake", "demo_synthesis", "demo_printing", "demo_coffee",
              "duplicate", "trash", "check", "clock", "warning"}


def _alpha(img) -> np.ndarray:
    img = img.convertToFormat(QImage.Format_ARGB32)
    arr = np.frombuffer(img.constBits(), dtype=np.uint32, count=img.bytesPerLine() * img.height() // 4)
    return (arr.reshape(img.height(), img.bytesPerLine() // 4)[:, :img.width()] >> 24) & 0xFF


@pytest.mark.parametrize("size", [16, 24, 28, 40, 48])
def test_icons_keep_their_names_stay_inside_and_share_one_stroke(app, size):
    """Every name the call sites use exists; no icon touches the edge of its canvas (nothing
    clipped); one pen width per size for the whole set, 1.25-2.5 px (same optical weight)."""
    from doe_gui import icons

    assert set(icons.DRAW) == ICON_NAMES
    for name in icons.DRAW:
        a = _alpha(icons.pixmap(name, "#ffffff", size).toImage())
        assert a.any(), name
        edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        assert edge.max() < 128, (name, size)   # the outer device pixel stays (almost) empty
    assert 1.25 <= icons.stroke_px(size) <= 2.5


def test_disabled_icons_are_drawn_in_the_disabled_colour(app):
    from PySide6.QtGui import QIcon

    from doe_gui import icons

    ic = icons.icon("save", theme.color("icon"))
    img = ic.pixmap(24, 24, QIcon.Disabled, QIcon.Off).toImage().convertToFormat(QImage.Format_ARGB32)
    inked = {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())
             if img.pixelColor(x, y).alpha() == 255}
    assert inked == {theme.color("disabled_fg")}


# --- rendered window ---------------------------------------------------------------------
@pytest.mark.parametrize("name", theme.NAMES)
def test_no_empty_or_unreadable_button_on_any_page(app, tmp_path, name):
    w = _window(tmp_path, name)
    try:
        assert w.open_example(), w.messages
        problems = []
        for i in range(len(SECTIONS)):
            w.go_to(i)
            app.processEvents()
            _fresh()
            # like the label test: a long page (the start page with its demo cards) is checked
            # scrolled in half-viewport steps, each button once it lies wholly inside the viewport
            buttons = [b for b in w.findChildren(QPushButton) + w.findChildren(QToolButton) if _on_screen(w, b)]
            seen = set()
            bar, view = w.pages[i].scroll.verticalScrollBar(), w.pages[i].scroll.viewport()
            for pos in [*range(bar.minimum(), bar.maximum(), max(1, view.height() // 2)), bar.maximum()]:
                bar.setValue(pos)
                app.processEvents()
                _fresh()
                for b in buttons:
                    inside = (not view.isAncestorOf(b)
                              or view.rect().contains(QRect(b.mapTo(view, QPoint(0, 0)), b.size())))
                    if id(b) in seen or not inside:
                        continue
                    seen.add(id(b))
                    label = b.text().strip() or b.toolTip()
                    if not b.text().strip():
                        if b.icon().isNull() or not b.toolTip():
                            problems.append((SECTIONS[i], "no text and no icon+tooltip", b.objectName()))
                        continue
                    if b is w.nav_home and b.isChecked():
                        # the lit pill: its ink comes from the ``:checked`` rule, and the crop stays inside
                        # the pill's rounded ends (their antialiased corners blend with the sidebar; half the
                        # radius clears the arc and stays above the text)
                        ok, detail = readable(b, QPalette.ButtonText, 4.5, margin=theme.SHELL["nav_radius"] // 2,
                                              ink=theme.tokens(name)["primary_fg"])
                    else:
                        ok, detail = readable(b, QPalette.ButtonText, 4.5 if b.isEnabled() else 3.0, margin=3)
                    if not ok:
                        problems.append((SECTIONS[i], label, detail))
            bar.setValue(bar.minimum())
            problems += [(SECTIONS[i], "button never on screen", b.text() or b.objectName())
                         for b in buttons if id(b) not in seen]
        assert not problems
    finally:
        _close(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_form_fields_have_visible_labels_and_labels_are_readable(app, tmp_path, name):
    w = _window(tmp_path, name)
    try:
        assert w.open_example(), w.messages
        problems, forms = [], 0
        for i in range(len(SECTIONS)):
            w.go_to(i)
            app.processEvents()
            _fresh()
            page = w.pages[i]
            for form in page.findChildren(QFormLayout):
                forms += 1
                for r in range(form.rowCount()):
                    field = form.itemAt(r, QFormLayout.FieldRole)
                    lab = form.itemAt(r, QFormLayout.LabelRole)
                    if field is None or field.widget() is None or not field.widget().isVisibleTo(w):
                        continue
                    if isinstance(field.widget(), (QLabel, QCheckBox)) and field.widget().text().strip():
                        continue  # a check box or a note carries its own text
                    if lab is None or not isinstance(lab.widget(), QLabel) or not lab.widget().text().strip():
                        problems.append((SECTIONS[i], "field without label", field.widget().objectName()))
            # a long page (the dashboard) is checked scrolled in half-viewport steps: a label that is
            # outside the scroll area's viewport has nothing to measure (it is clipped or covered)
            labels = [lab for lab in page.findChildren(QLabel)
                      if lab.isVisibleTo(w) and lab.text().strip() and lab.width() > 4 and lab.height() > 4]
            seen = set()
            bar, view = page.scroll.verticalScrollBar(), page.scroll.viewport()
            _settle(app, page)
            pos = bar.minimum()
            for _ in range(200):     # the range is read again at every step (the page settles as it is shown)
                bar.setValue(pos)
                app.processEvents()
                _fresh()
                for lab in labels:
                    inside = (not view.isAncestorOf(lab)
                              or view.rect().contains(QRect(lab.mapTo(view, QPoint(0, 0)), lab.size())))
                    if id(lab) in seen or not inside:
                        continue
                    seen.add(id(lab))
                    ok, detail = readable(lab, lab.foregroundRole(), 4.5 if lab.isEnabled() else 3.0)
                    if not ok:
                        problems.append((SECTIONS[i], lab.text()[:40], type(lab.parent()).__name__, detail))
                if pos >= bar.maximum():
                    break
                pos = min(bar.maximum(), pos + max(1, view.height() // 2))
            problems += [(SECTIONS[i], "label never on screen", lab.text()[:40]) for lab in labels if id(lab) not in seen]
        # 2.5: the Optimizasyon result group (a form) became a card, so two forms remain
        assert forms >= 2 and not problems
        pp = w.pages[6]
        labels = {pp.findChild(QFormLayout).labelForField(x).text() for x in (pp.name_edit, pp.notes_edit)}
        assert labels == {"Proje adı", "Açıklama"}
    finally:
        _close(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_inputs_use_the_theme_input_colour(app, tmp_path, name):
    """Inputs in the input colour (no white boxes from the OS palette), the project tree in the
    side bar colour like VS Code's explorer - or, in a glass theme, see-through: it shows the
    sidebar panel's fill over the aurora, never a box of its own."""
    w = _window(tmp_path, name)
    try:
        w.go_to(6)
        app.processEvents()
        _fresh()
        page = w.pages[6]
        g = theme.glass(name)
        for widget, token in ((page.name_edit, "field"), (page.notes_edit, "field"), (w.tree, "sidebar")):
            assert isinstance(widget, (QLineEdit, QPlainTextEdit, QListWidget, QTreeWidget))
            _, bg, _ = rendered_contrast(widget, margin=3)
            if widget is w.tree and g is not None:
                assert bg != theme.tokens(name)[token]
                assert any(_close_to(bg, c) for c in _glass_under(w, w.tree, g["panel"])), bg
                # below its rows the tree draws nothing at all: pixel for pixel the panel over the aurora
                aurora, shot = aurora_image(w), w.grab().toImage()
                view = w.tree.viewport()
                rows_end = w.tree.visualItemRect(w.tree_item(6)).bottom() + 4
                assert view.height() - rows_end > 40
                for fx in (0.1, 0.5, 0.9):
                    for y in range(rows_end, view.height() - 2, 12):
                        p = view.mapTo(w, QPoint(round(view.width() * fx), y))
                        want = theme.over(g["panel"], aurora.pixelColor(p).name())
                        assert _close_to(shot.pixelColor(p).name(), want), (p, shot.pixelColor(p).name(), want)
            else:
                assert bg == theme.tokens(name)[token], (type(widget).__name__, bg)
    finally:
        _close(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_dark_os_palette_does_not_change_the_look(app, tmp_path, name):
    """Simulate start-up under Windows dark mode (the platform palette is dark before the app
    applies its theme): the window must render pixel-identical to a light-OS start."""
    shots = []
    hints = app.styleHints()
    for os_palette, scheme in ((QPalette(), Qt.ColorScheme.Light), (_dark_os_palette(), Qt.ColorScheme.Dark)):
        if hasattr(hints, "setColorScheme"):
            hints.setColorScheme(scheme)
        app.setPalette(os_palette)
        theme.apply(app, name)
        w = _window(tmp_path, name)
        try:
            w.project.name = "test"
            w.project.notes = "leaching"
            w.refresh_all()
            w.go_to(0)
            _settle(app, w.pages[0])
            shots.append(_pixels(w))
            # the 1.1 symptom: the action buttons' labels had the button's own colour
            for b in w.pages[0].findChildren(QPushButton):
                if b.isVisibleTo(w):
                    # the demo cards' buttons lie below the fold: scroll each into view first
                    w.pages[0].scroll.ensureWidgetVisible(b, 0, 0)
                    app.processEvents()
                    _fresh()
                    ok, detail = readable(b, QPalette.ButtonText, 4.5, margin=3)
                    assert ok, (b.text(), detail)
        finally:
            _close(w)
    if hasattr(hints, "unsetColorScheme"):
        hints.unsetColorScheme()
    theme.apply(app, theme.DEFAULT)
    assert shots[0].shape == shots[1].shape
    assert np.array_equal(shots[0], shots[1])


def _view_menu(w):
    from PySide6.QtWidgets import QMenu

    menus = [m for m in w.menuBar().findChildren(QMenu) if m.title().replace("&", "") == "Görünüm"]
    assert len(menus) == 1
    return menus[0]


def test_theme_menu_lists_the_choices_with_the_current_one_checked(app, tmp_path):
    """Görünüm > Tema: Sistem / Açık / Koyu / Stüdyo, exclusive, the stored choice checked; the window
    entries before it are unchanged."""
    w = _window(tmp_path, "light")
    try:
        view = _view_menu(w)
        texts = [a.text().replace("&", "") for a in view.actions() if not a.isSeparator()]
        assert texts == SECTIONS + ["Tema", "Başlangıç ipucunu göster"]
        sub = [a.menu() for a in view.actions() if a.menu()]
        assert len(sub) == 1 and sub[0] is w.theme_menu
        assert [a.text() for a in w.theme_menu.actions()] == ["Sistem", "Açık", "Koyu", "Stüdyo", "Canlı"]
        assert [a.isChecked() for a in w.theme_menu.actions()] == [False, True, False, False, False]
        assert w.theme_group.isExclusive()
        assert all(a.toolTip() for a in w.theme_menu.actions())
    finally:
        _close(w)
        theme.apply(app, theme.DEFAULT)


@pytest.mark.parametrize("stored, shown", [("light", "light"), ("dark", "dark"), ("studio", "studio"), ("vivid", "vivid"),
                                           ("classic", "light"), ("system", "vivid"), (None, "vivid")])
def test_the_stored_choice_is_read_at_startup(app, tmp_path, stored, shown):
    """The window starts in the stored theme (an app setting, QSettings key "theme"): palette,
    stylesheet and the applied name; ``app.saved_theme_choice`` reads the same key for the splash.
    Offscreen there is no OS scheme, so "system" (and no setting at all) opens the default, "Canlı":
    a fresh install with no stored preference starts there."""
    from doe_gui.app import saved_theme_choice

    theme.apply(app, "light" if shown != "light" else "dark")   # start from the other theme
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    if stored is not None:
        settings.setValue("theme", stored)
    assert saved_theme_choice(settings) == theme.normalize_choice(stored)
    w = MainWindow(settings=settings, interactive=False)
    try:
        assert w.theme_name == shown == theme.current() == app.property("doe_theme")
        assert w.theme_choice == theme.normalize_choice(stored)
        assert app.palette().color(QPalette.Window).name() == theme.THEMES[shown]["bg"]
        assert app.styleSheet() == theme.stylesheet(shown)
        assert w.theme_actions[w.theme_choice].isChecked()
    finally:
        _close(w)
        theme.apply(app, theme.DEFAULT)


def test_system_choice_follows_the_os_scheme(app, tmp_path, monkeypatch):
    """Sistem asks Qt for the OS colour scheme (Windows: the app light/dark mode). The offscreen
    platform cannot fake a scheme, so the mapping is checked on Qt's enum and the OS answer is
    replaced for the window."""
    assert theme.theme_for_scheme(Qt.ColorScheme.Light) == theme.DEFAULT == "vivid"
    # the default is a light theme, so an OS dark mode must land on a dark one, not on it
    assert theme.theme_for_scheme(Qt.ColorScheme.Dark) == "studio"
    assert theme.theme_for_scheme(Qt.ColorScheme.Unknown) == theme.DEFAULT
    # no stored preference and no OS answer (the offscreen platform): a fresh start opens in "Canlı"
    assert theme.system_theme(app) == "vivid" and theme.resolve("system") == "vivid"
    assert theme.system_theme(app) == theme.theme_for_scheme(app.styleHints().colorScheme())
    w = _window(tmp_path, "dark")
    try:
        for os_theme in ("light", "dark"):
            monkeypatch.setattr(theme, "system_theme", lambda app=None, t=os_theme: t)
            assert theme.resolve("system") == os_theme
            assert w.set_theme_choice("system") == os_theme == theme.current()
            assert w.settings.value("theme") == "system"
            assert w.theme_actions["system"].isChecked()
            assert app.styleSheet() == theme.stylesheet(os_theme)
            w.set_theme_choice("light" if os_theme == "dark" else "dark")
    finally:
        _close(w)
        theme.apply(app, theme.DEFAULT)


def _rgba_name(c) -> str:
    from matplotlib.colors import to_hex

    return to_hex(c)


def test_switching_theme_is_live_and_leaves_the_project_alone(app, tmp_path):
    """Açık -> Koyu -> Açık without a restart: application palette and stylesheet, the stored
    setting, toolbar / tree / page-tab / home-button icons, cell colours pages wrote and every open chart follow; the
    project, the undo/redo stacks and the unsaved mark do not change."""
    from doe_gui import charts
    from doe_gui.mainwindow import PAGE_ICONS
    from doe_gui.pages.analysis_page import AnalysisPage
    from doe_gui.pages.worksheet_page import WorksheetPage

    w = _window(tmp_path, "dark")
    try:
        assert w.open_example(), w.messages
        ws = w.page(WorksheetPage)
        ws.set_included(2, False)   # an undo step and a grey (Hariç) row
        w.go_to(4)
        w.page(AnalysisPage).run_fit()
        assert w.tasks.wait(300)
        app.processEvents()
        state = copy.deepcopy(vars(w.project))
        undo, redo, dirty = list(w.undo_stack), list(w.redo_stack), w.dirty
        assert undo and dirty
        for name in ("light", "dark", "light"):
            assert w.set_theme_choice(name) == name
            app.processEvents()
            t = theme.THEMES[name]
            assert theme.current() == name and w.theme_name == name and app.property("doe_theme") == name
            assert app.palette().color(QPalette.Window).name() == t["bg"]
            assert app.palette().color(QPalette.Base).name() == t["input"]
            assert app.styleSheet() == theme.stylesheet(name)
            assert w.settings.value("theme") == name and w.theme_actions[name].isChecked()
            canvases = w.findChildren(charts.ChartCanvas)
            assert canvases
            for c in canvases:
                assert c.figure.doe_theme == name
                on_card = c.figure.doe_surface == "card"   # a chart on a card takes the card colour
                assert _rgba_name(c.figure.get_facecolor()) == (t["card"] if on_card else theme.CHARTS[name]["bg"])
                for ax in c.figure.axes:
                    if ax.axison and ax.get_xlabel():
                        assert _rgba_name(ax.xaxis.label.get_color()) == theme.CHARTS[name]["fg"]
            # toolbar icons: premultiplied alpha may move a channel by 1 at full opacity
            want = QColor(theme.icon_color("wizard", name))
            for ink in _inked(w.toolbar_actions[0].icon()):
                got = QColor(ink)
                assert max(abs(got.red() - want.red()), abs(got.green() - want.green()),
                           abs(got.blue() - want.blue())) <= 2, (ink, want.name())
            assert w.page_tab.text() == SECTIONS[4]
            assert _inked(w.page_tab.icon()) == {t[theme.PAGE_ACCENT["analysis"]]}
            assert _inked(w.tree_item(4).icon(0)) == {t[theme.PAGE_ACCENT[PAGE_ICONS[4]]]}
            assert _inked(w.nav_home.icon(), 20) == {t[theme.PAGE_ACCENT["start"]]}   # not lit: its page accent
            assert w.band.search.styleSheet() == theme.band_search_qss(name)
            assert all(b.styleSheet() == theme.band_button_qss(name) for b in w.band.icon_buttons)
            cell = ws.model.index(2, ws.columns.index("Yield"))
            assert ws.model.data(cell, Qt.BackgroundRole).color().name() == t["excluded"]
            assert ws.header.section_colors(4) == (t["factor_head"], t["factor_head_fg"])
            assert vars(w.project) == state
            assert w.undo_stack == undo and w.redo_stack == redo and w.dirty == dirty
    finally:
        _close(w)
        theme.apply(app, theme.DEFAULT)


@pytest.mark.parametrize("name", theme.NAMES)
def test_toolbar_tree_and_status_bar(app, tmp_path, name):
    w = _window(tmp_path, name)
    try:
        app.processEvents()
        _fresh()
        g = theme.glass(name)
        buttons = [w.toolbar.widgetForAction(a) for a in w.toolbar_actions]
        assert len(buttons) == 4 and w.toolbar.iconSize().width() == theme.SHELL["toolbar_icon"]
        for b in buttons:
            assert b.text().strip() and not b.icon().isNull()  # labelled: icon and text
            ok, detail = readable(b, QPalette.ButtonText, 4.5 if b.isEnabled() else 3.0, margin=2)
            assert ok, (b.text(), detail)
        assert w.open_example(), w.messages
        for i in range(len(SECTIONS)):
            w.go_to(i)
            app.processEvents()
            _fresh()
            assert w.page_tab.text() == SECTIONS[i]
            if g is None:
                ok, detail = readable(w.page_tab, QPalette.ButtonText, 4.5, margin=theme.CHROME["tab_radius"])
            else:   # the glass tab: its own panel_strong fill over the aurora behind it (_on_glass)
                ink = w.page_tab.palette().color(QPalette.ButtonText).name()
                ratio, bg, shown, drawn = _on_glass(w, w.page_tab, g["panel_strong"], ink, theme.CHROME["tab_radius"])
                ok, detail = ratio >= 4.5 and shown and drawn >= 3.0, (round(ratio, 2), ink, bg, shown, round(drawn, 2))
            assert ok, (SECTIONS[i], detail)
        # the home button, not lit (a project page is open): its text on the sidebar
        ok, detail = readable(w.nav_home, QPalette.ButtonText, 4.5, margin=3)
        assert ok and not w.nav_home.isChecked(), detail
        segments = [x for x in w.statusBar().findChildren(QLabel) if x.isVisible() and x.text().strip()]
        assert len(segments) >= 6
        ratio, bg, _ = rendered_contrast(w.statusBar())
        tree_ratio, tree_bg, _ = rendered_contrast(w.tree, margin=2)
        if g is None:
            assert bg == theme.tokens(name)["status"] and ratio >= 4.5
            assert tree_bg == theme.tokens(name)["sidebar"] and tree_ratio >= 4.5
        else:
            # a glass shell: the bar and the tree draw no box; each segment is read against what the window
            # shows behind it (the painted panel over the aurora), the tree against the sidebar panel
            # (cropped by 4 px: the first and last segment reach into the panel's rounded corners, where the
            # bare aurora shows and no text is drawn)
            for seg in segments:
                ok, detail = readable(seg, seg.foregroundRole(), 4.5, margin=4)
                assert ok, (seg.text(), detail)
                assert seg.palette().color(seg.foregroundRole()).name() == theme.tokens(name)["status_fg"]
            assert tree_ratio >= 4.5 and any(_close_to(tree_bg, c) for c in _glass_under(w, w.tree, g["panel"]))
            behind = _glass_under(w, w.status_label, g["fill"])
            assert any(_close_to(_hex(_behind(w.status_label)[2, -3]), c) for c in behind)
        w.project.name = "<b>x</b>"
        w.mark_dirty(invalidate=False)
        assert w.status_project.textFormat() == Qt.PlainText
        assert w.status_project.text().startswith("<b>x</b>")
    finally:
        _close(w)


@pytest.mark.parametrize("name", theme.NAMES)
def test_spin_and_combo_arrows_are_visible(app, name):
    """Fusion's spin arrows vanished on dark buttons (empty-looking buttons): the theme style
    draws them in the text colour."""
    from PySide6.QtWidgets import QComboBox, QSpinBox, QStyle, QStyleOptionComboBox, QStyleOptionSpinBox

    theme.apply(app, name)
    try:
        spin = QSpinBox()
        spin.setRange(0, 10)
        spin.setValue(5)
        combo = QComboBox()
        combo.addItems(["Kuadratik", "Doğrusal"])
        for w in (spin, combo):
            w.resize(160, 28)
            w.show()
        app.processEvents()
        style = spin.style()
        opt = QStyleOptionSpinBox()
        spin.initStyleOption(opt)
        copt = QStyleOptionComboBox()
        combo.initStyleOption(copt)
        rects = [(spin, style.subControlRect(QStyle.CC_SpinBox, opt, QStyle.SC_SpinBoxUp, spin)),
                 (spin, style.subControlRect(QStyle.CC_SpinBox, opt, QStyle.SC_SpinBoxDown, spin)),
                 (combo, style.subControlRect(QStyle.CC_ComboBox, copt, QStyle.SC_ComboBoxArrow, combo))]
        for w, r in rects:
            arr = _image(w)[r.top():r.bottom() + 1, r.left():r.right() + 1]
            values, counts = np.unique(arr, return_counts=True)
            bg = _hex(values[np.argmax(counts)])
            best = max(theme.contrast_ratio(_hex(v), bg) for v, n in zip(values, counts) if n >= 2)
            assert best >= 3.0, (type(w).__name__, r, bg, best)
        for w in (spin, combo):
            w.close()
            w.deleteLater()
        _flush_deleted()
    finally:
        theme.apply(app, theme.DEFAULT)


@pytest.mark.parametrize("name", theme.NAMES)
def test_arrow_buttons_are_flat_with_token_arrows(app, name):
    """Qt's default spin/combo arrow buttons carry a black-alpha bevel (#555555 / #aaaaaa on a
    white input: a hard grey line in the light theme). The stylesheet draws them flat, with arrow
    images in the theme's fg / disabled_fg."""
    from PySide6.QtWidgets import QComboBox, QHBoxLayout, QSpinBox, QWidget

    images = theme.arrow_images(name)
    assert images is not None
    t = theme.tokens(name)
    for key, path in images.items():
        img = QImage(path).convertToFormat(QImage.Format_ARGB32)
        assert not img.isNull(), path
        opaque = {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())
                  if img.pixelColor(x, y).alpha() == 255}
        assert opaque == {t["disabled_fg" if key.endswith("_off") else "fg"]}, (key, opaque)
        assert f"url({path})" in theme.stylesheet(name)
    theme.apply(app, name)
    box = QWidget()
    try:
        lay = QHBoxLayout(box)
        spin, combo = QSpinBox(), QComboBox()
        spin.setValue(5)
        combo.addItems(["Kuadratik"])
        lay.addWidget(spin)
        lay.addWidget(combo)
        box.resize(320, 50)
        box.show()
        app.processEvents()
        values, counts = np.unique(_image(box), return_counts=True)
        seen = {int(v): int(n) for v, n in zip(values, counts)}
        base = QColor(t["input"])
        # the bevel: black at 1/3 and 2/3 opacity over the input colour, a line of 80+ pixels
        bevel = [(round(base.red() * k) << 16) | (round(base.green() * k) << 8) | round(base.blue() * k)
                 for k in (2 / 3, 1 / 3)]
        assert all(seen.get(c, 0) < 20 for c in bevel), [(_hex(c), seen.get(c, 0)) for c in bevel]
    finally:
        box.close()
        box.deleteLater()
        _flush_deleted()
        theme.apply(app, theme.DEFAULT)


@pytest.mark.parametrize("name", theme.NAMES)
def test_wizard_steps_are_readable_in_every_theme(app, tmp_path, name):
    """Every button, tile and label of the 5 wizard steps is readable; the chevron of the
    current step is drawn in its token colour."""
    w = _window(tmp_path, name)
    wiz = None
    try:
        assert w.open_example(), w.messages
        wiz = w.open_wizard()
        wiz.resize(1280, 780)
        problems = []
        for step in range(5):
            wiz.go_step(step)
            assert w.tasks.wait(60)
            app.processEvents()
            _fresh()
            for b in wiz.findChildren(QPushButton) + wiz.findChildren(QToolButton):
                if not b.isVisibleTo(wiz):
                    continue
                if not b.text().strip():
                    if b.icon().isNull() or not b.toolTip():
                        problems.append((step, "no text and no icon+tooltip", b.objectName()))
                    continue
                ok, detail = readable(b, QPalette.ButtonText, 4.5 if b.isEnabled() else 3.0, margin=3)
                if not ok:
                    problems.append((step, b.text(), detail))
            for lab in wiz.findChildren(QLabel):
                if lab.isVisibleTo(wiz) and lab.text().strip() and lab.width() > 4 and lab.height() > 4:
                    ok, detail = readable(lab, lab.foregroundRole(), 4.5 if lab.isEnabled() else 3.0)
                    if not ok:
                        problems.append((step, lab.text()[:40], detail))
            bar = _pixels(wiz.bar)
            seg = bar.shape[1] // 5
            # a pixel left of the label in the current segment: the step colour
            x = int(seg * step + (seg * 0.18 if step else seg * 0.06))
            assert _hex(bar[bar.shape[0] // 2, x]) == theme.tokens(name)["step_current"], step
        assert not problems, problems
    finally:
        if wiz is not None:
            wiz.close()
        _close(w)


def _inked(icon, size=24) -> set:
    img = icon.pixmap(size, size).toImage().convertToFormat(QImage.Format_ARGB32)
    return {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())
            if img.pixelColor(x, y).alpha() == 255}


@pytest.mark.parametrize("name", theme.NAMES)
def test_every_page_shows_its_accent(app, tmp_path, name):
    """2.0 / 2.9: each page type has its own accent, shown where the page is named: the icon of the one page
    tab (rendered) and the icon of its tree row; the in-page title that used to carry an accent bar is not
    drawn any more (the tab names the page). The primary button is a gradient."""
    from doe_gui.mainwindow import PAGE_ICONS

    w = _window(tmp_path, name)
    try:
        assert w.open_example(), w.messages
        assert len(set(theme.PAGE_ACCENT[k] for k in PAGE_ICONS[1:])) == 6   # six pages, six hues
        for i in range(1, len(SECTIONS)):
            w.go_to(i)
            app.processEvents()
            _fresh()
            colour = theme.page_accent(PAGE_ICONS[i])
            head = w.pages[i].findChild(QLabel, "pageTitle")
            assert head.property("accent") == theme.PAGE_ACCENT[PAGE_ICONS[i]] and not head.isVisibleTo(w)
            assert w.page_tab.text() == SECTIONS[i] and _inked(w.page_tab.icon()) == {colour}
            # ... as drawn: the tab's icon area holds the accent's own colour
            px = _pixels(w.page_tab)
            icon_px = px[:, :w.page_tab.iconSize().width() + 2 * theme.CHROME["tab_pad_h"]]
            assert int(colour[1:], 16) in {int(v) for v in np.unique(icon_px)}, SECTIONS[i]
            assert _inked(w.tree_item(i).icon(0)) == {colour}
            # the accent reaches 3:1 on what the tab shows behind it (a glass tab: its translucent fill over every
            # aurora colour behind it, see _on_glass)
            g = theme.glass(name)
            if g is None:
                _, tab_bg, _ = rendered_contrast(w.page_tab, margin=theme.CHROME["tab_radius"])
            else:
                _, tab_bg, shown, _ = _on_glass(w, w.page_tab, g["panel_strong"], colour, theme.CHROME["tab_radius"])
                assert shown, SECTIONS[i]
            assert theme.contrast_ratio(colour, tab_bg) >= 3.0, (SECTIONS[i], colour, tab_bg)
        qss = theme.stylesheet(name)
        t = theme.tokens(name)
        assert f"stop: 0 {t['primary']}, stop: 1 {t['primary_end']}" in qss
    finally:
        _close(w)


def test_arrow_cache_is_per_user_not_the_shared_temp_name(app):
    import tempfile
    from pathlib import Path

    folder = Path(theme.arrow_dir())
    assert folder != Path(tempfile.gettempdir()) / "doemetry_arrows"


def test_arrow_cache_falls_back_to_a_private_per_process_folder(app, monkeypatch):
    import tempfile
    from pathlib import Path

    from PySide6.QtCore import QStandardPaths

    monkeypatch.setattr(QStandardPaths, "writableLocation", staticmethod(lambda *_: ""))
    monkeypatch.setattr(theme, "_ARROW_FALLBACK", None)
    folder = Path(theme.arrow_dir())
    try:
        assert folder.is_dir()
        assert folder.name.startswith("doemetry_arrows_") and folder.name != "doemetry_arrows"
        assert folder.parent == Path(tempfile.gettempdir())
        assert theme.arrow_dir() == folder   # once per process
    finally:
        import shutil
        shutil.rmtree(folder, ignore_errors=True)


def test_corrupt_cached_arrow_is_redrawn(app, monkeypatch, tmp_path):
    from pathlib import Path

    monkeypatch.setattr(theme, "arrow_dir", lambda: tmp_path)
    images = theme.arrow_images("dark")
    path = Path(images["up"])
    path.write_bytes(b"\x89PNG not really")
    assert QImage(str(path)).isNull()
    images = theme.arrow_images("dark")
    img = QImage(images["up"])
    assert not img.isNull() and img.width() == theme.ARROW_PX * 4


def test_arrow_images_none_when_no_cache_folder_can_be_made(app, monkeypatch):
    import tempfile

    from PySide6.QtCore import QStandardPaths

    def boom(*_a, **_k):
        raise OSError("no temp")

    monkeypatch.setattr(QStandardPaths, "writableLocation", staticmethod(lambda *_: ""))
    monkeypatch.setattr(theme, "_ARROW_FALLBACK", None)
    monkeypatch.setattr(tempfile, "mkdtemp", boom)
    assert theme.arrow_images("dark") is None
