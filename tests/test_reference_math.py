# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Independent-reference checks of the ``doe`` engine math.

Every assertion compares an engine number with a value obtained independently of the code
under test: a published table, a closed form, ``numpy.linalg`` (lstsq / inv / pinv),
``scipy.stats``, ``scipy.integrate`` or ``scipy.optimize``. Nothing is compared with itself.
"""

import itertools

import numpy as np
import pytest
from scipy import integrate, optimize as sopt, stats

from doe.design import box_behnken, central_composite, fractional_factorial, full_factorial
from doe.design.diagnostics import design_diagnostics
from doe.design.optimal import optimal_design
from doe.factors import Factor, FactorSet
from doe.fit import fit_response, select_components
from doe.optimize import Goal, optimize, probability_of_failure, total_desirability
from doe.terms import expand_model, model_matrix

NAMES = ["A", "B", "C", "D", "E", "F", "G"]


# --------------------------------------------------------------------------------------------
# 1. A published worked example
# --------------------------------------------------------------------------------------------

# Montgomery, D. C., Design and Analysis of Experiments, 8th ed., Wiley 2013, Example 6.1:
# plasma etch experiment, 2^3 factorial (A = gap, B = C2F6 flow, C = power), n = 2 replicates,
# response = etch rate (Angstrom/min). Runs in standard order (1), a, b, ab, c, ac, bc, abc.
ETCH_REP1 = [550, 669, 633, 642, 1037, 749, 1075, 729]
ETCH_REP2 = [604, 650, 601, 635, 1052, 868, 1063, 860]
# the published analysis of variance (effect estimates, sums of squares, F0 and P-values as
# printed: F to 2 decimals, P to 4 decimals; "< 0.0001" for C)
ETCH_TABLE = {
    "A": (-101.625, 41310.5625, 18.34, 0.0027),
    "B": (7.375, 217.5625, 0.10, 0.7639),
    "C": (306.125, 374850.0625, 166.41, None),
    "A*B": (-24.875, 2475.0625, 1.10, 0.3252),
    "A*C": (-153.625, 94402.5625, 41.91, 0.0002),
    "B*C": (-2.125, 18.0625, 0.01, 0.9308),
    "A*B*C": (5.625, 126.5625, 0.06, 0.8186),
}
ETCH_SS_ERROR, ETCH_SS_TOTAL = 18020.50, 531420.9375


def test_published_2cubed_plasma_etch_example():
    """Montgomery (8th ed., 2013), Example 6.1: every effect, SS, F and p of the published ANOVA.

    For a +-1 two-level design with N runs the effect is twice the coefficient, SS_effect =
    N b^2 and, the design being orthogonal, F (1 df) = t^2 of the coefficient."""
    d = full_factorial(2, 3).replicate(2).coded
    y = np.array(ETCH_REP1 + ETCH_REP2, dtype=float)
    terms = [(), (0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]
    m = fit_response(d, y, terms, ["A", "B", "C"])
    rows = {c["term"]: c for c in m.coefficients}
    assert m.anova["residual"]["df"] == 8
    assert m.anova["residual"]["SS"] == pytest.approx(ETCH_SS_ERROR, abs=1e-6)
    assert m.anova["total_corrected"]["SS"] == pytest.approx(ETCH_SS_TOTAL, abs=1e-6)
    assert m.anova["regression"]["SS"] == pytest.approx(sum(v[1] for v in ETCH_TABLE.values()), abs=1e-6)
    for name, (effect, ss, F, p) in ETCH_TABLE.items():
        c = rows[name]
        assert 2 * c["coef"] == pytest.approx(effect, abs=1e-9)
        assert 16 * c["coef"] ** 2 == pytest.approx(ss, abs=1e-6)
        assert round(c["t"] ** 2, 2) == pytest.approx(F, abs=1e-9)
        if p is None:
            assert c["p"] < 1e-4
        else:
            assert round(c["p"], 4) == pytest.approx(p, abs=1e-12)
    # the published summary statistics R^2 = 0.9661, adjusted R^2 = 0.9364
    assert round(m.summary["R2"], 4) == pytest.approx(0.9661)
    assert round(m.summary["R2adj"], 4) == pytest.approx(0.9364)


# --------------------------------------------------------------------------------------------
# 2. Seeded randomised cross-checks over the design families
# --------------------------------------------------------------------------------------------

def _random_case(seed: int):
    """(coded design, terms, k) for case ``seed``: the family cycles over full and fractional
    factorials, CCD, BBD and D-optimal designs, each with centre points or replicates so the
    residual and the pure-error DF are positive."""
    rng = np.random.default_rng(seed)
    fam = seed % 5
    if fam == 0:
        k = int(rng.integers(2, 5))
        d = full_factorial(2, k).add_centre_points(int(rng.integers(2, 5))).coded
        terms = expand_model(["linear", "interaction"][seed % 2], k)
    elif fam == 1:
        k, p = [(5, 1), (6, 2), (7, 3)][seed % 3]
        d = fractional_factorial(k, p).add_centre_points(3).coded
        terms = expand_model("linear", k)
    elif fam == 2:
        k = int(rng.integers(2, 5))
        variant = ["ccc", "ccf", "cci"][seed % 3]
        d = central_composite(k, variant).add_centre_points(int(rng.integers(3, 6))).coded
        terms = expand_model("quadratic", k)
    elif fam == 3:
        k = int(rng.integers(3, 6))
        d = box_behnken(k).add_centre_points(3).coded
        terms = expand_model("quadratic", k)
    else:
        k = int(rng.integers(2, 4))
        terms = expand_model("quadratic", k)
        n = len(terms) + 4
        d = optimal_design(k, terms, n, "D", seed=seed, n_starts=2).coded
        d = np.vstack([d, d[:3]])   # three replicated runs: pure error
    return d, terms, k


def _pure_error(d, y):
    _, inv = np.unique(np.round(d, 9), axis=0, return_inverse=True)
    inv = inv.ravel()
    ss = sum(float(np.sum((y[inv == g] - y[inv == g].mean()) ** 2)) for g in np.unique(inv))
    return ss, len(y) - len(np.unique(inv))


@pytest.mark.parametrize("seed", range(50))
def test_mlr_against_independent_linear_algebra(seed):
    d, terms, k = _random_case(seed)
    rng = np.random.default_rng(1000 + seed)
    X = model_matrix(d, terms)
    n, p = X.shape
    assert np.linalg.matrix_rank(X) == p
    beta = rng.normal(0, 2, p)
    y = X @ beta + 0.3 * rng.standard_t(5, n) + 0.4 * rng.normal(size=n) * d[:, 0] ** 2
    m = fit_response(d, y, terms, NAMES[:k])

    # coefficients: numpy least squares
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    scale = np.max(np.abs(y))
    assert np.max(np.abs(m.coef - b)) <= 1e-9 * scale

    # sums of squares, R2, adjusted R2 by hand
    fitted = X @ b
    res = y - fitted
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    ss_res = float(res @ res)
    ss_reg = float(np.sum((fitted - y.mean()) ** 2))
    a = m.anova
    assert a["residual"]["SS"] == pytest.approx(ss_res, rel=1e-9)
    assert a["regression"]["SS"] == pytest.approx(ss_reg, rel=1e-9)
    assert a["regression"]["SS"] + a["residual"]["SS"] == pytest.approx(ss_tot, rel=1e-12)
    df_res = n - p
    assert a["residual"]["df"] == df_res and a["regression"]["df"] == p - 1
    assert m.summary["R2"] == pytest.approx(1 - ss_res / ss_tot, rel=1e-9)
    assert m.summary["R2adj"] == pytest.approx(1 - (ss_res / df_res) / (ss_tot / (n - 1)), rel=1e-9)

    # residuals: y - Xb, summing to 0 with a constant in the model
    assert np.allclose(m.residuals, res, atol=1e-9 * scale)
    assert abs(np.sum(m.residuals)) <= 1e-9 * scale * n

    # coefficient SE, t, p and CI: numpy.linalg.inv + scipy.stats.t
    s = np.sqrt(ss_res / df_res)
    se = s * np.sqrt(np.diag(np.linalg.inv(X.T @ X)))
    tq = stats.t.ppf(0.975, df_res)
    for i, c in enumerate(m.coefficients):
        assert c["se"] == pytest.approx(se[i], rel=1e-8)
        assert c["t"] == pytest.approx(b[i] / se[i], rel=1e-7, abs=1e-9)
        assert c["p"] == pytest.approx(2 * stats.t.sf(abs(b[i] / se[i]), df_res), rel=1e-6, abs=1e-14)
        assert c["ci_high"] - c["coef"] == pytest.approx(tq * se[i], rel=1e-8)
        assert c["coef"] - c["ci_low"] == pytest.approx(tq * se[i], rel=1e-8)
    assert m.summary["t_crit"] == pytest.approx(tq, rel=1e-10)

    # regression F test: scipy.stats.f
    F = (ss_reg / (p - 1)) / (ss_res / df_res)
    assert a["regression"]["F"] == pytest.approx(F, rel=1e-8)
    assert a["regression"]["p"] == pytest.approx(stats.f.sf(F, p - 1, df_res), rel=1e-6, abs=1e-14)

    # lack of fit against pure error from replicated points: scipy.stats.f
    ss_pe, df_pe = _pure_error(d, y)
    df_lof = df_res - df_pe
    assert a["pure_error"]["df"] == df_pe and a["lack_of_fit"]["df"] == df_lof
    assert df_pe > 0
    assert a["pure_error"]["SS"] == pytest.approx(ss_pe, rel=1e-9)
    if df_lof > 0:
        F_lof = ((ss_res - ss_pe) / df_lof) / (ss_pe / df_pe)
        assert a["lack_of_fit"]["F"] == pytest.approx(F_lof, rel=1e-7)
        assert a["lack_of_fit"]["p"] == pytest.approx(stats.f.sf(F_lof, df_lof, df_pe), rel=1e-6, abs=1e-14)

    # leave-one-out Q2: the PRESS closed form e_i / (1 - h_ii) with H = X pinv(X)
    h = np.diag(X @ np.linalg.pinv(X))
    assert np.allclose(m.leverage, h, atol=1e-10)
    press = float(np.sum((res / (1 - h)) ** 2))
    assert m.summary["PRESS"] == pytest.approx(press, rel=1e-8)
    assert m.summary["Q2"] == pytest.approx(1 - press / ss_tot, rel=1e-8, abs=1e-12)

    # coded and natural units give the same predictions: a least-squares fit on the natural-unit
    # monomials spans the same model space (affine reparametrisation of every factor)
    lows = rng.uniform(-50, 50, k)
    highs = lows + rng.uniform(0.5, 80, k)
    fs = FactorSet([Factor(NAMES[j], float(lows[j]), float(highs[j])) for j in range(k)])
    nat = np.column_stack([fs[j].to_natural(d[:, j]) for j in range(k)]).astype(float)
    Xn = model_matrix(nat, terms)
    bn, *_ = np.linalg.lstsq(Xn, y, rcond=None)
    probe_nat = np.column_stack([rng.uniform(lows[j], highs[j], 25) for j in range(k)])
    probe_coded = fs.to_coded(probe_nat.tolist())
    assert np.allclose(m.predict(probe_coded), model_matrix(probe_nat, terms) @ bn, rtol=1e-7, atol=1e-7 * scale)


# --------------------------------------------------------------------------------------------
# 3. Optimal designs with known optima
# --------------------------------------------------------------------------------------------

QUAD1 = [(), (0,), (0, 0)]


def _uniform_moments_quad1():
    """W = (1/2) int_{-1}^{1} f(x) f(x)' dx for f = (1, x, x^2): scipy.integrate.quad."""
    f = lambda x: np.array([1.0, x, x * x])
    W = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            W[i, j] = integrate.quad(lambda x: 0.5 * f(x)[i] * f(x)[j], -1, 1)[0]
    return W


