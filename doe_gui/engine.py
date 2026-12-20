# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Qt-free bridge from a ``Project`` to the ``doe`` engine.

Each function mirrors the corresponding CLI command in ``doe/cli.py``
(``cmd_design``, ``cmd_designs``, ``cmd_fit``, ``cmd_optimize``) step by step, but in memory,
so the GUI and the CLI give the same numbers for the same inputs
(``tests/test_gui_engine.py`` checks this against the CLI on the example).
Nothing here computes statistics of its own except presentation helpers
(contour grid, normal quantiles for the residual plot).
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy import special

from doe import progress
from doe.constraints import lhs_value, to_coded, validate, violation
from doe.design import build_design
from doe.design.diagnostics import diagnostic_warnings
from doe.design.select import candidate_designs as _candidate_designs
from doe.factors import FactorSet
from doe.fit import backward_eliminate, fit_response
from doe.fit.model import ResponseModel
from doe.optimize import Goal, evaluate_models, factor_only, optimize, probability_of_failure
from doe.terms import MAX_TERMS, TermError, expand_model, n_columns, term_name

from doe_gui.project import Project, ProjectError, constraint_text, parse_number
from doe_gui.resources import examples_dir
from doe_gui.i18n import tr


class EngineInputError(ValueError):
    """Input problem detected before calling the engine (message is Turkish)."""


def factor_set(project: Project) -> FactorSet:
    return FactorSet.from_dicts(project.engine_factors())


def _num(v) -> float:
    try:
        x = parse_number(v)
    except ValueError:
        return float("nan")
    return float("nan") if x is None else x


# --- design -------------------------------------------------------------------

def project_constraints(project: Project) -> list[dict]:
    """The project's constraints for the engine; a constraint the current factors cannot take
    (unknown or qualitative factor, all coefficients zero) is a Turkish EngineInputError."""
    errs = project.validate_constraints()
    if errs:
        raise EngineInputError(tr("Kısıtlar kullanılamıyor:\n") + "\n".join(errs))
    return project.engine_constraints()


def design_request(settings: dict, constraints: list | None = None) -> dict:
    """The engine request for the chosen design type (only the keys it uses); ``constraints``
    (natural units) go into every design type, as in the CLI's design request."""
    t = settings["type"]
    r = {"type": t, "model": settings.get("model", "quadratic"),
         "center_points": int(settings.get("center_points", 0)),
         "replicates": int(settings.get("replicates", 1)),
         "randomize": bool(settings.get("randomize", True)), "seed": settings.get("seed")}
    if t == "ccd":
        r["variant"] = settings.get("variant", "ccc")
        if int(settings.get("fraction_p") or 0) > 0:
            r["fraction_p"] = int(settings["fraction_p"])
    elif t == "full_factorial":
        r["levels"] = 2
    elif t == "fractional_factorial":
        r["p"] = int(settings.get("p", 1))
    elif t == "plackett_burman" and int(settings.get("pb_runs") or 0) > 0:
        r["runs"] = int(settings["pb_runs"])
    elif t in ("d_optimal", "i_optimal"):
        r["runs"] = int(settings.get("runs", 12))
        r["starts"] = int(settings.get("starts", 10))
        if int(settings.get("levels") or 0) > 0:
            r["levels"] = int(settings["levels"])
    if constraints:
        r["constraints"] = list(constraints)
    return r


SETTING_KEYS = ("type", "model", "variant", "fraction_p", "p", "runs", "starts", "levels", "center_points",
                "replicates", "randomize", "seed")


def settings_from_request(request: dict) -> dict:
    """``project.design`` settings that make ``design_request`` return ``request`` again (the
    wizard stores the chosen candidate this way); keys the request lacks get neutral values."""
    s = {"fraction_p": 0, "levels": 0, "pb_runs": 0}
    s.update({k: request[k] for k in SETTING_KEYS if k in request})
    if request.get("type") == "plackett_burman":
        s["pb_runs"] = int(request.get("runs") or 0)
        s.pop("runs", None)
    if request.get("type") == "full_factorial":
        s["levels"] = 0
    return s


def candidate_designs(project: Project, objective: str, options: dict | None = None) -> dict:
    """Mirrors ``cmd_designs``: the candidate comparison for the wizard's 'Tasarım seç' step."""
    return _finite(_candidate_designs(factor_set(project), objective, options))


def _fmt(v):
    """Same rounding as the CLI's design CSV (``repr(round(v, 12))``)."""
    return round(v, 12) if isinstance(v, float) else v


def generate_design(project: Project) -> dict:
    """Build the design and return ``{"rows", "diagnostics", "info", "request"}``.

    Does not modify the project; ``apply_design`` does.
    """
    fs = factor_set(project)
    request = design_request(project.design, project_constraints(project))
    design, diag = build_design(fs, request)
    natural = fs.to_natural(design.coded)
    rows = []
    for i in range(design.n_runs):
        row = {"run_order": int(design.run_order[i]), "std_order": int(design.std_order[i]),
               "run_type": design.run_type[i], "exp_name": f"N{int(design.std_order[i])}", "include": True}
        for name, v in zip(fs.names, natural[i]):
            row[name] = _fmt(v)
        for name in project.response_names:
            row[name] = None
        rows.append(row)
    out = {"rows": rows, "diagnostics": _finite(diag), "info": _finite(design.info), "request": request}
    if diagnostic_warnings(diag):
        out["warnings"] = diagnostic_warnings(diag)   # as cmd_design: runs <= model parameters
    return out


def design_notes(result: dict) -> list[str]:
    """Turkish notes about a generated design's candidate set: vertices of the constrained region
    left out at the candidate cap, or not enumerated at all (``info["vertices"]``)."""
    from doe.constraints import MAX_VERTEX_SYSTEMS
    from doe.limits import MAX_CANDIDATES
    from doe_gui import texts

    v = (result.get("info") or {}).get("vertices") or {}
    notes = []
    if v.get("vertices_skipped"):
        notes.append(texts.VERTICES_SKIPPED.format(cap=f"{MAX_VERTEX_SYSTEMS:,}".replace(",", ".")))
    if v.get("vertices_dropped"):
        notes.append(texts.VERTICES_DROPPED.format(cap=f"{MAX_CANDIDATES:,}".replace(",", "."),
                                                   n=int(v["vertices_dropped"])))
    return notes


