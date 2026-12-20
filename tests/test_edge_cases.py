# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Edge-case robustness of the ``doe`` engine, its CLI and the GUI engine mirror.

Every case ends in a correct number (checked against a closed form or an independent reference:
``numpy.linalg.lstsq``, ``scipy.stats.f_oneway``) or in a clean, named engine error (a
``ValueError`` subclass; the CLI prints ``error: ...`` and exits 2, never a traceback). A NaN may
appear only where it is documented ("undefined", e.g. t / p with 0 residual degrees of freedom) and
is ``null`` in the CLI's strict JSON; an inf never appears.

The same data goes through three doors and must agree: the ``doe`` API (``fit_response``), the CLI
(``doe.cli.main``) and ``doe_gui.engine.fit_all``. Deliberate differences (``doe_gui/AGENTS.md``):
the GUI skips a response with fewer than 2 numeric values where the CLI fails.
"""

from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from scipy import stats

from doe.cli import _clean
from doe.cli import main as cli_main
from doe.factors import FactorSet
from doe.fit import fit_response
from doe.terms import expand_model
from doe_gui import engine
from doe_gui.project import Project
from doe_gui.texts import error_message

CONT = [{"name": "A", "low": 0, "high": 10}, {"name": "B", "low": 0, "high": 10}]
GRID3 = [(a, b) for a in (0.0, 5.0, 10.0) for b in (0.0, 5.0, 10.0)]
CENTER2 = [(5.0, 5.0), (5.0, 5.0)]


# --- three doors ---------------------------------------------------------------------------------

def _api(factors, rows, model="quadratic", resp="Y"):
    """``fit_response`` as ``cmd_fit`` calls it (rows: factor values then the response)."""
    fs = FactorSet.from_dicts(factors)
    k = len(fs)
    coded = fs.to_coded([[r[i] for i in range(k)] for r in rows])
    y = np.array([math.nan if r[k] is None else r[k] for r in rows], dtype=float)
    terms = expand_model(model, k, fs.names, fs.qual)
    return fit_response(coded, y, terms, fs.names, resp, "mlr", None, "loo", 7, fs.qual)


def _cli(tmp_path, capsys, factors, rows, model="quadratic", resp="Y"):
    """(exit code, model JSON or None, stderr) of ``python -m doe fit`` run in-process."""
    names = [f["name"] for f in factors]
    with open(tmp_path / "data.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(names + [resp])
        for r in rows:
            w.writerow(["" if v is None else repr(v) if isinstance(v, float) else v for v in r])
    (tmp_path / "fit.json").write_text(json.dumps({"factors": factors, "responses": [resp], "model": model}))
    capsys.readouterr()
    rc = cli_main(["fit", "--config", str(tmp_path / "fit.json"), "--data", str(tmp_path / "data.csv"),
                   "--out", str(tmp_path / "model.json")])
    err = capsys.readouterr().err
    if rc != 0:
        return rc, None, err
    # strict JSON: a NaN/inf literal would raise here
    out = json.loads((tmp_path / "model.json").read_text(encoding="utf-8"), parse_constant=_no_constant)
    return rc, out["responses"][resp], err


def _no_constant(name):
    raise AssertionError(f"non-strict JSON constant {name}")


def _project(factors, rows, model="quadratic", resp="Y"):
    p = Project()
    p.factors = []
    for f in factors:
        if f.get("kind") == "categorical":
            p.factors.append({"name": f["name"], "unit": "", "kind": "categorical", "levels": list(f["levels"])})
        else:
            p.factors.append({"name": f["name"], "unit": "", "kind": "continuous", "low": f["low"], "high": f["high"]})
    p.responses = [{"name": resp, "unit": ""}]
    names = [f["name"] for f in factors] + [resp]
    p.worksheet = [{"run_order": i, "std_order": i, "run_type": "x", **dict(zip(names, r))}
                   for i, r in enumerate(rows, 1)]
    p.fit.update(model=model, refine=False)   # the API and CLI doors fit the full model
    return p


def _gui(factors, rows, model="quadratic", resp="Y"):
    return engine.fit_all(_project(factors, rows, model, resp))[resp].model


def three(tmp_path, capsys, factors, rows, model="quadratic"):
    """The same fit through the API, the CLI and the GUI engine; the three must agree. Returns
    (API model, the model as a strict-JSON dict from the CLI)."""
    api = _api(factors, rows, model)
    rc, cli, err = _cli(tmp_path, capsys, factors, rows, model)
    assert rc == 0, err
    gui = _gui(factors, rows, model)
    assert _clean(api.to_dict()) == cli, "API != CLI"
    assert _clean(gui.to_dict()) == cli, "GUI != CLI"
    return api, cli


def _walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{path}/{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from _walk(v, f"{path}[{i}]")
    else:
        yield path, obj


def no_inf(obj):
    bad = [p for p, v in _walk(obj) if isinstance(v, float) and math.isinf(v)]
    assert not bad, f"inf in {bad}"


def nulls(model_dict) -> set[str]:
    """Paths of the NaN (null) values of a CLI model dict."""
    return {p for p, v in _walk(model_dict) if v is None}


# --- response data ---------------------------------------------------------------------------------

@pytest.mark.parametrize("c", [3.0, 0.1, 7.7, -2.5, 1e-9, 1e6 + 0.1])
def test_constant_response_has_undefined_fit_statistics(tmp_path, capsys, c):
    """A constant response has SS_total = 0, so R2, R2adj, Q2, the F tests, the validity and every
    t / p are undefined (null), at any level: 7.7 repeated has a mean that differs from 7.7 in
    the last bit, which used to give R2 = -4.9 (SS_total ~ 1e-30 instead of 0)."""
    rows = [(a, b, c) for a, b in GRID3 + CENTER2]
    api, cli = three(tmp_path, capsys, CONT, rows)
    s = cli["summary"]
    for key in ("R2", "R2adj", "Q2", "model_validity", "reproducibility"):
        assert s[key] is None, key
    for part in ("regression", "lack_of_fit"):
        assert cli["anova"][part]["F"] is None and cli["anova"][part]["p"] is None
    assert cli["anova"]["regression"]["SS"] == 0.0
    assert all(co["t"] is None and co["p"] is None for co in cli["coefficients"])
    tol = 1e-12 * max(1.0, abs(c))
    assert cli["coef"][0] == pytest.approx(c, abs=tol)
    assert np.allclose(cli["coef"][1:], 0.0, atol=tol)
    assert s["df_residual"] == 5 and s["n"] == 11
    no_inf(cli)


def test_constant_response_real_variation_is_not_mistaken_for_constant():
    """The constant test is rounding-sized: 1e6 plus a 1e-3 wiggle is a real response."""
    rows = [(a, b, 1e6 + 1e-3 * (a + 2 * b)) for a, b in GRID3]
    m = _api(CONT, rows, "linear")
    assert m.summary["R2"] == pytest.approx(1.0, abs=1e-9)
    assert m.coef[1] == pytest.approx(1e-3 * 5.0, rel=1e-6)   # +-1 coded = +-5 natural


def test_two_runs_fit_exactly_and_flag_the_undefined(tmp_path, capsys):
    """n = 2, linear model: rank 2 of 3 columns, 0 residual df. The line through both points is
    exact (R2 = 1); everything that needs a residual variance is undefined."""
    rows = [(0.0, 0.0, 1.0), (10.0, 10.0, 2.0)]
    api, cli = three(tmp_path, capsys, CONT, rows, "linear")
    s = cli["summary"]
    assert s["n"] == 2 and s["rank"] == 2 and s["df_residual"] == 0 and s["R2"] == 1.0
    for key in ("R2adj", "Q2", "s_residual", "t_crit", "model_validity", "reproducibility"):
        assert s[key] is None, key
    np.testing.assert_allclose(api.predict(np.array([[-1.0, -1.0], [1.0, 1.0]])), [1.0, 2.0], atol=1e-12)
    # minimum-norm solution of [1 -1 -1; 1 1 1] c = [1 2]: no weight on the unused direction
    np.testing.assert_allclose(cli["coef"], [1.5, 0.25, 0.25], atol=1e-12)
    assert all(co["se"] is None and co["t"] is None and co["p"] is None for co in cli["coefficients"])
    no_inf(cli)


def test_saturated_model_is_exact_with_undefined_inference(tmp_path, capsys):
    """2^2 with the interaction model: 4 runs, 4 parameters, 0 residual df. Coefficients are the
    closed-form contrasts, R2 = 1 and the leverage is 1 everywhere; se / t / p / CI, R2adj, Q2
    and s are undefined, never inf and never a finite made-up number."""
    y = {(-1, -1): 10.0, (1, -1): 14.0, (-1, 1): 9.0, (1, 1): 20.0}
    rows = [(5.0 + 5.0 * a, 5.0 + 5.0 * b, v) for (a, b), v in y.items()]
    api, cli = three(tmp_path, capsys, CONT, rows, "interaction")
    mean = sum(y.values()) / 4
    ca = sum(a * v for (a, b), v in y.items()) / 4
    cb = sum(b * v for (a, b), v in y.items()) / 4
    cab = sum(a * b * v for (a, b), v in y.items()) / 4
    np.testing.assert_allclose(cli["coef"], [mean, ca, cb, cab], atol=1e-12)
    s = cli["summary"]
    assert s["df_residual"] == 0 and s["rank"] == 4 and s["R2"] == pytest.approx(1.0, abs=1e-12)
    for key in ("R2adj", "Q2", "s_residual", "t_crit", "model_validity", "reproducibility"):
        assert s[key] is None, key
    np.testing.assert_allclose(cli["leverage"], 1.0, atol=1e-12)
    np.testing.assert_allclose(cli["residuals"], 0.0, atol=1e-12)
    for co in cli["coefficients"]:
        assert all(co[k] is None for k in ("se", "t", "ci_low", "ci_high", "p")), co
        assert co["coef"] is not None
    assert s["condition_number"] is not None and math.isfinite(s["condition_number"])
    no_inf(cli)


def test_rank_deficient_model_is_the_minimum_norm_fit(tmp_path, capsys):
    """A quadratic model (6 columns) on 4 runs has rank 4: the coefficients are the minimum-norm
    least-squares solution (``numpy.linalg.lstsq``) and the fit reproduces the data."""
    pts = [(-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)]
    y = [3.0, 7.0, 1.0, 12.0]
    rows = [(5.0 + 5.0 * a, 5.0 + 5.0 * b, v) for (a, b), v in zip(pts, y)]
    api, cli = three(tmp_path, capsys, CONT, rows, "quadratic")
    X = np.array([[1, a, b, a * b, a * a, b * b] for a, b in pts], dtype=float)
    ref = np.linalg.lstsq(X, np.array(y), rcond=None)[0]
    np.testing.assert_allclose(cli["coef"], ref, atol=1e-10)
    assert cli["summary"]["rank"] == 4 and cli["summary"]["df_residual"] == 0
    np.testing.assert_allclose(X @ np.array(cli["coef"]), y, atol=1e-10)
    no_inf(cli)


def test_aliased_factors_split_the_effect_evenly(tmp_path, capsys):
    """Two factors that always move together (B = A in every run): rank 2 of 3, the effect is
    shared equally (minimum norm) and the prediction on the line is exact."""
    rows = [(a, a, 4.0 + 3.0 * (a - 5.0) / 5.0) for a in (0.0, 2.5, 5.0, 7.5, 10.0)]
    api, cli = three(tmp_path, capsys, CONT, rows, "linear")
    assert cli["summary"]["rank"] == 2 and cli["summary"]["R2"] == pytest.approx(1.0, abs=1e-12)
    np.testing.assert_allclose(cli["coef"], [4.0, 1.5, 1.5], atol=1e-12)
    no_inf(cli)


def test_only_replicated_runs_give_the_replicate_statistics(tmp_path, capsys):
    """Every run at one setting: only the constant is estimable. R2 = 0, the residual is pure
    error (s = standard deviation of the replicates), the leave-one-out PRESS is (n/(n-1))^2
    SS (Q2 = 1 - 16/9 for n = 4) and the lack-of-fit F is undefined (0 df)."""
    y = np.array([1.0, 1.2, 0.9, 1.1])
    rows = [(5.0, 5.0, float(v)) for v in y]
    api, cli = three(tmp_path, capsys, CONT, rows, "linear")
    s = cli["summary"]
    ss = float(np.sum((y - y.mean()) ** 2))
    assert s["rank"] == 1 and s["df_residual"] == 3
    assert cli["coef"][0] == pytest.approx(y.mean(), abs=1e-12)
    assert np.allclose(cli["coef"][1:], 0.0, atol=1e-12)
    assert s["R2"] == pytest.approx(0.0, abs=1e-12)
    assert s["s_residual"] == pytest.approx(y.std(ddof=1), rel=1e-12)
    assert s["PRESS"] == pytest.approx((4 / 3) ** 2 * ss, rel=1e-12)
    assert s["Q2"] == pytest.approx(1 - 16 / 9, rel=1e-12)
    assert cli["anova"]["pure_error"]["SS"] == pytest.approx(ss, rel=1e-12)
    assert cli["anova"]["lack_of_fit"]["df"] == 0 and cli["anova"]["lack_of_fit"]["F"] is None
    assert s["model_validity"] is None
    se0 = cli["coefficients"][0]["se"]
    assert se0 == pytest.approx(y.std(ddof=1) / 2.0, rel=1e-12)     # s / sqrt(n)
    no_inf(cli)


def test_replicated_design_points_give_closed_form_pure_error(tmp_path, capsys):
    """2^2 plus 3 centre runs, linear model: pure error is the centre runs' scatter."""
    centre = [10.0, 10.4, 9.8]
    cod = [(-1, -1, 8.0), (1, -1, 12.0), (-1, 1, 9.0), (1, 1, 13.5)]
    rows = [(5.0 + 5 * a, 5.0 + 5 * b, v) for a, b, v in cod] + [(5.0, 5.0, v) for v in centre]
    api, cli = three(tmp_path, capsys, CONT, rows, "linear")
    ss_pe = float(np.sum((np.array(centre) - np.mean(centre)) ** 2))
    assert cli["anova"]["pure_error"]["SS"] == pytest.approx(ss_pe, rel=1e-12)
    assert cli["anova"]["pure_error"]["df"] == 2
    no_inf(cli)


