# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""'Faktör değişikliği' notes about a formula name taken by a new item (regression QA, tutorial 08):
a formula typed on the wizard's Yanıtlar step names factors that do not exist yet (#43); defining
them is not taking a deleted name, so no note may appear. A name that existed, was deleted while a
formula named it, and is then taken by a new item is still reported - for a factor and for a response
named by another response's formula, in one session and after a reopen."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import grids  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.project import Project  # noqa: E402

NOTE = "formülü silinmiş bir adı kullanıyordu"
FORMULA = "[CuttingSpeed] * [Feed] * [DepthOfCut]"


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


def _type(app, grid, row, col, text):
    grid.table.item(row, col).setText(text)
    for _ in range(5):
        app.processEvents()


def _notes(win):
    return [m for m in win.messages if NOTE in str(m)]


def test_tutorial_08_in_readme_order_gives_no_note_and_keeps_the_derived_response(win, app):
    """tutorials/README.md, 8: the formula on the Yanıtlar step, then the three factors, then Bitir."""
    wiz = win.new_design()
    wiz.tiles["rsm"].click()
    assert wiz.next(), win.messages
    g = wiz.responses
    for name, formula in (("Ra", ""), ("RemovalRate", FORMULA)):
        n = g.table.rowCount() - 1
        _type(app, g, n, 0, name)
        if formula:
            _type(app, g, n, 8, formula)
    assert wiz.next(), win.messages
    for name, settings in (("CuttingSpeed", "100 – 300"), ("Feed", "0.05 – 0.25"), ("DepthOfCut", "0.5 – 1.5")):
        n = wiz.factors.table.rowCount() - 1
        _type(app, wiz.factors, n, 0, name)
        _type(app, wiz.factors, n, 4, settings)
    assert wiz.next(), win.messages
    assert win.tasks.wait(300)
    for _ in range(10):
        app.processEvents()
    assert wiz.finish(), win.messages
    assert win.tasks.wait(300)
    for _ in range(10):
        app.processEvents()
    assert _notes(win) == []
    p = win.project
    assert p.factor_names == ["CuttingSpeed", "Feed", "DepthOfCut"]
    derived = {r["name"]: r.get("formula") for r in p.responses if r.get("derived")}
    assert derived == {"RemovalRate": FORMULA}
    assert p.worksheet and all(r["RemovalRate"] == pytest.approx(r["CuttingSpeed"] * r["Feed"] * r["DepthOfCut"])
                               for r in p.worksheet)


def _project():
    p = Project()
    p.factors = [{"name": "A", "abbr": "A", "unit": "", "kind": "continuous", "low": 1, "high": 2},
                 {"name": "B", "abbr": "B", "unit": "", "kind": "continuous", "low": 1, "high": 2}]
    p.responses = [{"name": "Y", "abbr": "Y", "unit": ""},
                   {"name": "Z", "abbr": "Z", "unit": "", "formula": "[A] * [Y]", "derived": True},
                   {"name": "W", "abbr": "W", "unit": "", "formula": "[Z] + 1", "derived": True}]
    return p


def test_a_factor_deleted_and_taken_again_is_reported_once():
    p = _project()
    assert grids.apply_factor_items(p, [dict(p.factors[1])], {}) == []          # A deleted: no note yet
    notes = grids.apply_factor_items(p, [dict(p.factors[0]), {**p.factors[0], "name": "A", "abbr": "A"}], {})
    assert len(notes) == 1 and f"'Z' {NOTE} (A)" in notes[0]
    assert grids.apply_factor_items(p, [dict(f) for f in p.factors], {}) == []   # reported once


def test_a_response_named_by_another_formula_deleted_and_taken_again_is_reported():
    p = _project()
    grids.apply_response_items(p, [dict(r) for r in p.responses if r["name"] != "Z"], {})
    notes = grids.apply_response_items(p, [dict(r) for r in p.responses] + [{"name": "Z", "abbr": "Z", "unit": ""}], {})
    assert len(notes) == 1 and f"'W' {NOTE} (Z)" in notes[0]


def test_a_formula_name_defined_for_the_first_time_is_not_reported():
    """The wizard's order without the wizard: a formula over names that never existed, then the items."""
    p = _project()
    p.responses.append({"name": "V", "abbr": "V", "unit": "", "formula": "[C] * [U]", "derived": True})
    assert grids.apply_factor_items(p, [dict(f) for f in p.factors] + [{**p.factors[0], "name": "C", "abbr": "C"}], {}) == []
    assert grids.apply_response_items(p, [dict(r) for r in p.responses] + [{"name": "U", "abbr": "U", "unit": ""}], {}) == []


def test_a_deleted_name_in_an_opened_file_is_reported_when_taken(win, app, tmp_path):
    """A saved formula naming a missing item (it was deleted before saving): taking the name notes it,
    also inside the wizard's copy of the project."""
    p = _project()
    grids.apply_factor_items(p, [dict(p.factors[1])], {})
    path = tmp_path / "gone.doeproj"
    p.save(path)
    win.open_project(path, ask=False)
    assert win.tasks.wait(300)
    page_notes = grids.apply_factor_items(win.project, [dict(f) for f in win.project.factors]
                                          + [{**win.project.factors[0], "name": "A", "abbr": "A"}], {})
    assert len(page_notes) == 1 and f"'Z' {NOTE} (A)" in page_notes[0]
    win.open_project(path, ask=False)
    assert win.tasks.wait(300)
    wiz = win.open_wizard()                      # the wizard on a copy of the opened project
    wiz_notes = grids.apply_factor_items(wiz.project, [dict(f) for f in wiz.project.factors]
                                         + [{**wiz.project.factors[0], "name": "A", "abbr": "A"}], {})
    assert len(wiz_notes) == 1 and f"'Z' {NOTE} (A)" in wiz_notes[0]