def _i_crit(points, W):
    X = model_matrix(np.asarray(points, float).reshape(-1, 1), QUAD1)
    return float(np.trace(np.linalg.inv(X.T @ X) @ W))


@pytest.mark.parametrize("n,expected", [(3, [-1, 0, 1]), (6, [-1, -1, 0, 0, 1, 1]), (9, [-1] * 3 + [0] * 3 + [1] * 3)])
def test_d_optimal_quadratic_one_factor_support(n, expected):
    """D-optimal for a quadratic in one factor on [-1, 1]: support {-1, 0, 1} with equal weights
    (Atkinson, Donev & Tobias 2007, ch. 9); det(X'X) = 4 (n/3)^3 in closed form."""
    d = optimal_design(1, QUAD1, n, "D", seed=3)
    assert sorted(d.coded.ravel().tolist()) == expected
    X = model_matrix(d.coded, QUAD1)
    assert np.linalg.det(X.T @ X) == pytest.approx(4 * (n / 3) ** 3, rel=1e-12)
    assert d.info["log_det"] == pytest.approx(np.log(4 * (n / 3) ** 3), rel=1e-12)


def test_d_optimal_first_order_three_factors_is_the_2cubed():
    """D-optimal first-order design in 3 factors with 8 runs: the 2^3 factorial, X'X = 8 I."""
    lin = expand_model("linear", 3)
    d = optimal_design(3, lin, 8, "D", levels=3, seed=5)
    X = model_matrix(d.coded, lin)
    assert np.allclose(X.T @ X, 8 * np.eye(4))
    assert d.info["log_det"] == pytest.approx(4 * np.log(8.0), rel=1e-12)


