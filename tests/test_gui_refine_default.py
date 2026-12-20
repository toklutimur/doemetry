# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""'Modeli incelt' (backward elimination) is on for a new project: tutorial 08 then reproduces the optimum
``tutorials/README.md`` gives (Feed 0.0944, RemovalRate 42.50) without touching a control. A saved project
keeps its stored choice; a file that stores none keeps the old default (off)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from gui_support import dispose  # noqa: E402
from tutorial_support import fit_and_optimize, settle, tutorial_project, window  # noqa: E402
from doe_gui import theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import ANALYSIS  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.project import Project, default_fit  # noqa: E402


@pytest.fixture(scope="module")
def app():
    a = make_app()
    yield a
    theme.apply(a, theme.DEFAULT)


@pytest.fixture
def win(app, tmp_path):
    w = window(tmp_path)
    yield w
    dispose(w)


# --- 1. "Modeli incelt" is on for a new project ------------------------------------------------------
def test_new_project_refines_and_tutorial_08_gives_the_readme_optimum(win, app):
    assert default_fit()["refine"] is True and Project().fit["refine"] is True
    win.set_project(tutorial_project("08_turning"), None)
    win.go_to(ANALYSIS)
    settle(app)
    assert win.page(AnalysisPage).refine_check.isChecked()   # shown ticked, never touched
    fit_and_optimize(win, app)
    res = win.opt_result
    # tutorials/README.md, scenario 08: Feed 0.0944 mm/rev, RemovalRate 42.50 cm3/min (refined model)
    assert round(res["x_natural"]["Feed"], 4) == 0.0944
    assert f"{res['predicted']['RemovalRate']:.2f}" == "42.50"
    assert all("refinement" in fr.to_dict() for fr in win.fits.values())   # the backward elimination ran


def test_project_saved_with_refine_off_reopens_with_it_off(win, app, tmp_path):
    p = tutorial_project("08_turning")
    p.fit["refine"] = False
    p.save(tmp_path / "off.doeproj")
    assert win.open_project(tmp_path / "off.doeproj", ask=False)
    assert win.tasks.wait(300)
    win.go_to(ANALYSIS)
    settle(app)
    assert win.project.fit["refine"] is False and not win.page(AnalysisPage).refine_check.isChecked()
    # the unrefined numbers of the same data (what this project gave before the default changed)
    assert round(win.opt_result["x_natural"]["Feed"], 4) == 0.0951


def test_file_without_a_refine_key_keeps_the_old_default():
    d = tutorial_project("08_turning").to_dict()
    del d["fit"]["refine"]
    assert Project.from_dict(d).fit["refine"] is False
    d.pop("fit")
    assert Project.from_dict(d).fit["refine"] is False
