# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Dashboard redesign, round 5 (2.5): the Optimizasyon results card, the compact Analiz gauge, the card
frame around the worksheet, the restyled wizard, the Proje Panosu preview section, contour grids off the
UI thread and the Pareto hover read-out. Every number shown is compared with the engine."""

import os
import threading

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

import numpy as np  # noqa: E402
from PySide6.QtCore import QPoint, QRect, QSettings  # noqa: E402
from PySide6.QtGui import QFont, QFontMetrics  # noqa: E402
from PySide6.QtWidgets import QLabel, QTableView, QWidget  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import charts, engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.base import fmt  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402
from doe_gui.pages.worksheet_page import WorksheetPage  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402
from doe_gui.texts import DASH_PREVIEW_HEAD_RUN_TIP, OPT_STATUS_DONE  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


def settle(app, n=25):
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


def fit_and_optimize(w, app):
    w.go_to(4)
    w.page(AnalysisPage).run_fit()
    assert w.tasks.wait(120)
    w.go_to(5)
    op = w.page(OptimizePage)
    op.run_optimize()
    assert w.tasks.wait(120)
    op.wait_charts()
    w.page(AnalysisPage).wait_charts()
    settle(app, 8)
    return w.page(AnalysisPage), op


# --- Optimizasyon: the results card -------------------------------------------------------------
def test_results_card_equals_the_engine_values(win, app):
    ap, op = fit_and_optimize(win, app)
    res = win.opt_result
    ref = engine.run_optimization(win.project, win.fits)   # an independent run of the same optimisation
    assert res["desirability"] == pytest.approx(ref["desirability"], abs=1e-9)
    assert float(op.desir_label.text()) == pytest.approx(round(ref["desirability"], 2), abs=1e-9)
    # the gauge on this page is the engine's 0 - 1 value, not a re-scaling done here
    assert op.gauge.value() == pytest.approx(ref["desirability_01"], abs=1e-12)
    assert op.gauge.value() == pytest.approx(res["desirability_01"], abs=1e-12)
    for i, (name, v) in enumerate(ref["x_natural"].items()):
        assert op.best_table.item(i, 1).text() == (v if isinstance(v, str) else fmt(round(float(v), 4))), name
    for i, (name, v) in enumerate(ref["predicted"].items()):
        assert op.pred_table.item(i, 1).text() == fmt(round(v, 4)), name
    # both numbers are labelled: the raw one and the 0 - 1 one (and the status line names both)
    texts = [lab.text() for lab in op.result_box.findChildren(QLabel)]
    assert any("Ham uzaklık puanı" in t for t in texts) and any("0 - 1" in t for t in texts)
    shown = OPT_STATUS_DONE.format(f"{res['desirability']:.2f}", f"{res['desirability_01']:.2f}")
    assert "ham" in shown.lower() and "0 - 1" in shown


def test_results_card_is_a_card_and_keeps_the_old_content(win, app):
    ap, op = fit_and_optimize(win, app)
    assert op.result_box.property("card") == "true" and op.result_box.property("stage") == "optimize"
    for name in ("best_table", "pred_table", "pof_label", "constraint_label", "contour_canvas", "sweet_canvas",
                 "plot_tabs", "held_table", "c_resp", "c_x", "c_y"):
        assert getattr(op, name) is not None
    assert op.plot_tabs.count() == 2


# --- Analiz: the compact gauge ------------------------------------------------------------------
def test_gauge_follows_set_opt_result_without_go_to(win, app):
    """A built Analiz page updates its gauge when the optimum changes, with no go_to / refresh."""
    win.go_to(4)
    ap = win.page(AnalysisPage)
    ap.run_fit()
    assert win.tasks.wait(120)
    ap.wait_charts()
    assert not ap.gauge_card.isVisibleTo(ap)           # no optimum yet
    win.go_to(0)                                        # the Analiz page stays built, but is not shown
    res = engine.run_optimization(win.project, win.fits)
    win.set_opt_result(res)                             # no go_to(4)
    assert ap.gauge_card.isVisibleTo(ap)
    assert ap.gauge.value() == pytest.approx(res["desirability_01"], abs=1e-12)
    win.set_opt_result(None)
    assert not ap.gauge_card.isVisibleTo(ap)


@pytest.mark.parametrize("theme_name", list(theme.NAMES))
def test_a_chart_is_above_the_fold_next_to_the_gauge_at_1024(win, app, theme_name):
    win.set_theme_choice(theme_name)
    win.resize(1024, 700)
    ap, _ = fit_and_optimize(win, app)
    win.go_to(4)
    ap.wait_charts()
    settle(app, 12)
    ap.scroll.verticalScrollBar().setValue(0)
    settle(app, 4)
    assert ap.gauge_card.isVisibleTo(ap) and ap.gauge.compact
    vp = ap.scroll.viewport()
    area = QRect(vp.mapTo(ap, QPoint(0, 0)), vp.size())
    seen = 0
    for c in (ap.surface_canvas, ap.contour_canvas):
        r = QRect(c.mapTo(ap, QPoint(0, 0)), c.size()).intersected(area)
        seen = max(seen, r.height())
    # the first chart row starts inside the page's own viewport: real plot area (a third of the minimum
    # chart height, below the card and chart titles) is in view above the fold, not just a title
    assert seen >= charts.CHART_MIN_PX // 3, seen
    gauge_box = QRect(ap.gauge_card.mapTo(ap, QPoint(0, 0)), ap.gauge_card.size())
    assert area.contains(gauge_box)
    # the gauge card is no taller than the selector strip beside it (selectors + note), so it adds no height
    sel_top = ap.x_combo.parentWidget().mapTo(ap, QPoint(0, 0)).y()
    sel_bottom = ap.graph_note.mapTo(ap, QPoint(0, ap.graph_note.height())).y()
    assert ap.gauge_card.height() <= sel_bottom - sel_top + 2, (ap.gauge_card.height(), sel_bottom - sel_top)


def test_gauge_token_sizes():
    assert theme.GAUGE["compact_h"] < theme.GAUGE["min_h"] and theme.GAUGE["compact_w"] < theme.GAUGE["min_w"]
    assert theme.DASH["grid_cell_min"] == 440
    from doe_gui.pages import analysis_page

    assert analysis_page.GRID_CELL_MIN == theme.DASH["grid_cell_min"]


# --- contour grids run off the UI thread --------------------------------------------------------
def test_contour_grids_run_off_the_ui_thread(win, app, monkeypatch):
    ap, op = fit_and_optimize(win, app)
    seen = []
    real = engine.contour_grid

    def spy(*a, **k):
        seen.append(threading.get_ident())
        return real(*a, **k)

    monkeypatch.setattr(engine, "contour_grid", spy)
    ap._draw_graphs()
    op.draw_contour()
    ap.wait_charts()
    op.wait_charts()
    assert len(seen) == 3                                   # Analiz: contour + surface, Optimizasyon: contour
    assert all(t != threading.get_ident() for t in seen)    # none on the UI thread
    # the drawn data are the engine's: the Analiz contour hover grid equals a direct call
    name, fx, fy = ap.resp_combo.currentText(), ap.x_combo.currentText(), ap.y_combo.currentText()
    base = {"x_coded": engine.held_point(win.project, win.opt_result)}
    X, Y, Z = real(win.project, win.fits, base, name, fx, fy)
    spec = ap.contour_canvas.figure.doe_hover
    assert np.array_equal(spec["Z"], Z) and np.array_equal(spec["X"], X)
    X2, Y2, Z2 = real(win.project, win.fits, win.opt_result, op.c_resp.currentText(), op.c_x.currentText(),
                      op.c_y.currentText())
    assert np.array_equal(op.contour_canvas.figure.doe_hover["Z"], Z2)


def test_only_the_newest_grid_is_drawn(win, app):
    """Two quick combo changes: the older request's result is dropped, the chart shows the newest."""
    ap, _ = fit_and_optimize(win, app)
    win.go_to(4)
    n = ap.y_combo.count()
    assert n >= 3
    ap.y_combo.setCurrentIndex(1)
    ap.y_combo.setCurrentIndex(2)
    ap.wait_charts()
    fx, fy = ap.x_combo.currentText(), ap.y_combo.currentText()
    assert fx != fy
    assert ap.contour_canvas.figure.axes[0].get_ylabel().startswith(win.project.label(fy).split(" (")[0])


