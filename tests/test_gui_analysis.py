# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Analiz (2.4): segmented sub-tabs, the 3D surface, the Pareto chart, the contour's hover read-out
and the desirability gauge. Values are checked against the engine's own numbers (the fit's t values
and critical t, the contour grid, the optimum's ``desirability_01``): the GUI computes nothing."""

from __future__ import annotations

import copy
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
from matplotlib.colors import to_hex  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QPushButton  # noqa: E402

from doe_gui import charts, engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.gauge import Gauge  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402
from doe_gui.texts import ANALYSIS_TABS, PARETO_OLD_MODEL  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    p = engine.example_project()
    engine.simulate_example_responses(p)
    w.set_project(p, None)
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


def settle(app, n=6):
    for _ in range(n):
        app.processEvents()


def fitted(win, app, size=(1400, 900), optimize=False):
    win.resize(*size)
    win.show()
    win.go_to(4)
    ap = win.page(AnalysisPage)
    ap.run_fit()
    win.tasks.wait(120)
    if optimize:
        win.go_to(5)
        win.page(OptimizePage).run_optimize()
        win.tasks.wait(120)
        win.go_to(4)
    settle(app)
    return ap


# --- the grid lookup behind the hover read-out ---------------------------------------------------
def _plane(n=5):
    xs, ys = np.linspace(10.0, 20.0, n), np.linspace(-1.0, 3.0, n)
    X, Y = np.meshgrid(xs, ys)
    return X, Y, 2.0 * X - 3.0 * Y + 7.0   # bilinear interpolation is exact on a plane


def test_grid_value_is_the_node_value_and_interpolates_between_nodes():
    X, Y, Z = _plane()
    for i in (0, 2, 4):
        for j in (0, 3, 4):
            assert charts.grid_value(X, Y, Z, X[i, j], Y[i, j]) == pytest.approx(Z[i, j], abs=1e-12)
    for x, y in ((11.3, 0.1), (19.99, 2.9), (15.0, 1.0)):
        assert charts.grid_value(X, Y, Z, x, y) == pytest.approx(2 * x - 3 * y + 7, abs=1e-9)
    # reversed axes (a factor whose natural scale runs downhill) give the same answer
    assert charts.grid_value(X[::-1, ::-1], Y[::-1, ::-1], Z[::-1, ::-1], 11.3, 0.1) == pytest.approx(
        2 * 11.3 - 3 * 0.1 + 7, abs=1e-9)


def test_grid_value_is_none_outside_the_grid_and_for_nan():
    X, Y, Z = _plane()
    for x, y in ((9.99, 0.0), (20.01, 0.0), (15.0, -1.01), (15.0, 3.01), (np.nan, 1.0), (1.0, np.nan), (None, 1.0)):
        assert charts.grid_value(X, Y, Z, x, y) is None
    Z2 = Z.copy()
    Z2[2, 2] = np.nan
    assert charts.grid_value(X, Y, Z2, X[2, 2], Y[2, 2]) is None


# --- sub-tabs ---------------------------------------------------------------------------------------
def test_sub_tabs_hold_every_former_content(win, app):
    ap = fitted(win, app)
    assert [ap.tabs.tab_text(i) for i in range(ap.tabs.count())] == [t for t, _ in ANALYSIS_TABS]
    assert all(isinstance(b, QPushButton) for b in ap.tabs._buttons)
    holders = {0: (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas, ap.obs_canvas), 1: (ap.anova_table,),
               2: (ap.coef_canvas, ap.coef_table), 3: (ap.sof_canvas, ap.npp_canvas, ap.summary_table, ap.refine_table)}
    for index, widgets in holders.items():
        page = ap.tabs.widget(index)
        for w in widgets:
            assert w is page or page.isAncestorOf(w), (index, w)
    assert ap.anova_table.rowCount() > 0 and ap.coef_table.rowCount() > 0 and ap.summary_table.rowCount() > 0
    assert ap.refine_table.rowCount() > 0
    ap.tabs.setCurrentIndex(2)
    assert ap.tabs.currentIndex() == 2 and ap.tabs._buttons[2].isChecked() and not ap.tabs._buttons[0].isChecked()
    ap.tabs._buttons[1].click()
    assert ap.tabs.currentIndex() == 1


@pytest.mark.parametrize("name", theme.NAMES)
def test_grid_is_one_column_at_1024x700_and_two_at_1400x900_without_squashed_charts(win, app, name):
    win.set_theme_choice(name)
    ap = fitted(win, app, (1024, 700))
    ap.tabs.setCurrentIndex(0)
    settle(app, 10)
    assert ap.grid.columns == 1
    for c in (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas, ap.obs_canvas):
        card = c.parentWidget()
        assert c.height() >= charts.CHART_MIN_PX and c.width() > 0, (c, c.size())
        assert card.rect().contains(c.geometry())
    win.resize(1400, 900)
    settle(app, 10)
    assert ap.grid.columns == 2
    for c in (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas, ap.obs_canvas):
        assert c.height() >= charts.CHART_MIN_PX and c.parentWidget().rect().contains(c.geometry())