def test_all_responses_missing_is_a_named_error_in_every_door(tmp_path, capsys):
    rows = [(a, b, None) for a, b in GRID3]
    with pytest.raises(ValueError, match="fewer than 2 observations"):
        _api(CONT, rows)
    rc, cli, err = _cli(tmp_path, capsys, CONT, rows)
    assert rc == 2 and cli is None
    assert err.startswith("error: ") and "fewer than 2 observations" in err and "Traceback" not in err
    with pytest.raises(engine.EngineInputError, match="Uydurulacak veri yok") as exc:
        _gui(CONT, rows)
    assert "Traceback" not in error_message(exc.value)


def test_one_numeric_value_is_an_error_in_the_cli_and_skipped_by_the_gui(tmp_path, capsys):
    """The documented difference: CLI fails on < 2 values, the GUI skips that response (and
    then raises its 'nothing to fit' error when no other response has data)."""
    rows = [(a, b, 1.0 if i == 0 else None) for i, (a, b) in enumerate(GRID3)]
    rc, _, err = _cli(tmp_path, capsys, CONT, rows)
    assert rc == 2 and "fewer than 2 observations" in err
    with pytest.raises(engine.EngineInputError):
        _gui(CONT, rows)


def test_gui_skips_the_empty_response_and_fits_the_other():
    p = _project(CONT, [(a, b, a + b) for a, b in GRID3], "linear")
    p.responses.append({"name": "Z", "unit": ""})
    fits = engine.fit_all(p)
    assert list(fits) == ["Y"]    # Z has no values: skipped, not an error
    assert fits["Y"].model.summary["R2"] == pytest.approx(1.0, abs=1e-12)