# --- Pareto hover and label placement -----------------------------------------------------------
LONG = "Reaktör İç Sıcaklığı Ölçüm Noktası Üst Bölge"


def _pareto_canvas(app, crit=2.2):
    rows = [[LONG, 5.1, 0.001], ["Time", 2.25, 0.04], ["Catalyst", 2.0, 0.3], [f"{LONG}*Time", 0.4, 0.7]]
    c = charts.ChartCanvas(None, 5, 3.6, surface="card")
    c.resize(500, 360)
    c.plot(charts.pareto, rows, crit, "Yield")
    c.draw()
    return c, rows


def test_pareto_bar_tip_carries_the_full_term_name(app):
    c, rows = _pareto_canvas(app)
    ax = c.figure.axes[0]
    ticks = [t.get_text() for t in ax.get_yticklabels()]
    assert ticks[0] != LONG and len(ticks[0]) <= charts.PARETO_TICK_CHARS          # the tick is shortened ...
    tip = c.bar_tip_at(0.5, 0.0)                                                    # ... the hover is not
    assert LONG in tip and "5.10" in tip and "0.0010" in tip
    assert c.bar_tip_at(0.5, 1.0).startswith("Time")
    assert c.bar_tip_at(0.5, -3.0) == "" and c.bar_tip_at(float("nan"), 0.0) == ""
    # the mouse path: moving over the first bar sets the widget tooltip, leaving clears it
    px, py = ax.transData.transform((0.5, 0.0))
    from matplotlib.backend_bases import MouseEvent

    c._on_motion(MouseEvent("motion_notify_event", c, px, py))
    assert LONG in c.toolTip()
    c._on_leave(None)
    assert c.toolTip() == ""