# --- surface -----------------------------------------------------------------------------------------
def test_surface_shows_the_engines_grid_and_keeps_the_view(win, app):
    ap = fitted(win, app)
    fits, p = win.fits, win.project
    name, fx, fy = ap.resp_combo.currentText(), ap.x_combo.currentText(), ap.y_combo.currentText()
    base = {"x_coded": engine.held_point(p, None)}
    _, _, Z = engine.contour_grid(p, fits, base, name, fx, fy, n=31)
    ax = ap.surface_canvas.figure.axes[0]
    assert ax.name == "3d" and len(ax.collections) >= 1
    lo, hi = ax.get_zlim()
    assert lo <= Z.min() + 1e-9 and hi >= Z.max() - 1e-9 and hi - lo < 1.6 * (Z.max() - Z.min())
    # the plotted polygons are the grid: their highest z is the grid's maximum
    surf = ax.collections[0]
    # matplotlib has no public accessor for the 3D vertices: 3.10 keeps them in `_vec` (4 x N,
    # homogeneous), 3.11 in `_faces` (polygons x vertices x xyz)
    z = np.asarray(surf._vec)[2] if hasattr(surf, "_vec") else np.asarray(surf._faces)[..., 2]
    assert np.nanmax(z) == pytest.approx(Z.max(), abs=1e-9)
    ax.view_init(elev=11, azim=33)
    ap.surface_canvas.restyle()
    ax = ap.surface_canvas.figure.axes[0]
    assert (round(ax.elev), round(ax.azim)) == (11, 33)


def test_surface_and_contour_say_so_with_fewer_than_two_continuous_factors(win, app):
    ap = fitted(win, app)
    ap.y_combo.setCurrentIndex(ap.x_combo.currentIndex())   # the same factor on both axes
    settle(app)
    for c in (ap.surface_canvas, ap.contour_canvas):
        assert "en az iki sürekli faktör" in c.figure.axes[0].texts[0].get_text()


# --- Pareto ---------------------------------------------------------------------------------------------
def test_pareto_bars_and_critical_line_are_the_engines_numbers(win, app):
    ap = fitted(win, app)
    name = ap.resp_combo.currentText()
    pr = engine.pareto_rows(win.fits[name].model)
    ax = ap.pareto_canvas.figure.axes[0]
    widths = [b.get_width() for b in ax.patches]
    assert widths == pytest.approx([r[1] for r in pr["rows"][:charts.PARETO_MAX]], abs=1e-12)
    assert widths == sorted(widths, reverse=True)
    dashed = [ln for ln in ax.lines if ln.get_linestyle() == "--"]
    assert len(dashed) == 1 and dashed[0].get_xdata()[0] == pytest.approx(pr["t_crit"], abs=1e-12)
    assert str(round(pr["t_crit"], 2)) in ax.get_legend().get_texts()[0].get_text()
    ticks = [t.get_text() for t in ax.get_yticklabels()]
    assert len(ticks) == len(widths) and all(ticks)


def test_old_model_without_t_values_gets_a_message_not_a_crash(win, app):
    ap = fitted(win, app)
    old = copy.deepcopy(win.fits)
    for fr in old.values():
        for c in fr.model.coefficients:
            c.pop("t", None)
    win.fits = old
    ap.show_results()   # must not raise
    ax = ap.pareto_canvas.figure.axes[0]
    assert ax.texts and ax.texts[0].get_text() == PARETO_OLD_MODEL
    assert ap.contour_canvas.figure.axes   # the other charts still drew


# --- hover read-out ----------------------------------------------------------------------------------
def test_contour_hover_reads_the_grid_without_evaluating_the_model(win, app, monkeypatch):
    ap = fitted(win, app)
    canvas = ap.contour_canvas
    spec = canvas.figure.doe_hover
    X, Y, Z = spec["X"], spec["Y"], spec["Z"]
    calls = []
    for fr in win.fits.values():
        monkeypatch.setattr(type(fr.model), "predict", lambda *a, **k: calls.append(1), raising=True)
    i, j = 17, 40
    v = canvas.hover_at(X[i, j], Y[i, j])
    assert v == pytest.approx(Z[i, j], abs=1e-12)
    assert spec["note"].get_visible() and spec["marker"].get_visible()
    assert f"{Z[i, j]:.4g}" in spec["note"].get_text() and "Tahmin" in spec["note"].get_text()
    mid = canvas.hover_at((X[i, j] + X[i, j + 1]) / 2, Y[i, j])
    assert min(Z[i, j], Z[i, j + 1]) - 1e-12 <= mid <= max(Z[i, j], Z[i, j + 1]) + 1e-12
    assert canvas.hover_at(X.max() + 1.0, Y.min()) is None
    assert not spec["note"].get_visible() and not spec["marker"].get_visible()
    assert calls == []   # the model was never evaluated while hovering


