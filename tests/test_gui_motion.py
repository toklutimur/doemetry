# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Phase 4 motion and the four carried-over findings: view-mode fade, chip / progress count-up and the refusal
pulse all go through ``doe_gui.anim``; every one must reach the same final state with animations off (the
reduced-motion path: a ``None`` return) as with them on, and stay inside the 120-220 ms motion budget.
Also: the 3D design-space axis label is not clipped, ``charts.desirability`` uses its ``goal`` and a card
removed during ``refresh`` cannot commit."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QWidget  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import anim, charts, engine, grids, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.cards import ViewModeSwitcher  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages import worksheet_page as wsp  # noqa: E402
from doe_gui.pages.factors_page import FactorsPage, ResponsesPage  # noqa: E402
from doe_gui.pages.worksheet_page import WorksheetPage  # noqa: E402

BUDGET = (120, 220)


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture(autouse=True)
def automatic():
    anim.set_enabled(None)
    yield
    anim.set_enabled(None)


def settle(app, ms=0):
    import time

    end = time.monotonic() + ms / 1000
    app.processEvents()
    while time.monotonic() < end:
        app.processEvents()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat), interactive=False)
    w.project = engine.example_project()
    engine.simulate_example_responses(w.project)
    w.refresh_all()
    w.show()
    w.resize(1400, 900)
    yield w
    dispose(w)


class Spy:
    """Records the ``duration_ms`` every anim helper is called with and what it returned."""

    def __init__(self, monkeypatch):
        self.calls = []
        for name in ("fade_in", "animate_value", "pulse"):
            real = getattr(anim, name)

            def wrapped(*a, _real=real, _name=name, **k):
                r = _real(*a, **k)
                self.calls.append((_name, k.get("duration_ms"), r))
                return r

            monkeypatch.setattr(anim, name, wrapped)


def test_motion_budget_tokens_are_inside_120_220():
    assert BUDGET[0] <= theme.MOTION["fast_ms"] <= theme.MOTION["normal_ms"] <= BUDGET[1]


# --- finding 1: the 3D axis labels stay inside the figure ---------------------------------------------
@pytest.mark.parametrize("name", theme.NAMES)
def test_design_space_3d_axis_labels_are_not_clipped(app, name):
    pts = np.array([[-1, -1, -1], [1, -1, -1], [-1, 1, -1], [1, 1, -1], [-1, -1, 1], [1, -1, 1], [-1, 1, 1],
                    [1, 1, 1], [0, 0, 0]], float)
    theme.apply(app, name)
    for width in (300, 400, 520):
        c = charts.ChartCanvas(None, 4.6, 3.0, min_height=240, surface="card")
        c.resize(width, 240)
        c.plot(charts.design_space, pts, ["factorial"] * 8 + ["centre"], ["Temperature", "Time", "Catalyst"], "3d")
        c.draw()
        fig = c.figure
        ax = fig.axes[0]
        box = fig.bbox
        for label in (ax.xaxis.label, ax.yaxis.label, ax.zaxis.label):
            ext = label.get_window_extent(fig.canvas.get_renderer())
            assert ext.x0 >= box.x0 - 1 and ext.y0 >= box.y0 - 1 and ext.x1 <= box.x1 + 1 and ext.y1 <= box.y1 + 1, (
                name, width, label.get_text(), ext.bounds, box.bounds)
    theme.apply(app, "studio")


# --- finding 2: goal draws the target marker ---------------------------------------------------------
def test_desirability_goal_target_marks_the_peak_and_other_goals_do_not():
    from matplotlib.figure import Figure

    def lines(goal, low, target, high):
        fig = Figure(figsize=(5, 3.6), dpi=100)
        fig.doe_theme = "studio"
        y, d = engine.desirability_curve(goal, low, target, high)
        charts.desirability(fig, y, d, "Verim", goal)
        ax = fig.axes[0]
        vertical = [ln for ln in ax.lines if len(set(ln.get_xdata())) == 1 and len(ln.get_xdata()) == 2]
        return y, d, vertical

    y, d, v = lines("target", 0, 4, 10)
    assert len(v) == 1 and v[0].get_xdata()[0] == pytest.approx(y[int(np.argmax(d))]) == pytest.approx(4.0, abs=0.1)
    assert not lines("maximize", 0, 10, None)[2] and not lines("minimize", None, 0, 10)[2]


