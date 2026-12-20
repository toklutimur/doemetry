# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Every GUI chart shows the engine's numbers, read off the matplotlib artists (never the inputs).

Each expected value is built independently of the code under test: R2 from observed / predicted, the
coefficient CI from ``scipy.stats.t``, the normal-probability points from ``scipy.stats.norm.ppf`` of
the Blom positions, the observed-vs-predicted points from the worksheet and ``model.predict``, the
Pareto widths from coef / se, the contour nodes from ``model.predict`` at the coded node. Both a
quantitative and a qualitative-factor project are used. The second half is about the display of
undefined statistics (a constant response gives NaN R2 / Q2 / F / t / p): "-" or an empty state, never
"nan", a 0.00 or a crash, and about the summary-of-fit bar that is clipped to its axis.
"""

from __future__ import annotations

import math
import os
import re
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from matplotlib.colors import to_hex  # noqa: E402
from matplotlib.container import ErrorbarContainer  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from PySide6.QtCore import QSettings  # noqa: E402
from scipy import stats  # noqa: E402

from doe_gui import charts, engine, report, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.gauge import NO_VALUE as GAUGE_NO_VALUE, Gauge  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402
from doe_gui.project import Project  # noqa: E402

BAD_TEXT = re.compile(r"\bnan\b|\binf\b|\bnone\b|\bnull\b", re.IGNORECASE)


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


def settle(app, n=8):
    for _ in range(n):
        app.processEvents()


def quantitative_project(constant: str | None = None) -> Project:
    """The 3-factor example with a quadratic model; ``constant`` makes that response constant."""
    p = engine.example_project()
    p.fit["model"] = "quadratic"
    if constant:
        for r in p.worksheet:
            r[constant] = 5.0
    return p


def qualitative_project(constant: bool = False) -> Project:
    """Two continuous factors and one qualitative factor of 3 levels, 42 runs, a known response
    (quadratic in A, B plus a level effect and a level x A interaction, small noise)."""
    rng = np.random.default_rng(11)
    p = Project()
    p.name = "qual"
    p.factors = [{"name": "A", "unit": "", "kind": "continuous", "low": 0.0, "high": 10.0},
                 {"name": "B", "unit": "", "kind": "continuous", "low": 0.0, "high": 10.0},
                 {"name": "K", "unit": "", "kind": "categorical", "levels": ["x", "y", "z"]}]
    p.responses = [{"name": "Y", "unit": ""}]
    levels = {"x": 0.0, "y": 1.5, "z": -1.0}
    pts = [(a, b, k) for a in (0.0, 5.0, 10.0) for b in (0.0, 5.0, 10.0) for k in levels]
    pts += [(float(rng.uniform(0, 10)), float(rng.uniform(0, 10)), k) for k in ("x", "y", "z") * 3]
    pts += [(5.0, 5.0, k) for k in ("x", "y", "z") * 2]   # replicates: validity and reproducibility are defined
    rows = []
    for i, (a, b, k) in enumerate(pts, 1):
        y = 10 + 2 * a + 3 * b - 0.15 * a * b + 0.08 * a * a + levels[k] + 0.2 * a * (k == "y") + rng.normal(0, 0.3)
        rows.append({"run_order": i, "std_order": i, "run_type": "x", "A": a, "B": b, "K": k,
                     "Y": 5.0 if constant else round(float(y), 4)})
    p.worksheet = rows
    p.fit.update(model="quadratic", refine=False)   # the full model: every term the checks below expect
    return p


def analyse(win, app, project, size=(1400, 900), optimize=False) -> AnalysisPage:
    win.set_project(project, None)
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
    ap.wait_charts()
    settle(app)
    return ap


@pytest.fixture(params=["quantitative", "qualitative"])
def case(request, win, app):
    """(analysis page, project, response name) of a fitted project, once per kind of factor."""
    p = quantitative_project() if request.param == "quantitative" else qualitative_project()
    ap = analyse(win, app, p)
    if request.param == "quantitative":
        ap.resp_combo.setCurrentText("Impurity")   # has terms on both sides of the significance line
        settle(app)
    return ap, p, ap.resp_combo.currentText(), request.param


def all_text(fig) -> list[str]:
    out = [t.get_text() for t in fig.findobj(lambda a: hasattr(a, "get_text") and hasattr(a, "get_position"))]
    return [t for t in out if t]


def table_text(table) -> list[str]:
    return [table.item(r, c).text() for r in range(table.rowCount()) for c in range(table.columnCount())
            if table.item(r, c) is not None]


# --- summary of fit ---------------------------------------------------------------------------------
def test_summary_of_fit_bars_and_labels_are_the_fits_numbers(win, app, case):
    ap, p, name, kind = case
    fits = win.fits
    ax = ap.sof_canvas.figure.axes[0]
    keys = ["R2", "Q2", "model_validity", "reproducibility"]
    expected = [fits[n].model.summary[k] for k in keys for n in fits]
    assert not any(math.isnan(v) for v in expected)
    heights = [b.get_height() for b in ax.patches]
    assert heights == pytest.approx(expected, abs=1e-12)
    assert [t.get_text() for t in ax.texts] == [f"{v:.2f}" for v in expected]
    # R2 again, independently: 1 - SSE / SST from the observed and the predicted values
    for i, (n, fr) in enumerate(fits.items()):
        obs, pred = np.asarray(fr.observed), np.asarray(fr.predicted)
        r2 = 1 - np.sum((obs - pred) ** 2) / np.sum((obs - obs.mean()) ** 2)
        assert heights[i] == pytest.approx(r2, abs=1e-9)


def _fits(**summary):
    base = {"R2": 0.9, "Q2": 0.8, "model_validity": 0.5, "reproducibility": 0.7}
    return {"Y": SimpleNamespace(model=SimpleNamespace(summary={**base, **summary}))}


def _sof(fits):
    fig = Figure(figsize=(6.4, 3.6), layout="constrained")
    fig.doe_theme = "vivid"
    charts.summary_of_fit(fig, fits)
    return fig, fig.axes[0]


def test_a_negative_q2_below_the_floor_prints_the_true_value_with_a_clip_marker():
    fig, ax = _sof(_fits(Q2=-0.8))
    assert [b.get_height() for b in ax.patches] == pytest.approx([0.9, -0.2, 0.5, 0.7])   # the bar stays clipped
    texts = [t.get_text() for t in ax.texts]
    assert texts[1] == "-0.80▼"   # the true value, marked as clipped; never "-0.20"
    assert texts[0] == "0.90" and "▼" not in texts[0] + texts[2] + texts[3]
    assert ax.get_ylim()[0] == pytest.approx(-0.2)   # the axis makes room for the clipped bar


def test_a_negative_q2_inside_the_axis_is_not_marked():
    fig, ax = _sof(_fits(Q2=-0.15))
    assert [t.get_text() for t in ax.texts][1] == "-0.15"
    assert ax.patches[1].get_height() == pytest.approx(-0.15)
    assert ax.get_ylim()[0] == pytest.approx(-0.2)


def test_a_missing_statistic_has_no_bar_and_a_dash_never_zero():
    for missing in (float("nan"), None, float("inf")):
        fig, ax = _sof(_fits(reproducibility=missing))
        assert len(ax.patches) == 3   # no bar for it
        texts = [t.get_text() for t in ax.texts]
        assert texts[3] == charts.NO_VALUE == "–"
        assert "0.00" not in texts
        assert ax.get_ylim()[0] == 0   # a missing value does not open the negative range
        lo, hi = ax.get_xlim()
        assert lo < ax.texts[3].get_position()[0] < hi   # the dash of the last slot is inside the axes
    assert GAUGE_NO_VALUE == charts.NO_VALUE


def test_a_series_with_no_bar_at_all_keeps_its_legend_entry():
    fig, ax = _sof(_fits(R2=float("nan"), Q2=float("nan"), model_validity=float("nan"), reproducibility=float("nan")))
    assert len(ax.patches) == 0
    assert [t.get_text() for t in fig.legends[0].get_texts()][0] == "R2"
    assert len(fig.legends[0].get_texts()) == 4


# --- coefficients ---------------------------------------------------------------------------------------
def _coef_axes(ap, name):
    fr = ap.main.fits[name]
    ax = ap.coef_canvas.figure.axes[0]
    rows = [c for c in engine.coefficient_entries(fr.model) if c["term"] != "1"]
    return fr, ax, rows


def _half_widths(ax) -> tuple[list[float], list[float]]:
    """(lower, upper) error-bar arm lengths per bar, read from the drawn segments."""
    err = [c for c in ax.containers if isinstance(c, ErrorbarContainer)][0]
    segs = err.lines[2][0].get_segments()
    return ([b.get_height() - s[0][1] for b, s in zip(ax.patches, segs)],
            [s[1][1] - b.get_height() for b, s in zip(ax.patches, segs)])


def test_coefficient_bars_are_the_coefficients_and_the_error_bars_the_ci(win, app, case):
    ap, p, name, kind = case
    fr, ax, rows = _coef_axes(ap, name)
    assert len(ax.patches) == len(rows)
    heights = [b.get_height() for b in ax.patches]
    assert heights == pytest.approx([c["coef"] for c in rows], abs=1e-12)
    lower, upper = _half_widths(ax)
    # symmetric CI: the same arm below and above the bar (a t interval is coef +- t * se)
    assert lower == pytest.approx(upper, abs=1e-9)
    df = fr.model.summary["df_residual"]
    t975 = stats.t.ppf(0.975, df)
    for c, up, lo in zip(rows, upper, lower):
        assert c["ci_high"] - c["coef"] == pytest.approx(c["coef"] - c["ci_low"], abs=1e-9)
        assert up == pytest.approx(c["ci_high"] - c["coef"], abs=1e-9)
        assert lo == pytest.approx(c["coef"] - c["ci_low"], abs=1e-9)
        assert up == pytest.approx(t975 * c["se"], rel=1e-6, abs=1e-12)   # the engine's CI is the textbook one


def test_coefficient_colour_follows_the_ci_excluding_zero_and_p(win, app, case):
    ap, p, name, kind = case
    fr, ax, rows = _coef_axes(ap, name)
    st = charts._st(ap.coef_canvas.figure)
    seen = set()
    for bar, c in zip(ax.patches, rows):
        excludes = c["ci_low"] > 0 or c["ci_high"] < 0
        assert excludes == (c["p"] < 0.05)   # the two readings of "significant" agree
        want = st["point"] if excludes else st["insignificant"]
        assert to_hex(bar.get_facecolor()) == to_hex(want)
        seen.add(excludes)
    assert seen == {True, False}, "the project must show both colours for the test to mean something"


def test_the_reference_level_is_a_bar_and_the_effects_of_a_factor_sum_to_zero(win, app):
    ap = analyse(win, app, qualitative_project())
    fr, ax, rows = _coef_axes(ap, "Y")
    refs = [i for i, c in enumerate(rows) if c.get("reference")]
    assert len(refs) == 1
    ticks = [t.get_text() for t in ax.get_xticklabels()]
    assert charts.REF_TICK in ticks[refs[0]] and sum(charts.REF_TICK in t for t in ticks) == 1
    levels = [b.get_height() for i, b in enumerate(ax.patches) if re.fullmatch(r"K\[.\]", rows[i]["term"])
              or rows[i].get("reference")]
    assert len(levels) == 3
    assert sum(levels) == pytest.approx(0.0, abs=1e-9)   # sum-to-zero coding: the reference is minus the others


def test_a_constant_responses_coefficients_are_never_drawn_significant(win, app):
    """Its p is undefined; the CI of rounding noise may still miss 0 and must not colour a bar."""
    p = quantitative_project(constant="Yield")
    ap = analyse(win, app, p)
    ap.resp_combo.setCurrentText("Yield")
    settle(app)
    fr, ax, rows = _coef_axes(ap, "Yield")
    st = charts._st(ap.coef_canvas.figure)
    assert all(math.isnan(c["p"]) for c in rows)
    assert {to_hex(b.get_facecolor()) for b in ax.patches} == {to_hex(st["insignificant"])}
    fake = {"ci_low": 1e-16, "ci_high": 3e-16, "p": float("nan")}
    assert charts._significant(fake) is False
    assert charts._significant({**fake, "p": 0.01}) is True


# --- observed vs predicted -----------------------------------------------------------------------------
def test_observed_vs_predicted_points_are_the_worksheet_and_the_model_prediction(win, app, case):
    ap, p, name, kind = case
    fr = win.fits[name]
    ax = ap.obs_canvas.figure.axes[0]
    pts = ax.collections[0].get_offsets()
    rows = p.included_rows()
    y = np.array([r[name] for r in rows], dtype=float)
    pred = fr.model.predict(engine.coded_worksheet(p))
    assert fr.run_order == [r["run_order"] for r in rows]
    np.testing.assert_allclose(pts[:, 0], pred, atol=1e-9)   # x = predicted
    np.testing.assert_allclose(pts[:, 1], y, atol=1e-12)     # y = observed
    ref = ax.lines[0]
    np.testing.assert_allclose(ref.get_xdata(), ref.get_ydata())   # the y = x line
    r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
    assert f"R2 = {r2:.3f}" in ax.get_title()
    assert f"N = {len(y)}" in ax.get_title()


# --- normal probability plot ------------------------------------------------------------------------------
def test_normal_plot_points_are_blom_quantiles_against_sorted_standardised_residuals(win, app, case):
    ap, p, name, kind = case
    fr = win.fits[name]
    ax = ap.npp_canvas.figure.axes[0]
    pts = ax.collections[0].get_offsets()
    rows = p.included_rows()
    y = np.array([r[name] for r in rows], dtype=float)
    res = y - fr.model.predict(engine.coded_worksheet(p))
    n = len(res)
    s = math.sqrt(np.sum(res ** 2) / fr.model.summary["df_residual"])
    assert s == pytest.approx(fr.model.s_residual, rel=1e-9)
    i = np.arange(1, n + 1)
    blom = stats.norm.ppf((i - 3 / 8) / (n + 1 / 4))
    assert len(pts) == n
    np.testing.assert_allclose(pts[:, 0], np.sort(res / s), atol=1e-9)
    np.testing.assert_allclose(pts[:, 1], blom, atol=1e-12)
    assert np.all(np.diff(pts[:, 1]) > 0)


# --- Pareto -------------------------------------------------------------------------------------------------
def test_pareto_widths_are_abs_t_and_the_line_is_the_critical_t(win, app, case):
    ap, p, name, kind = case
    fr = win.fits[name]
    ax = ap.pareto_canvas.figure.axes[0]
    entries = [c for c in engine.coefficient_entries(fr.model) if c["term"] != "1"]
    abs_t = sorted((abs(c["coef"] / c["se"]) for c in entries), reverse=True)
    widths = [b.get_width() for b in ax.patches]
    assert widths == pytest.approx(abs_t[:charts.PARETO_MAX], rel=1e-6, abs=1e-9)
    assert widths == sorted(widths, reverse=True)
    crit = stats.t.ppf(0.975, fr.model.summary["df_residual"])
    dashed = [ln for ln in ax.lines if ln.get_linestyle() == "--"]
    assert len(dashed) == 1 and dashed[0].get_xdata()[0] == pytest.approx(crit, rel=1e-9)
    # colour: a bar reaching the line is the accent colour, the others the muted one
    st = charts._st(ap.pareto_canvas.figure)
    for b in ax.patches:
        assert to_hex(b.get_facecolor()) == to_hex(st["point"] if b.get_width() >= crit else st["insignificant"])
    assert {b.get_width() >= crit for b in ax.patches} == {True, False}


# --- contour hover ---------------------------------------------------------------------------------------
def _held_coded(win, p, ap):
    return engine.held_point(p, win.opt_result)


def _contour_case(win, app, kind):
    p = quantitative_project() if kind == "quantitative" else qualitative_project()
    ap = analyse(win, app, p)
    name = ap.resp_combo.currentText()
    fx, fy = ap.x_combo.currentText(), ap.y_combo.currentText()
    return ap, p, name, fx, fy


@pytest.mark.parametrize("kind", ["quantitative", "qualitative"])
def test_contour_hover_is_the_model_prediction_at_the_nodes_of_a_quadratic_model(win, app, kind):
    ap, p, name, fx, fy = _contour_case(win, app, kind)
    model = win.fits[name].model
    canvas = ap.contour_canvas
    spec = canvas.figure.doe_hover
    X, Y = spec["X"], spec["Y"]
    n = X.shape[0]
    g = np.linspace(-1, 1, n)   # the coded node positions, built here, not read from the chart
    fs = engine.factor_set(p)
    ix, iy = fs.index(fx), fs.index(fy)
    base = _held_coded(win, p, ap)
    rng = np.random.default_rng(3)
    nodes = [(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1), (n // 2, n // 2)] + \
            [tuple(rng.integers(0, n, 2)) for _ in range(25)]
    for i, j in nodes:
        x = base.copy()
        x[ix], x[iy] = g[j], g[i]
        want = float(model.predict(x.reshape(1, -1))[0])
        got = canvas.hover_at(X[i, j], Y[i, j])
        assert got == pytest.approx(want, abs=1e-9)
        assert charts.grid_value(X, Y, spec["Z"], X[i, j], Y[i, j]) == pytest.approx(want, abs=1e-9)


@pytest.mark.parametrize("kind", ["quantitative", "qualitative"])
def test_contour_hover_between_nodes_is_within_the_bilinear_bound_of_the_model(win, app, kind):
    """Between nodes the read-out is the bilinear interpolation of the drawn grid. For a quadratic
    model its error is at most h_x^2/8 |f_xx| + h_y^2/8 |f_yy| (the textbook bound, f_xx and f_yy
    constant for a quadratic: measured here by central differences of ``model.predict``)."""
    ap, p, name, fx, fy = _contour_case(win, app, kind)
    model = win.fits[name].model
    canvas = ap.contour_canvas
    spec = canvas.figure.doe_hover
    X, Y = spec["X"], spec["Y"]
    n = X.shape[0]
    g = np.linspace(-1, 1, n)
    fs = engine.factor_set(p)
    ix, iy = fs.index(fx), fs.index(fy)
    base = _held_coded(win, p, ap)

    def f(a, b):
        x = base.copy()
        x[ix], x[iy] = a, b
        return float(model.predict(x.reshape(1, -1))[0])

    d = 0.1
    fxx = max(abs(f(a - d, b) - 2 * f(a, b) + f(a + d, b)) / d ** 2 for a in (-0.5, 0.0, 0.5) for b in (-0.5, 0.0, 0.5))
    fyy = max(abs(f(a, b - d) - 2 * f(a, b) + f(a, b + d)) / d ** 2 for a in (-0.5, 0.0, 0.5) for b in (-0.5, 0.0, 0.5))
    h = g[1] - g[0]
    bound = h * h / 8 * (fxx + fyy)
    assert bound > 0
    lo_x, hi_x = X[0, 0], X[0, -1]
    lo_y, hi_y = Y[0, 0], Y[-1, 0]
    rng = np.random.default_rng(5)
    worst = 0.0
    for _ in range(60):
        a, b = rng.uniform(-1, 1, 2)
        nx = lo_x + (a + 1) / 2 * (hi_x - lo_x)
        ny = lo_y + (b + 1) / 2 * (hi_y - lo_y)
        got = canvas.hover_at(nx, ny)
        worst = max(worst, abs(got - f(a, b)))
    assert worst <= bound * (1 + 1e-6) + 1e-9, (worst, bound)


# --- a constant response: undefined statistics read "-", never "nan" / 0.00 / a crash ----------------------------
@pytest.fixture(params=["quantitative", "qualitative"])
def constant(request, win, app):
    p = quantitative_project(constant="Yield") if request.param == "quantitative" else qualitative_project(constant=True)
    ap = analyse(win, app, p)
    name = "Yield" if request.param == "quantitative" else "Y"
    ap.resp_combo.setCurrentText(name)
    settle(app)
    ap.wait_charts()
    settle(app)
    return ap, p, name


def test_constant_response_tables_show_dashes_never_nan(win, app, constant):
    ap, p, name = constant
    fr = win.fits[name]
    s = fr.model.summary
    assert all(math.isnan(s[k]) for k in ("R2", "R2adj", "Q2", "model_validity", "reproducibility"))   # the D2 premise
    for t in (ap.summary_table, ap.anova_table, ap.coef_table, ap.refine_table):
        texts = table_text(t)
        assert texts and not [x for x in texts if BAD_TEXT.search(x)], texts
    row = [ap.summary_table.item(r, 0).text() for r in range(ap.summary_table.rowCount())].index(name)
    assert [ap.summary_table.item(row, c).text() for c in range(1, 6)] == ["-"] * 5   # R2 R2adj Q2 validity repro
    p_col = [ap.coef_table.item(r, 5).text() for r in range(ap.coef_table.rowCount())
             if not ap.coef_table.item(r, 0).text().endswith(engine.REFERENCE_SUFFIX)]   # see the xfail below
    assert p_col and set(p_col) == {"-"}
    assert "R2 = -, Q2 = -" in ap.status_label.text()
    assert "nan" not in ap.status_label.text().lower()


def test_constant_response_status_bar_shows_a_dash_for_r2(win, app):
    p = quantitative_project(constant="Yield")   # the first response is the status bar's
    analyse(win, app, p)
    text = win.status_fit.text()
    assert not BAD_TEXT.search(text)
    assert text.count("-") >= 2 and "0.00" not in text and "0" not in text.replace("Yield", "")


def test_constant_response_charts_show_no_nan_and_no_invented_bar(win, app, constant):
    ap, p, name = constant
    for canvas in (ap.sof_canvas, ap.coef_canvas, ap.obs_canvas, ap.npp_canvas, ap.pareto_canvas, ap.contour_canvas):
        bad = [t for t in all_text(canvas.figure) if BAD_TEXT.search(t)]
        assert not bad, (canvas, bad)
    # summary of fit: the constant response has no R2 / Q2 / validity / reproducibility bar and reads a dash
    ax = ap.sof_canvas.figure.axes[0]
    names = list(win.fits)
    texts = [t.get_text() for t in ax.texts]
    i = names.index(name)
    for k in range(4):
        assert texts[k * len(names) + i] == "–"
    assert len(ax.patches) == 4 * (len(names) - 1)
    # Pareto: t is undefined, no bar has width, the labels are dashes
    pax = ap.pareto_canvas.figure.axes[0]
    rows = engine.pareto_rows(win.fits[name].model)["rows"]
    own = [(r, b) for r, b in zip(rows, pax.patches) if not r[0].endswith(engine.REFERENCE_SUFFIX)]
    assert own and all(b.get_width() == 0 for _, b in own)   # (the reference-level row: the xfail below)
    assert {t.get_text() for r, t in zip(rows, pax.texts) if not r[0].endswith(engine.REFERENCE_SUFFIX)} == {"-"}
    title = ap.obs_canvas.figure.axes[0].get_title()
    assert "R2 = –" in title and "R2 = -" not in title   # en dash, like every other chart


def test_constant_response_normal_plot_draws_no_points_and_shows_the_note(win, app, constant):
    ap, p, name = constant
    ax = ap.npp_canvas.figure.axes[0]
    assert not ax.collections and not ax.lines     # no scatter, no reference line
    notes = [t.get_text() for t in ax.texts]
    assert notes == [charts.tr("Yanıt sabit: artıklar yalnızca yuvarlama gürültüsü, grafik çizilmedi")]


def test_a_varying_response_keeps_its_normal_plot_points(win, app):
    ap = analyse(win, app, quantitative_project())
    ax = ap.npp_canvas.figure.axes[0]
    assert len(ax.collections[0].get_offsets()) == len(win.fits[ap.resp_combo.currentText()].run_order)
    assert ax.lines and charts.tr("Yanıt sabit: artıklar yalnızca yuvarlama gürültüsü, grafik çizilmedi") not in [t.get_text() for t in ax.texts]


def test_constant_response_reference_level_row_is_undefined_too(win):
    fr = engine.fit_all(qualitative_project(constant=True))["Y"]
    refs = [c for c in engine.coefficient_entries(fr.model) if c.get("reference")]
    assert refs and all(math.isnan(c["t"]) and math.isnan(c["p"]) for c in refs)


def test_the_report_of_a_constant_response_has_no_nan(win, app):
    p = quantitative_project(constant="Yield")
    analyse(win, app, p)
    html, images = report.build_report(p, win.fits, win.opt_result)
    body = re.sub(r"<[^>]*>", " ", html)
    assert not BAD_TEXT.search(body), BAD_TEXT.search(body).group(0)
    assert images


def test_a_constant_response_does_not_hide_the_other_responses_bars(win, app):
    p = quantitative_project(constant="Yield")
    ap = analyse(win, app, p)
    ax = ap.sof_canvas.figure.axes[0]
    imp = win.fits["Impurity"].model.summary
    heights = sorted(b.get_height() for b in ax.patches)
    assert heights == pytest.approx(sorted(imp[k] for k in ("R2", "Q2", "model_validity", "reproducibility")), abs=1e-12)


# --- the gauge: no optimum is an empty state, not a 0.00 reading -------------------------------------------------
def _needle_pixels(g: Gauge) -> int:
    """Pixels differing from the background along the horizontal needle of the compact gauge at 0
    (it points left from the hub), between the hub and the arc: the geometry of ``Gauge.paintEvent``."""
    t = theme.GAUGE
    w, h = g.width(), g.height()
    pad = t["compact_pad"] + t["compact_stroke"] // 2
    side = max(20, min(w - 2 * pad, 2 * (h - 2 * pad)))
    cy = pad + t["compact_stroke"] / 2 + max(0.0, (h - pad * 2 - side / 2) / 2) + side / 2
    length = side / 2 - t["compact_stroke"] * 1.3
    img = g.grab().toImage()
    bg = img.pixelColor(int(w / 2 - length * 0.6), int(cy) - 14)   # above the needle, clear of arc and texts
    xs = range(int(w / 2 - length * 0.9), int(w / 2 - t["hub"] - 4))
    return sum(1 for x in xs if img.pixelColor(x, int(cy)) != bg)


@pytest.mark.parametrize("bad", [None, float("nan"), float("inf")])
def test_gauge_without_a_value_is_a_dash_with_no_needle(app, bad):
    g = Gauge(compact=True)
    g.resize(g.sizeHint())
    g.set_value(0.0)
    zero = g.grab().toImage()
    assert g.has_value() and g.text() == "0.00"   # a real zero is still shown as one
    assert _needle_pixels(g) > 5   # ... with its needle drawn (this also proves the probe sees a needle)
    g.set_value(bad)
    assert not g.has_value() and g.text() == GAUGE_NO_VALUE
    assert "0.00" not in g.toolTip() and GAUGE_NO_VALUE in g.toolTip()
    assert g.grab().toImage() != zero   # no needle, no 0.00
    assert _needle_pixels(g) == 0
    g.set_value(0.42)
    assert g.has_value() and g.text() == "0.42" and g.value() == 0.42


def test_strip_gauge_has_the_same_empty_state(app):
    g = Gauge(strip=True)
    g.resize(g.sizeHint())
    g.set_value(0.0)
    zero = g.grab().toImage()
    g.set_value(None)
    assert g.text() == GAUGE_NO_VALUE and g.grab().toImage() != zero


def test_optimize_page_gauge_is_empty_until_there_is_an_optimum(win, app):
    ap = analyse(win, app, quantitative_project())
    op = win.page(OptimizePage)
    win.go_to(5)
    settle(app)
    assert win.opt_result is None
    op.show_result()
    assert not op.gauge.has_value() and op.gauge.text() == GAUGE_NO_VALUE
    assert op.desir_label.text() == "-"
    op.run_optimize()
    win.tasks.wait(120)
    settle(app)
    assert op.gauge.has_value() and op.gauge.value() == pytest.approx(win.opt_result["desirability_01"], abs=1e-15)
    assert op.gauge.text() == f"{win.opt_result['desirability_01']:.2f}"
    win.set_opt_result(None)
    op.show_result()
    assert not op.gauge.has_value()


def test_analysis_gauge_card_is_hidden_without_an_optimum(win, app):
    ap = analyse(win, app, quantitative_project())
    assert win.opt_result is None and not ap.gauge_card.isVisibleTo(ap)