def test_i_optimal_quadratic_continuous_weights_are_quarter_half_quarter():
    """Reference only (no engine call): with W the uniform moment matrix on [-1, 1], the
    symmetric design with weight w at each end and 1 - 2w at 0 has its I-criterion minimum
    at w = 1/4 (Atkinson, Donev & Tobias 2007, ch. 10). scipy.optimize confirms it, and among all
    4-run designs on {-1, 0, 1} the exact minimum is (-1, 0, 0, 1) with value 8/15."""
    W = _uniform_moments_quad1()
    assert np.allclose(W, [[1, 0, 1 / 3], [0, 1 / 3, 0], [1 / 3, 0, 1 / 5]])

    def crit(w):
        M = np.array([[1, 0, 2 * w], [0, 2 * w, 0], [2 * w, 0, 2 * w]])
        return float(np.trace(np.linalg.solve(M, W)))

    r = sopt.minimize_scalar(crit, bounds=(0.01, 0.49), method="bounded", options={"xatol": 1e-10})
    assert r.x == pytest.approx(0.25, abs=1e-6)
    best = min((c for c in itertools.combinations_with_replacement([-1, 0, 1], 4)
                if len(set(c)) == 3), key=lambda c: _i_crit(c, W))
    assert best == (-1, 0, 0, 1)
    assert _i_crit(best, W) == pytest.approx(8 / 15, rel=1e-12)


