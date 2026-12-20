# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""A saturated model (runs == terms, no residual degrees of freedom) is never refined."""
import numpy as np

from doe.design import full_factorial
from doe.design.diagnostics import design_diagnostics, diagnostic_warnings
from doe.design.factorial import fractional_factorial
from doe.fit import backward_eliminate, fit_response
from doe.terms import expand_model

NAMES = list("ABCDE")


def _data():
    d = fractional_factorial(5, 1).coded                     # 2^(5-1): 16 runs
    rng = np.random.default_rng(3)
    y = (10 + 3 * d[:, 0] - 2 * d[:, 1] + 1.5 * d[:, 2] + 1.0 * d[:, 3] + 1.2 * d[:, 0] * d[:, 1]
         + rng.normal(0, 0.06, len(d)))
    return d, y


def test_saturated_model_is_not_refined():
    d, y = _data()
    terms = expand_model("interaction", 5)
    assert len(terms) == len(d) == 16
    model, hist = backward_eliminate(d, y, terms, NAMES)
    assert len(model.terms) == 16 and len(hist) == 1       # nothing eliminated
    assert hist[0]["saturated"] is True and "saturated" in hist[0]["reason"]
    assert not np.isfinite(hist[0]["Q2"])                    # Q2 undefined
    assert model.df_residual == 0 and "saturated" in model.warnings()[0]


def test_unsaturated_linear_model_still_refines_to_planted_terms():
    d, y = _data()
    model, hist = backward_eliminate(d, y, expand_model("linear", 5), NAMES)
    assert set(model.term_names) == {"1", "A", "B", "C", "D"} or set(model.term_names) >= {"A", "B", "C", "D"}
    assert "E" not in model.term_names and "saturated" not in hist[0]
    assert model.warnings() == []


def test_design_diagnostics_warns_when_runs_not_above_parameters():
    d = fractional_factorial(5, 1).coded
    sat = design_diagnostics(d, expand_model("interaction", 5))     # 16 runs, 16 parameters
    assert sat["saturated"] is True and "saturated" in diagnostic_warnings(sat)[0]
    over = design_diagnostics(d, expand_model("linear", 5))          # 16 runs, 6 parameters
    assert "saturated" not in over and diagnostic_warnings(over) == []
    under = design_diagnostics(full_factorial(2, 3).coded, expand_model("quadratic", 3))  # 8 runs, 10 params
    assert under["saturated"] is True and under["singular"] is True


def test_cli_design_info_carries_the_warning(tmp_path):
    import json
    from doe.cli import main
    cfg = {"factors": [{"name": n, "low": 0, "high": 1} for n in NAMES],
           "design": {"type": "fractional_factorial", "p": 1, "center_points": 0, "model": "interaction"}}
    (tmp_path / "c.json").write_text(json.dumps(cfg))
    main(["design", "--config", str(tmp_path / "c.json"), "--out", str(tmp_path / "d.csv"),
          "--info", str(tmp_path / "i.json")])
    info = json.loads((tmp_path / "i.json").read_text())
    assert info["diagnostics"]["saturated"] is True and "saturated" in info["warnings"][0]


def test_fit_response_warns_only_when_saturated():
    d, y = _data()
    assert fit_response(d, y, expand_model("interaction", 5), NAMES).warnings()
    assert not fit_response(d, y, expand_model("linear", 5), NAMES).warnings()