def test_pareto_value_labels_stay_off_the_critical_line(app):
    c, rows = _pareto_canvas(app, crit=2.2)
    ax = c.figure.axes[0]
    r = c.figure.canvas.get_renderer()
    line_x = ax.transData.transform((2.2, 0))[0]
    labels = [t for t in ax.texts if t.get_text() not in ("",)]
    assert labels
    for t in labels:
        box = t.get_window_extent(r)
        assert not (box.x0 - 1 <= line_x <= box.x1 + 1), (t.get_text(), box.x0, box.x1, line_x)
    # the 2.25 bar ends just right of the line: its label does not start on the line either
    assert any(t.get_text() == "2.25" for t in labels)


def test_pareto_fixture_has_a_label_that_would_span_the_line():
    """The Catalyst bar (|t| = 2.0) is the one whose label the rule must move; without the rule the test
    above fails (proved by switching the rule off)."""
    # a label of a bar that ends just left of the line would span it: 2.0 + 0.015 * top < 2.2 < + 0.11 * top
    top, v, crit = 5.1, 2.0, 2.2
    start = v + top * 0.015
    assert start < crit < start + top * charts.PARETO_LABEL_W


def test_canvas_edge_beyond_the_agg_buffer_is_painted_in_the_figure_colour(app):
    """The Agg buffer is the figure size truncated to whole px: the widget's last column must not keep
    the pixels of an earlier layout (the stale 1 px sliver of shot 31)."""
    c, rows = _pareto_canvas(app)
    c.resize(506, 360)
    c.figure.set_size_inches(505.6 / c.figure.dpi, 360 / c.figure.dpi)   # a fractional width: buffer is 505 px
    c.draw()
    assert c.buffer_rgba().shape[1] == 505
    img = c.grab().toImage()
    face = c.figure.get_facecolor()
    want = (round(face[0] * 255), round(face[1] * 255), round(face[2] * 255))
    for y in range(0, img.height(), 20):
        px = img.pixelColor(505, y)
        assert (px.red(), px.green(), px.blue()) == want, (y, px.getRgb(), want)


# --- Çalışma tablosu: a card, still model/view --------------------------------------------------
def test_worksheet_is_a_card_with_a_header_row_and_no_row_widgets(win, app):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    settle(app, 8)
    assert isinstance(ws.table, QTableView)
    assert ws.table_card.property("card") == "true" and ws.table_card.property("stage") == "runs"
    assert ws.table.parentWidget() is ws.table_card
    assert str(len(win.project.worksheet)) in ws.counts_label.text()
    # no widget lives in a cell: the delegate paints, the viewport holds no children
    assert [w for w in ws.table.viewport().findChildren(QWidget)] == []
    for r in range(min(5, ws.model.rowCount())):
        for c in range(ws.model.columnCount()):
            assert ws.table.indexWidget(ws.model.index(r, c)) is None