def test_i_optimal_quadratic_one_factor_four_runs():
    """The engine's I-optimal 4-run design for a one-factor quadratic is (-1, 0, 0, 1) and its
    criterion is the average prediction variance over [-1, 1], 8/15 (closed form above)."""
    d = optimal_design(1, QUAD1, 4, "I", seed=1)
    assert sorted(d.coded.ravel().tolist()) == [-1, 0, 0, 1]
    assert d.info["criterion_value"] == pytest.approx(8 / 15, rel=1e-10)
    assert d.info["criterion_value"] == pytest.approx(_i_crit(d.coded.ravel(), _uniform_moments_quad1()), rel=1e-10)
    # the comparison diagnostic is the same number (box region, exact moments)
    assert design_diagnostics(d.coded, QUAD1)["avg_pred_variance"] == pytest.approx(8 / 15, rel=1e-10)


def test_avg_pred_variance_of_fixed_quadratic_design_is_8_over_15():
    pts = np.array([[-1.0], [0.0], [0.0], [1.0]])
    assert design_diagnostics(pts, QUAD1)["avg_pred_variance"] == pytest.approx(8 / 15, rel=1e-12)


def test_avg_pred_variance_explicit_region_is_the_mean_over_those_points():
    pts = np.array([[-1.0], [0.0], [0.0], [1.0]])
    region = np.array([[-1.0], [-0.5], [0.25], [1.0]])
    X = model_matrix(pts, QUAD1)
    R = model_matrix(region, QUAD1)
    minv = np.linalg.inv(X.T @ X)
    ref = np.mean([r @ minv @ r for r in R])
    assert design_diagnostics(pts, QUAD1, i_region=region)["avg_pred_variance"] == pytest.approx(ref, rel=1e-12)
    # the G region alone does not move I: it stays the box value 8/15, while G takes the max there
    diag = design_diagnostics(pts, QUAD1, region=region)
    assert diag["avg_pred_variance"] == pytest.approx(8 / 15, rel=1e-12)
    assert diag["g_efficiency"] == pytest.approx(100 * 3 / (4 * max(r @ minv @ r for r in R)), rel=1e-12)


def test_avg_pred_variance_falls_back_to_the_candidate_grid_mean_when_the_box_rule_is_too_large(monkeypatch):
    """With no box rule (region_moments returns None), I is the mean of x'(X'X)^-1 x over the
    optimiser's default candidate grid ({-1, 0, 1} for a squared factor), the explicit G region
    when one is given, and the runs alone when that grid is over the size cap too."""
    import doe.design.diagnostics as diagmod
    pts = np.array([[-1.0], [0.0], [0.0], [1.0]])
    minv = np.linalg.inv(model_matrix(pts, QUAD1).T @ model_matrix(pts, QUAD1))
    # by hand: d(-1) = d(1) = 1, d(0) = 1/2
    monkeypatch.setattr(diagmod, "region_moments", lambda *a, **k: None)
    assert diagmod.design_diagnostics(pts, QUAD1)["avg_pred_variance"] == pytest.approx(5 / 6, rel=1e-12)
    region = np.array([[-1.0], [-0.5], [0.25], [1.0]])
    Rr = model_matrix(region, QUAD1)
    ref = np.mean([r @ minv @ r for r in Rr])
    assert diagmod.design_diagnostics(pts, QUAD1, region=region)["avg_pred_variance"] == pytest.approx(ref, rel=1e-12)
    monkeypatch.undo()
    monkeypatch.setattr(diagmod, "MAX_CANDIDATES", 2)   # 3 nodes / 3 grid points for a squared factor > 2
    assert diagmod.region_moments(1, QUAD1) is None
    # runs only: (1 + 1/2 + 1/2 + 1) / 4 = 3/4
    assert diagmod.design_diagnostics(pts, QUAD1)["avg_pred_variance"] == pytest.approx(3 / 4, rel=1e-12)


def test_avg_pred_variance_fallback_equals_the_i_optimal_search_criterion(monkeypatch):
    """Without the box rule the optimiser minimises trace((X'X)^-1 F'F/len(F)) over its candidate
    grid F; the diagnostic of a box design falls back to the same W, so the two agree."""
    import doe.design.diagnostics as diagmod
    import doe.design.optimal as optmod
    monkeypatch.setattr(diagmod, "region_moments", lambda *a, **k: None)
    monkeypatch.setattr(optmod, "region_moments", lambda *a, **k: None)
    for k, n_runs, seed in ((1, 4, 1), (2, 9, 3), (3, 12, 5)):
        q = expand_model("quadratic", k)
        d = optimal_design(k, q, n_runs, "I", seed=seed)
        X = model_matrix(d.coded, q)
        F = model_matrix(np.array(list(itertools.product([-1.0, 0.0, 1.0], repeat=k))), q)
        ref = np.trace(np.linalg.inv(X.T @ X) @ (F.T @ F) / F.shape[0])
        assert d.info["criterion_value"] == pytest.approx(ref, rel=1e-10)
        assert diagmod.design_diagnostics(d.coded, q)["avg_pred_variance"] == pytest.approx(ref, rel=1e-10)


