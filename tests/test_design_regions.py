# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Edge regions of the design diagnostics: an empty G region, and a real (unpatched) request
whose box quadrature is over the size cap, so the I-criterion falls back to the default
candidate grid (``doe.design.diagnostics.box_candidates``)."""

import math
import warnings

import numpy as np
import pytest

import doe.design.diagnostics as diagmod
from doe.design import build_design
from doe.design.diagnostics import design_diagnostics, region_moments
from doe.factors import Factor, FactorSet
from doe.limits import MAX_CANDIDATES
from doe.terms import expand_model, model_matrix

QUAD1 = expand_model("quadratic", 1)

# 9 factors, every main effect and its cube: a cubed factor needs 4 Gauss-Legendre nodes, so the
# box rule has 4^9 = 262144 > MAX_CANDIDATES points, while the default candidate grid (3 levels,
# the model has a power above 1) has 3^9 = 19683 <= MAX_CANDIDATES.
K9 = 9
NAMES9 = [chr(ord("A") + i) for i in range(K9)]
CUBIC9 = NAMES9 + [f"{n}^3" for n in NAMES9]


def _grid_moment(exponents) -> float:
    """E[prod x_j^e_j] with every x_j independent and uniform on {-1, 0, 1}: 1 for e = 0,
    2/3 for an even e > 0, 0 for an odd e (closed form)."""
    out = 1.0
    for e in exponents:
        out *= 1.0 if e == 0 else (2.0 / 3.0 if e % 2 == 0 else 0.0)
    return out


def _box_moment(exponents) -> float:
    """E[prod x_j^e_j] with every x_j independent and uniform on [-1, 1]: 1/(e + 1) for an even
    e, 0 for an odd e (closed form)."""
    out = 1.0
    for e in exponents:
        out *= 1.0 / (e + 1) if e % 2 == 0 else 0.0
    return out


def _grid_w(terms, k, moment=_grid_moment) -> np.ndarray:
    """Moment matrix W = E[f(x) f(x)'] (default: over the 3-level grid), entry by entry from the
    closed form (no grid is built)."""
    p = len(terms)
    W = np.empty((p, p))
    for i, s in enumerate(terms):
        for j, t in enumerate(terms):
            W[i, j] = moment([s.count(f) + t.count(f) for f in range(k)])
    return W


def test_empty_g_region_gives_nan_without_a_warning():
    """No point to take the maximum over: g_efficiency is NaN (documented, our choice), never a
    ValueError from max() and never a RuntimeWarning; every other number is unchanged."""
    pts = np.array([[-1.0], [0.0], [0.0], [1.0]])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        diag = design_diagnostics(pts, QUAD1, region=np.zeros((0, 1)))
    assert np.isnan(diag["g_efficiency"])
    # I keeps the exact box value of this design (closed form 8/15), the box rule is small here
    assert diag["avg_pred_variance"] == pytest.approx(8 / 15, rel=1e-12)
    ref = design_diagnostics(pts, QUAD1)
    assert {k: v for k, v in diag.items() if k != "g_efficiency"} == \
        {k: v for k, v in ref.items() if k != "g_efficiency"}


def test_empty_g_region_also_empties_the_i_fallback_without_a_warning():
    """When the box rule is over the cap, I falls back to the G region; an empty one gives NaN
    for both, with no 0/0 RuntimeWarning (real 9-factor cubic model, nothing patched)."""
    fs = FactorSet([Factor(n, -1, 1) for n in NAMES9])
    terms = expand_model(CUBIC9, K9, fs.names, fs.qual)
    assert region_moments(K9, terms) is None
    d, _ = build_design(fs, {"type": "ccd", "fraction_p": 2, "model": CUBIC9, "seed": 1})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        diag = design_diagnostics(d.coded, terms, region=np.zeros((0, K9)))
    assert np.isnan(diag["g_efficiency"])
    assert np.isnan(diag["avg_pred_variance"])
    assert diag["singular"] is False and math.isfinite(diag["log_det"])


def test_real_cubic_request_reaches_the_candidate_grid_fallback():
    """A 9-factor CCD (fraction 2^(9-2), 149 runs, within every doe.limits cap) for a cubic model,
    nothing patched: the box quadrature (4^9 points) is over MAX_CANDIDATES, so build_design's
    I-criterion is trace((X'X)^-1 W) with W the moments of the 3^9 candidate grid, checked here
    against the closed-form moments of {-1, 0, 1}^9 (2/3 for every even power, 0 for an odd one).
    The exact box value (moments 1/(e+1) of uniform [-1, 1]) is far from it, so the number shows
    which branch ran."""
    assert 4 ** K9 > MAX_CANDIDATES >= 3 ** K9
    fs = FactorSet([Factor(n, -1, 1) for n in NAMES9])
    terms = expand_model(CUBIC9, K9, fs.names, fs.qual)
    assert region_moments(K9, terms) is None
    d, diag = build_design(fs, {"type": "ccd", "fraction_p": 2, "model": CUBIC9, "seed": 1,
                                "randomize": False})
    assert d.n_runs == 2 ** (K9 - 2) + 2 * K9 + 3
    minv = np.linalg.inv(model_matrix(d.coded, terms).T @ model_matrix(d.coded, terms))
    ref = float(np.trace(minv @ _grid_w(terms, K9)))
    assert diag["avg_pred_variance"] == pytest.approx(ref, rel=1e-10)
    box = float(np.trace(minv @ _grid_w(terms, K9, _box_moment)))
    assert abs(box - ref) > 0.1 * ref
    # the closed form is the grid's own moment matrix (a check on the reference, not the code)
    F = model_matrix(diagmod.box_candidates(d.coded, terms), terms)
    assert F.shape[0] == 3 ** K9
    assert np.allclose(F.T @ F / F.shape[0], _grid_w(terms, K9), atol=1e-12)
