# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Small windows and long names (QA cycle 2, defects D6, D7).

* D6: at 1024 x 700 the main window fits (no page forces it wider), the Proje tree keeps a
  readable width, the primary buttons of Analiz and Optimizasyon are on screen without
  scrolling, and the Uyum özeti legend never covers the response names.
* D7: 65-character factor / response names do not squeeze the Optimizasyon panes (both keep
  their minimum width at 1400 x 900), name columns and combo boxes are capped (full name in the
  tooltip), and chart labels are shortened in the middle."""

import html
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QPoint, QRect, QSettings, Qt  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import charts, engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.grids import apply_factor_items, apply_response_items  # noqa: E402
from doe_gui.mainwindow import TREE_MIN_WIDTH, MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.base import NAME_COL_MAX, NAME_COMBO_MAX  # noqa: E402
from doe_gui.pages.optimize_page import LEFT_MIN, RIGHT_MIN, OptimizePage  # noqa: E402
from doe_gui.texts import SECTIONS  # noqa: E402

LF = "Sıcaklık İç Ortam Ölçümü Çok Uzun Bir Faktör Adı Denemesi ığüşöç İlı"
LR = "Verim Oranı Çok Uzun Yanıt Adı İçin Bir Deneme ĞÜŞİÖÇ ğüşıöç"


@pytest.fixture(scope="module")
def app():
    return make_app()


def _settle(app, n=25):
    for _ in range(n):
        app.processEvents()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.project = engine.example_project()
    engine.simulate_example_responses(w.project)
    w.refresh_all()
    w.show()
    w.resize(1400, 900)
    yield w
    dispose(w)


def _fit_and_optimize(w, app):
    w.go_to(4)
    w.page(AnalysisPage).run_fit()
    w.tasks.wait(120)
    w.go_to(5)
    w.page(OptimizePage).run_optimize()
    w.tasks.wait(300)
    _settle(app)


def _long_names(p):
    items = [dict(f) for f in p.factors]
    old = items[0]["name"]
    items[0]["name"] = LF
    apply_factor_items(p, items, {old: LF})
    items = [dict(r) for r in p.responses]
    old = items[0]["name"]
    items[0]["name"] = LR
    apply_response_items(p, items, {old: LR})


def _fully_visible(w, widget) -> bool:
    """Inside the page area (the page stack) and not clipped by a scroll area."""
    area = QRect(w.stack.mapTo(w, QPoint(0, 0)), w.stack.size())
    r = QRect(widget.mapTo(w, QPoint(0, 0)), widget.size())
    return widget.isVisible() and area.contains(r) and widget.visibleRegion().boundingRect().size() == widget.size()


@pytest.mark.parametrize("theme_name", list(theme.NAMES))
@pytest.mark.parametrize("long", [False, True])
def test_every_page_fits_1024x700(win, app, long, theme_name):
    """In every theme (2.1, `theme.NAMES`): each has its own stylesheet, so its sizes are checked too."""
    win.set_theme_choice(theme_name)
    assert app.property("doe_theme") == theme_name
    if long:
        _long_names(win.project)
        win.refresh_all()
    _fit_and_optimize(win, app)
    win.resize(1024, 700)
    inside = QRect(0, 0, 1024, 700)
    for i in range(7):
        win.go_to(i)
        _settle(app)
        assert win.width() <= 1024 and win.height() <= 700, (i, win.size())
        assert win.tree.width() >= TREE_MIN_WIDTH
        # the shell around the page is whole at this size: the tab with the page's full name, every page row
        # of the tree without scrolling, the toolbar's four commands and the band's controls
        tab = win.page_tab
        assert tab.text() == SECTIONS[i] and tab.isVisible()
        assert tab.width() >= tab.fontMetrics().horizontalAdvance(tab.text()) + tab.iconSize().width()
        view = win.tree.viewport().rect()
        assert all(view.contains(win.tree.visualItemRect(win.tree_item(k))) for k in win.TREE_PAGES), i
        shell = [win.nav_home, win.search, *win.band.icon_buttons, *win.band.buttons,
                 *[win.toolbar.widgetForAction(a) for a in win.toolbar_actions]]
        for b in shell:
            r = QRect(b.mapTo(win, QPoint(0, 0)), b.size())
            assert b.isVisible() and inside.contains(r), (i, b.objectName(), r)
            assert b.visibleRegion().boundingRect().size() == b.size(), (i, b.objectName())
        # texts are whole (a round band button is a fixed circle with a glyph, checked in test_gui_chrome.py)
        assert all(b.width() >= b.sizeHint().width() for b in shell if b not in win.band.icon_buttons), i
        assert all(b.width() == theme.CHROME["band_button"] for b in win.band.icon_buttons)
        # the page keeps most of the window: the shell (band, toolbar, tab, status bar) takes under 200 px
        assert win.stack.height() >= 500 and win.stack.width() >= 1024 - 260, (i, win.stack.size())
        if i:   # the next step is told on every project page, outside the page scroll, as text only
            page = win.pages[i]
            assert _fully_visible(win, page.next_label) and not page.next_btn.isVisible()
    win.go_to(4)
    _settle(app)
    ap = win.page(AnalysisPage)
    assert _fully_visible(win, ap.fit_btn)
    # the report has one home, the toolbar: no second button on the page
    assert not hasattr(ap, "report_btn") and win.toolbar.widgetForAction(win.toolbar_report).isVisible()
    win.go_to(5)
    _settle(app)
    op = win.page(OptimizePage)
    assert _fully_visible(win, op.opt_btn) and not hasattr(op, "report_btn")
    # a narrow page stacks the inputs over the results, so every column of both input tables is in
    # view without a horizontal scroll bar and the inputs do not scroll inside the page scroll
    assert op.split.orientation() == Qt.Vertical
    for t in (op.goal_table, op.factor_table):
        assert t.horizontalHeader().length() <= t.viewport().width(), t.horizontalHeader().length()
        assert t.verticalHeader().length() <= t.viewport().height()
    assert op.inputs_scroll.height() >= op.inputs.sizeHint().height()
    assert win.pages[0].next_bar.isHidden()   # the start page has no next-step bar


def test_long_names_keep_optimize_panes_readable_at_1400(win, app):
    _long_names(win.project)
    win.refresh_all()
    _fit_and_optimize(win, app)
    op = win.page(OptimizePage)
    assert op.split.orientation() == Qt.Horizontal   # wide page: inputs beside the results
    left, right = op.split.sizes()
    assert left >= LEFT_MIN and right >= RIGHT_MIN
    # the result tables sit side by side only when both fit; long names stack them, and either way
    # every row and column is in view: no scroll bar, no clipped column
    for t in (op.best_table, op.pred_table):
        assert not t.horizontalScrollBar().isVisible() and not t.verticalScrollBar().isVisible()
        assert t.horizontalHeader().length() <= t.viewport().width()
        assert t.verticalHeader().length() <= t.viewport().height()
    assert op.opt_btn.width() >= op.opt_btn.sizeHint().width()        # text not cut
    for combo in (op.c_resp, op.c_x):
        assert combo.width() <= NAME_COMBO_MAX and combo.minimumSizeHint().width() < 250   # not sized by a name
    assert win.page(AnalysisPage).resp_combo.width() <= NAME_COMBO_MAX
    assert op.goal_table.columnWidth(0) <= NAME_COL_MAX
    tip = op.goal_table.item(0, 0).toolTip()
    assert html.escape(LR) in tip
    assert op.factor_table.columnWidth(0) <= NAME_COL_MAX


def test_tree_cannot_be_squeezed(win, app):
    win.splitter.setSizes([10, 2000])
    _settle(app)
    assert win.tree.width() >= TREE_MIN_WIDTH - 2


def test_short_keeps_both_ends():
    s = charts.short(LF)
    assert len(s) == charts.LABEL_CHARS and s.startswith("Sıcaklık İç") and s.endswith("İlı") and "…" in s
    assert charts.short("Yield (%)") == "Yield (%)"
    a, b = charts.short(LF + " A", 22), charts.short(LF + " B", 22)
    assert a != b


def _fake_fits(names):
    class M:
        summary = {"R2": 0.9, "Q2": 0.8, "model_validity": 0.7, "reproducibility": 0.95}

    class F:
        model = M()

    return {n: F() for n in names}


@pytest.mark.parametrize("width", [3.6, 6.5])
def test_summary_legend_never_covers_response_names(width):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(width, 2.2), dpi=100, layout="constrained")
    fig.doe_theme = "print"
    FigureCanvasAgg(fig)
    charts.summary_of_fit(fig, _fake_fits(["Yield", "Impurity", LR]))
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    assert fig.legends and not fig.axes[0].get_legend()
    leg = fig.legends[0].get_window_extent(r)
    ticks = [t.get_window_extent(r) for t in fig.axes[0].get_xticklabels() if t.get_text()]
    assert all(not leg.overlaps(t) for t in ticks)
    assert leg.x0 >= -1 and leg.x1 <= fig.bbox.width + 1        # not cut at the sides
    assert max(len(t.get_text()) for t in fig.axes[0].get_xticklabels()) <= charts.TICK_CHARS


def test_worksheet_long_name_column_is_capped(win, app):
    from doe_gui.pages.worksheet_page import WorksheetPage

    _long_names(win.project)
    win.refresh_all()
    win.go_to(3)
    _settle(app)
    ws = win.page(WorksheetPage)
    j = ws.columns.index(LF)
    assert ws.table.columnWidth(j) <= NAME_COL_MAX
    assert html.escape(LF) in ws.table.horizontalHeaderItem(j).toolTip()


# --- part B: nothing readable is clipped (name combos, status-bar window segment) ---

MIDDLE = "Oven temperature"   # 16 characters: cut to 'Oven temperat...' by the old 8-character combo


def _named(w, factor_names):
    items = [dict(f) for f in w.project.factors]
    mapping = {}
    for f, new in zip(items, factor_names):
        mapping[f["name"]] = new
        f["name"] = new
    apply_factor_items(w.project, items, mapping)
    w.refresh_all()


def test_axis_combos_fit_a_name_of_ordinary_length(win, app):
    """The Analiz axis combos are as wide as their longest name needs (frame and arrow included)."""
    _named(win, [MIDDLE, "Sugar", "Time"][:len(win.project.factors)])
    win.go_to(4)
    _settle(app)
    ap = win.page(AnalysisPage)
    for combo in (ap.x_combo, ap.y_combo):
        widest = max(combo.fontMetrics().horizontalAdvance(combo.itemText(i)) for i in range(combo.count()))
        assert combo.width() >= widest + 40, (combo.width(), widest)   # room for the arrow and the frame
    ap.y_combo.setCurrentText(MIDDLE)
    assert MIDDLE in ap.y_combo.toolTip()


def test_a_very_long_name_is_capped_and_shown_in_full_by_the_tooltip(win, app):
    _named(win, [LF, "Sugar", "Time"][:len(win.project.factors)])
    win.go_to(4)
    _settle(app)
    ap = win.page(AnalysisPage)
    ap.x_combo.setCurrentText(LF)
    assert ap.x_combo.width() <= NAME_COMBO_MAX
    assert html.escape(LF) in ap.x_combo.toolTip()


@pytest.mark.parametrize("size", [(1400, 900), (1024, 700)])
def test_the_page_tab_shows_the_whole_name_of_every_page(win, app, size):
    """The tab is the one place that names the page (the status bar no longer repeats it): never elided, never
    clipped by the window, at either size, and the status bar carries no page segment."""
    from PySide6.QtWidgets import QLabel

    win.resize(*size)
    for i in range(len(SECTIONS)):
        win.go_to(i)
        _settle(app, 8)
        tab = win.page_tab
        need = tab.fontMetrics().horizontalAdvance(SECTIONS[i]) + tab.iconSize().width()
        assert tab.text() == SECTIONS[i] and tab.width() >= need, (size, tab.text(), tab.width(), need)
        assert tab.width() >= tab.sizeHint().width()
        r = QRect(tab.mapTo(win, QPoint(0, 0)), tab.size())
        assert QRect(0, 0, *size).contains(r) and tab.visibleRegion().boundingRect().size() == tab.size()
        status = [x.text() for x in win.statusBar().findChildren(QLabel) if x.isVisible()]
        assert not [t for t in status if SECTIONS[i] in t or "Pencere" in t], status