# --- Proje Panosu: the preview section ----------------------------------------------------------
def test_preview_section_only_with_data_and_equal_to_the_engine(win, app):
    win.go_to(0)
    sp = win.page(StartPage)
    settle(app, 8)
    # the example has a worksheet but no fit yet: the rows show, the chart and the optimum say why not
    assert sp.preview_section.isVisibleTo(sp)
    assert sp.preview_canvas is None
    sp.show_mode("optimum")     # the optimum is one segment of the analysis section now
    settle(app, 2)
    assert sp.preview_opt_note.isVisibleTo(sp)
    assert len(sp.preview_rows()) == theme.DASH["preview_rows"]
    ap, op = fit_and_optimize(win, app)
    win.go_to(0)
    sp.wait_preview()
    settle(app, 8)
    assert sp.preview_section.isVisibleTo(sp)
    rows = sp.preview_rows()
    assert 0 < len(rows) <= theme.DASH["preview_rows"]
    ws = win.project.worksheet
    first = win.project.factor_names[0]
    assert [float(r[first]) for r in rows] == [float(r[first]) for r in ws[:len(rows)]]
    res = win.opt_result
    sp.show_mode("optimum")
    settle(app, 2)
    assert f"{res['desirability']:.2f}" in sp.preview_opt_text()
    assert f"{res['desirability_01']:.2f}" in sp.preview_opt_text()
    first_resp = next(iter(win.fits))
    sp.show_mode("contour")
    settle(app, 2)
    assert first_resp in sp.preview_chart_title()
    assert sp.preview_canvas.figure.doe_hover is not None   # the contour of the first fitted response


def test_preview_section_hides_again_for_a_new_project(win, app):
    ap, op = fit_and_optimize(win, app)
    win.go_to(0)
    sp = win.page(StartPage)
    sp.wait_preview()
    assert sp.preview_section.isVisibleTo(sp)
    assert win.new_project()
    win.go_to(0)
    settle(app, 8)
    assert not win.project.worksheet and win.fits is None
    assert not sp.preview_section.isVisibleTo(sp)


@pytest.mark.parametrize("theme_name", list(theme.NAMES))
@pytest.mark.parametrize("width", [1024, 1400])
def test_preview_headers_fit_their_sections_or_end_with_an_ellipsis(win, app, theme_name, width):
    win.set_theme_choice(theme_name)
    win.resize(width, 700)
    fit_and_optimize(win, app)
    win.go_to(0)
    sp = win.page(StartPage)
    sp.wait_preview()
    settle(app, 20)
    t = sp.preview_table
    hh = t.horizontalHeader()
    bold = hh.font()
    bold.setWeight(QFont.DemiBold)                          # the style sheet's header weight (600)
    fm = QFontMetrics(bold)
    tb = theme.TABLE                                        # the one token behind the QSS padding and the elision
    assert f"padding: {tb['header_pad_y']}px {tb['header_pad_x']}px" in theme.stylesheet(theme_name)
    inner = lambda j: hh.sectionSize(j) - theme.header_inset()  # noqa: E731
    full = [DASH_PREVIEW_HEAD_RUN_TIP] +[win.project.label(n) for n in win.project.factor_names + win.project.response_names]
    assert t.columnCount() == len(full)
    for j in range(t.columnCount()):
        it = t.horizontalHeaderItem(j)
        assert it.toolTip() == full[j]                       # the full name stays reachable
        assert fm.horizontalAdvance(it.text()) <= inner(j), (it.text(), inner(j))
        short = sp._header_names[j]
        if it.text() != short:
            assert it.text().endswith("…") and short.startswith(it.text()[:-1]), (it.text(), short)
    # a header too long for its section really is elided (not silently clipped)
    win.project.factors[0]["name"] = "Çok uzun bir faktör adı " * 3
    sp._fill_preview_sheet(win.project)
    settle(app, 8)
    it = t.horizontalHeaderItem(1)
    assert it.text().endswith("…") and fm.horizontalAdvance(it.text()) <= inner(1)


def test_preview_chart_of_an_earlier_project_is_hidden_without_two_continuous_factors(win, app):
    fit_and_optimize(win, app)
    win.go_to(0)
    sp = win.page(StartPage)
    sp.wait_preview()
    assert sp.preview_canvas is not None and sp.preview_canvas.isVisibleTo(sp)
    for f in win.project.factors[1:]:
        f["kind"] = "categorical"
    sp.update_preview()
    assert not sp.preview_canvas.isVisibleTo(sp)
    assert sp.preview_chart_note.isVisibleTo(sp)