def test_missing_rows_are_dropped_not_zero_filled(tmp_path, capsys):
    """A blank response cell drops that run; the fit equals the fit of the other rows."""
    full = [(a, b, 2.0 + a - 0.5 * b + 0.01 * (i % 3)) for i, (a, b) in enumerate(GRID3)]
    holed = [r if i != 4 else (r[0], r[1], None) for i, r in enumerate(full)]
    api, cli = three(tmp_path, capsys, CONT, holed, "linear")
    ref = _api(CONT, [r for i, r in enumerate(full) if i != 4], "linear")
    assert cli["summary"]["n_missing"] == 1 and cli["summary"]["n"] == 8
    np.testing.assert_allclose(cli["coef"], ref.coef, atol=1e-12)


# --- factor scaling --------------------------------------------------------------------------------

def _truth(a, b):
    """A response in coded units (a, b in [-1, 1]), with a little curvature."""
    return 3.0 + 2.0 * a - 1.5 * b + 0.7 * a * b + 1.1 * a * a + 0.02 * math.sin(7 * a + 3 * b)


CODED_DESIGN = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)] + [(0, 0)]


@pytest.mark.parametrize("lo, hi", [(0.0, 10.0), (0.0, 1e-6), (0.0, 1e6), (999999.0, 1000001.0),
                                    (1e6 - 1e-3, 1e6 + 1e-3), (-10.0, -2.0), (-1e-6, -5e-7),
                                    (-1e6, -999999.0), (-1e6, 1e6)],
                         ids=lambda v: repr(v))
