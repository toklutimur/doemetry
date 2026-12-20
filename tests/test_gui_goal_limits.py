# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""'Optimize et' with a goal whose limits are missing or out of order (regression QA, tutorial 07:
a screening study, the default maximize goal, no limits): the page says, in the UI language, which
limits to enter and where, before any job runs - not the engine's English 'maximize needs low <
target' inside a Turkish failure box. The rules are the desirability goal's (Derringer & Suich
1980): maximize low < target, minimize target < high, target low < target < high."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe.optimize.desirability import Goal, GoalError  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage, goal_limit_problems  # noqa: E402
from doe_gui.project import Project  # noqa: E402

WHERE = "Sınırları bu sayfadaki 'Yanıt hedefleri' tablosuna veya Yanıtlar sayfasına girin."


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


def _project(goals: dict) -> Project:
    p = Project()
    p.factors = [{"name": n, "abbr": n[:2], "unit": "", "kind": "continuous", "low": 0, "high": 1}
                 for n in ("Water", "Light", "Depth")]
    p.responses = [{"name": n, "abbr": n[:3], "unit": ""} for n in goals]
    p.goals = {n: dict({"weight": 1.0, "critical": False}, **g) for n, g in goals.items()}
    return p


CASES = [   # (goal, low, target, high), refused by the engine?
    ("maximize", None, None, None, True), ("maximize", 5, None, None, True), ("maximize", 9, 5, None, True),
    ("maximize", 5, 9, None, False), ("maximize", "5", "9,5", None, False),
    ("minimize", None, 1, None, True), ("minimize", None, 4, 2, True), ("minimize", None, 1, 4, False),
    ("target", 1, None, None, True), ("target", 4, None, 1, True), ("target", 1, 7, 4, True),
    ("target", 1, None, 4, False), ("target", 1, 2, 4, False), ("none", None, None, None, False)]


@pytest.mark.parametrize("goal,low,target,high,refused", CASES)
def test_the_check_agrees_with_the_engine(goal, low, target, high, refused):
    p = _project({"Germination": {"goal": goal, "low": low, "target": target, "high": high}})
    problems = goal_limit_problems(p)
    assert bool(problems) == refused
    if goal != "none":
        num = [float(str(v).replace(",", ".")) if v is not None else None for v in (low, target, high)]
        try:
            Goal("Germination", goal, *num)
            engine_refuses = False
        except GoalError:
            engine_refuses = True
        assert engine_refuses == refused
    if refused:
        assert problems[0].startswith("Germination (") and problems[-1] == WHERE


def test_an_unreadable_cell_is_left_to_the_engine():
    assert goal_limit_problems(_project({"Y": {"goal": "maximize", "low": "abc", "target": None}})) == []


def test_optimize_with_the_default_maximize_goal_and_no_limits_shows_the_hint(win, app):
    win.set_project(_project({"Germination": {"goal": "maximize", "low": None, "target": None, "high": None},
                              "Height": {"goal": "minimize", "low": None, "target": 2.0, "high": 5.0}}), None)
    win.go_to(5)
    app.processEvents()
    started = []
    win.run_job = lambda *a, **k: started.append(a)
    win.messages.clear()
    win.page(OptimizePage).run_optimize()
    assert started == []
    assert len(win.messages) == 1
    title, text = win.messages[0]
    assert title == "Optimizasyon"
    assert text == ("Germination (Maksimize): 'Alt sınır' ve 'Hedef' girin; alt sınır hedeften küçük olmalı.\n"
                    + WHERE)
    assert "Ayrıntı" not in text and "needs" not in text and "maximize" not in text
