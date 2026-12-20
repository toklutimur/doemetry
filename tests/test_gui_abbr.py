# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Automatic factor and response abbreviations (QA PR 3, item 8): readable (word initials, not the
first six letters: 'CuttingSpeed' was 'Cuttin'; a long single word cut after a consonant, not at six
letters: 'Stirring' was 'Stirri', regression QA), unique within the project ('WaterTemp' and
'WaterVolume' were 'WaterT' / 'WaterV'), an abbreviation other than the automatic one (typed or
loaded) is never rewritten, and one equal to the automatic one follows a rename."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.grids import default_abbr, name_words  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.factors_page import FactorsPage  # noqa: E402
from doe_gui.project import Project, same_name  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


@pytest.mark.parametrize("name, words", [
    ("WaterTemp", ["Water", "Temp"]), ("DepthOfCut", ["Depth", "Of", "Cut"]), ("Faktör12", ["Faktör", "12"]),
    ("pHValue", ["p", "H", "Value"]), ("ABCWord", ["ABC", "Word"]), ("Pişirme süresi", ["Pişirme", "süresi"]),
    ("cutting_speed-2", ["cutting", "speed", "2"]), ("Sıcaklık", ["Sıcaklık"])])
def test_name_words(name, words):
    assert name_words(name) == words


@pytest.mark.parametrize("name, abbr", [
    ("CuttingSpeed", "CS"), ("Feed", "Feed"), ("DepthOfCut", "DOC"), ("WaterTemp", "WT"), ("Faktör3", "F3"),
    ("Pişirme süresi", "PS"), ("Temperature", "Temp"), ("Sıcaklık", "Sıcak"), ("Yield", "Yield"),
    ("Stirring", "Stir"), ("Pressure", "Pres"), ("Surface", "Surf"), ("Çözücü", "Çözücü"),
    ("Concentration", "Conc"), ("Yoğunluk", "Yoğun"), ("Agitation", "Agit")])
def test_default_abbr_is_readable(name, abbr):
    assert default_abbr(name) == abbr


def test_default_abbr_resolves_collisions():
    assert default_abbr("WaterVolume", ["WaterTemp", "WT"]) == "WV"
    assert default_abbr("WaterTemp", ["WaterTension", "WT"]) == "WaTe"      # one more letter per word
    assert default_abbr("Temperature", ["Temp"]) == "Temper"              # a single word: its next cut,
    assert default_abbr("Temperature", ["Temp", "Temper"]) == "Temp2"     # then a number
    assert default_abbr("Feed", ["feed"]) == "Feed2"
    assert default_abbr("F1", ["F1", "F12"]) == "F1_2"                    # never 'F13' (reads as F + 13)
    assert default_abbr("F1", ["F1", "F12", "F1_2"]) == "F1_3"
    assert default_abbr("WT", ["wt", "WT2"]) == "WT3"                    # case-folded like same_name
    assert default_abbr("İç ısı", ["II"]) != "İI"                          # Turkish letters folded too
    assert not any(same_name(default_abbr("İç ısı", ["II"]), t) for t in ["II"])


@pytest.mark.parametrize("name", ["", "   ", "\t"])
def test_a_blank_name_has_no_abbreviation(name):
    assert default_abbr(name) == "" and default_abbr(name, ["2", "F1"]) == ""


def test_long_single_words_typed_into_the_grid_are_readable_and_unique(win, app):
    win.set_project(Project(), None)
    win.go_to(1)
    grid = win.page(FactorsPage).grid
    for name in ("Stirring", "Temperature", "Pressure", "Surface", "Stirrer", "Temper"):
        n = grid.table.rowCount() - 1
        grid.table.item(n, 0).setText(name)
        for _ in range(5):
            app.processEvents()
    assert [(f["name"], f["abbr"]) for f in win.project.factors] == [
        ("Stirring", "Stir"), ("Temperature", "Temp"), ("Pressure", "Pres"), ("Surface", "Surf"),
        ("Stirrer", "Stirr"), ("Temper", "Temper")]
    labels = [f["abbr"] for f in win.project.factors]
    assert len({a.casefold() for a in labels}) == len(labels)


