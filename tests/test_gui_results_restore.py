# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Reopening a saved project (``MainWindow.restore_results``): the file stores inputs only, so the model and
the optimum are recomputed from the stored data and settings on open, bit-identical to the numbers on
screen before saving (tutorial data, ``tutorials/``). A project without goals is refitted only; one that
cannot be fitted opens unfitted, as before, with no message."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from gui_support import dispose  # noqa: E402
from tutorial_support import fit_and_optimize, settle, tutorial_project, window  # noqa: E402
from doe_gui import theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
import json  # noqa: E402

from doe_gui.mainwindow import ANALYSIS, OPTIMIZE  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402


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


# --- 3. save, close, reopen ------------------------------------------------------------------------
def _same(a, b) -> bool:
    """Bit-identical: the same JSON text (floats written with repr, every digit)."""
    return json.dumps(a, sort_keys=True, default=repr) == json.dumps(b, sort_keys=True, default=repr)


@pytest.mark.parametrize("key", ["08_turning", "06_cookies"])
def test_reopened_project_shows_the_same_model_and_optimum(app, tmp_path, key):
    w = window(tmp_path, "a")
    try:
        w.set_project(tutorial_project(key), None)
        fit_and_optimize(w, app)
        fits = {n: fr.to_dict() for n, fr in w.fits.items()}
        res = w.opt_result
        assert w.save_to(tmp_path / "p.doeproj")
    finally:
        dispose(w)
    w = window(tmp_path, "b")
    try:
        assert w.open_project(tmp_path / "p.doeproj", ask=False)
        assert w.tasks.wait(300)
        assert w.fits and w.opt_result, w.messages
        assert _same({n: fr.to_dict() for n, fr in w.fits.items()}, fits)
        assert _same(w.opt_result, res)
        assert not w.dirty   # recomputing is not an edit
        w.go_to(ANALYSIS)
        ap = w.page(AnalysisPage)
        ap.wait_charts()
        settle(app)
        assert "henüz uydurulmadı" not in ap.status_label.text()
        w.go_to(OPTIMIZE)
        op = w.page(OptimizePage)
        settle(app)
        assert op.desir_label.text() == f"{res['desirability']:.2f}" and op.best_table.rowCount()
    finally:
        dispose(w)


def test_reopen_without_goals_refits_only_and_an_empty_sheet_stays_unfitted(win, app, tmp_path):
    p = tutorial_project("08_turning")
    p.goals = {}
    p.save(tmp_path / "nogoals.doeproj")
    assert win.open_project(tmp_path / "nogoals.doeproj", ask=False)
    assert win.tasks.wait(300)
    assert win.fits and win.opt_result is None
    q = tutorial_project("08_turning")
    for row in q.worksheet:
        row["Ra"] = None
    q.responses = [r for r in q.responses if r["name"] == "Ra"]
    q.goals = {}
    q.save(tmp_path / "empty.doeproj")
    assert win.open_project(tmp_path / "empty.doeproj", ask=False)
    assert win.tasks.wait(30)
    assert win.fits is None and win.opt_result is None and not win.messages


# --- opening another project while the restore runs (QA item 12) ------------------------------------
def test_opening_a_project_during_the_restore_cancels_it_silently(win, app, tmp_path):
    from doe_gui.mainwindow import START, WORKSHEET

    first = tutorial_project("08_turning")
    first.save(tmp_path / "first.doeproj")
    second = tutorial_project("06_cookies")
    second.save(tmp_path / "second.doeproj")
    assert win.open_project(tmp_path / "first.doeproj", ask=False)
    assert win.tasks.busy and win._restoring   # the restore job of 'first' runs now
    # the start page, the recent list and the open actions stay usable; editing pages wait for the restore
    assert win.pages[START].isEnabled() and not win.pages[WORKSHEET].isEnabled()
    assert win.open_action.isEnabled() and win.recent_menu.isEnabled() and not win.wizard_action.isEnabled()
    assert win.open_project(tmp_path / "second.doeproj", ask=False)
    assert not win.messages   # no 'a calculation is running' box
    assert win.tasks.wait(300)
    assert not win.messages
    assert win.project.name == "06_cookies" and win.fits and win.opt_result
    assert set(win.fits) == {r["name"] for r in second.responses}
    # the numbers are the second project's own: a fresh window restoring it alone gives the same
    w = window(tmp_path, "solo")
    try:
        assert w.open_project(tmp_path / "second.doeproj", ask=False)
        assert w.tasks.wait(300)
        assert _same({n: fr.to_dict() for n, fr in w.fits.items()}, {n: fr.to_dict() for n, fr in win.fits.items()})
        assert _same(w.opt_result, win.opt_result)
    finally:
        dispose(w)
    assert all(p is None or p.isEnabled() for p in win.pages)