def test_empty_i_region_gives_nan_without_a_warning():
    """Nothing to average over: avg_pred_variance is NaN (documented), with no RuntimeWarning,
    and the other diagnostics stay as they are without an I region."""
    import warnings
    pts = np.array([[-1.0], [0.0], [0.0], [1.0]])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        diag = design_diagnostics(pts, QUAD1, i_region=np.zeros((0, 1)))
    assert np.isnan(diag["avg_pred_variance"])
    ref = design_diagnostics(pts, QUAD1)
    assert {k: v for k, v in diag.items() if k != "avg_pred_variance"} == \
        {k: v for k, v in ref.items() if k != "avg_pred_variance"}
    assert diag["g_efficiency"] == pytest.approx(100 * 3 / (4 * 1.0), rel=1e-12)   # max d = 1 at +-1


def test_i_optimal_criterion_is_the_region_average_two_factors():
    """For a 2-factor quadratic the reported I-criterion equals trace((X'X)^-1 W) with W the
    uniform moment matrix of the square, integrated by scipy.integrate.dblquad, and the design
    is at least as good as every 9-run design on the 3^2 grid tried at random."""
    q = expand_model("quadratic", 2)
    d = optimal_design(2, q, 9, "I", seed=2)

    def f(x1, x2):
        return model_matrix(np.array([[x1, x2]]), q)[0]

    W = np.zeros((6, 6))
    for i in range(6):
        for j in range(i, 6):
            W[i, j] = W[j, i] = integrate.dblquad(lambda b, a: 0.25 * f(a, b)[i] * f(a, b)[j],
                                                  -1, 1, -1, 1)[0]
    X = model_matrix(d.coded, q)
    assert d.info["criterion_value"] == pytest.approx(np.trace(np.linalg.inv(X.T @ X) @ W), rel=1e-9)
    assert design_diagnostics(d.coded, q)["avg_pred_variance"] == pytest.approx(np.trace(np.linalg.inv(X.T @ X) @ W), rel=1e-9)
    assert design_diagnostics(d.coded, q)["avg_pred_variance"] == pytest.approx(d.info["criterion_value"], rel=1e-10)
    grid = full_factorial(3, 2).coded
    rng = np.random.default_rng(0)
    for _ in range(200):
        Xr = model_matrix(grid[rng.integers(0, 9, 9)], q)
        if np.linalg.matrix_rank(Xr) == 6:
            assert d.info["criterion_value"] <= np.trace(np.linalg.inv(Xr.T @ Xr) @ W) + 1e-12


# --------------------------------------------------------------------------------------------
# 4. Box-Behnken: the published designs
# --------------------------------------------------------------------------------------------

# Box & Behnken (1960), the 3-factor design (without its centre runs): a 2^2 in each factor
# pair, the third factor at 0
BBD3 = {(-1, -1, 0), (1, -1, 0), (-1, 1, 0), (1, 1, 0),
        (-1, 0, -1), (1, 0, -1), (-1, 0, 1), (1, 0, 1),
        (0, -1, -1), (0, 1, -1), (0, -1, 1), (0, 1, 1)}


