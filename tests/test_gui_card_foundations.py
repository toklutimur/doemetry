# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Widget-free foundations of the Factors/Responses card views: the commit sequence of an item table
(``grids.commit_edit``), the desirability curve (``engine.desirability_curve``) and the two charts
(``charts.desirability``, ``charts.design_space``)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("PySide6")

from matplotlib.figure import Figure  # noqa: E402

from doe.optimize import Goal  # noqa: E402
from doe_gui import charts, engine, grids, theme  # noqa: E402
from doe_gui.texts import RUN_TYPES  # noqa: E402


# --- grids.commit_edit -------------------------------------------------------------------
def _sequence(old, new, refuse=None):
    log = []
    refused, notes = grids.commit_edit(
        old, new, edit_problem=lambda o, n: log.append("check") or refuse,
        before=lambda: log.append("before"),
        apply=lambda items, renames: log.append(("apply", items, renames)) or ["note"],
        after=lambda: log.append("after"))
    return log, refused, notes


def test_commit_edit_order_renames_and_notes():
    old = [{"name": "A"}, {"name": "B"}, {"name": ""}]
    new = [{"name": "A2"}, {"name": "B"}, {"name": "C"}]
    log, refused, notes = _sequence(old, new)
    assert refused is None and notes == ["note"]
    assert log[0] == "check" and log[1] == "before" and log[-1] == "after"
    assert log[2] == ("apply", new, {"A": "A2"})   # positional; an empty old name is not a rename


def test_commit_edit_refusal_changes_nothing():
    log, refused, notes = _sequence([{"name": "A"}], [{"name": "B"}], refuse=("T", "no"))
    assert refused == ("T", "no") and notes == [] and log == ["check"]


# --- engine.desirability_curve vs the optimizer's transform --------------------------------
@pytest.mark.parametrize("goal,low,target,high", [("maximize", 10, 20, None), ("minimize", None, 5, 15),
                                                  ("target", 0, 4, 10), ("target", 0, None, 10)])
def test_desirability_curve_is_the_optimizer_transform(goal, low, target, high):
    y, d = engine.desirability_curve(goal, low, target, high, n=61)
    g = Goal(response="r", goal=goal, low=low, target=target, high=high)
    assert y.shape == d.shape == (61,)
    for yi, di in zip(y, d):
        assert di == pytest.approx(1.0 + g.score(float(yi)) / 100.0, abs=1e-12)
    # closed forms: quadratic shape, d = 1 - (1 - u)^2 inside, u = 0 at a limit, 1 at the target
    t = g.target
    assert np.interp(t, y, d) == pytest.approx(1.0, abs=2e-3)
    lim = {"maximize": g.low, "minimize": g.high}.get(goal)
    if lim is not None:
        assert np.interp(lim, y, d) == pytest.approx(0.0, abs=2e-2)
    assert d.max() <= 1.0 + 1e-12 and d.min() < 0   # the linear tail beyond the limits is drawn


def test_desirability_curve_quadratic_midpoint():
    y, d = engine.desirability_curve("maximize", 0, 10, None, n=121)
    i = int(np.argmin(np.abs(y - 5.0)))
    assert d[i] == pytest.approx(1 - (1 - y[i] / 10) ** 2, abs=1e-12)   # 0.75 at u = 0.5
    assert y[0] < 0 and y[-1] > 10


def test_desirability_curve_rejects_bad_goal():
    with pytest.raises(engine.EngineInputError):
        engine.desirability_curve("maximize", 10, 5, None)


# --- charts ---------------------------------------------------------------------------
def _fig(name):
    fig = Figure(figsize=(5, 3.6), dpi=100, layout="constrained")
    fig.doe_theme = name
    return fig


@pytest.mark.parametrize("name", theme.NAMES)
def test_desirability_chart_renders_in_every_theme(name):
    y, d = engine.desirability_curve("target", 0, 4, 10)
    fig = _fig(name)
    charts.desirability(fig, y, d, "Verim", "target")
    charts._finish(fig)
    fig.canvas.draw() if fig.canvas else None
    ax = fig.axes[0]
    assert len(ax.lines) >= 3 and ax.get_ylabel() == charts.DESIRABILITY_YLABEL and ax.get_xlabel() == "Verim"
    xs, ys = ax.lines[0].get_data()
    assert np.allclose(ys, d) and np.allclose(xs, y)
    assert "Verim" in ax.get_title()
    assert fig.get_facecolor()[:3] == pytest.approx(
        tuple(int(theme.chart_style(name)["bg"][i:i + 2], 16) / 255 for i in (1, 3, 5)), abs=1e-3)


@pytest.mark.parametrize("name", theme.NAMES)
@pytest.mark.parametrize("view", ["3d", "xy", "xz", "yz"])
def test_design_space_chart_views(name, view):
    pts = np.array([[-1, -1, -1], [1, -1, -1], [-1, 1, 1], [1, 1, 1], [0, 0, 0], [0, 0, 0], [1.68, 0, 0]], float)
    kinds = ["factorial"] * 4 + ["centre"] * 2 + ["axial"]
    fig = _fig(name)
    charts.design_space(fig, pts, kinds, ["Sıcaklık", "Süre", "pH"], view=view)
    charts._finish(fig)
    ax = fig.axes[0]
    assert hasattr(ax, "zaxis") == (view == "3d")
    legend = [t.get_text() for t in ax.get_legend().get_texts()]
    assert legend == [RUN_TYPES["factorial"], RUN_TYPES["centre"], RUN_TYPES["axial"]]
    names = {"3d": ("Sıcaklık", "Süre", "pH"), "xy": ("Sıcaklık", "Süre"), "xz": ("Sıcaklık", "pH"),
             "yz": ("Süre", "pH")}[view]
    got = (ax.get_xlabel(), ax.get_ylabel()) + ((ax.get_zlabel(),) if view == "3d" else ())
    assert got == names
    assert sum(len(c.get_offsets()) if view != "3d" else len(c._offsets3d[0]) for c in ax.collections) == 7
    assert ax.get_xlim()[1] >= 1.68   # an axial point outside the cube widens the axes


def test_design_space_two_factors_falls_back_to_plane():
    fig = _fig("studio")
    charts.design_space(fig, np.array([[-1, -1], [1, 1], [0, 0]], float), ["factorial", "factorial", "centre"],
                        ["A", "B"], view="3d")
    assert not hasattr(fig.axes[0], "zaxis") and fig.axes[0].get_xlabel() == "A"


def test_short_canvas_replots_without_crushing_axes():
    """The in-card canvas is short: the width-band replot must keep drawing real axes."""
    from doe_gui.app import make_app

    make_app()
    c = charts.ChartCanvas(min_height=140)
    c.resize(560, 150)
    y, d = engine.desirability_curve("maximize", 0, 10, None)
    c.plot(charts.desirability, y, d, "Verim", "maximize")
    c.resize(300, 150)   # crosses the narrow band: resizeEvent re-plots
    c.draw()
    c.resize(700, 150)
    c.draw()
    h = c.figure.axes[0].get_position().height
    assert h > 0
