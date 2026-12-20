# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Design diagnostics on the coded model matrix X (n runs x p terms).

These are the standard textbook definitions (Atkinson, Donev & Tobias 2007),
"our definition":

* ``log_det``           log det(X'X), from the SVD of X: 2 * sum(log s_i)
* ``d_efficiency``      100 * det(X'X)^(1/p) / n   (100 for an orthogonal +-1 design)
* ``g_efficiency``      100 * p / (n * max_x x'(X'X)^-1 x), max over the region
                        points (``build_design``: the feasible candidate set with constraints or
                        user candidates, plus the runs of a classical design; else a 3-level
                        grid plus the runs); an empty region gives NaN (undefined, our choice)
* ``condition_number``  s_max / s_min of X
* ``avg_pred_variance`` I-criterion trace((X'X)^-1 W), the average of x'(X'X)^-1 x over the
                        I region (``i_region``, separate from the G ``region``). Without one W is
                        the exact moment matrix of the coded box (``region_moments``, the same W
                        the I-optimal search minimises, so an I-optimal design has the smallest
                        value); with one (constraints, candidate set) W = R'R/len(R) of those
                        points, i.e. their mean (our choice where no closed form exists). When
                        the box rule is too large, W = F'F/len(F) of the optimiser's own fallback
                        set: the G region when one is given, else the default candidate grid
                        (``box_candidates``; the runs alone when that grid is over the size cap,
                        our choice), so it equals the I-optimal search's criterion. An
                        empty ``i_region`` gives NaN (undefined, our choice).

``df_breakdown`` splits the degrees of freedom into model / residual / pure error / lack of
fit (closed form, see its docstring). ``coefficient_power`` gives the t-test power of each
coefficient for an effect of one residual SD (our definition, see its docstring).
"""

from __future__ import annotations

import math

import numpy as np
from scipy import special

from doe.design.base import full_grid, grid_levels
from doe.limits import MAX_CANDIDATES
from doe.terms import column_terms, has_squares, model_matrix

SINGULAR_MIN = 1e-17   # min eigenvalue of X'X (= min singular value of X squared)
SINGULAR_COND = 1e5    # max/min eigenvalue of X'X


class SingularDesignError(ValueError):
    pass


SINGULAR_MESSAGE = (
    "Matrix is singular. The current candidate set might not be rich enough "
    "or the model is too complex for the number of runs."
)


def log_det(X: np.ndarray) -> float:
    s = np.linalg.svd(X, compute_uv=False)
    if X.shape[0] < X.shape[1] or s.min() <= 0:
        return float("-inf")
    return float(2.0 * np.sum(np.log(s)))


def information_ok(X: np.ndarray) -> bool:
    """Singularity guard on the information matrix X'X."""
    if X.shape[0] < X.shape[1]:
        return False
    s = np.linalg.svd(X, compute_uv=False)
    ev_min, ev_max = s.min() ** 2, s.max() ** 2
    return bool(ev_min >= SINGULAR_MIN and ev_max / ev_min <= SINGULAR_COND)


def inverse_information(X: np.ndarray) -> np.ndarray:
    _, s, vt = np.linalg.svd(X, full_matrices=False)
    return (vt.T / s**2) @ vt


def region_points(coded: np.ndarray, levels: int = 3, categorical=()) -> np.ndarray:
    k = coded.shape[1]
    lv = grid_levels(k, levels, categorical)
    grid = full_grid(lv) if math.prod(lv) <= 50_000 else np.empty((0, k))  # exact int (no int64 overflow)
    return np.vstack([grid, coded])


def box_candidates(coded: np.ndarray, terms, categorical=()) -> np.ndarray:
    """The grid an unconstrained optimal design searches by default (3 levels with a squared
    term, else 2; ``doe.design.optimal.candidate_grid``), or the runs alone when that grid is
    larger than ``MAX_CANDIDATES`` (the optimiser refuses such a grid as well). The runs-alone
    fallback is our choice: the literature gives no region once neither the box rule nor the
    grid can be built, and the runs are the only points every such design has."""
    k = coded.shape[1]
    lv = grid_levels(k, 3 if has_squares(terms) else 2, categorical)
    return full_grid(lv) if math.prod(lv) <= MAX_CANDIDATES else coded


def region_moments(n_factors: int, terms, categorical=()) -> np.ndarray | None:
    """Moment matrix ``W = E[f(x) f(x)']`` of the model columns ``f`` over the coded box: every
    quantitative factor uniform on [-1, 1], every categorical factor uniform over its level
    codes, independently (the I-criterion region, Atkinson, Donev & Tobias 2007, ch. 10).

    Computed exactly by a product Gauss-Legendre rule: a factor that appears with power at most
    ``m`` in a term gets ``m + 1`` nodes, exact for the degree-``2m`` products in ``W``. None when
    the rule would need more than ``MAX_CANDIDATES`` points (the caller then falls back to the
    candidate-set moments)."""
    cat = set(categorical)
    power = [0] * n_factors
    for t in terms:
        for j in set(t):
            power[j] = max(power[j], t.count(j))
    axes, weights = [], []
    for j in range(n_factors):
        if j in cat:
            k = grid_levels(n_factors, 2, categorical)[j]
            axes.append(np.linspace(-1.0, 1.0, k))
            weights.append(np.full(k, 1.0 / k))
        else:
            nodes, w = np.polynomial.legendre.leggauss(power[j] + 1)
            axes.append(nodes)
            weights.append(w / 2.0)
    if math.prod(len(a) for a in axes) > MAX_CANDIDATES:
        return None
    pts = np.column_stack([m.ravel() for m in np.meshgrid(*axes, indexing="ij")]) if axes else np.zeros((1, 0))
    wt = np.ones(pts.shape[0])
    for m in np.meshgrid(*weights, indexing="ij"):
        wt = wt * m.ravel()
    R = model_matrix(pts, terms, categorical)
    return (R * wt[:, None]).T @ R


def df_breakdown(coded: np.ndarray, n_terms: int, decimals: int = 9) -> dict:
    """Degrees of freedom of a design for a model with ``n_terms`` coefficients (constant
    included), closed form (Montgomery, Design and Analysis of Experiments, ch. 6 and 11):

    * ``n``            runs
    * ``model``        n_terms - 1 (the constant is not counted)
    * ``residual``     n - n_terms
    * ``pure_error``   sum over distinct factor settings of (replicates - 1), i.e.
                       n - number of distinct settings
    * ``lack_of_fit``  residual - pure_error = distinct settings - n_terms

    Settings are compared after rounding to ``decimals`` places (our choice: coded values from
    different builders differ only by float noise). Negative residual / lack-of-fit values mean
    the model has more terms than the design can estimate; they are reported as they are.
    """
    coded = np.atleast_2d(np.asarray(coded, dtype=float))
    n = int(coded.shape[0])
    distinct = int(np.unique(np.round(coded, decimals) + 0.0, axis=0).shape[0]) if n else 0
    residual = n - int(n_terms)
    pure_error = n - distinct
    return {"n": n, "n_terms": int(n_terms), "model": int(n_terms) - 1, "residual": residual,
            "pure_error": pure_error, "lack_of_fit": residual - pure_error, "distinct": distinct}


def coefficient_power(coded: np.ndarray, terms, alpha: float = 0.05, effect: float = 1.0,
                      categorical=()) -> dict:
    """Power of the two-sided t-test of each model coefficient, our choice of definition: the design is judged for a coefficient of size
    ``effect`` residual standard deviations in coded units (default 1, i.e. coefficient = sigma).

    With c_jj = diag((X'X)^-1)_j and df = n - p (the residual DF of ``df_breakdown``) the test
    statistic b_j / se(b_j) follows a noncentral t with df and noncentrality
    delta_j = effect / sqrt(c_jj), so

        power_j = P(|T| > t_crit) = 1 - F(t_crit; df, delta_j) + F(-t_crit; df, delta_j),
        t_crit = t(1 - alpha/2; df)

    (``scipy.special.nctdtr`` / ``stdtrit``; ``scipy.stats`` stays out of ``doe/``). As the
    effect goes to 0 the power goes to ``alpha``. Returns ``{"df", "power": [per term, NaN when
    it cannot be computed], "min_power": minimum over the non-constant terms (NaN when there
    is none, df <= 0 or X'X is singular)}``. With a qualitative factor of k > 2 levels
    (``categorical``, see ``doe.terms``) ``power`` has one entry per model-matrix column (each
    contrast column), not per term."""
    X = model_matrix(coded, terms, categorical)
    n, p = X.shape
    df = n - p
    nan = float("nan")
    s = np.linalg.svd(X, compute_uv=False) if X.size else np.zeros(0)
    if df <= 0 or p == 0 or s.min() <= 1e-12 * s.max():
        return {"df": int(df), "power": [nan] * p, "min_power": nan}
    c = np.clip(np.diag(inverse_information(X)), 1e-300, None)
    delta = float(effect) / np.sqrt(c)
    t_crit = special.stdtrit(df, 1.0 - alpha / 2.0)
    power = 1.0 - special.nctdtr(df, delta, t_crit) + special.nctdtr(df, delta, -t_crit)
    power = np.clip(power, 0.0, 1.0)
    col_term = column_terms(terms, categorical)
    others = [float(power[j]) for j, ti in enumerate(col_term) if len(terms[ti]) > 0]
    return {"df": int(df), "power": [float(v) for v in power], "min_power": min(others) if others else nan}


def diagnostic_warnings(diag: dict) -> list[str]:
    """Plain-English warnings for a ``design_diagnostics`` result (empty when none)."""
    if diag.get("saturated"):
        n, p = diag["n_runs"], diag["n_terms"]
        return [f"saturated: {n} runs for {p} model parameters leaves no residual degrees of "
                "freedom; the model cannot be tested or cross-validated"]
    return []


def design_diagnostics(coded: np.ndarray, terms, region: np.ndarray | None = None, categorical=(),
                       i_region: np.ndarray | None = None) -> dict:
    """G and I each have their own region. ``region`` holds the points of the G-efficiency
    maximum (None: a 3-level grid plus the runs). ``i_region`` holds the points of the
    I-criterion average, W = R'R/len(R) (constraints or a user candidate set: the feasible
    candidate set the optimiser searches); None means the coded box, W = ``region_moments``.
    When that rule is too large W falls back to F'F/len(F) of the set the optimiser itself falls
    back to: ``region`` when given (``build_design`` passes the optimal design's candidate set),
    else ``box_candidates`` (the default candidate grid; the runs alone above
    ``MAX_CANDIDATES``, our choice). An empty ``i_region`` (0 rows) gives ``avg_pred_variance`` NaN without a
    warning: our choice, matching how every caller already treats an undefined statistic (the
    CLI's JSON and the GUI engine turn a non-finite value into null) rather than an error that would drop a design
    whose other diagnostics are fine. An empty ``region`` (0 rows) likewise gives
    ``g_efficiency`` NaN (no maximum to take) instead of a ValueError, and NaN for
    ``avg_pred_variance`` when the I fallback above would average over it (our choice, same
    reason; ``build_design`` never passes one, it always adds the runs). ``n_terms`` is the
    number of model-matrix columns (a k-level qualitative main effect counts k - 1, see
    ``doe.terms``). When runs <= parameters the result also carries ``"saturated": True`` and a
    (absent otherwise).
    Diagnostics stay numeric/boolean (the project file validates them); the text is
    ``diagnostic_warnings``."""
    X = model_matrix(coded, terms, categorical)
    n, p = X.shape
    s = np.linalg.svd(X, compute_uv=False)
    out = {"n_runs": n, "n_terms": p}
    if n <= p:
        # warning, not an error (our choice): with runs <= parameters the model is saturated
        # (n == p, no residual df) or not estimable (n < p); ``diagnostic_warnings`` words it
        out["saturated"] = True
    if n < p or s.min() <= 1e-12 * s.max():
        out.update(log_det=float("-inf"), d_efficiency=0.0, g_efficiency=0.0,
                   condition_number=float("inf"), avg_pred_variance=float("inf"), singular=True)
        return out
    ld = float(2.0 * np.sum(np.log(s)))
    minv = inverse_information(X)
    nan = float("nan")
    R = model_matrix(region if region is not None else region_points(coded, 3, categorical), terms, categorical)
    d = np.einsum("ij,jk,ik->i", R, minv, R)
    # nothing to take the maximum over: undefined, never a ValueError from max()
    g = float(100.0 * p / (n * d.max())) if d.size else nan
    if i_region is not None:
        if len(i_region) == 0:
            apv = nan   # nothing to average over: undefined, never a 0/0 warning
        else:
            Ri = model_matrix(i_region, terms, categorical)
            apv = float(np.einsum("ij,jk,ik->i", Ri, minv, Ri).mean())
    else:
        W = region_moments(coded.shape[1], terms, categorical)
        if W is None:
            pts = region if region is not None else box_candidates(coded, terms, categorical)
            if len(pts) == 0:
                apv = nan   # an empty fallback set (an empty ``region``): undefined as well
            else:
                Rf = model_matrix(pts, terms, categorical)
                W = Rf.T @ Rf / Rf.shape[0]
        if W is not None:
            apv = float(np.trace(minv @ W))
    out.update(
        log_det=ld,
        d_efficiency=float(100.0 * np.exp(ld / p) / n),
        g_efficiency=g,
        condition_number=float(s.max() / s.min()),
        avg_pred_variance=apv,
        singular=not information_ok(X),
    )
    return out