def test_preview_chart_failure_shows_a_generic_text(win, app, monkeypatch):
    fit_and_optimize(win, app)
    win.go_to(0)
    sp = win.page(StartPage)
    sp.wait_preview()
    monkeypatch.setattr(engine, "contour_grid", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    sp._chart_key = None
    sp.update_preview()
    sp.wait_preview()
    settle(app, 8)
    from doe_gui.texts import NEED_TWO_FACTORS, PREVIEW_CHART_FAILED

    assert sp.preview_chart_note.text() == PREVIEW_CHART_FAILED != NEED_TWO_FACTORS
    assert not sp.preview_canvas.isVisibleTo(sp)


def test_preview_cache_key_keeps_the_fits_alive(win, app):
    """The key holds the objects (identity compared), never id() values that can be reused after a free."""
    fit_and_optimize(win, app)
    win.go_to(0)
    sp = win.page(StartPage)
    sp.wait_preview()
    assert sp._chart_key[0] is win.fits and sp._chart_key[1] is win.opt_result


def test_status_text_is_complete_in_the_tooltip_when_narrow(win, app):
    win.resize(1024, 700)
    fit_and_optimize(win, app)
    res = win.opt_result
    shown = OPT_STATUS_DONE.format(f"{res['desirability']:.2f}", f"{res['desirability_01']:.2f}")
    assert win.status_label.text() == shown and win.status_label.toolTip() == shown


# --- the wizard, 1024x700, every theme ----------------------------------------------------------
def _unclipped_labels(root):
    """Visible single-line labels whose text is wider than the label (clipped), and wrapped labels whose
    text needs more height than they have."""
    bad = []
    for lab in root.findChildren(QLabel):
        if not lab.isVisibleTo(root) or not lab.text() or lab.pixmap() is not None and not lab.text():
            continue
        fm = lab.fontMetrics()
        if lab.wordWrap():
            need = fm.boundingRect(0, 0, max(lab.width(), 1), 10000, int(lab.alignment()) | 0x1000, lab.text()).height()
            if need > lab.height() + 2:
                bad.append((lab.text()[:40], need, lab.height()))
        elif fm.horizontalAdvance(lab.text()) > lab.width() + 2:
            bad.append((lab.text()[:40], fm.horizontalAdvance(lab.text()), lab.width()))
    return bad


def test_wizard_stage_icon_follows_the_token(win, app, monkeypatch):
    """The stage-header icon is drawn at ``theme.DASH['stage_icon']`` (28 px), never a literal size."""
    from doe_gui import theme as _theme
    assert _theme.DASH["stage_icon"] == 28   # the size the header was designed and screenshotted at
    wiz = win.open_wizard()
    for step in range(5):
        wiz.go_step(step)
        win.tasks.wait(120)
        size = wiz.stage_icon.pixmap().deviceIndependentSize()
        assert (size.width(), size.height()) == (28, 28), step
    monkeypatch.setitem(_theme.DASH, "stage_icon", 40)   # the icon follows a token change
    wiz.go_step(0)
    size = wiz.stage_icon.pixmap().deviceIndependentSize()
    assert (size.width(), size.height()) == (40, 40)


@pytest.mark.parametrize("theme_name", list(theme.NAMES))
def test_wizard_card_language_at_1024x700(win, app, theme_name):
    win.set_theme_choice(theme_name)
    wiz = win.open_wizard()
    wiz.resize(1024, 700)
    for step in range(5):
        wiz.go_step(step)
        win.tasks.wait(120)
        settle(app, 10)
        assert wiz.stage_header.property("card") == "true" and wiz.stage_header.property("stage") == "plan"
        assert wiz.stage_title.text() and wiz.stage_caption.text()
        assert wiz.stage_counter.text() == f"Adım {step + 1} / 5"
        assert wiz.width() <= 1024 + 2, (step, wiz.width())   # no content forces the dialog wider
        assert not _unclipped_labels(wiz), (step, _unclipped_labels(wiz))
        for lab in wiz.findChildren(QLabel):                    # nothing sticks out of the dialog
            if lab.isVisibleTo(wiz) and lab.text():
                assert lab.mapTo(wiz, QPoint(lab.width(), 0)).x() <= wiz.width() + 1, (step, lab.text()[:40])
        # every step's content and the button row stay inside the 1024 x 700 dialog
        for b in (wiz.back_btn, wiz.next_btn, wiz.finish_btn, wiz.close_btn):
            assert QRect(b.mapTo(wiz, QPoint(0, 0)), b.size()).bottom() <= wiz.height()
            assert QRect(b.mapTo(wiz, QPoint(0, 0)), b.size()).right() <= wiz.width()
    wiz.skip_confirm = True
    wiz.reject()


def test_wizard_result_is_unchanged_by_the_restyle(win, app):
    """Bitir still builds the same design (one undo step): the wizard's logic did not move."""
    n_before = len(win.project.worksheet)
    wiz = win.open_wizard()
    wiz.go_step(3)
    assert win.tasks.wait(120)
    assert wiz.finish() and win.tasks.wait(120)
    assert len(win.project.worksheet) > 0 and n_before > 0
    assert win.undo_stack[-1][0] == "Tasarım sihirbazı"
