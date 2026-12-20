# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""A derived response whose formula uses only factors is evaluated exactly, not predicted.

A derived response (``doe.formula``) is a function of other columns. When every name its formula
uses is a factor (or another such derived response), its value at any factor setting is known
exactly: ``RemovalRate = [Speed] * [Feed] * [Depth]`` is that product at the candidate point. A
regression model fitted to the worksheet column would only approximate it, and can be wrong
away from the runs (in a Box-Behnken design the three-factor product has no run to be fitted
from, so the quadratic model's value at a corner differs from the product).

``FormulaModel`` has the interface the optimiser and the Monte Carlo need (``predict`` on coded
factors, ``s_residual``, ``df_residual``). Our choices: it has no residual error (``df_residual``
is 0, ``s_residual`` is 0), so Monte Carlo adds no noise to such a response: its spread comes
only from the factor distributions pushed through the formula. A point where the formula has no
value (a division by zero) predicts NaN. A derived response whose formula uses a measured
response (directly or through another derived response) keeps its regression model.
``evaluate_models`` is the one place the CLI and the desktop app swap the models.
"""

from __future__ import annotations

import numpy as np

from doe.factors import FactorSet
from doe.formula import FormulaError, compile_formula, derived_order, references


def _qualitative(factors: FactorSet) -> list[str]:
    return [f.name for f in factors if f.kind == "categorical"]


def factor_only(formulas: dict, factor_names, qualitative=()) -> list[str]:
    """Names of the derived responses of ``formulas`` whose formula uses only factors, directly
    or through other such derived responses, in evaluation order. A formula with a problem
    (syntax, unknown or qualitative name, cycle) is not among them."""
    factor_names, qual = set(factor_names), set(qualitative)
    order, _ = derived_order(formulas, set(factor_names) | set(formulas), qual)
    ok: list[str] = []
    for name in order:
        if all(r in factor_names or r in ok for r in references(formulas[name])):
            ok.append(name)
    return ok


class FormulaModel:
    """Exact value of one factor-only derived response (see the module docstring)."""

    df_residual = 0
    s_residual = 0.0

    def __init__(self, response: str, formulas: dict, factors: FactorSet):
        self.response = response
        names = factor_only(formulas, factors.names, _qualitative(factors))
        if response not in names:
            raise FormulaError("input", response)
        # the chain of formulas from the factors up to this response, evaluation order
        need: set[str] = set()
        todo = [response]
        while todo:
            n = todo.pop()
            if n in need:
                continue
            need.add(n)
            todo += [r for r in references(formulas[n]) if r in formulas]
        self._steps = []
        for n in (m for m in names if m in need):
            refs = references(formulas[n])
            self._steps.append((n, refs, compile_formula(formulas[n], refs)))
        self._factors = factors

    def predict(self, coded) -> np.ndarray:
        c = np.atleast_2d(np.asarray(coded, dtype=float))
        fs = self._factors
        cols = {f.name: np.asarray(f.to_natural(c[:, j]), dtype=float) for j, f in enumerate(fs)
                if f.kind != "categorical"}
        out = np.full(c.shape[0], np.nan)
        for n, refs, f in self._steps:
            vals = np.full(c.shape[0], np.nan)
            for i in range(c.shape[0]):
                try:
                    v = f([self._value(cols, r, i) for r in refs])
                except ArithmeticError:
                    v = None
                vals[i] = np.nan if v is None or not np.isfinite(v) else v
            cols[n] = vals
            out = vals
        return out

    @staticmethod
    def _value(cols: dict, name: str, i: int):
        x = cols[name][i]
        return float(x) if np.isfinite(x) else None


def evaluate_models(models: dict, formulas: dict | None, factors: FactorSet) -> list[str]:
    """Replace, in ``models`` (response -> object with ``predict``), every response whose formula
    in ``formulas`` uses only factors by its ``FormulaModel``; return those names (sorted). The
    same call serves ``doe.cli`` and the desktop app."""
    if not formulas:
        return []
    names = [n for n in factor_only(formulas, factors.names, _qualitative(factors)) if n in models]
    for n in names:
        models[n] = FormulaModel(n, formulas, factors)
    return sorted(names)