def test_natural_scale_does_not_change_the_coded_fit(tmp_path, capsys, lo, hi):
    """The coefficients are in coded units and the predictions are natural-unit invariant: any
    range (1e-6 or 1e6 wide, offset by 1e6, entirely negative) gives the fit of the coded
    problem within 1e-9 relative."""
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    fac = [{"name": "A", "low": lo, "high": hi}, {"name": "B", "low": lo, "high": hi}]
    rows = [(mid + a * half, mid + b * half, _truth(a, b)) for a, b in CODED_DESIGN]
    ref_rows = [(float(a), float(b), _truth(a, b)) for a, b in CODED_DESIGN]
    ref = _api([{"name": "A", "low": -1, "high": 1}, {"name": "B", "low": -1, "high": 1}], ref_rows)
    api, cli = three(tmp_path, capsys, fac, rows)
    np.testing.assert_allclose(cli["coef"], ref.coef, rtol=1e-9, atol=1e-12)
    for key in ("R2", "R2adj", "Q2", "s_residual"):
        assert cli["summary"][key] == pytest.approx(ref.summary[key], rel=1e-8, abs=1e-12), key
    probe = FactorSet.from_dicts(fac).to_coded([[mid + 0.3 * half, mid - 0.6 * half]])
    # a natural value near 1e6 is stored to ~1e-10, i.e. 1e-7 of a 1e-3 half range
    np.testing.assert_allclose(probe, [[0.3, -0.6]], atol=4 * np.spacing(abs(mid)) / half + 1e-12)
    np.testing.assert_allclose(api.predict(probe), ref.predict(probe), rtol=1e-9)
    no_inf(cli)