def test_a_demo_opened_during_the_restore_proceeds(win, app, tmp_path):
    tutorial_project("08_turning").save(tmp_path / "first.doeproj")
    assert win.open_project(tmp_path / "first.doeproj", ask=False)
    assert win.tasks.busy
    assert win.open_demo("cake")
    assert win.demo is not None and not win.messages
    assert win.tasks.wait(300)
    assert not win.messages and win.fits and win.opt_result
    assert set(win.fits) == set(win.project.response_names)


def test_other_jobs_still_refuse_a_new_project(win, app, tmp_path):
    """Only the restore gives way: a running fit keeps the 'calculation running' message."""
    tutorial_project("08_turning").save(tmp_path / "first.doeproj")
    win.set_project(tutorial_project("08_turning"), None)
    win.go_to(ANALYSIS)
    win.page(AnalysisPage).run_fit()
    assert win.tasks.busy and not win._restoring
    assert not win.open_project(tmp_path / "first.doeproj", ask=False)
    assert win.messages and win.project.name == "08_turning"
    assert win.tasks.wait(300)


def test_restore_reports_the_warnings_of_modeli_uydur(app, tmp_path):
    """A saturated model: 'Modeli uydur' shows its warnings in a box, on Analiz and behind the bell; the
    restore of the saved project shows the same lines on Analiz and the bell and says so in the status."""
    from doe_gui.texts import RESTORE_WARNINGS

    p = tutorial_project("08_turning")
    names = [f["name"] for f in p.factors]
    p.fit.update(model="quadratic", refine=False)
    keep = p.worksheet[: len(names) * (len(names) + 3) // 2 + 1]   # as many runs as quadratic terms
    p.worksheet = [dict(r, Extra=None) for r in keep]
    p.responses.append({"name": "Extra", "unit": ""})   # never measured: skipped by the fit
    w = window(tmp_path, "a")
    try:
        w.set_project(p, None)
        w.go_to(ANALYSIS)
        w.page(AnalysisPage).run_fit()
        assert w.tasks.wait(300)
        boxed = w.messages[-1]
        assert boxed[0] == "Model uyarısı"
        expected = w.model_warnings()
        assert expected and boxed[1] == "\n\n".join(expected)
        skipped_status = w.status_label.text()
        assert w.save_to(tmp_path / "sat.doeproj")
    finally:
        dispose(w)
    w = window(tmp_path, "b")
    try:
        assert w.open_project(tmp_path / "sat.doeproj", ask=False)
        assert w.tasks.wait(300)
        assert not w.messages   # opening shows no box
        assert w.model_warnings() == expected
        assert not w.band_warnings.dot.isHidden()   # the bell carries its dot
        status = w.status_label.text()
        assert RESTORE_WARNINGS in status
        skipped = skipped_status.split("(", 1)[1]
        assert skipped in status   # the same 'no data, skipped: ...' list as after 'Modeli uydur'
        w.go_to(ANALYSIS)
        ap = w.page(AnalysisPage)
        settle(app)
        shown = ap.warn_label.text()
        assert ap.warn_label.isVisibleTo(w)
        for line in expected:
            assert line in shown
    finally:
        dispose(w)
