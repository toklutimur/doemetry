# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""A derived response that uses only factors is evaluated exactly by the optimiser and the Monte
Carlo (``doe.optimize.formula_model``); one that uses a measured response keeps its regression.
Known result: the value is the product of the factor values at the optimum, to rounding."""

import importlib.util
import json

import numpy as np
import pytest

from doe.cli import main as cli_main
from doe.factors import FactorSet
from doe.optimize import FormulaModel, evaluate_models, factor_only, probability_of_failure
from doe_gui import engine
from doe_gui.resources import examples_dir

EX = examples_dir()
PRODUCT = "[Temperature] * [Time] * [Catalyst]"


def _run(tmp_path, derived):
    assert cli_main(["design", "--config", str(EX / "design.json"), "--out", str(tmp_path / "design.csv")]) == 0
    spec = importlib.util.spec_from_file_location("mk", EX / "make_responses.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main([str(EX / "design.json"), str(tmp_path / "design.csv"), str(tmp_path / "responses.csv")]) == 0
    cfg = json.loads((EX / "fit.json").read_text(encoding="utf-8"))
    cfg.update(responses=["Yield", "Impurity", *derived], derived=derived, refine=False)
    (tmp_path / "fit.json").write_text(json.dumps(cfg), encoding="utf-8")
    assert cli_main(["fit", "--config", str(tmp_path / "fit.json"), "--data", str(tmp_path / "responses.csv"),
                     "--out", str(tmp_path / "model.json")]) == 0
    opt = json.loads((EX / "optimize.json").read_text(encoding="utf-8"))
    opt["goals"]["Prod"] = {"goal": "maximize", "low": 1000, "target": 240000, "weight": 1}
    opt["monte_carlo"] = {"n": 200, "seed": 3, "distributions": {"Temperature": {"type": "normal", "sd": 2}}}
    (tmp_path / "optimize.json").write_text(json.dumps(opt), encoding="utf-8")
    assert cli_main(["optimize", "--model", str(tmp_path / "model.json"), "--config", str(tmp_path / "optimize.json"),
                     "--out", str(tmp_path / "result.json")]) == 0
    return (json.loads((tmp_path / "model.json").read_text()), json.loads((tmp_path / "result.json").read_text()))


def test_cli_optimum_of_a_factor_only_derived_response_is_the_exact_product(tmp_path):
    model, res = _run(tmp_path, {"Prod": PRODUCT, "Ratio": "[Yield] / [Impurity]"})
    x = res["x_natural"]
    assert res["predicted"]["Prod"] == pytest.approx(x["Temperature"] * x["Time"] * x["Catalyst"], rel=1e-12)
    assert res["evaluated_from_formula"] == ["Prod"]
    assert model["responses"]["Prod"]["evaluated_from_formula"] is True
    assert "evaluated_from_formula" not in model["responses"]["Ratio"]   # uses measured responses: regression
    assert model["derived"] == {"Prod": PRODUCT}


def test_model_without_a_factor_only_derived_response_is_unchanged(tmp_path):
    """Only a measured-response formula: no flag, no ``derived`` key, no ``evaluated_from_formula``."""
    model, res = _run(tmp_path, {"Ratio": "[Yield] / [Impurity]", "Prod": "[Yield] * 2 + [Temperature]"})
    assert "derived" not in model and "evaluated_from_formula" not in res
    assert not any("evaluated_from_formula" in d for d in model["responses"].values())


def test_gui_engine_equals_cli_for_a_factor_only_derived_response(tmp_path):
    _, cli_res = _run(tmp_path, {"Prod": PRODUCT})
    p = engine.example_project()
    p.responses.append({"name": "Prod", "abbr": "P", "unit": "", "formula": PRODUCT, "derived": True})
    p.recompute_derived()
    p.fit["refine"] = False
    p.goals["Prod"] = {"goal": "maximize", "low": 1000, "target": 240000, "weight": 1}
    p.optimizer["monte_carlo"]["enabled"] = False
    res = engine.run_optimization(p, engine.fit_all(p))
    x = res["x_natural"]
    assert res["evaluated_from_formula"] == ["Prod"]
    assert res["predicted"]["Prod"] == pytest.approx(x["Temperature"] * x["Time"] * x["Catalyst"], rel=1e-12)
    for n in x:
        assert x[n] == pytest.approx(cli_res["x_natural"][n], rel=1e-6)


def test_factor_only_follows_chains_and_stops_at_measured_responses():
    f = {"A": "[x] * [y]", "B": "[A] + 1", "C": "[A] / [Yield]", "D": "[C] * 2", "E": "[E] + 1"}
    assert factor_only(f, ["x", "y"]) == ["A", "B"]
    assert factor_only({"Q": "[x] + [y]"}, ["x", "y"], qualitative=["y"]) == []   # qualitative: a problem


def test_formula_model_chain_and_division_by_zero():
    fs = FactorSet.from_dicts([{"name": "x", "low": 0, "high": 4}, {"name": "y", "low": -2, "high": 2}])
    f = {"A": "[x] * [y]", "B": "[A] + 1", "R": "1 / [y]"}
    m = FormulaModel("B", f, fs)
    # coded (1, 0.5) is x = 4, y = 1; coded (-1, -1) is x = 0, y = -2
    np.testing.assert_allclose(m.predict([[1.0, 0.5], [-1.0, -1.0], [0.0, 0.0]]), [5.0, 1.0, 1.0], rtol=0, atol=1e-12)
    assert np.isnan(FormulaModel("R", f, fs).predict([[0.0, 0.0]])[0])   # y = 0: no value
    with pytest.raises(ValueError):
        FormulaModel("Z", {"Z": "[Yield]"}, fs)


def test_monte_carlo_pushes_factors_through_the_formula_without_noise():
    fs = FactorSet.from_dicts([{"name": "x", "low": 0, "high": 10}, {"name": "y", "low": 0, "high": 10}])
    models = {"P": FormulaModel("P", {"P": "[x] * [y]"}, fs)}
    sp = [4.0, 5.0]   # P = 20 exactly, with fixed distributions
    for noise in (True, False):
        below = probability_of_failure(models, {"P": {"low": 20.5}}, fs, sp, {}, 50, 1, noise)
        above = probability_of_failure(models, {"P": {"low": 19.5}}, fs, sp, {}, 50, 1, noise)
        assert below["probability_of_failure"] == 1.0 and above["probability_of_failure"] == 0.0
    # a spread on x: failures are exactly the samples with x * 5 < 20, i.e. x < 4: about half
    r = probability_of_failure(models, {"P": {"low": 20.0}}, fs, sp, {"x": {"type": "normal", "sd": 0.5}}, 4000, 1)
    assert abs(r["probability_of_failure"] - 0.5) < 0.03
    assert r["probability_of_failure"] == probability_of_failure(
        models, {"P": {"low": 20.0}}, fs, sp, {"x": {"type": "normal", "sd": 0.5}}, 4000, 1, False)["probability_of_failure"]


def test_evaluate_models_swaps_only_the_factor_only_responses():
    fs = FactorSet.from_dicts([{"name": "x", "low": 0, "high": 4}])
    models = {"Y": object(), "P": object(), "R": object()}
    swapped = evaluate_models(models, {"P": "[x] * 2", "R": "[Y] / [x]"}, fs)
    assert swapped == ["P"] and isinstance(models["P"], FormulaModel) and not isinstance(models["R"], FormulaModel)
    assert evaluate_models(models, None, fs) == []


def test_contour_and_sweet_spot_grids_use_the_formula():
    """The plots and the report must agree with the optimum table: every contour value is the
    product of the grid's factor values, and the sweet-spot goal test sees those values."""
    p = engine.example_project()
    p.responses.append({"name": "Prod", "abbr": "P", "unit": "", "formula": PRODUCT, "derived": True})
    p.recompute_derived()
    p.fit["refine"] = False
    p.goals = {"Prod": {"goal": "maximize", "low": 60000, "target": 240000, "weight": 1}}
    p.optimizer["monte_carlo"]["enabled"] = False
    fits = engine.fit_all(p)
    res = engine.run_optimization(p, fits)
    fs = engine.factor_set(p)
    base = np.asarray(res["x_coded"])
    cat = float(fs[2].to_natural(base[2]))
    X, Y, Z = engine.contour_grid(p, fits, res, "Prod", "Temperature", "Time", n=7)
    np.testing.assert_allclose(Z, X * Y * cat, rtol=1e-12, atol=0)
    # a goal limit between the exact product and the fitted surface at the cell where they differ
    # most, so the two models classify cells differently (a vacuous limit would hide a revert)
    g = np.linspace(-1.0, 1.0, 7)
    A, B = np.meshgrid(g, g)
    coded = np.tile(base, (A.size, 1))
    coded[:, 0], coded[:, 1] = A.ravel(), B.ravel()
    fitted = fits["Prod"].model.predict(coded).reshape(A.shape)
    exact = X * Y * cat
    k = np.unravel_index(np.argmax(np.abs(fitted - exact)), exact.shape)
    low = float((fitted[k] + exact[k]) / 2)
    p.goals["Prod"] = {"goal": "maximize", "low": low, "target": float(exact.max()) * 2, "weight": 1}
    X, Y, met, _classes, n_goals = engine.sweet_spot_grid(p, fits, "Temperature", "Time", base, n=7)
    goal = engine.goals(p, fits)[0]
    np.testing.assert_array_equal(met, engine.goal_met(goal, exact).astype(int))
    assert (met != engine.goal_met(goal, fitted).astype(int)).any()   # the fitted surface would differ
    assert n_goals == 1