@pytest.mark.parametrize("lo, hi", [(0.0, 1e6), (999999.0, 1000001.0), (-10.0, -2.0), (-1e-6, -5e-7)],
                         ids=lambda v: repr(v))
def test_optimum_on_a_bound_is_reached_in_natural_units_at_any_scale(tmp_path, capsys, lo, hi):
    """y rises with A and falls with B: the optimum is the corner (hi, lo) of the natural box."""
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    fac = [{"name": "A", "low": lo, "high": hi}, {"name": "B", "low": lo, "high": hi}]
    rows = [(mid + a * half, mid + b * half, 10.0 + 4.0 * a - 3.0 * b) for a, b in CODED_DESIGN]
    res = _optimize_both(tmp_path, capsys, fac, rows, {"Y": {"goal": "maximize", "low": 0, "target": 17}})
    for r in res:
        assert r["x_natural"]["A"] == pytest.approx(hi, abs=1e-9 * (hi - lo))
        assert r["x_natural"]["B"] == pytest.approx(lo, abs=1e-9 * (hi - lo))
        assert r["predicted"]["Y"] == pytest.approx(17.0, abs=1e-6)


def test_reversed_range_is_a_named_error(tmp_path, capsys):
    bad = [{"name": "A", "low": 10, "high": 0}, {"name": "B", "low": 0, "high": 10}]
    rows = [(a, b, a) for a, b in GRID3]
    with pytest.raises(ValueError, match="high must be greater than low"):
        _api(bad, rows)
    rc, _, err = _cli(tmp_path, capsys, bad, rows)
    assert rc == 2 and "high must be greater than low" in err and "Traceback" not in err