def apply_design(project: Project, result: dict) -> None:
    project.worksheet = result["rows"]
    project.design_result = {"diagnostics": result["diagnostics"], "info": result["info"],
                             "request": result["request"]}


def _finite(obj):
    if isinstance(obj, dict):
        return {str(k): _finite(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_finite(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return _finite(obj.tolist())
    if isinstance(obj, np.generic):
        obj = obj.item()
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    return obj


# --- fit ------------------------------------------------------------------

@dataclass
class FitResult:
    response: str
    model: ResponseModel
    history: list | None
    run_order: list = field(default_factory=list)
    observed: list = field(default_factory=list)
    predicted: list = field(default_factory=list)

    def to_dict(self) -> dict:
        d = self.model.to_dict()
        if self.history is not None:
            d["refinement"] = self.history
        return d


def coded_worksheet(project: Project, fs: FactorSet | None = None, rows: list | None = None) -> np.ndarray:
    """Coded factor settings of ``rows`` (default: the included rows, as ``cmd_fit`` drops the
    excluded ones before coding)."""
    fs = fs or factor_set(project)
    if not project.worksheet:
        raise EngineInputError(tr("Çalışma tablosu boş: önce Yeni tasarım sihirbazıyla bir tasarım oluşturun "
                               "veya bir tablo içe aktarın."))
    rows = project.included_rows() if rows is None else rows
    if not rows:
        raise EngineInputError(tr("Tüm deneyler 'Hariç' işaretli: en az bir deneyi 'Dahil' yapın."))
    position = {id(r): i for i, r in enumerate(project.worksheet, 1)}
    table = []
    for r in rows:
        i = position.get(id(r), 0)
        row = []
        for f in fs:
            v = r.get(f.name)
            if f.kind == "categorical":
                if v is None or f.level_index(v) is None:
                    raise EngineInputError(tr("Çalışma tablosu satır {i}: '{0}' faktörünün değeri ({1}) seviyelerinden biri değil: {2}.").format(f.name, tr('boş') if v is None else repr(v), ', '.join(str(x) for x in f.levels), i=i))
                row.append(v)
            else:
                x = _num(v)
                if math.isnan(x):
                    raise EngineInputError(tr("Çalışma tablosu satır {i}: '{0}' faktörünün değeri eksik veya sayı değil.").format(f.name, i=i))
                row.append(x)
        table.append(row)
    return fs.to_coded(table)


def response_terms(project: Project, fs: FactorSet, default_terms: list) -> dict:
    """Mirrors ``doe.cli.response_terms``: ``project.fit["models"]`` gives a response its own
    term list (the Analiz window's 'Modeli düzenle'); the others use ``fit["model"]``. Keys of
    responses that no longer exist are ignored (they can be left over after a rename); a term
    that no longer parses (a renamed or removed factor) is a Turkish input error."""
    models = project.fit.get("models") or {}
    out = {}
    for resp in project.response_names:
        items = models.get(resp)
        if not items:
            out[resp] = default_terms
            continue
        try:
            out[resp] = expand_model(list(items), len(fs), fs.names, fs.qual)
        except TermError:
            raise EngineInputError(_model_problem(resp, items, fs)) from None
    return out


def _model_problem(resp: str, items, fs: FactorSet) -> str:
    """Turkish reason a per-response term list does not parse (the engine's TermError text is
    English): the first term that fails, and why."""
    reason = tr("geçersiz bir terim var")
    for t in items:
        text = str(t).strip()
        if text == "-1":
            continue
        try:
            expand_model([text], len(fs), fs.names, fs.qual)
        except TermError:
            missing = [n for n in (x.partition("^")[0].strip() for x in text.split("*"))
                       if n not in fs.names and text not in ("1", "const", "constant")]
            if missing:
                reason = (tr(
                              "'{0}' teriminde artık olmayan bir faktör var ('{1}'; faktör silinmiş veya adı değiştirilmiş "
                              "olabilir)").format(text[:80], missing[0][:60]))
            else:
                reason = tr("'{0}' terimi geçersiz (nitel bir faktörün karesi veya kübikten yüksek bir terim)").format(text[:80])
            break
    else:
        reason = tr("'-1' (sabit terim yok) ile sabit terim birlikte seçilmiş")
    return (tr(
                "'{resp}' yanıtının modeli geçersiz: {reason}. Analiz sayfasında 'Modeli düzenle' ile "
                "terimleri yeniden seçin.").format(resp=resp, reason=reason))


def model_term_names(project: Project, response: str) -> list[str]:
    """The term strings ``fit_all`` uses for ``response`` (its own list, else the expansion of
    ``fit["model"]``), constant first as "1"."""
    fs = factor_set(project)
    terms = expand_model(project.fit.get("model", "quadratic"), len(fs), fs.names, fs.qual)
    rt = response_terms(project, fs, terms)[response]
    return [term_name(t, fs.names) for t in rt]


def default_term_names(project: Project) -> list[str]:
    """Term strings of the 'Model:' setting (``fit["model"]``), without the constant."""
    fs = factor_set(project)
    terms = expand_model(project.fit.get("model", "quadratic"), len(fs), fs.names, fs.qual)
    return [term_name(t, fs.names) for t in terms if t]


def term_choices(project: Project) -> list[str]:
    """Terms the model editor offers: the full quadratic of the project's factors (no square of
    a categorical factor), plus any other term a response already uses (e.g. a cubic term
    from a project file). Constant not included (always in the model unless '-1')."""
    fs = factor_set(project)
    names = [term_name(t, fs.names) for t in expand_model("quadratic", len(fs), fs.names, fs.qual)]
    out = [n for n in names if n != "1"]
    for resp in project.response_names:
        try:
            extra = model_term_names(project, resp)
        except EngineInputError:
            continue
        out += [t for t in extra if t != "1" and t not in out]
    return out


def hierarchy_missing(project: Project, terms: list[str]) -> list[tuple[str, str]]:
    """(term, missing lower term) pairs: a term whose factors' lower-order terms are not all in
    ``terms`` (A*B without A, A^2 without A). The fit accepts such models (our choice); the
    model editor warns. Lower terms are the proper sub-multisets of the factor counts (A^2*B:
    A, B, A^2, A*B), built from the counts, not by enumerating index combinations; the term
    degree is capped by ``doe.terms.MAX_DEGREE`` when parsing."""
    from collections import Counter
    from itertools import product

    if len(terms) > MAX_TERMS:
        raise TermError(f"{len(terms)} terms is more than {MAX_TERMS}")
    fs = factor_set(project)
    parsed = {t: tuple(sorted(expand_model([t], len(fs), fs.names, fs.qual)[-1])) for t in terms
              if t not in ("1", "-1")}
    have = set(parsed.values())
    out = []
    for name, t in parsed.items():
        counts = sorted(Counter(t).items())
        subs = set()
        for picked in product(*(range(c + 1) for _, c in counts)):
            sub = tuple(i for (i, _), n in zip(counts, picked) for _ in range(n))
            if 0 < len(sub) < len(t):
                subs.add(sub)
        for sub in sorted(subs, key=lambda s: (len(s), s)):
            if sub not in have:
                out.append((name, term_name(sub, fs.names)))
    return out


def fit_all(project: Project) -> dict[str, FitResult]:
    """Fit every response that has at least 2 values (mirrors ``cmd_fit``; rows marked
    'Hariç' are left out like the CLI's ``include`` column; ``fit["models"]`` like the CLI's
    ``models``; a row's ``excluded_for`` like the CLI's ``exclude``: the value counts as missing
    for that response only). Derived responses are already computed in the worksheet
    (``Project.recompute_derived``, the same ``doe.formula.evaluate`` as the CLI's ``derived``).
    A response cell that is not a number counts as missing here (the CLI stops on it);
    ``model_warnings`` lists every such cell by row (``text_cells``)."""
    fs = factor_set(project)
    rows = project.included_rows()
    coded = coded_worksheet(project, fs, rows)
    s = project.fit
    terms = expand_model(s.get("model", "quadratic"), len(fs), fs.names, fs.qual)
    per_response = response_terms(project, fs, terms)
    method, cv, groups = s.get("method", "mlr"), s.get("cv", "loo"), int(s.get("cv_groups", 7))
    n_comp = s.get("n_components")
    out: dict[str, FitResult] = {}
    for n_done, resp in enumerate(project.response_names):
        progress.step(n_done, len(project.response_names))
        y = np.array([math.nan if project.excluded_for(r, resp) else _num(r.get(resp)) for r in rows])
        if int(np.isfinite(y).sum()) < 2:
            continue
        rt = per_response[resp]
        if s.get("refine"):
            model, history = backward_eliminate(coded, y, rt, fs.names, resp, method, cv, groups,
                                                float(s.get("refine_tolerance", 0.0)), n_comp, fs.qual)
        else:
            model = fit_response(coded, y, rt, fs.names, resp, method, n_comp, cv, groups, fs.qual)
            history = None
        ok = np.isfinite(y)
        pred = model.predict(coded[ok])
        out[resp] = FitResult(resp, model, history,
                              [int(r["run_order"]) for r, k in zip(rows, ok) if k],
                              y[ok].tolist(), pred.tolist())
    if not out:
        raise EngineInputError(tr("Uydurulacak veri yok: en az bir yanıt sütununa en az 2 sayısal değer girin."))
    return out


REFERENCE_SUFFIX = " (referans)"   # marks a reference-level row in the table and the report


def coefficient_entries(model: ResponseModel) -> list[dict]:
    """The model's coefficient rows (``model.coefficients``) with every reference-level row
    (``model.reference_coefficients``: effect, SE, CI and p of the first level of a qualitative
    factor with k > 2 levels, computed by the fit) placed right after its factor's last level
    column; those carry ``"reference": True``. Without such a factor this is
    ``model.coefficients`` unchanged."""
    after: dict[int, list] = {}
    for r in model.reference_coefficients or ():
        after.setdefault(int(r["after"]), []).append({**r, "reference": True})
    out = []
    for i, c in enumerate(model.coefficients):
        out.append(c)
        out.extend(after.get(i, ()))
    return out


def coefficient_rows(model: ResponseModel) -> list[list]:
    """Rows of the coefficient table (Analiz page and report): term, coefficient, SE, CI, p per
    model column ("Sabit terim" for the constant: its own key, as "Sabit" is the held factor / fixed
    distribution and reads "Fixed" in English). A qualitative factor of k > 2 levels has one row
    per non-reference level ("Solvent[EtOH]"); its reference (first) level follows as the row
    "Solvent[Water] (referans)" with its own effect, SE, CI and p (``coefficient_entries``)."""
    rows = []
    for c in coefficient_entries(model):
        term = tr("Sabit terim") if c["term"] == "1" else c["term"] + (REFERENCE_SUFFIX if c.get("reference") else "")
        rows.append([term, c["coef"], c["se"], c["ci_low"], c["ci_high"], c["p"]])
    return rows


def pareto_rows(model: ResponseModel) -> dict:
    """Pareto of the standardized effects: ``{"rows": [[term, |t|, p], ...], "t_crit": float}``.
    Terms are labelled as in ``coefficient_rows`` (reference-level rows included, the constant
    left out) and sorted by |t| descending, undefined (NaN) |t| last in model order; ``t_crit``
    is the two-sided 5 % critical t of the fit (``summary["t_crit"]``, NaN without residual
    df). Selection and sorting only: t, p and t_crit come from the fit."""
    rows = []
    for c in coefficient_entries(model):
        if c["term"] == "1":
            continue
        t = c["t"]
        label = c["term"] + (REFERENCE_SUFFIX if c.get("reference") else "")
        rows.append([label, abs(float(t)), c["p"]])
    rows.sort(key=lambda r: (math.isnan(r[1]), -r[1] if not math.isnan(r[1]) else 0.0))
    return {"rows": rows, "t_crit": float(model.summary.get("t_crit", float("nan")))}


ON_BOUNDARY = 1e-6  # relative distance to the limit shown as "sınırda" (our choice)


def constraint_rows(p, opt) -> list[list]:
    """One row per constraint: number, the inequality as text, its left side at the optimum and
    whether the optimum is on the boundary or inside (plain values; ``_table`` escapes them)."""
    names = p.factor_names
    values = {c_i: c.get("value") for c_i, c in enumerate((opt or {}).get("constraints") or [])}
    rows = []
    for i, c in enumerate(p.constraints):
        v = values.get(i)
        if v is None:
            state = "-"
        else:
            rhs = float(c.get("rhs", 0))
            slack = rhs - v if c.get("type", "<=") == "<=" else v - rhs
            state = (tr("sınırda") if abs(slack) <= ON_BOUNDARY * (1 + abs(rhs)) else
                     tr("içinde") if slack > 0 else tr("dışında"))
        rows.append([str(i + 1), constraint_text(c, names), "-" if v is None else float(v), state])
    return rows


def distinct_points(project: Project, response: str | None = None) -> int:
    """Number of distinct factor settings in the worksheet (rows with a value for
    ``response`` only, when given)."""
    names = project.factor_names
    rows = (project.included_rows() if response is None else
            [r for r in project.response_rows(response) if r.get(response) is not None])
    return len({tuple(repr(r.get(n)) for n in names) for r in rows})


MAX_LISTED_CELLS = 10   # text cells named per response in a warning (the rest are counted)


def text_cells(project: Project) -> dict[str, list[tuple[int, object]]]:
    """Response cells of the included rows that hold something that is not a number (a note
    typed into a measurement, '12.3 (tekrar)'): ``{response: [(worksheet row, value), ...]}``
    with 1-based rows. ``fit_all`` leaves such a cell out like an empty one; the CLI stops
    with an error on the same data, so the GUI must say which cells it did not use."""
    included = {id(r) for r in project.included_rows()}
    out: dict[str, list] = {}
    for i, row in enumerate(project.worksheet, 1):
        if id(row) not in included:
            continue
        for resp in project.response_names:
            v = row.get(resp)
            if v is None or (isinstance(v, str) and not v.strip()) or project.excluded_for(row, resp):
                continue
            if math.isnan(_num(v)) and not (isinstance(v, float) and math.isnan(v)):
                out.setdefault(resp, []).append((i, v))
    return out


def model_warnings(project: Project, fits: dict) -> list[str]:
    """Turkish warnings: response cells that hold text and were left out of the fit
    (``text_cells``), and fits that 'succeed' but cannot be trusted: more model terms than
    the data can estimate (rank-deficient X), more terms than distinct design points, or no
    residual degrees of freedom."""
    out = [e + tr(" Sütunu boş kaldı; formülü Yanıtlar sayfasında düzeltin.") for e in project.formula_errors()]
    for name, cells in text_cells(project).items():
        listed = "; ".join(tr("satır {i}: {0!r}").format(str(v)[:40], i=i) for i, v in cells[:MAX_LISTED_CELLS])
        more = tr(" ve {0} hücre daha").format(len(cells) - MAX_LISTED_CELLS) if len(cells) > MAX_LISTED_CELLS else ""
        out.append(tr(
                       "{name}: {0} hücre sayı değil ve modele katılmadı ({listed}{more}). Ölçülen değeri sayı "
                       "olarak yazın; notları Notlar sayfasına taşıyın.").format(len(cells), name=name, listed=listed, more=more))
    for name, fr in fits.items():
        s = fr.model.summary
        terms, rank, pts = int(s["n_terms"]), int(s["rank"]), distinct_points(project, name)
        if rank < terms or terms > pts:
            out.append(tr(
                           "{name}: model {terms} terim içeriyor, ancak veriler yalnızca {0} tanesini ayırt edebiliyor "
                           "({pts} farklı deney noktası). Katsayılar, Q2 ve optimizasyon güvenilmez: daha basit bir "
                           "model seçin (ör. 2 seviyeli tasarımda kuadratik yerine etkileşimli) veya tasarımı yanıt "
                           "yüzeyi tasarımıyla (CCD) genişletin.").format(min(rank, pts), name=name, terms=terms, pts=pts))
        elif int(s["df_residual"]) <= 0:
            out.append(tr(
                           "{name}: artık serbestlik derecesi yok (deney sayısı = terim sayısı); Q2, ANOVA ve güven "
                           "aralıkları hesaplanamaz. Daha fazla deney veya daha basit bir model gerekir.").format(name=name))
            if fr.history and fr.history[0].get("saturated"):
                out.append(tr(
                               "{name}: model doymuş (artık serbestlik derecesi yok), bu yüzden terim çıkarma (inceltme) "
                               "yapılmadı ve tüm terimler korundu. R2 = 1 bu durumda bir anlam taşımaz.").format(name=name))
        elif s["Q2"] != s["Q2"] and fr.model.anova["total_corrected"]["SS"] > 0:
            # Q2 is NaN (undefined): LOO with a run of leverage 1 (QA4, our choice)
            out.append(tr(
                           "{name}: Q2 tanımsız. Birini dışarıda bırakma (LOO) çapraz doğrulamasında kaldıracı 1 olan "
                           "bir deney var: o deney bir model terimini tek başına belirliyor, dışarıda bırakılınca kalan "
                           "deneylerden tahmin edilemiyor, bu yüzden Q2 hesaplanamaz. R2 ve katsayılar geçerli. Q2 için "
                           "o bölgeye deney ekleyin veya daha basit bir model seçin.").format(name=name))
    return out


def design_warning(project: Project) -> str | None:
    """Turkish warning when the generated design cannot estimate its chosen model."""
    res = project.design_result or {}
    diag = res.get("diagnostics") or {}
    if not diag:
        return None
    terms, pts = int(diag.get("n_terms") or 0), distinct_points(project)
    if diag.get("singular") or terms > pts:
        model = (res.get("request") or {}).get("model", project.design.get("model"))
        return (tr(
                    "Seçilen model ({model}, {terms} terim) bu tasarımla tahmin edilemez: tasarımda yalnızca "
                    "{pts} farklı nokta var veya bazı terimler birbirinden ayırt edilemiyor (örneğin 2 seviyeli "
                    "bir tasarımda kare terimleri). Daha basit bir model seçin ya da CCD/Box-Behnken gibi 3 "
                    "seviyeli bir tasarım kullanın.").format(model=model, terms=terms, pts=pts))
    if diag.get("saturated"):
        return saturated_text(diag.get("n_runs"), terms)
    return None


def saturated_text(runs, terms) -> str:
    """Turkish warning for a saturated design (runs <= model terms): the generated design's
    warning (``design_warning``) and the wizard's candidate warning share it."""
    return tr(
              "Deney sayısı ({runs}) model terim sayısına ({terms}) eşit veya daha az: artık serbestlik derecesi "
              "kalmıyor, model sınanamaz ve çapraz doğrulanamaz. Model terimi sayısını azaltın veya deney ekleyin."
              ).format(runs=runs, terms=terms)


def model_term_count(project: Project, model: str) -> int:
    """Number of coefficients of ``model`` for the project's factors (same expansion as the fit:
    a k-level qualitative main effect counts k - 1)."""
    fs = factor_set(project)
    return n_columns(expand_model(model, len(fs), fs.names, fs.qual), fs.qual)


def recommended_design(project: Project) -> tuple[dict, str]:
    """A safe default design for a first-time user: (settings for ``project.design``, Turkish
    explanation). Our choice, following the usual textbook advice: a face-centred CCD for 2-4
    continuous factors (3 levels, stays inside the ranges, quadratic model for optimisation);
    D-optimal for categorical factors, a single factor or 5-6 factors (a CCD would need too many
    runs), with terms + 5 runs; Plackett-Burman screening for 7 or more factors. Three centre
    points in every case so reproducibility and model validity can be estimated."""
    fs = factor_set(project)
    k, cat = len(fs), bool(fs.categorical_indices)
    if k >= 7:
        s = {"type": "plackett_burman", "model": "linear", "pb_runs": 0, "center_points": 3}
        why = (tr(
                   "{k} faktör var: önce önemli faktörleri ayıklamak için Plackett-Burman tarama tasarımı "
                   "(doğrusal model) önerilir.").format(k=k))
    elif cat or k == 1 or k >= 5:
        runs = model_term_count(project, "quadratic") + 5
        s = {"type": "d_optimal", "model": "quadratic", "runs": runs, "center_points": 3}
        why = (tr("Kategorik faktör var: ") if cat else tr("{k} faktör için: ").format(k=k)) + (
            tr("D-optimal tasarım, kuadratik model, {runs} deney + 3 merkez noktası önerilir.").format(runs=runs))
    else:
        s = {"type": "ccd", "variant": "ccf", "model": "quadratic", "center_points": 3}
        why = (tr(
                   "{k} sürekli faktör için merkezi kompozit tasarım (CCF, kuadratik model, 3 merkez noktası) "
                   "önerilir: optimum aramak için standart seçimdir.").format(k=k))
    return s, why


def normal_quantiles(n: int) -> np.ndarray:
    """Blom plotting positions (i - 3/8) / (n + 1/4) -> standard normal quantiles."""
    i = np.arange(1, n + 1)
    return special.ndtri((i - 0.375) / (n + 0.25))


# --- optimize ---------------------------------------------------------------

def goals(project: Project, fits: dict) -> list[Goal]:
    out = []
    for name in project.response_names:
        g = project.goals.get(name)
        if not g or g.get("goal", "none") == "none":
            continue
        if name not in fits:
            raise EngineInputError(tr("'{name}' yanıtı için model yok: önce bu yanıta veri girip modeli uydurun.").format(name=name))
        d = {k: g.get(k) for k in ("goal", "low", "target", "high")}
        d["weight"] = float(g.get("weight", 1.0) or 1.0)
        d["critical"] = bool(g.get("critical", False))
        out.append(Goal.from_dict(name, d))
    if not out:
        raise EngineInputError(tr("En az bir yanıt için bir hedef (maksimize / minimize / hedef) seçin."))
    return out


def response_models(project: Project, fits: dict, fs: FactorSet | None = None) -> tuple[dict, list]:
    """(models, exact): the fitted model of every response, except that a derived response whose
    formula uses only factors is its ``FormulaModel`` (evaluated exactly; ``doe.optimize.formula_model``),
    and the sorted names of those. The one source for the optimiser, the contour and sweet-spot
    grids and so the report, so a plot never disagrees with the optimum table."""
    models = {name: fr.model for name, fr in fits.items()}
    exact = evaluate_models(models, project.derived_formulas(), fs or factor_set(project))
    return models, exact


def run_optimization(project: Project, fits: dict) -> dict:
    """Mirrors ``cmd_optimize``: bounds, fixed factors, constraints, multi-start, Monte Carlo."""
    fs = factor_set(project)
    # mirrors cmd_optimize: a derived response that uses only factors is evaluated from its formula
    models, exact = response_models(project, fits, fs)
    gl = goals(project, fits)
    k = len(fs)
    lower, upper, fixed = np.full(k, -1.0), np.full(k, 1.0), {}
    labels = {"lower": tr("alt sınırı"), "upper": tr("üst sınırı"), "fixed": tr("sabit değeri")}

    def number(name: str, key: str, v) -> float:
        x = _num(v)
        if math.isnan(x):
            raise EngineInputError(tr("Optimizasyon: '{name}' faktörünün {0} sayı değil ({v!r}).").format(labels[key], name=name, v=v))
        return x

    for name, lim in (project.optimizer.get("limits") or {}).items():
        if name not in fs.names:
            continue
        j = fs.index(name)
        f = fs[j]
        fx = lim.get("fixed")
        if fx not in (None, ""):
            if f.kind == "categorical" and str(fx) not in [str(v) for v in f.levels]:
                raise EngineInputError(tr("Optimizasyon: '{name}' için sabit değer şu seviyelerden biri olmalı: {0} ({fx!r}).").format(', '.join(str(v) for v in f.levels), name=name, fx=fx))
            v = fx if f.kind == "categorical" else number(name, "fixed", fx)
            fixed[j] = float(np.atleast_1d(f.to_coded(v))[0])
            continue
        if f.kind == "categorical":
            continue
        if lim.get("lower") not in (None, ""):
            lower[j] = float(f.to_coded(number(name, "lower", lim["lower"])))
        if lim.get("upper") not in (None, ""):
            upper[j] = float(f.to_coded(number(name, "upper", lim["upper"])))
    if np.any(lower > upper):
        raise EngineInputError(tr("Optimizasyon sınırları: bir faktörün alt sınırı üst sınırından büyük."))
    cons = validate(fs, project_constraints(project))
    coded_cons = to_coded(fs, cons)
    starts = coded_worksheet(project, fs)
    res = optimize(models, gl, k, starts=starts, lower=lower, upper=upper, fixed=fixed,
                   scheme=project.optimizer.get("scheme", "distance"),
                   bounds=project.optimizer.get("bounds", "clip"), categorical=fs.qual, constraints=coded_cons)
    nat = fs.to_natural(np.asarray(res["x_coded"]))[0]
    res["x_natural"] = dict(zip(fs.names, nat))
    if exact:
        res["evaluated_from_formula"] = exact
    for s in res["starts"]:
        s["x_natural"] = dict(zip(fs.names, fs.to_natural(np.asarray(s["x"]))[0]))
    if cons:
        res["constraints"] = [{**c, "value": lhs_value(c, res["x_natural"])} for c in cons]
    mc = project.optimizer.get("monte_carlo") or {}
    if mc.get("enabled"):
        specs = {g.response: {"low": g.low, "high": g.high} for g in gl}
        dists = {n: d for n, d in (mc.get("distributions") or {}).items()
                 if n in fs.names and d.get("type", "fixed") != "fixed"}
        for n, d in dists.items():
            key = "sd" if d["type"] == "normal" else "half_width"
            if key in d or not ("low" in d and "high" in d):
                v = _num(d.get(key))
                if math.isnan(v) or v < 0:
                    raise EngineInputError(tr("Monte Carlo: '{n}' dağılımı için parametre negatif olmayan bir sayı olmalı ({0!r}).").format(d.get(key), n=n))
        res["monte_carlo"] = probability_of_failure(
            models, specs, fs, nat, dists, int(mc.get("n", 10_000)), mc.get("seed"),
            bool(mc.get("residual_noise", True)), coded_cons)
    return res


def contour_grid(project: Project, fits: dict, result: dict, response: str, fx: str, fy: str,
                 n: int = 61) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Predicted ``response`` over factors ``fx`` x ``fy`` (natural units), the
    other factors held at the optimum ``result['x_coded']``."""
    fs = factor_set(project)
    i, j = fs.index(fx), fs.index(fy)
    if i == j:
        raise EngineInputError(tr("Kontur grafiği için iki farklı faktör seçin."))
    if fs[i].kind == "categorical" or fs[j].kind == "categorical":
        raise EngineInputError(tr("Kontur grafiği yalnızca sürekli faktörlerle çizilebilir."))
    g = np.linspace(-1.0, 1.0, n)
    A, B = np.meshgrid(g, g)
    X = np.tile(np.asarray(result["x_coded"], dtype=float), (A.size, 1))
    X[:, i], X[:, j] = A.ravel(), B.ravel()
    Z = response_models(project, fits, fs)[0][response].predict(X).reshape(A.shape)
    return fs[i].to_natural(A), fs[j].to_natural(B), Z


def infeasible_field(project: Project, fx: str, fy: str, base_coded, n: int) -> np.ndarray | None:
    """Constraint violation over the ``n`` x ``n`` plot grid of ``fx`` x ``fy`` (the grid of
    ``contour_grid`` / ``sweet_spot_grid`` with the same ``n``), the other factors at
    ``base_coded``: ``doe.constraints.violation``, > 0 exactly where a grid point is outside the
    project's constraints. A constraint on factors that are not on the axes is evaluated at
    their held values (it can shade the whole plot). None when the project has no constraints,
    so an unconstrained plot is drawn exactly as before; invalid constraints are the Turkish
    EngineInputError of ``project_constraints``."""
    items = project_constraints(project)
    if not items:
        return None
    fs = factor_set(project)
    i, j = fs.index(fx), fs.index(fy)
    g = np.linspace(-1.0, 1.0, n)
    A, B = np.meshgrid(g, g)
    X = np.tile(np.asarray(base_coded, dtype=float), (A.size, 1))
    X[:, i], X[:, j] = A.ravel(), B.ravel()
    return violation(X, to_coded(fs, items)).reshape(A.shape)


# --- sweet spot ------------------------------------------------------------------

SWEET_NONE, SWEET_SOME, SWEET_ALL = 0, 1, 2


DESIRABILITY_MARGIN = 0.15   # share of the limit span drawn beyond each limit (our choice: shows the linear tail)


def desirability_curve(goal: str, low, target, high, n: int = 121) -> tuple[np.ndarray, np.ndarray]:
    """``(y, d)`` of one response's desirability, for the card's picture. ``d`` is the optimizer's own
    per-response value: ``Goal.score`` of ``doe.optimize`` (default shape, not critical) mapped back
    from ``100 (d - 1)`` to ``d``, so 1 is fully satisfied, 0 is at a limit and the linear tail
    beyond a limit is negative. ``y`` spans the limits plus ``DESIRABILITY_MARGIN`` of their span
    on each side. Raises ``EngineInputError`` for a goal the optimizer would refuse."""
    try:
        g = Goal(response="", goal=goal, low=low, target=target, high=high)
    except ValueError as e:   # GoalError
        raise EngineInputError(str(e)) from e
    lo = g.target if g.goal == "minimize" else g.low
    hi = g.target if g.goal == "maximize" else g.high
    pad = (hi - lo) * DESIRABILITY_MARGIN
    y = np.linspace(lo - pad, hi + pad, int(n))
    return y, np.array([1.0 + g.score(float(v)) / 100.0 for v in y])


def goal_met(goal: Goal, y: np.ndarray) -> np.ndarray:
    """Where a prediction meets a goal's acceptance limit. Our choice: the same limits the
    desirability treats as the edge of acceptable - maximize: y >= low; minimize:
    y <= high; target: low <= y <= high."""
    y = np.asarray(y, dtype=float)
    if goal.goal == "maximize":
        return y >= goal.low
    if goal.goal == "minimize":
        return y <= goal.high
    return (y >= goal.low) & (y <= goal.high)


def held_point(project: Project, result: dict | None, values: dict | None = None) -> np.ndarray:
    """Coded factor setting for the factors not on the plot axes: the optimum when there is
    one, else the design centre (a categorical factor at its first level), overridden by
    ``values`` (name -> natural value or level text; '' / None = keep)."""
    fs = factor_set(project)
    if result is not None:
        x = np.asarray(result["x_coded"], dtype=float).copy()
    else:
        x = np.zeros(len(fs))
        for j in fs.categorical_indices:
            x[j] = -1.0
    for name, v in (values or {}).items():
        if name not in fs.names or v in (None, ""):
            continue
        j = fs.index(name)
        f = fs[j]
        if f.kind == "categorical":
            if str(v).strip() not in [str(lv) for lv in f.levels]:
                raise EngineInputError(tr("'{name}' için değer şu seviyelerden biri olmalı: {0} ({v!r}).").format(', '.join(str(lv) for lv in f.levels), name=name, v=v))
            x[j] = float(np.atleast_1d(f.to_coded(str(v).strip()))[0])
        else:
            num = _num(v)
            if math.isnan(num):
                raise EngineInputError(tr("'{name}' için girilen değer sayı değil ({v!r}).").format(name=name, v=v))
            x[j] = float(f.to_coded(num))
    return x


def sweet_spot_grid(project: Project, fits: dict, fx: str, fy: str, base_coded, n: int = 101):
    """Sweet-spot map over factors ``fx`` x ``fy`` (natural units), the other factors at
    ``base_coded``: returns (X, Y, met, classes, n_goals) where ``met`` counts the goals met
    at each grid point and ``classes`` is SWEET_NONE / SWEET_SOME / SWEET_ALL."""
    fs = factor_set(project)
    gl = goals(project, fits)
    i, j = fs.index(fx), fs.index(fy)
    if i == j:
        raise EngineInputError(tr("Sweet spot grafiği için iki farklı faktör seçin."))
    if fs[i].kind == "categorical" or fs[j].kind == "categorical":
        raise EngineInputError(tr("Sweet spot grafiği yalnızca sürekli faktörlerle çizilebilir."))
    g = np.linspace(-1.0, 1.0, n)
    A, B = np.meshgrid(g, g)
    X = np.tile(np.asarray(base_coded, dtype=float), (A.size, 1))
    X[:, i], X[:, j] = A.ravel(), B.ravel()
    met = np.zeros(A.size, dtype=int)
    models = response_models(project, fits, fs)[0]
    for goal in gl:
        met += goal_met(goal, models[goal.response].predict(X)).astype(int)
    met = met.reshape(A.shape)
    classes = sweet_spot_classes(met, len(gl))
    return fs[i].to_natural(A), fs[j].to_natural(B), met, classes, len(gl)


def sweet_spot_classes(met: np.ndarray, n_goals: int) -> np.ndarray:
    met = np.asarray(met)
    return np.where(met >= n_goals, SWEET_ALL, np.where(met > 0, SWEET_SOME, SWEET_NONE))


# --- example project -------------------------------------------------------------

EXAMPLE_UNITS = {"Temperature": "°C", "Time": "dk", "Catalyst": "g", "Yield": "%", "Impurity": "%"}


def _read_example(name: str) -> dict:
    path = examples_dir() / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ProjectError(tr("Örnek dosyası bulunamadı: {path}").format(path=path)) from None


def simulate_example_responses(project: Project, seed: int = 7) -> None:
    """Fill the example's responses with ``examples/make_responses.py`` (the
    same simulated laboratory the CLI example uses), run on the current worksheet."""
    script = examples_dir() / "make_responses.py"
    spec = importlib.util.spec_from_file_location("doe_example_make_responses", script)
    if spec is None or spec.loader is None or not script.is_file():
        raise ProjectError(tr("Örnek simülasyon betiği bulunamadı: {script}").format(script=script))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fs_names = project.factor_names
    with tempfile.TemporaryDirectory(prefix="doe-studio-") as tmp:
        d_csv, r_csv = Path(tmp) / "design.csv", Path(tmp) / "responses.csv"
        with open(d_csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["run_order", *fs_names])
            for r in project.worksheet:
                w.writerow([r["run_order"], *[repr(r[n]) for n in fs_names]])
        rc = mod.main([str(examples_dir() / "design.json"), str(d_csv), str(r_csv), str(seed)])
        if rc != 0:
            raise ProjectError(tr("Örnek yanıtlar üretilemedi."))
        with open(r_csv, newline="", encoding="utf-8") as fh:
            sim = list(csv.DictReader(fh))
    for row, s in zip(project.worksheet, sim):
        for resp in project.response_names:
            if resp in s:
                row[resp] = float(s[resp])


def example_project() -> Project:
    """The 3-factor chemical reaction from ``examples/`` with design generated
    and simulated responses filled, ready to fit and optimise."""
    dcfg, fcfg, ocfg = _read_example("design.json"), _read_example("fit.json"), _read_example("optimize.json")
    p = Project()
    p.name = tr("Örnek: Kimyasal reaksiyon (3 faktör)")
    p.notes = (tr("Sıcaklık, süre ve katalizör miktarının verim (Yield) ve safsızlık (Impurity) üzerindeki etkisi. "
               "Yanıtlar examples/make_responses.py ile simüle edilmiştir."))
    p.example = True
    p.factors = [{"name": f["name"], "unit": EXAMPLE_UNITS.get(f["name"], ""), "kind": "continuous",
                  "low": f["low"], "high": f["high"]} for f in dcfg["factors"]]
    p.responses = [{"name": r, "unit": EXAMPLE_UNITS.get(r, "")} for r in fcfg["responses"]]
    p.design.update(dcfg["design"])
    p.fit.update({k: fcfg[k] for k in ("model", "method", "cv", "cv_groups", "refine") if k in fcfg})
    p.goals = {name: {"goal": g["goal"], "low": g.get("low"), "target": g.get("target"),
                      "high": g.get("high"), "weight": g.get("weight", 1), "critical": bool(g.get("critical"))}
               for name, g in ocfg["goals"].items()}
    mc = ocfg.get("monte_carlo") or {}
    p.optimizer.update({"scheme": ocfg.get("scheme", "distance"), "bounds": ocfg.get("bounds", "clip")})
    p.optimizer["monte_carlo"] = {"enabled": bool(mc), "n": mc.get("n", 10000), "seed": mc.get("seed", 1),
                                  "residual_noise": mc.get("residual_noise", True),
                                  "distributions": mc.get("distributions", {})}
    apply_design(p, generate_design(p))
    simulate_example_responses(p)
    return p


# --- experiment sheet helpers (derived values; nothing here mutates or stores on the project) ---

def sheet_summary(rows: list, responses: list) -> dict:
    """Counts for the Experiment Sheet header, over ``rows`` (the caller passes the rows it wants
    counted, normally ``project.worksheet``) and the response names ``responses``.

    A cell is filled when it is not ``None`` (as ``Project.filled_count``). A run is completed when
    every response is filled, pending when none is, partial otherwise; with no responses a run
    is pending. Keys: ``total``, ``included``, ``excluded`` (``include`` false), ``completed``,
    ``pending``, ``partial``, ``progress`` (completed / total, 0.0 when empty), ``filled``
    (response -> filled cells) and ``excluded_for`` (entries over all rows' ``excluded_for`` lists)."""
    names = list(responses)
    completed = pending = partial = excluded = per_response = 0
    filled = {n: 0 for n in names}
    for r in rows:
        k = 0
        for n in names:
            if r.get(n) is not None:
                filled[n] += 1
                k += 1
        if names and k == len(names):
            completed += 1
        elif k:
            partial += 1
        else:
            pending += 1
        if r.get("include", True) is False:
            excluded += 1
        per_response += len(r.get("excluded_for") or ())
    total = len(rows)
    return {"total": total, "included": total - excluded, "excluded": excluded, "completed": completed,
            "pending": pending, "partial": partial, "progress": completed / total if total else 0.0,
            "filled": filled, "excluded_for": per_response}


def coded_columns(project: Project, rows: list) -> list[dict]:
    """Coded factor value of every cell of ``rows``: one dict per row, ``{factor name: float | None}``.
    ``None`` where the cell is missing, not a number, not finite, or (qualitative) not one of the
    levels, so a half-filled sheet works where ``coded_worksheet`` raises. Excluded rows are not
    dropped (the caller chooses ``rows``); no rows give ``[]``. The value comes from the same
    ``Factor.to_coded`` as ``coded_worksheet``, so on a complete sheet the two agree exactly; a
    number outside the factor's range is coded as is (beyond +-1), as ``coded_worksheet`` does."""
    if not rows:
        return []
    fs = factor_set(project) if project.factors else []
    out = []
    for r in rows:
        d: dict = {}
        for f in fs:
            v = r.get(f.name)
            if f.kind == "categorical":
                ok = v is not None and f.level_index(v) is not None
                d[f.name] = float(f.to_coded(np.asarray([v], dtype=object))[0]) if ok else None
            else:
                x = _num(v)
                d[f.name] = float(f.to_coded([x])[0]) if math.isfinite(x) else None
        out.append(d)
    return out


def worksheet_stats(project: Project) -> list[dict]:
    """Descriptive statistics per response over the rows its fit uses (``Project.response_rows``:
    included and not excluded for that response), numeric cells only. Keys: ``name``, ``label``,
    ``rows`` (rows considered), ``n`` (numeric values), ``missing`` (rows - n), ``mean``, ``std``
    (sample, ddof = 1; ``None`` below 2 values), ``min``, ``median``, ``max`` (``None`` when n = 0)."""
    out = []
    for name in project.response_names:
        rows = len(project.response_rows(name))
        v = np.asarray(project.numeric_values(name), dtype=float)
        n = int(v.size)
        out.append({"name": name, "label": project.label(name), "rows": rows, "n": n, "missing": rows - n,
                    "mean": float(v.mean()) if n else None,
                    "std": float(v.std(ddof=1)) if n > 1 else None,
                    "min": float(v.min()) if n else None,
                    "median": float(np.median(v)) if n else None,
                    "max": float(v.max()) if n else None})
    return out


def row_status(row: dict, responses: list) -> str:
    """Status of one run, by the rule ``sheet_summary`` counts with: ``"completed"`` when every response
    is filled (a cell is filled when it is not ``None``), ``"partial"`` when some are, ``"pending"``
    when none is or there are no responses. Derived at paint time, never stored on the row."""
    k = sum(1 for n in responses if row.get(n) is not None)
    if responses and k == len(responses):
        return "completed"
    return "partial" if k else "pending"