# --- finding 4: a card removed during refresh commits nothing ----------------------------------------
def test_a_focus_out_of_a_card_removed_by_refresh_cannot_commit(win, app, monkeypatch):
    fp = win.page(FactorsPage)
    view = fp.cards
    n = len(view.cards)
    doomed = view.cards[-1]
    doomed.name_edit.setText("zzz")                 # a real change: fields() != _shown
    assert doomed.fields() != doomed._shown
    committed = []
    monkeypatch.setattr(view, "commit_card", lambda i, b: committed.append(i))
    real_set_parent = doomed.setParent

    def focus_out_then_remove(parent):
        doomed.name_edit.editingFinished.emit()      # what losing focus during removal does
        real_set_parent(parent)

    monkeypatch.setattr(doomed, "setParent", focus_out_then_remove)
    items = view.grid.items()[:-1]
    monkeypatch.setattr(view.grid, "items", lambda: items)
    view.refresh()
    assert len(view.cards) == n - 1
    assert committed == [] and view.rebuilding is False


def test_the_guard_is_what_blocks_it(win, app, monkeypatch):
    """Without the guard the same focus-out commits: proves the test above can fail."""
    view = win.page(FactorsPage).cards
    card = view.cards[0]
    card.name_edit.setText("zzz")
    committed = []
    monkeypatch.setattr(view, "commit_card", lambda i, b: committed.append(i))
    view.rebuilding = True
    card._edited()
    assert committed == []
    view.rebuilding = False
    card._edited()
    assert committed == [0]


# --- view-mode fade ---------------------------------------------------------------------------------
@pytest.mark.parametrize("page_class", [FactorsPage, ResponsesPage])
def test_view_switch_fades_in_and_ends_in_the_same_state(win, app, monkeypatch, page_class):
    page = win.page(page_class)
    sw = page.switcher
    assert isinstance(sw, ViewModeSwitcher)
    spy = Spy(monkeypatch)
    sw.show_mode("table")
    assert sw.mode == "table" and sw.fade is None            # animations off: None, state set
    assert spy.calls and spy.calls[-1][:2] == ("fade_in", theme.MOTION["normal_ms"]) and spy.calls[-1][2] is None
    anim.set_enabled(True)
    sw.show_mode("cards")
    assert sw.mode == "cards" and sw.fade is not None
    assert BUDGET[0] <= sw.fade.duration() <= BUDGET[1]
    target = sw.widget(sw.CARDS)
    for _ in range(40):   # a page with charts paints slowly through the effect: wait for the end, not a fixed time
        settle(app, 100)
        if target.graphicsEffect() is None:
            break
    assert target.graphicsEffect() is None and target.isVisibleTo(sw)   # the effect is dropped at the end


def test_sheet_mode_switch_fades_in_and_ends_in_the_same_state(win, app):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    anim.set_enabled(False)
    ws.set_view_mode("heat")
    assert ws.mode == "heat" and ws.mode_fade is None
    anim.set_enabled(True)
    ws.set_view_mode("table" if "table" in dict(wsp.VIEW_MODES) else wsp.VIEW_MODES[0][0])
    assert ws.mode_fade is not None and BUDGET[0] <= ws.mode_fade.duration() <= BUDGET[1]
    rows = len(ws.rows)
    settle(app, 300)
    assert ws.table.graphicsEffect() is None and len(ws.rows) == rows and ws.model.rowCount() == rows