# --- qualitative factors -----------------------------------------------------------------------------

def _two_level_rows(levels):
    """A qualitative factor K (2 levels) and a numeric T, 8 runs, written with level texts or
    with the -1 / +1 numbers for the first / second level."""
    base = [(-1, 0.0, 4.1), (1, 0.0, 6.3), (-1, 10.0, 7.2), (1, 10.0, 10.9),
            (-1, 5.0, 5.0), (1, 5.0, 8.1), (-1, 5.0, 5.4), (1, 5.0, 7.7)]
    return [(levels[0] if k < 0 else levels[1], t, y) for k, t, y in base]


def test_two_level_qualitative_is_bit_identical_to_a_minus_one_plus_one_column(tmp_path, capsys):
    qual = [{"name": "K", "kind": "categorical", "levels": ["lo", "hi"]}, {"name": "T", "low": 0, "high": 10}]
    quant = [{"name": "K", "low": -1, "high": 1}, {"name": "T", "low": 0, "high": 10}]
    # "interaction": a qualitative factor has no square term, so quadratic would differ by K^2
    q_api, q_cli = three(tmp_path, capsys, qual, _two_level_rows(["lo", "hi"]), "interaction")
    (tmp_path / "quant").mkdir()
    n_api, n_cli = three(tmp_path / "quant", capsys, quant,
                         [(float(k), t, y) for k, t, y in _two_level_rows([-1, 1])], "interaction")
    assert q_api.coef.tolist() == n_api.coef.tolist()           # bit for bit, not allclose
    for key in ("summary", "anova", "coefficients", "leverage", "residuals", "terms"):
        assert q_cli[key] == n_cli[key], key


@pytest.mark.parametrize("k", [3, 4, 5])
def test_multi_level_one_way_anova_equals_f_oneway(tmp_path, capsys, k):
    """One qualitative factor of k levels, linear model, unbalanced replicates: the model's
    regression F and p are the one-way ANOVA of the groups (scipy.stats.f_oneway), and with
    sum-to-zero coding the constant is the mean of the level means."""
    rng = np.random.default_rng(100 + k)
    levels = [f"L{i}" for i in range(k)]
    sizes = [3 + (i % 3) for i in range(k)]          # 3, 4, 5, 3, 4 runs
    groups = [rng.normal(10.0 + 2.0 * i, 1.0, size=n) for i, n in enumerate(sizes)]
    rows = [(lv, float(v)) for lv, g in zip(levels, groups) for v in g]
    fac = [{"name": "K", "kind": "categorical", "levels": levels}]
    api, cli = three(tmp_path, capsys, fac, rows, "linear")
    F, p = stats.f_oneway(*groups)
    assert cli["anova"]["regression"]["F"] == pytest.approx(F, rel=1e-9)
    assert cli["anova"]["regression"]["p"] == pytest.approx(p, rel=1e-8)
    assert cli["anova"]["regression"]["df"] == k - 1
    assert cli["anova"]["residual"]["df"] == sum(sizes) - k
    assert cli["coef"][0] == pytest.approx(np.mean([g.mean() for g in groups]), rel=1e-12)
    ss_within = sum(float(np.sum((g - g.mean()) ** 2)) for g in groups)
    assert cli["anova"]["residual"]["SS"] == pytest.approx(ss_within, rel=1e-9)


