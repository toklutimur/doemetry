# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Factors / Responses card views (``doe_gui.cards``): a card edit is the same edit as the table's, the
curve in a card is ``engine.desirability_curve``, the design-space points are ``engine.coded_worksheet``,
and both pages fit 1024 x 700 in every theme. Synthetic example project."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QPushButton, QScrollArea  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.cards import ChipList, RangeStrip  # noqa: E402
from doe_gui.grids import read_response  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.factors_page import FactorsPage, ResponsesPage  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


def _settle(app, n=25):
    for _ in range(n):
        app.processEvents()


def _make(app, tmp_path, name):
    w = MainWindow(settings=QSettings(str(tmp_path / f"{name}.ini"), QSettings.IniFormat), interactive=False)
    w.project = engine.example_project()
    engine.simulate_example_responses(w.project)
    w.refresh_all()
    w.show()
    return w


@pytest.fixture
def win(app, tmp_path):
    w = _make(app, tmp_path, "a")
    yield w
    dispose(w)


@pytest.fixture
def twin(app, tmp_path):
    w = _make(app, tmp_path, "b")
    yield w
    dispose(w)


def _messages(page):
    log = []
    page.grid.message = lambda title, text: log.append((title, text))
    return log


def _state(w):
    """The project as saved. The table re-reads every row on an edit, so an untouched row's missing
    abbreviation (None) becomes ""; a card only rewrites its own item: None and "" are the same here."""
    d = w.project.to_dict()
    for f in d["factors"]:
        f["abbr"] = f.get("abbr") or ""
    return d


# --- a card edit == the equivalent table edit ------------------------------------------------
def test_factor_card_edit_equals_table_edit(win, twin, app):
    card = win.page(FactorsPage).cards.cards[0]
    card.low_edit.setText("35")
    card._edited()
    _settle(app)
    twin.page(FactorsPage).table.item(0, 4).setText("35 – 80")
    assert win.project.factors[0] != engine.example_project().factors[0]
    assert _state(win) == _state(twin)
    assert [lbl for lbl, _ in win.undo_stack] == [lbl for lbl, _ in twin.undo_stack]


def test_factor_card_rename_equals_table_rename(win, twin, app):
    card = win.page(FactorsPage).cards.cards[0]
    card.name_edit.setText("Sıcaklık")
    card._edited()
    _settle(app)
    twin.page(FactorsPage).table.item(0, 0).setText("Sıcaklık")
    assert win.project.factor_names[0] == "Sıcaklık" and "Sıcaklık" in win.project.worksheet[0]
    assert _state(win) == _state(twin)


def test_refused_duplicate_name_changes_nothing(win, app):
    fp = win.page(FactorsPage)
    log = _messages(fp)
    before, depth = _state(win), len(win.undo_stack)
    card = fp.cards.cards[0]
    card.name_edit.setText("time")                     # case-insensitive twin of "Time"
    card._edited()
    _settle(app)
    assert log and log[0][0] == "Ad kullanılamaz"
    assert _state(win) == before and len(win.undo_stack) == depth
    assert fp.cards.cards[0].name_edit.text() == "Temperature"   # the card shows the stored name again


def test_unchanged_focus_out_is_no_undo_step(win, app):
    fp = win.page(FactorsPage)
    depth = len(win.undo_stack)
    for card in fp.cards.cards:
        card._edited()
    _settle(app)
    assert len(win.undo_stack) == depth


def test_response_goal_edit_equals_table_edit(win, twin, app):
    card = win.page(ResponsesPage).cards.cards[1]      # Impurity
    card.goal_combo.setCurrentIndex(card.goal_combo.findData("minimize"))
    card.target_edit.setText("1")
    card.high_edit.setText("5")
    card._edited()
    _settle(app)
    rt = twin.page(ResponsesPage)
    old = rt.grid.items()
    new = [dict(x) for x in old]
    goals: dict = {}
    new[1], err = read_response(twin.project, old[1], "Impurity", "", old[1].get("unit", ""), "",
                                bool(twin.project.goals["Impurity"].get("critical")),
                                "minimize", {"low": "", "target": "1", "high": "5"}, goals)
    assert err is None
    rt.grid.before("x")
    rt.grid.apply(new, {}, goals=goals)
    assert win.project.goals["Impurity"] == twin.project.goals["Impurity"]
    assert win.project.goals["Impurity"]["goal"] == "minimize"


def test_delete_and_duplicate(win, app):
    fp = win.page(FactorsPage)
    fp.cards.duplicate(0)
    _settle(app)
    assert win.project.factor_names[-1] == "Temperature 2" and len(fp.cards.cards) == 4
    fp.cards.remove(3)
    _settle(app)
    assert win.project.factor_names == ["Temperature", "Time", "Catalyst"] and len(fp.cards.cards) == 3
    assert win.undo() and len(win.project.factors) == 4