@pytest.mark.parametrize("k,runs", [(3, 12), (4, 24), (5, 40)])
def test_box_behnken_published_run_counts_and_structure(k, runs):
    """Published sizes without centre runs: 12 (k=3), 24 (k=4), 40 (k=5); with the usual
    3/3/6 centre runs 15, 27, 46. Every run has exactly two factors at +-1, every factor pair
    carries a full 2^2, and the first-order and interaction columns of the quadratic model are
    orthogonal to every other column (Box & Behnken 1960)."""
    d = box_behnken(k).coded
    assert d.shape == (runs, k)
    assert np.all(np.sum(d != 0, axis=1) == 2) and set(np.unique(d)) <= {-1.0, 0.0, 1.0}
    for i, j in itertools.combinations(range(k), 2):
        sub = d[(d[:, i] != 0) & (d[:, j] != 0)][:, [i, j]]
        assert sorted(map(tuple, sub)) == [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    if k == 3:
        assert set(map(tuple, d.astype(int).tolist())) == BBD3
    centred = box_behnken(k).add_centre_points({3: 3, 4: 3, 5: 6}[k]).coded
    assert centred.shape[0] == {3: 15, 4: 27, 5: 46}[k]
    q = expand_model("quadratic", k)
    X = model_matrix(centred, q)
    G = X.T @ X
    odd = [c for c, t in enumerate(q) if len(t) == 1 or (len(t) == 2 and t[0] != t[1])]
    for c in odd:
        others = [o for o in range(len(q)) if o != c]
        assert np.allclose(G[c, others], 0.0)
    assert np.linalg.matrix_rank(X) == len(q)


@pytest.mark.parametrize("k,rotatable", [(3, False), (4, True), (5, False)])
def test_box_behnken_rotatability(k, rotatable):
    """Rotatability condition sum x_i^4 = 3 sum x_i^2 x_j^2 (Box & Hunter 1957): the 4-factor
    Box-Behnken design is rotatable, the 3- and 5-factor ones are not (Box & Behnken 1960)."""
    d = box_behnken(k).coded
    m4 = float(np.sum(d[:, 0] ** 4))
    m22 = float(np.sum(d[:, 0] ** 2 * d[:, 1] ** 2))
    assert (m4 == pytest.approx(3 * m22)) is rotatable


# --------------------------------------------------------------------------------------------
# 5. Desirability
# --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("u", [0.0, 0.1, 0.37, 0.5, 0.9, 1.0])
def test_exponential_shape_closed_form(u):
    """Distance scheme, exponential shape: d = (e^(2u) - 1) / (e^2 - 1), score 100 (d - 1)."""
    g = Goal("y", "maximize", low=10.0, target=30.0, shape="exponential")
    y = 10.0 + 20.0 * u
    d = (np.exp(2 * u) - 1) / (np.exp(2) - 1)
    assert g.score(y) == pytest.approx(100 * (d - 1), abs=1e-12)
    gm = Goal("y", "minimize", target=10.0, high=30.0, shape="exponential")
    assert gm.score(30.0 - 20.0 * u) == pytest.approx(100 * (d - 1), abs=1e-12)


def test_target_goal_asymmetric_derringer_exponents():
    """Derringer & Suich (1980) two-sided desirability: ((y - L)/(T - L))^s_low below the
    target, ((H - y)/(H - T))^s_high above it, 0 outside [L, H]."""
    g = Goal("y", "target", low=2.0, target=5.0, high=11.0, s_low=0.5, s_high=3.0)
    for y in [2.0, 2.7, 4.2, 5.0, 6.5, 9.9, 11.0]:
        ref = ((y - 2) / 3) ** 0.5 if y <= 5 else ((11 - y) / 6) ** 3
        assert g.derringer(y) == pytest.approx(ref, abs=1e-14)
    assert g.derringer(1.0) == 0.0 and g.derringer(12.0) == 0.0
    # the total is the weighted geometric mean
    h = Goal("z", "maximize", low=0.0, target=10.0, s_low=2.0, weight=3.0)
    total, per = total_desirability([g, h], {"y": 4.2, "z": 7.0}, "derringer")
    d1, d2 = ((4.2 - 2) / 3) ** 0.5, 0.7 ** 2
    assert total == pytest.approx((d1 * d2 ** 3) ** 0.25, rel=1e-12)


class _Quadratic:
    """A response model y = c + g'x + x'Hx/2 (coded units), only ``predict`` is needed."""

    def __init__(self, c, g, H):
        self.c, self.g, self.H = c, np.asarray(g, float), np.asarray(H, float)

    def predict(self, X):
        X = np.atleast_2d(X)
        return self.c + X @ self.g + 0.5 * np.einsum("ij,jk,ik->i", X, self.H, X)


@pytest.mark.parametrize("k", [2, 3])
def test_optimizer_finds_analytic_optimum_of_a_quadratic(k):
    """Maximising a concave quadratic whose stationary point x* = -H^-1 g lies inside the box:
    the optimiser's x equals x* (closed form) and scipy.optimize.minimize agrees."""
    rng = np.random.default_rng(10 + k)
    Q = np.linalg.qr(rng.normal(size=(k, k)))[0]
    H = -Q @ np.diag(rng.uniform(1.0, 4.0, k)) @ Q.T
    x_star = rng.uniform(-0.6, 0.6, k)
    g = -H @ x_star
    model = _Quadratic(50.0, g, H)
    y_star = float(model.predict(x_star)[0])
    goal = Goal("y", "maximize", low=y_star - 40.0, target=y_star + 5.0)   # target out of reach
    res = optimize({"y": model}, [goal], k, ftol=1e-14)
    assert np.allclose(res["x_coded"], x_star, atol=1e-4)
    assert res["predicted"]["y"] == pytest.approx(y_star, abs=1e-7)
    ref = sopt.minimize(lambda x: -model.predict(x)[0], np.zeros(k), method="L-BFGS-B",
                        bounds=[(-1, 1)] * k, options={"ftol": 1e-15, "gtol": 1e-12})
    assert np.allclose(ref.x, x_star, atol=1e-5)
    assert np.allclose(res["x_coded"], ref.x, atol=1e-4)


def test_optimizer_boundary_optimum_matches_scipy():
    """Minimising a convex quadratic whose unconstrained minimum lies outside the box: the
    optimum sits on the boundary; scipy.optimize.minimize (L-BFGS-B, same box) agrees."""
    H = np.array([[2.0, 0.6], [0.6, 1.0]])
    x_free = np.array([1.8, -0.3])
    model = _Quadratic(5.0, -H @ x_free, H)
    goal = Goal("y", "minimize", target=-100.0, high=200.0)
    res = optimize({"y": model}, [goal], 2, ftol=1e-14)
    ref = sopt.minimize(lambda x: model.predict(x)[0], np.zeros(2), method="L-BFGS-B",
                        bounds=[(-1, 1)] * 2, options={"ftol": 1e-15, "gtol": 1e-12})
    assert ref.x[0] == pytest.approx(1.0, abs=1e-9)
    assert np.allclose(res["x_coded"], ref.x, atol=1e-4)


# --------------------------------------------------------------------------------------------
# 6. Monte Carlo probability of failure
# --------------------------------------------------------------------------------------------

def _linear_model(slope_coded, intercept, factor):
    """An exact straight-line fit (no residual DF), built through fit_response."""
    coded = np.array([[-1.0], [1.0]])
    y = intercept + slope_coded * coded[:, 0]
    return fit_response(coded, y, expand_model("linear", 1), [factor.name])


def _within_4_sigma(p_hat, p, n):
    return abs(p_hat - p) <= 4 * np.sqrt(p * (1 - p) / n) + 1e-12


@pytest.mark.parametrize("sd,low,high", [(10.0, 48.5, 53.5), (25.0, 47.0, None), (6.0, None, 51.5)])
def test_monte_carlo_normal_factor_analytic_probability(sd, low, high):
    """Factor ~ N(set point, sd) in natural units through a linear model: y is normal, so the
    probability of failure is P(y < low) + P(y > high) from scipy.stats.norm."""
    f = Factor("T", 100.0, 200.0)
    fs = FactorSet([f])
    m = _linear_model(8.0, 50.0, f)   # y = 50 + 8 * coded = 50 + 0.16 (T - 150)
    assert m.df_residual == 0
    sp = 155.0
    mu, sigma = 50.0 + 0.16 * (sp - 150.0), 0.16 * sd
    p = (stats.norm.cdf(low, mu, sigma) if low is not None else 0.0) + \
        (stats.norm.sf(high, mu, sigma) if high is not None else 0.0)
    n = 40_000
    r = probability_of_failure({"y": m}, {"y": {"low": low, "high": high}}, fs, [sp],
                               {"T": {"type": "normal", "sd": sd}}, n=n, seed=11)
    assert 0.001 < p < 0.999
    assert _within_4_sigma(r["probability_of_failure"], p, n)
    assert r["standard_error"] == pytest.approx(np.sqrt(r["probability_of_failure"] * (1 - r["probability_of_failure"]) / n))


def test_monte_carlo_residual_noise_is_student_t():
    """A fixed factor and residual noise s * t(df): PoF = P(t_df > (high - mu) / s), scipy.stats.t."""
    f = Factor("T", 0.0, 10.0)
    fs = FactorSet([f])
    coded = np.array([[-1.0], [-1.0], [0.0], [0.0], [1.0], [1.0]])
    y = np.array([9.0, 11.0, 14.0, 16.5, 20.0, 19.0])
    m = fit_response(coded, y, expand_model("linear", 1), ["T"])
    s, df = m.s_residual, m.df_residual
    sp = 7.0
    mu = float(m.predict(fs.to_coded([[sp]]))[0])
    high = mu + 1.3 * s
    p = stats.t.sf(1.3, df)
    n = 50_000
    r = probability_of_failure({"y": m}, {"y": {"high": high}}, fs, [sp], {}, n=n, seed=4)
    assert _within_4_sigma(r["probability_of_failure"], p, n)


# --------------------------------------------------------------------------------------------
# 7. PLS
# --------------------------------------------------------------------------------------------

def test_pls_standard_errors_are_the_mlr_type_approximation():
    """PLS coefficient SE, t, CI and p use the MLR-type covariance with the PLS residuals (our
    choice, ``doe.fit.model`` docstring): se = s_pls sqrt(diag((X'X)^-1)), s_pls^2 = SS_res(PLS) /
    (n - p); checked with numpy.linalg.inv and scipy.stats.t."""
    d = central_composite(3).add_centre_points(4).coded
    rng = np.random.default_rng(21)
    terms = expand_model("quadratic", 3)
    X = model_matrix(d, terms)
    y = X @ rng.normal(0, 1, X.shape[1]) + rng.normal(0, 0.5, len(d))
    m = fit_response(d, y, terms, NAMES[:3], method="pls", n_components=2)
    n, p = X.shape
    res = y - X @ m.coef
    s = np.sqrt(res @ res / (n - p))
    se = s * np.sqrt(np.diag(np.linalg.inv(X.T @ X)))
    tq = stats.t.ppf(0.975, n - p)
    assert m.summary["s_residual"] == pytest.approx(s, rel=1e-10)
    for i, c in enumerate(m.coefficients):
        assert c["se"] == pytest.approx(se[i], rel=1e-8)
        assert c["ci_high"] - c["coef"] == pytest.approx(tq * se[i], rel=1e-8)
        assert c["p"] == pytest.approx(2 * stats.t.sf(abs(c["coef"] / se[i]), n - p), rel=1e-6, abs=1e-14)


def _krylov_pls1(Xt, yt, a):
    """PLS1 with ``a`` components as least squares over the Krylov space span{s, Ss, ...,
    S^(a-1) s}, S = X'X, s = X'y, on autoscaled data (Helland 1988) - a construction
    independent of NIPALS. Returns the coded-unit coefficients including the constant, or None
    when the Krylov space has dimension < a."""
    Xv = Xt[:, 1:]
    xm, ym = Xv.mean(axis=0), yt.mean()
    xs = Xv.std(axis=0, ddof=1)
    xs = np.where(xs > 1e-12, xs, 1.0)
    ys = yt.std(ddof=1) if yt.std(ddof=1) > 1e-12 else 1.0
    Z, v = (Xv - xm) / xs, (yt - ym) / ys
    S, s = Z.T @ Z, Z.T @ v
    K = [s]
    for _ in range(a - 1):
        K.append(S @ K[-1])
    Q, R = np.linalg.qr(np.column_stack(K))
    if np.min(np.abs(np.diag(R))) < 1e-9 * np.abs(R[0, 0]):
        return None
    B = Q @ np.linalg.solve(Q.T @ S @ Q, Q.T @ s)
    b = B * ys / xs
    return np.concatenate([[ym - xm @ b], b])


def _reference_components(X, y, q2_limit=0.097):
    """The documented component rule (module docstring of ``doe.fit.model``) on the Krylov PLS:
    add component a while its fit explains >= 1 % of the Y variance and its leave-one-out
    Q2_a = 1 - PRESS_a / SS_(a-1) exceeds 0.097; a <= min(K, N - 3)."""
    N, K = X.shape[0], X.shape[1] - 1
    ss_prev = ss0 = float(np.sum((y - y.mean()) ** 2))
    chosen, q2s = 1, []
    for a in range(1, max(1, min(K, N - 3)) + 1):
        b = _krylov_pls1(X, y, a)
        if b is None:
            break
        press = 0.0
        for i in range(N):
            keep = np.arange(N) != i
            bi = _krylov_pls1(X[keep], y[keep], a)
            press += float((y[i] - X[i] @ bi) ** 2)
        ss_a = float(np.sum((y - X @ b) ** 2))
        q2 = 1 - press / ss_prev
        q2s.append(q2)
        if not ((ss_prev - ss_a) / ss0 >= 0.01 and q2 > q2_limit):
            break
        chosen, ss_prev = a, ss_a
    return chosen, q2s


def _pls_case(seed: int):
    """Seeds 0-5: quadratic models on face-centred CCDs (correlated square columns). Seeds 6-13:
    a linear model on 16 random points whose three factors share one latent variable (strongly
    correlated columns) with y a contrast of them, so PLS1 needs several components."""
    if seed < 6:
        k = 2 + seed % 2
        d = central_composite(k, "ccf").add_centre_points(3).coded
        rng = np.random.default_rng(300 + seed)
        y = 2 * d[:, 0] ** 2 - 1.5 * d[:, -1] ** 2 + d[:, 0] + rng.normal(0, 0.3 + 0.2 * seed, len(d))
        return d, expand_model("quadratic", k), y
    rng = np.random.default_rng(500 + seed - 6)
    z = rng.uniform(-1, 1, (16, 1))
    d = np.clip(z + 0.35 * rng.normal(size=(16, 3)), -1, 1)
    y = d[:, 0] - d[:, 1] + 0.5 * d[:, 2] + rng.normal(0, 0.05, 16)
    return d, expand_model("linear", 3), y


@pytest.mark.parametrize("seed", range(14))
def test_pls_component_rule_against_krylov_reference(seed):
    """The number of components and every component Q2 (leave-one-out) match the reference."""
    d, terms, y = _pls_case(seed)
    X = model_matrix(d, terms)
    chosen, q2s = _reference_components(X, y)
    sel = select_components(X, y, np.arange(len(y)))
    assert sel["n_components"] == chosen
    assert [h["q2"] for h in sel["history"]] == pytest.approx(q2s, rel=1e-7, abs=1e-9)
    m = fit_response(d, y, terms, NAMES[:d.shape[1]], method="pls")
    assert m.n_components == chosen
    assert np.allclose(m.coef, _krylov_pls1(X, y, chosen), atol=1e-8)


def test_pls_component_rule_known_answers():
    """Exact y = 3 A on an orthogonal 2^2 + centre design: one component reproduces y (any
    PLS1 component on an orthogonal design is the MLR fit), so exactly 1 is chosen. The
    correlated cases of ``_pls_case`` need 2 and 3 components (Krylov reference), so the rule
    is exercised past the first component."""
    d = full_factorial(2, 2).add_centre_points(3).coded
    y = 3 * d[:, 0]
    m = fit_response(d, y, expand_model("linear", 2), ["A", "B"], method="pls")
    assert m.n_components == 1
    assert m.coef == pytest.approx([0, 3, 0], abs=1e-12)
    found = set()
    for seed in range(14):
        dd, terms, yy = _pls_case(seed)
        found.add(_reference_components(model_matrix(dd, terms), yy)[0])
    assert {1, 2, 3} <= found