@pytest.mark.parametrize("constant", [True, False])
def test_reference_level_row_follows_the_other_rows_for_a_constant_response(tmp_path, capsys, constant):
    """k = 3 qualitative factor: for a constant response the reference-level row has t and p
    undefined (null) like every other row, coef / SE / CI unchanged; for a normal response they
    are finite and equal to effect / SE and its two-sided t p-value. API, CLI and GUI engine agree."""
    levels = ["x", "y", "z"]
    ys = {"x": [4.1, 4.5, 3.9], "y": [6.2, 5.8, 6.5], "z": [2.0, 2.4, 1.7]}
    rows = [(lv, 5.0 if constant else v) for lv in levels for v in ys[lv]]
    fac = [{"name": "K", "kind": "categorical", "levels": levels}]
    api, cli = three(tmp_path, capsys, fac, rows, "linear")
    ref, = api.reference_coefficients
    cref, = cli["reference_coefficients"]
    assert cref["term"] == "K[x]" and cref["t"] == (None if constant else cref["t"])
    for c in (ref, cref):
        assert c["se"] is not None and c["coef"] is not None
    if constant:
        assert math.isnan(ref["t"]) and math.isnan(ref["p"])
        assert cref["t"] is None and cref["p"] is None
        assert all(math.isnan(c["t"]) and math.isnan(c["p"]) for c in api.coefficients)
    else:
        assert ref["t"] == pytest.approx(ref["coef"] / ref["se"], rel=1e-12)
        assert ref["p"] == pytest.approx(2 * stats.t.sf(abs(ref["t"]), 6), rel=1e-8)
        assert 0 < ref["p"] < 1


# --- constraints and the optimiser ----------------------------------------------------------------------

def _optimize_both(tmp_path, capsys, factors, rows, goals, constraints=None, limits=None):
    """``optimize`` through the CLI and through ``engine.run_optimization``; both results."""
    rc, model, err = _cli(tmp_path, capsys, factors, rows, "linear")
    assert rc == 0, err
    full = json.loads((tmp_path / "model.json").read_text(encoding="utf-8"))
    cfg = {"goals": goals, **({"constraints": constraints} if constraints else {}), **(limits or {})}
    (tmp_path / "opt.json").write_text(json.dumps(cfg))
    capsys.readouterr()
    rc = cli_main(["optimize", "--model", str(tmp_path / "model.json"), "--config", str(tmp_path / "opt.json"),
                   "--out", str(tmp_path / "res.json")])
    assert rc == 0, capsys.readouterr().err
    cli_res = json.loads((tmp_path / "res.json").read_text(encoding="utf-8"))
    p = _project(factors, rows, "linear")
    p.goals = {n: {"goal": g["goal"], "low": g.get("low"), "target": g.get("target"), "high": g.get("high"),
                   "weight": 1, "critical": False} for n, g in goals.items()}
    p.constraints = list(constraints or [])
    p.optimizer["limits"] = {n: {k: v for k, v in lim.items()} for n, lim in _gui_limits(limits).items()}
    fits = engine.fit_all(p)
    assert full["responses"]["Y"]["coef"] == pytest.approx(fits["Y"].model.coef.tolist(), abs=1e-12)
    return cli_res, engine.run_optimization(p, fits)


def _gui_limits(limits):
    out: dict = {}
    for key in ("lower", "upper"):
        for name, v in ((limits or {}).get(key) or {}).items():
            out.setdefault(name, {})[key] = v
    return out


YSUM = [(a, b, a + b) for a, b in GRID3]
MAXY = {"Y": {"goal": "maximize", "low": 0, "target": 20}}