def test_wizard_grids_give_unique_readable_abbreviations(win, app):
    """Typed into the wizard's Ekle... rows, as the QA run did: responses first, then factors."""
    wiz = win.new_design()
    wiz.tiles[next(iter(wiz.tiles))].click()
    assert wiz.next(), win.messages
    for name in ("WaterTemp", "WaterVolume"):
        n = wiz.responses.table.rowCount() - 1
        wiz.responses.table.item(n, 0).setText(name)
        app.processEvents()
    assert wiz.next(), win.messages
    for name in ("CuttingSpeed", "Feed", "DepthOfCut", "WaterTension"):
        n = wiz.factors.table.rowCount() - 1
        wiz.factors.table.item(n, 0).setText(name)
        app.processEvents()
    p = wiz.project
    assert [(r["name"], r["abbr"]) for r in p.responses] == [("WaterTemp", "WT"), ("WaterVolume", "WV")]
    assert [(f["name"], f["abbr"]) for f in p.factors] == [
        ("CuttingSpeed", "CS"), ("Feed", "Feed"), ("DepthOfCut", "DOC"), ("WaterTension", "WaTe")]
    labels = [d["abbr"] for d in p.factors + p.responses]
    assert len({a.casefold() for a in labels}) == len(labels)


def test_rename_follows_an_automatic_abbreviation_only(win, app):
    win.set_project(Project(), None)
    win.go_to(1)
    grid = win.page(FactorsPage).grid
    grid.add_row()                                       # 'Faktör1' / 'F1' (the Yeni... button path)
    app.processEvents()
    assert [(f["name"], f["abbr"]) for f in win.project.factors] == [("Faktör1", "F1")]
    grid.table.item(0, 0).setText("WaterTemp")           # untouched automatic abbreviation: follows
    app.processEvents()
    assert win.project.factors[0]["abbr"] == "WT"
    grid.table.item(0, 1).setText("Tw")                  # the user's own abbreviation ...
    app.processEvents()
    grid.table.item(0, 0).setText("WaterTemperature")    # ... survives a rename
    app.processEvents()
    assert [(f["name"], f["abbr"]) for f in win.project.factors] == [("WaterTemperature", "Tw")]


def test_loaded_abbreviations_are_kept(win, app):
    p = Project()
    p.factors = [{"name": "CuttingSpeed", "abbr": "Cuttin", "unit": "", "kind": "continuous", "low": 1, "high": 2},
                 {"name": "Temperature", "abbr": "Temper", "unit": "", "kind": "continuous", "low": 1, "high": 2}]
    win.set_project(p, None)
    app.processEvents()
    assert [f["abbr"] for f in win.project.factors] == ["Cuttin", "Temper"]   # the 2.x automatic ones stay


def test_a_loaded_abbreviation_follows_a_rename_only_when_it_is_the_automatic_one(win, app):
    """README: the file does not record who wrote an abbreviation, so one equal to the automatic one
    follows a rename like a fresh one; any other is kept."""
    p = Project()
    p.factors = [{"name": "Faktör1", "abbr": "F1", "unit": "", "kind": "continuous", "low": 1, "high": 2},
                 {"name": "Temperature", "abbr": "Temper", "unit": "", "kind": "continuous", "low": 1, "high": 2}]
    win.set_project(p, None)
    win.go_to(1)
    grid = win.page(FactorsPage).grid
    grid.table.item(0, 0).setText("WaterTemp")
    app.processEvents()
    grid.table.item(1, 0).setText("Sıcaklık")
    app.processEvents()
    assert [(f["name"], f["abbr"]) for f in win.project.factors] == [("WaterTemp", "WT"), ("Sıcaklık", "Temper")]
