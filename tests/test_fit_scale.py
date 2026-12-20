# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Scale invariance of the fit statistics: a response y * s gives the same R2, R2adj, Q2, F, p,
model validity, reproducibility and t values as y for every positive s in the normal float range,
and the statistics that carry units (coefficients, SE, CI, residual SD, residuals; PRESS and the
ANOVA sums of squares in units squared) scale by s (s^2). At s = 1e-300 the sums of squares of the
raw data underflow to 0 and at s = 1e300 they overflow to inf, so a fit computed on the raw values
reads R2 = 1 / Q2 = 1 or NaN there."""

import math

import numpy as np
import pytest

from doe.design import full_factorial
from doe.fit import fit_response
from doe.fit.refine import backward_eliminate
from doe.fit.validation import unit_scale
from doe.terms import expand_model

NAMES = ["A", "B", "C"]
SCALES = [1e-300, 1e-200, 2.0**-1000, 3.7, 1e200, 1e300]
REL = 1e-12

# ratios: the same at every scale
RATIO_KEYS = ["R2", "R2adj", "Q2", "model_validity", "reproducibility", "condition_number", "t_crit"]


def _data():
    """2^3 full factorial plus 4 centre points (replicates: pure error and lack of fit are defined)
    and a fixed noise vector, so the fit is neither perfect nor constant."""
    d = full_factorial(2, 3).add_centre_points(4).coded
    e = np.array([0.1, -0.2, 0.15, -0.05, 0.3, -0.25, 0.0, 0.05, -0.1, 0.12, 0.07, -0.11])
    y0 = 5 + 2 * d[:, 0] + d[:, 1] - 0.5 * d[:, 0] * d[:, 1] + 0.4 * d[:, 2] ** 2 + e
    return d, y0


def _same(a, b, rel=REL, abs_=0.0):
    if isinstance(a, float) and math.isnan(a):
        return isinstance(b, float) and math.isnan(b)
    return b == pytest.approx(a, rel=rel, abs=abs_)


def _check(ref, m, s):
    for k in RATIO_KEYS:
        assert _same(ref.summary[k], m.summary[k]), (k, s, ref.summary[k], m.summary[k])
    assert _same(ref.summary["s_residual"] * s, m.summary["s_residual"])
    # a coefficient the data leave at ~1e-15 (A*C here) is rounding noise: absolute tolerance
    scale = float(np.max(np.abs(ref.coef)))
    assert m.coef == pytest.approx(ref.coef * s, rel=REL, abs=1e-12 * scale * s)
    assert np.asarray(m.residuals) == pytest.approx(np.asarray(ref.residuals) * s, rel=1e-9, abs=1e-12 * s)
    for rc, mc in zip(ref.coefficients, m.coefficients):
        assert _same(rc["t"], mc["t"], abs_=1e-9) and _same(rc["p"], mc["p"], abs_=1e-12), (rc["term"], s)
        assert _same(rc["se"] * s, mc["se"])
    for row in ("regression", "lack_of_fit"):
        for k in ("F", "p"):
            assert _same(ref.anova[row][k], m.anova[row][k]), (row, k, s)
    s2 = s * s
    if 1e-290 < s2 < 1e290:   # units squared: only comparable where s^2 is a normal float
        assert _same(ref.summary["PRESS"] * s2, m.summary["PRESS"])
        for row in ("total_corrected", "regression", "residual", "pure_error"):
            assert _same(ref.anova[row]["SS"] * s2, m.anova[row]["SS"]), (row, s)


@pytest.mark.parametrize("s", SCALES)
@pytest.mark.parametrize("method,cv", [("mlr", "loo"), ("mlr", "kfold"), ("pls", "kfold")])
def test_every_fit_statistic_is_scale_invariant(s, method, cv):
    d, y0 = _data()
    terms = expand_model("quadratic", 3, NAMES)
    ref = fit_response(d, y0, terms, NAMES, method=method, cv=cv)
    assert 0.5 < ref.summary["R2"] < 1 and np.isfinite(ref.summary["Q2"])    # a real, imperfect fit
    m = fit_response(d, y0 * s, terms, NAMES, method=method, cv=cv)
    if method == "pls":
        assert m.n_components == ref.n_components
    _check(ref, m, s)


def test_pls_component_selection_is_scale_invariant():
    d, y0 = _data()
    terms = expand_model("quadratic", 3, NAMES)
    ref = fit_response(d, y0, terms, NAMES, method="pls", cv="kfold")
    for s in (1e-300, 1e300):
        m = fit_response(d, y0 * s, terms, NAMES, method="pls", cv="kfold")
        assert [h["component"] for h in m.component_history] == [h["component"] for h in ref.component_history]
        for a, b in zip(ref.component_history, m.component_history):
            for k in ("q2", "q2_cum", "explained"):
                assert _same(a[k], b[k]), (k, s)


def test_closed_form_simple_regression_at_1e_minus_300():
    """y = b0 + b1 x on x = -1, -1, 0, 1, 1: R2 = Sxy^2 / (Sxx Syy), LOO PRESS = sum (e_i / (1 - h_i))^2
    with h_i = 1/n + x_i^2 / Sxx, s_res = sqrt(SS_res / (n - 2)); the same at y and y * 1e-300."""
    x = np.array([-1.0, -1.0, 0.0, 1.0, 1.0])
    y = np.array([1.0, 2.0, 2.0, 3.0, 5.0])
    n = len(x)
    sxx = float(np.sum((x - x.mean()) ** 2))                    # 4
    syy = float(np.sum((y - y.mean()) ** 2))                    # 9.2
    sxy = float(np.sum((x - x.mean()) * (y - y.mean())))        # 5
    r2 = sxy**2 / (sxx * syy)
    b1 = sxy / sxx
    b0 = y.mean() - b1 * x.mean()
    e = y - (b0 + b1 * x)
    h = 1 / n + x**2 / sxx
    press = float(np.sum((e / (1 - h)) ** 2))
    q2 = 1 - press / syy
    s_res = math.sqrt(float(e @ e) / (n - 2))
    terms = expand_model("linear", 1, ["A"])
    for s in (1.0, 1e-300, 1e300):
        m = fit_response(x[:, None], y * s, terms, ["A"], cv="loo")
        assert m.summary["R2"] == pytest.approx(r2, rel=REL)
        assert m.summary["Q2"] == pytest.approx(q2, rel=REL)
        assert m.summary["s_residual"] == pytest.approx(s_res * s, rel=REL)
        assert m.coef == pytest.approx(np.array([b0, b1]) * s, rel=REL)
    assert r2 == pytest.approx(25 / 36.8) and q2 < r2


@pytest.mark.parametrize("s", [2.0**-997, 2.0**997])
def test_backward_elimination_picks_the_same_model_at_any_scale(s):
    """Powers of two (~7e-301, ~1.3e300): y * s is exact, so the whole history must be identical.
    (With s = 1e-300 the product rounds and this data has a 1-ulp Q2 tie between removing B^2 and
    stopping, which rounding may flip at any scale; that is a tie, not a scale effect.)"""
    d, y0 = _data()
    terms = expand_model("quadratic", 3, NAMES)
    ref, ref_hist = backward_eliminate(d, y0, terms, NAMES)
    m, hist = backward_eliminate(d, y0 * s, terms, NAMES)
    assert m.terms == ref.terms
    assert [h["removed"] for h in hist] == [h["removed"] for h in ref_hist]
    assert [h["Q2"] for h in hist] == [h["Q2"] for h in ref_hist]


def test_unit_scale_is_the_power_of_two_that_brings_max_abs_y_into_half_open_unit_interval():
    assert unit_scale(np.array([3.0, -1.0])) == 0.25                 # 3 * 0.25 = 0.75
    assert unit_scale(np.array([0.5, 0.1])) == 1.0 and unit_scale(np.array([-1.0])) == 0.5
    assert unit_scale(np.zeros(4)) == 1.0 and unit_scale(np.array([np.nan, np.inf])) == 1.0
    for big in (1e-300, 7.3, 1e300, np.finfo(float).tiny):
        c = unit_scale(np.array([big, -big / 3, np.nan]))
        assert math.log2(c) == int(math.log2(c)) and 0.5 <= big * c < 1.0
    assert unit_scale(np.array([5e-324])) == 2.0**1023               # subnormal: capped, finite


@pytest.mark.parametrize("s", [2.0**-997, 2.0**997])
def test_backward_elimination_screens_as_many_trials_at_any_scale(s, monkeypatch):
    """The closed-form PRESS screen runs on the scaled y too: at 1e-300 an unscaled screen ties every
    trial at PRESS 0 and at 1e300 it overflows, and either way every trial is refitted (same model,
    many more fits). The number of exact refits must equal the s = 1 count."""
    import doe.fit.refine as refine

    calls = []
    real = refine.fit_response

    def counting(*a, **k):
        calls.append(1)
        return real(*a, **k)

    monkeypatch.setattr(refine, "fit_response", counting)
    d, y0 = _data()
    terms = expand_model("quadratic", 3, NAMES)
    backward_eliminate(d, y0, terms, NAMES)
    n_ref, calls[:] = len(calls), []
    backward_eliminate(d, y0 * s, terms, NAMES)
    assert len(calls) == n_ref