def test_response_duplicate_keeps_goal(win, app):
    rp = win.page(ResponsesPage)
    rp.cards.duplicate(0)
    _settle(app)
    assert win.project.goals["Yield 2"]["goal"] == win.project.goals["Yield"]["goal"]


def test_table_edit_shows_in_the_cards(win, app):
    fp = win.page(FactorsPage)
    fp.switcher.show_mode("table")
    fp.table.item(0, 4).setText("30 – 80")
    fp.switcher.show_mode("cards")
    _settle(app)
    assert fp.cards.cards[0].low_edit.text() == "30"


# --- the drawn curve and the design space -----------------------------------------------------
def test_card_curve_is_engine_desirability_curve(win, app):
    card = win.page(ResponsesPage).cards.cards[0]
    g = win.project.goals["Yield"]
    y, d = engine.desirability_curve(g["goal"], g.get("low"), g.get("target"), g.get("high"))
    got_y, got_d, _label, goal = card.curve_args
    assert np.array_equal(got_y, y) and np.array_equal(got_d, d) and goal == g["goal"]


def test_goal_none_draws_no_curve(win, app):
    card = win.page(ResponsesPage).cards.cards[0]
    card.goal_combo.setCurrentIndex(card.goal_combo.findData("none"))
    _settle(app)
    assert card.curve_args is None


def test_design_space_points_are_coded_worksheet(win, app):
    fp = win.page(FactorsPage)
    assert fp.wait_charts(60)
    _settle(app)
    pts, kinds, names, view = fp.side.points
    assert np.array_equal(pts, engine.coded_worksheet(win.project)[:, [0, 1, 2]])
    assert len(kinds) == len(win.project.worksheet) and names == win.project.factor_names and view == "3d"


def test_summary_matches_project_and_dashes_without_design(win, app):
    fp = win.page(FactorsPage)
    s = fp.side.summary()
    assert s["factors"] == "3" and s["runs"] == str(len(win.project.worksheet))
    a = (win.project.design_result or {}).get("info", {}).get("alpha")
    assert (s["alpha"] == "—") == (a is None)
    win.project.worksheet = []
    win.project.design_result = None
    win.project.design = {}
    s = fp.side.summary()
    assert s["design"] == "—" and s["runs"] == "—" and s["centre"] == "—" and s["alpha"] == "—"


# --- widgets ------------------------------------------------------------------------------------
def test_range_strip_labels_and_chiplist(app):
    r = RangeStrip()
    r.set_range("40", "80", "°C")
    assert r.labels() == [("−1", "40 °C"), ("0", "60 °C"), ("+1", "80 °C")]
    r.set_range("", "x")
    assert r.centre() is None
    c = ChipList()
    c.set_items(["A", "B", "C"])
    assert c.items() == ["A", "B", "C"]


def test_switcher_toggles_and_constraints_stay(win, app):
    assert win.add_constraint()
    _settle(app)
    fp = win.page(FactorsPage)
    for mode in ("cards", "table"):
        fp.switcher.show_mode(mode)
        assert fp.switcher.mode == mode
        _settle(app)
        assert fp.constraint_section.isVisibleTo(fp) and fp.constraint_table.rowCount() >= 1
        # below the cards / table (a card view does not swallow the section)
        assert fp.constraint_section.mapTo(fp, fp.constraint_section.rect().topLeft()).y() >             fp.switcher.mapTo(fp, fp.switcher.rect().topLeft()).y()


# --- fit at 1024 x 700 in every theme ----------------------------------------------------------
@pytest.mark.parametrize("theme_name", list(theme.NAMES))
@pytest.mark.parametrize("mode", ["cards", "table"])
def test_pages_fit_1024x700(win, app, theme_name, mode):
    win.set_theme_choice(theme_name)
    win.resize(1024, 700)
    for idx, cls in ((1, FactorsPage), (2, ResponsesPage)):
        win.go_to(idx)
        page = win.page(cls)
        page.switcher.show_mode(mode)
        _settle(app)
        assert page.wait_charts(60)
        _settle(app)
        assert win.width() <= 1024 and win.height() <= 700
        for sc in page.findChildren(QScrollArea):
            assert sc.horizontalScrollBar().maximum() == 0, (cls.__name__, theme_name, mode)
        for b in page.findChildren(QPushButton):
            if b.isVisible() and b.text():
                assert b.width() >= b.fontMetrics().horizontalAdvance(b.text()), (b.text(), theme_name)