def test_optimum_on_the_factor_box_corner_is_reached(tmp_path, capsys):
    for r in _optimize_both(tmp_path, capsys, CONT, YSUM, MAXY):
        assert r["x_natural"]["A"] == pytest.approx(10.0, abs=1e-9)
        assert r["x_natural"]["B"] == pytest.approx(10.0, abs=1e-9)
        assert r["desirability_01"] == pytest.approx(1.0, abs=1e-9)


def test_optimum_on_a_user_bound_is_reached(tmp_path, capsys):
    for r in _optimize_both(tmp_path, capsys, CONT, YSUM, MAXY, limits={"upper": {"A": 4.0}}):
        assert r["x_natural"]["A"] == pytest.approx(4.0, abs=1e-9)
        assert r["x_natural"]["B"] == pytest.approx(10.0, abs=1e-9)


def test_optimum_on_a_constraint_is_reached(tmp_path, capsys):
    """max A + B subject to A + B <= 12: every point of the line A + B = 12 is optimal, the
    constraint is active (equality to rounding) and the prediction is 12."""
    cons = [{"coefficients": {"A": 1.0, "B": 1.0}, "type": "<=", "rhs": 12.0}]
    for r in _optimize_both(tmp_path, capsys, CONT, YSUM, MAXY, constraints=cons):
        x = r["x_natural"]
        assert x["A"] + x["B"] == pytest.approx(12.0, abs=1e-9)
        assert 0.0 - 1e-9 <= x["A"] <= 10.0 + 1e-9 and 0.0 - 1e-9 <= x["B"] <= 10.0 + 1e-9
        assert r["predicted"]["Y"] == pytest.approx(12.0, abs=1e-9)
        assert r["constraints"][0]["value"] == pytest.approx(12.0, abs=1e-9)


@pytest.mark.parametrize("cons, text", [
    ([{"coefficients": {"A": 1.0, "B": 1.0}, "type": "<=", "rhs": -5.0}], "no point inside the factor ranges"),
    ([{"coefficients": {"A": 1.0, "B": 1.0}, "type": "<=", "rhs": 12.0},
      {"coefficients": {"A": 1.0, "B": 1.0}, "type": ">=", "rhs": 15.0}], "no feasible factor setting"),
], ids=["outside-the-box", "contradictory"])
def test_infeasible_constraints_are_a_named_error(tmp_path, capsys, cons, text):
    rc, _, err = _cli(tmp_path, capsys, CONT, YSUM, "linear")
    assert rc == 0, err
    (tmp_path / "opt.json").write_text(json.dumps({"goals": MAXY, "constraints": cons}))
    capsys.readouterr()
    rc = cli_main(["optimize", "--model", str(tmp_path / "model.json"), "--config", str(tmp_path / "opt.json"),
                   "--out", str(tmp_path / "res.json")])
    err = capsys.readouterr().err
    assert rc == 2 and err.startswith("error: ") and text in err and "Traceback" not in err
    assert not (tmp_path / "res.json").exists()
    p = _project(CONT, YSUM, "linear")
    p.goals = {"Y": {"goal": "maximize", "low": 0, "target": 20, "high": None, "weight": 1, "critical": False}}
    p.constraints = cons
    fits = engine.fit_all(p)
    with pytest.raises(ValueError, match=text) as exc:
        engine.run_optimization(p, fits)
    assert "Traceback" not in error_message(exc.value)


# --- the real command line --------------------------------------------------------------------------------

def test_python_dash_m_doe_reports_an_error_line_not_a_traceback(tmp_path):
    (tmp_path / "data.csv").write_text("A,B,Y\n0,0,\n10,10,\n", encoding="utf-8")
    (tmp_path / "fit.json").write_text(json.dumps({"factors": CONT, "responses": ["Y"], "model": "linear"}))
    r = subprocess.run([sys.executable, "-m", "doe", "fit", "--config", str(tmp_path / "fit.json"),
                        "--data", str(tmp_path / "data.csv"), "--out", str(tmp_path / "m.json")],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 2
    assert r.stderr.startswith("error: ") and "Traceback" not in r.stderr
