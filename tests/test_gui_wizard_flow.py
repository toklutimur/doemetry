# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Design wizard, headless, driven through its widgets: the tutorial designs whose run count is a
choice (06 cookies: 26-run constrained D-optimal with a 3-level categorical factor; 07 cress:
12-run Plackett-Burman for 7 factors), a derived response whose formula names factors before they
exist (08 turning), and the saturated-design warning in the selection step and at Bitir."""

import csv
import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings  # noqa: E402

from doe.cli import main as cli_main  # noqa: E402
from gui_support import dispose  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402

TUTORIALS = Path(__file__).resolve().parent.parent / "tutorials"


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


def _pump(app):
    app.processEvents()
    app.processEvents()


def _type(app, grid, row, col, text):
    grid.table.item(row, col).setText(text)
    _pump(app)


def _add(app, grid, name):
    n = grid.table.rowCount() - 1
    _type(app, grid, n, 0, name)
    return n


def _add_factor(app, wiz, f):
    n = _add(app, wiz.factors, f["name"])
    if f.get("kind") == "categorical":
        kind = wiz.factors.table.cellWidget(n, 3)
        kind.setCurrentIndex(kind.findData("categorical"))
        _pump(app)
        _type(app, wiz.factors, n, 4, ", ".join(f["levels"]))
    else:
        _type(app, wiz.factors, n, 4, f"{f['low']} - {f['high']}")


def _to_factors(app, win, objective, responses):
    wiz = win.new_design()
    wiz.tiles[objective].click()
    assert wiz.next(), win.messages
    for name in responses:
        _add(app, wiz.responses, name)
    assert wiz.next(), win.messages
    return wiz


def _recompute(win, wiz):
    wiz.compute_candidates()
    assert win.tasks.wait(120)


def _tutorial(key):
    return json.loads((TUTORIALS / key / "design.json").read_text(encoding="utf-8"))


def _cli_rows(tmp_path, factors, request):
    (tmp_path / "d.json").write_text(json.dumps({"factors": factors, "design": request}), encoding="utf-8")
    assert cli_main(["design", "--config", str(tmp_path / "d.json"), "--out", str(tmp_path / "d.csv")]) == 0
    with open(tmp_path / "d.csv", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _same_rows(worksheet, rows, names):
    """Worksheet rows == design CSV rows (in standard order), factor by factor."""
    ws = sorted(worksheet, key=lambda r: r["std_order"])
    ref = sorted(rows, key=lambda r: int(r["std_order"]))
    assert len(ws) == len(ref)
    for g, c in zip(ws, ref):
        for name in names:
            v = g[name]
            assert (v == c[name]) if isinstance(v, str) else (v == float(c[name])), (name, v, c[name])


def test_tutorial_06_cookies_26_run_constrained_d_optimal_from_the_wizard(app, win, tmp_path):
    cfg = _tutorial("06_cookies")
    want = cfg["design"]
    wiz = _to_factors(app, win, "rsm", ["Diameter", "Taste"])
    for f in cfg["factors"]:
        _add_factor(app, wiz, f)
    assert wiz.project.engine_factors() == cfg["factors"]
    wiz.constraint_check.setChecked(True)
    _pump(app)
    t = wiz.constraint_table
    cols = {t.horizontalHeaderItem(j).text(): j for j in range(t.columnCount())}
    (con,) = want["constraints"]
    for name, coef in con["coefficients"].items():
        t.item(0, cols[name]).setText(str(coef))
        _pump(app)
    t.item(0, cols["Sınır"]).setText(str(con["rhs"]))
    _pump(app)
    (got,) = wiz.project.engine_constraints()
    assert ({k: v for k, v in got["coefficients"].items() if v}, got["type"], got["rhs"]) == \
        (con["coefficients"], con["type"], con["rhs"])
    assert wiz.next(), win.messages
    assert win.tasks.wait(120)
    # the run-count control is there for the D-Optimal candidate (rsm offers no Plackett-Burman)
    assert wiz.dopt_runs.isVisibleTo(wiz) and not wiz.pb_combo.isVisibleTo(wiz)
    assert wiz.options_form.labelForField(wiz.dopt_runs).text() == "D-Optimal deney:"
    assert wiz.dopt_runs.value() == 0 and wiz.dopt_runs.text() == "Otomatik"
    assert wiz.candidate("d_optimal")["design_runs"] == 18 + 3   # automatic: model terms + 3
    wiz.center_spin.setValue(want["center_points"])
    wiz.dopt_runs.setValue(want["runs"])
    _recompute(win, wiz)
    c = wiz.candidate("d_optimal")
    assert wiz.selected_key == "d_optimal" and c["group"] == "recommended"
    assert (c["total_runs"], c["n_terms"], c["df"]["residual"], c["saturated"]) == (26, 18, 8, False)
    assert {s["key"] for s in wiz.candidates["skipped"]} == {"ccf", "ccc", "bbd"}   # categorical + constraint
    assert not wiz.saturated_note.isVisibleTo(wiz)
    request = c["request"]
    for key in ("type", "runs", "center_points", "model"):
        assert request[key] == want[key], key
    assert wiz.next() and wiz.finish(), win.messages
    assert win.tasks.wait(120)
    p = win.project
    assert len(p.worksheet) == 26
    assert all(0.1 * r["OvenTemp"] + r["BakeTime"] <= 32 + 1e-9 for r in p.worksheet)
    assert {r["Fat"] for r in p.worksheet} == set(cfg["factors"][0]["levels"])
    assert p.design["runs"] == 26 and p.design["center_points"] == 0
    # GUI == CLI for the same request (the engine mirror)
    _same_rows(p.worksheet, _cli_rows(tmp_path, p.engine_factors(), request), p.factor_names)


def test_tutorial_07_cress_12_run_plackett_burman_from_the_wizard(app, win):
    cfg = _tutorial("07_cress")
    want = cfg["design"]
    wiz = _to_factors(app, win, "screening", ["Germination"])
    for f in cfg["factors"]:
        _add_factor(app, wiz, f)
    assert wiz.project.engine_factors() == cfg["factors"]
    assert wiz.next(), win.messages
    assert win.tasks.wait(120)
    assert wiz.pb_combo.isVisibleTo(wiz) and wiz.dopt_runs.isVisibleTo(wiz)
    assert wiz.options_form.labelForField(wiz.pb_combo).text() == "Plackett-Burman deney:"
    # 7 factors: sizes with at least 8 runs, multiples of 4
    assert [wiz.pb_combo.itemData(i) for i in range(wiz.pb_combo.count())] == [0, 8, 12, 16, 20, 24, 28, 32, 36]
    assert wiz.pb_combo.itemText(2) == "12 deney"
    wiz.center_spin.setValue(want["center_points"])
    _recompute(win, wiz)
    smallest = wiz.candidate("pb")
    assert (smallest["total_runs"], smallest["df"]["residual"], smallest["saturated"]) == (8, 0, True)
    wiz.pb_combo.setCurrentIndex(wiz.pb_combo.findData(want["runs"]))
    _recompute(win, wiz)
    wiz.select_candidate("pb")
    c = wiz.candidate()
    assert (c["total_runs"], c["n_terms"], c["df"]["residual"], c["saturated"]) == (12, 8, 4, False)
    assert c["group"] != "not_met" and not wiz.saturated_note.isVisibleTo(wiz)
    assert (c["request"]["type"], c["request"]["runs"], c["request"]["center_points"]) == \
        (want["type"], want["runs"], want["center_points"])
    assert wiz.next() and wiz.finish(), win.messages
    assert win.tasks.wait(120)
    p = win.project
    assert p.design["pb_runs"] == 12
    # the same 12 runs as the tutorial's design.csv (only the random run order depends on the seed)
    with open(TUTORIALS / "07_cress" / "design.csv", newline="", encoding="utf-8") as fh:
        _same_rows(p.worksheet, list(csv.DictReader(fh)), p.factor_names)


def test_tutorial_08_formula_naming_factors_is_taken_at_the_responses_step(app, win):
    cfg = _tutorial("08_turning")
    formula = "[CuttingSpeed] * [Feed] * [DepthOfCut]"
    wiz = win.new_design()
    wiz.tiles["rsm"].click()
    assert wiz.next()
    _add(app, wiz.responses, "Ra")
    n = _add(app, wiz.responses, "RemovalRate")
    # a syntax error is still refused at once
    _type(app, wiz.responses, n, 8, "[CuttingSpeed] * * 2")
    assert win.messages and "okunamadı" in win.messages[-1][1]
    assert not wiz.project.derived_formulas()
    win.messages.clear()
    _type(app, wiz.responses, n, 8, formula)
    assert not win.messages, win.messages   # no factor exists yet, the names wait for step 3
    assert wiz.project.derived_formulas() == {"RemovalRate": formula}
    assert not wiz.responses.errors.isVisibleTo(wiz), wiz.responses.errors.text()
    assert wiz.next(), win.messages
    # a name that is still unknown when the factors step is left: a clear message, no step change
    for f in cfg["factors"][:2]:
        _add_factor(app, wiz, f)
    assert not wiz.next()
    title, text = win.messages[-1]
    assert "Yanıt formüllerini düzeltin" in text and "'DepthOfCut' bir faktör veya yanıt değil" in text
    _add_factor(app, wiz, cfg["factors"][2])
    win.messages.clear()
    assert wiz.next(), win.messages
    assert win.tasks.wait(120)
    wiz.select_candidate("bbd")
    assert wiz.candidate()["total_runs"] == 15
    assert wiz.next() and wiz.finish(), win.messages
    assert win.tasks.wait(120)
    p = win.project
    assert p.response_names == ["Ra", "RemovalRate"] and p.derived_formulas() == {"RemovalRate": formula}
    assert len(p.worksheet) == 15
    for r in p.worksheet:
        assert r["RemovalRate"] == pytest.approx(r["CuttingSpeed"] * r["Feed"] * r["DepthOfCut"], rel=1e-12)


def test_saturated_design_is_warned_in_the_selection_step_and_at_finish(app, win):
    # 2^(5-1) resolution V: 16 runs for the 16-term interaction model, no centre points
    wiz = _to_factors(app, win, "characterization", ["Y"])
    for name in "ABCDE":
        _add_factor(app, wiz, {"name": name, "low": 0, "high": 1})
    assert wiz.next(), win.messages
    assert win.tasks.wait(120)
    wiz.center_spin.setValue(0)
    _recompute(win, wiz)
    wiz.show()
    wiz.select_candidate("frac_fac_v")
    _pump(app)
    c = wiz.candidate()
    assert (c["total_runs"], c["n_terms"], c["df"]["residual"], c["saturated"]) == (16, 16, 0, True)
    note = wiz.saturated_note
    assert note.isVisible()
    assert note.text().startswith("Doymuş tasarım: Deney sayısı (16) model terim sayısına (16) eşit veya daha az")
    # readable: the wrapped text gets the height it needs and stays inside the dialog
    assert note.height() >= note.heightForWidth(note.width())
    assert note.mapTo(wiz, note.rect().bottomRight()).y() <= wiz.height()
    # a design with residual degrees of freedom hides the warning again
    wiz.select_candidate("full_fac")
    _pump(app)
    assert wiz.candidate()["saturated"] is False and not note.isVisible()
    wiz.select_candidate("frac_fac_v")
    _pump(app)
    assert wiz.next()
    win.messages.clear()
    assert wiz.finish()   # non-interactive confirm answers yes and records the question
    assert win.tasks.wait(120)
    asked = [text for title, text in win.messages if title == "Onay"]
    assert asked and "Doymuş tasarım: Deney sayısı (16)" in asked[0] and "yine de oluşturulsun mu?" in asked[0]
    assert len(win.project.worksheet) == 16


def test_run_count_skip_reasons_are_turkish():
    from doe.design.select import candidate_designs
    from doe.factors import FactorSet
    from doe_gui.texts import candidate_reason

    fs = FactorSet.from_dicts([{"name": f"X{i}", "low": 0, "high": 1} for i in range(9)])
    reasons = {s["key"]: candidate_reason(s["reason"])
               for s in candidate_designs(fs, "screening", {"pb_runs": 8, "optimal_runs": 5})["skipped"]}
    assert reasons == {"pb": "deney sayısı bu kadar faktör için çok küçük",
                       "d_optimal": "deney sayısı model terim sayısından az"}