def test_hover_is_the_model_prediction_at_a_node(win, app):
    ap = fitted(win, app, optimize=True)
    canvas = ap.contour_canvas
    spec = canvas.figure.doe_hover
    p, name = win.project, ap.resp_combo.currentText()
    fx, fy = ap.x_combo.currentText(), ap.y_combo.currentText()
    fs = engine.factor_set(p)
    ix, iy = fs.index(fx), fs.index(fy)
    x = np.asarray(win.opt_result["x_coded"], dtype=float).copy()
    x[ix], x[iy] = -1.0, 1.0   # the grid's corner (row = y index, column = x index)
    expected = float(win.fits[name].model.predict(x.reshape(1, -1))[0])
    got = canvas.hover_at(spec["X"][-1, 0], spec["Y"][-1, 0])
    assert got == pytest.approx(expected, abs=1e-9)


# --- gauge ------------------------------------------------------------------------------------------------
def test_gauge_shows_the_value_and_colours_by_band(app):
    g = Gauge()
    g.resize(260, 160)
    g.set_value(0.73)
    assert g.value() == 0.73 and g.shown_value() == 0.73   # offscreen: no animation, end value at once
    assert "0.73" in g.toolTip()
    low, mid, high = (g.arc_color(v) for v in (0.1, 0.5, 0.9))
    assert len({low, mid, high}) == 3
    g.set_value(None)
    assert g.value() == 0.0
    img = g.grab().toImage()
    assert img.width() == 260 and not img.isNull()


def test_gauge_needle_angle_follows_the_value(app):
    g = Gauge()
    g.resize(260, 160)
    g.set_value(0.0)
    left = g.grab().toImage()
    g.set_value(1.0)
    right = g.grab().toImage()
    g.set_value(0.5)
    mid = g.grab().toImage()
    assert left != right and left != mid and right != mid


def test_page_gauge_appears_only_with_the_optimum_and_shows_its_desirability(win, app):
    ap = fitted(win, app)
    assert not ap.gauge_card.isVisibleTo(ap)
    win.go_to(5)
    win.page(OptimizePage).run_optimize()
    win.tasks.wait(120)
    win.go_to(4)
    settle(app)
    assert ap.gauge_card.isVisibleTo(ap)
    assert ap.gauge.value() == pytest.approx(win.opt_result["desirability_01"], abs=1e-15)
    # the legend sits below the axes (figure legend): inside, it could cover the optimum star
    fig = ap.contour_canvas.figure
    assert fig.axes[0].get_legend() is None
    assert "Optimum" in [t.get_text() for lg in fig.legends for t in lg.get_texts()]


# --- theme switch ----------------------------------------------------------------------------------------
def test_theme_switch_restyles_the_new_charts(win, app):
    ap = fitted(win, app, optimize=True)
    for name in ("light", "dark", "light"):
        win.set_theme_choice(name)
        settle(app)
        t = theme.THEMES[name]
        for c in (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas):
            assert c.figure.doe_theme == name
            assert to_hex(c.figure.get_facecolor()) == t["card"]
        ax = ap.pareto_canvas.figure.axes[0]
        dashed = [ln for ln in ax.lines if ln.get_linestyle() == "--"][0]
        assert dashed.get_color() == theme.CHARTS[name]["ref"]
        assert ap.pareto_canvas.figure.axes[0].xaxis.label.get_color() == theme.CHARTS[name]["fg"]


# --- screenshots: no local path in a committed PNG ------------------------------------------------------
def _screenshots_module():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "packaging" / "screenshots.py"
    spec = importlib.util.spec_from_file_location("doe_screenshots", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_screenshot_status_bar_never_shows_a_temp_or_home_path(win, app, tmp_path):
    shots = _screenshots_module()
    win.status(f"Rapor kaydedildi: {tmp_path / 'rapor.pdf'}")   # what an export writes to the status bar
    assert shots.leaks(win)                                      # the leak is detected ...
    shots.scrub(win)
    assert win.status_label.text() == shots.STATUS_NEUTRAL       # ... and replaced by a neutral text
    assert shots.leaks(win) == []
    win.status("Başka bir leak: " + os.path.expanduser("~"))
    shots.scrub(win)
    assert shots.leaks(win) == []