# --- progress bar and chip counts -------------------------------------------------------------------
def _summary(ws):
    return ({k: v.text() for k, v in ws.chip_values.items()}, ws.progress.value(), ws.progress_label.text())


def _fill_one(win, ws):
    """Empty three measurements, refresh, then fill one back through the model: the counts move."""
    names = win.project.response_names
    rows = sorted(win.project.worksheet, key=lambda r: r["std_order"])
    for n in names:
        rows[3][n] = None
    win.mark_dirty()
    ws.refresh()


def test_counts_reach_the_same_state_with_animations_off_and_on(win, app, monkeypatch):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    anim.set_enabled(False)
    _fill_one(win, ws)
    off = _summary(ws)
    assert not ws.count_anims                                  # None returns kept nothing
    sm = engine.sheet_summary(win.project.worksheet, win.project.response_names)
    assert off[0]["pending"] == str(sm["pending"]) and off[1] == round(sm["progress"] * wsp.PROGRESS_STEPS)
    # same edit again with animations on, starting from the complete sheet
    win.undo_stack.clear()
    win.project = engine.example_project()
    engine.simulate_example_responses(win.project)
    win.refresh_all()
    ws = win.page(WorksheetPage)
    ws.refresh()
    anim.set_enabled(True)
    spy = Spy(monkeypatch)
    _fill_one(win, ws)
    assert ws.count_anims and "progress" in ws.count_anims    # a real count is running
    for name, dur, running in spy.calls:
        if name == "animate_value":
            assert dur == theme.MOTION["normal_ms"] and BUDGET[0] <= dur <= BUDGET[1] and running is not None
    settle(app, 400)
    assert _summary(ws) == off
    assert all(a.state() != a.State.Running for a in ws.count_anims.values())


def test_a_newer_summary_replaces_a_running_count(win, app):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    anim.set_enabled(True)
    _fill_one(win, ws)
    anim.set_enabled(False)   # switched off mid-count: the next update lands at once on the end state
    ws.refresh()
    sm = engine.sheet_summary(win.project.worksheet, win.project.response_names)
    assert ws.chip_values["pending"].text() == str(sm["pending"])
    assert ws.progress.value() == round(sm["progress"] * wsp.PROGRESS_STEPS)
    settle(app, 300)
    assert ws.chip_values["pending"].text() == str(sm["pending"])
    assert ws.progress.value() == round(sm["progress"] * wsp.PROGRESS_STEPS)


def test_an_edit_on_the_sheet_never_resets_the_model_or_adds_row_widgets(win, app):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    anim.set_enabled(True)
    resets = []
    ws.model.modelReset.connect(lambda: resets.append(1))
    j = ws.columns.index(win.project.response_names[0])
    ws.table.item(0, j).setText("55")
    settle(app, 300)
    assert resets == []
    assert not any(ws.table.indexWidget(ws.model.index(r, c)) for r in range(min(5, ws.model.rowCount()))
                   for c in range(min(5, ws.model.columnCount())))


# --- refusal pulse ----------------------------------------------------------------------------------
@pytest.mark.parametrize("enabled", [False, True])
def test_refusal_pulse_ends_clear_and_refuses_the_same(win, app, monkeypatch, enabled):
    anim.set_enabled(enabled)
    fp = win.page(FactorsPage)
    log = []
    fp.grid.message = lambda t, x: log.append(t)
    spy = Spy(monkeypatch)
    before, depth = win.project.to_dict(), len(win.undo_stack)
    card = fp.cards.cards[0]
    card.name_edit.setText("time")
    card._edited()
    assert log and log[0] == "Ad kullanılamaz"
    pulses = [c for c in spy.calls if c[0] == "pulse"]
    assert pulses and pulses[0][1] == theme.MOTION["normal_ms"]
    assert (pulses[0][2] is not None) == enabled
    if enabled:
        assert pulses[0][2].duration() == theme.MOTION["normal_ms"]
    settle(app, 400)
    assert fp.cards.cards[0].property("refused") in (None, "", False)   # the flash is over
    assert win.project.to_dict() == before and len(win.undo_stack) == depth


def test_table_refusal_pulses_the_table_and_ends_clear(win, app, monkeypatch):
    anim.set_enabled(True)
    fp = win.page(FactorsPage)
    fp.grid.message = lambda t, x: None
    fp.switcher.show_mode("table")
    fp.table.item(0, 0).setText("time")
    settle(app, 400)
    assert win.project.factor_names[0] == "Temperature"
    assert fp.table.property("refused") in (None, "", False)
    assert getattr(fp.table, "_refusal_anim", None) is None


def test_pulse_refusal_on_a_plain_widget_tolerates_both_paths(app):
    w = QWidget()
    for enabled in (False, True):
        anim.set_enabled(enabled)
        grids.pulse_refusal(w)
        assert w.property("refused") in (None, "", False) or enabled
        settle(app, 300)
        assert w.property("refused") in (None, "", False)
    w.deleteLater()


@pytest.mark.parametrize("enabled", [False, True])
def test_sheet_cell_parse_error_pulses_the_table_and_ends_the_same(win, app, monkeypatch, enabled):
    win.go_to(3)
    ws = win.page(WorksheetPage)
    anim.set_enabled(enabled)
    shown = []
    monkeypatch.setattr(win, "show_message", lambda t, x: shown.append(t))
    spy = Spy(monkeypatch)
    resets = []
    ws.model.modelReset.connect(lambda: resets.append(1))
    changed = []
    ws.model.dataChanged.connect(lambda *a: changed.append(1))
    j = ws.columns.index(win.project.response_names[0])
    ws.table.item(0, j).setText("abc")
    assert shown == ["Geçersiz değer"]
    pulses = [c for c in spy.calls if c[0] == "pulse"]
    assert pulses and pulses[0][1] == theme.MOTION["normal_ms"] and (pulses[0][2] is not None) == enabled
    if enabled:
        assert BUDGET[0] <= pulses[0][2].duration() <= BUDGET[1]
    settle(app, 400)
    assert ws.table.property("refused") in (None, "", False)
    assert resets == [] and changed
    assert not any(ws.table.indexWidget(ws.model.index(r, j)) for r in range(min(5, ws.model.rowCount())))


def test_a_second_refusal_inside_the_first_pulse_leaves_no_stale_timer_error(app, monkeypatch):
    """The first pulse's pending stop-timer must not touch the animation the second call deleted."""
    import sys

    from PySide6.QtCore import QCoreApplication, QEvent, QEventLoop, QTimer

    errors = []
    monkeypatch.setattr(sys, "excepthook", lambda *a: errors.append(a))
    anim.set_enabled(True)
    w = QWidget()
    grids.pulse_refusal(w)
    QTimer.singleShot(90, lambda: grids.pulse_refusal(w))
    QTimer.singleShot(130, lambda: QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete))
    loop = QEventLoop()
    QTimer.singleShot(500, loop.quit)
    loop.exec()
    assert errors == []
    assert w.property("refused") in (None, "", False)
    assert getattr(w, "_refusal_anim", None) is None
    w.deleteLater()


def test_a_second_view_switch_after_the_first_fade_finished_does_not_raise(win, app, monkeypatch):
    """fade_in deletes its animation when it finishes: a later switch must not stop the dead wrapper."""
    import sys

    from PySide6.QtCore import QCoreApplication, QEvent

    errors = []
    monkeypatch.setattr(sys, "excepthook", lambda *a: errors.append(a))
    anim.set_enabled(True)
    sw = win.page(FactorsPage).switcher
    sw.show_mode("table")
    settle(app, 2 * theme.MOTION["normal_ms"] + 300)
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    sw.show_mode("cards")
    assert errors == []
    assert sw.mode == "cards" and sw.fade is not None and sw.fade.state() == sw.fade.State.Running
