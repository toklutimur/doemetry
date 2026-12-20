# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The illustrative demo projects (``demos/``): reproducible, recover their true model, open in the app."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "demos"

# the generator is a script (demos/ is not a package): load it by path
_spec = importlib.util.spec_from_file_location("demos_generate", DEMO_DIR / "generate.py")
gen = importlib.util.module_from_spec(_spec)
sys.modules["demos_generate"] = gen
_spec.loader.exec_module(gen)

from doe.terms import model_matrix  # noqa: E402
from doe_gui import engine  # noqa: E402
from doe_gui.project import Project  # noqa: E402

# design type and number of runs of each demo (design size is a closed form of the type)
EXPECTED = {"cake": ("ccd", 8 + 6 + 3), "synthesis": ("box_behnken", 24 + 3),
            "printing": ("full_factorial", 8 + 4), "coffee": ("ccd", 16 + 8 + 3)}
KEYS = list(gen.DEMOS)
CASES = [(k, lang) for k in KEYS for lang in gen.LANGS]


def test_demo_list_is_what_the_tests_expect():
    assert set(KEYS) == set(EXPECTED)
    assert len({EXPECTED[k][0] for k in KEYS}) >= 3   # variety of designs


@pytest.mark.parametrize("key,lang", CASES)
def test_regenerating_reproduces_the_committed_file(key, lang):
    path = DEMO_DIR / gen.file_name(key, lang)
    assert path.is_file(), f"{path.name} missing: run python demos/generate.py"
    # a checkout with autocrlf turns LF into CRLF: compare line-ending neutral
    assert path.read_bytes().replace(b"\r\n", b"\n") == gen.render(key, lang).encode("utf-8")


def test_check_mode_flags_a_changed_file(tmp_path):
    for key in KEYS:
        for lang in gen.LANGS:
            (tmp_path / gen.file_name(key, lang)).write_bytes(gen.render(key, lang).encode("utf-8"))
    assert gen.main(["--check", str(tmp_path)]) == 0
    victim = tmp_path / gen.file_name(KEYS[0], "tr")
    victim.write_bytes(victim.read_bytes().replace(b"\"seed\"", b"\"seed \"", 1))
    assert gen.main(["--check", str(tmp_path)]) == 1


@pytest.mark.parametrize("key,lang", CASES)
def test_demo_opens_with_design_responses_fit_and_optimisation(key, lang):
    p = Project.load(DEMO_DIR / gen.file_name(key, lang))
    kind, runs = EXPECTED[key]
    assert p.design["type"] == kind and len(p.worksheet) == runs
    assert p.design_result and p.design_result["request"]["type"] == kind
    assert p.design_result["diagnostics"] and p.design_result["info"]
    assert not p.example and p.validate_factors() == [] and p.validate_responses() == []
    for r in p.worksheet:   # every response cell is a finite number
        assert all(isinstance(r[n], float) and np.isfinite(r[n]) for n in p.response_names)
    assert any(w in p.notes for w in ("synthetic", "yapay", "künstlich"))
    fits = engine.fit_all(p)
    assert list(fits) == p.response_names
    for fr in fits.values():
        assert fr.model.summary["R2"] > 0.8   # the true effects dominate the noise
    res = engine.run_optimization(p, fits)
    assert 0.0 < res["desirability_01"] <= 1.0
    assert res["monte_carlo"]
    assert set(res["x_natural"]) == set(p.factor_names)
    # the Analiz surface and contour have data to draw
    fx, fy = p.factor_names[:2]
    _, _, z = engine.contour_grid(p, fits, res, p.response_names[0], fx, fy, n=9)
    assert np.all(np.isfinite(z))


@pytest.mark.parametrize("key", KEYS)
def test_fit_recovers_the_true_coefficients_within_noise(key):
    """|b_hat - b| <= 4.5 sigma sqrt((X'X)^-1_jj): the sampling error of least squares, from the known sigma."""
    p = Project.load(DEMO_DIR / gen.file_name(key, "en"))
    fits = engine.fit_all(p)
    coded = engine.coded_worksheet(p)
    for rkey, rspec in gen.DEMOS[key]["responses"].items():
        name = p.response_names[list(gen.DEMOS[key]["responses"]).index(rkey)]
        model = fits[name].model
        assert set(rspec["truth"]) <= set(model.terms)   # the fitted model can express the truth
        truth = np.array([rspec["truth"].get(t, 0.0) for t in model.terms])
        X = model_matrix(coded, model.terms, model.categorical)
        se = rspec["sigma"] * np.sqrt(np.diag(np.linalg.inv(X.T @ X)))
        err = np.abs(model.coef - truth)
        assert np.all(err <= 4.5 * se), (key, name, err / se)
        # the residual spread estimates sigma (chi-square bound: +-40 % at >= 10 df)
        assert model.df_residual >= 4
        ratio = model.s_residual / rspec["sigma"]
        assert 0.4 < ratio < 1.9, (key, name, ratio)


@pytest.mark.parametrize("key", KEYS)
def test_clipping_never_binds_and_values_follow_the_model(key):
    """The clip is a safety net: no value sits on a bound, and data minus the closed form is noise-sized."""
    p = Project.load(DEMO_DIR / gen.file_name(key, "en"))
    coded = engine.coded_worksheet(p)
    for rkey, rspec in gen.DEMOS[key]["responses"].items():
        name = p.response_names[list(gen.DEMOS[key]["responses"]).index(rkey)]
        y = np.array([r[name] for r in p.worksheet])
        lo, hi = rspec["clip"]
        assert y.min() > lo and y.max() < hi
        resid = y - gen.truth_value(rspec["truth"], coded)
        assert abs(resid.mean()) < 4 * rspec["sigma"] / np.sqrt(len(y))
        assert 0.4 * rspec["sigma"] < resid.std(ddof=0) < 1.7 * rspec["sigma"]


def test_truth_value_closed_form():
    """A hand-computed value of the closed form: 3 + 2 x1 - x1 x2 + 0.5 x2^2 at (1, -1) = 3 + 2 + 1 + 0.5."""
    truth = {(): 3.0, (0,): 2.0, (0, 1): -1.0, (1, 1): 0.5}
    assert gen.truth_value(truth, np.array([[1.0, -1.0], [0.0, 0.0]])).tolist() == [6.5, 3.0]


@pytest.mark.parametrize("other", [lang for lang in gen.LANGS if lang != "tr"])
@pytest.mark.parametrize("key", KEYS)
def test_every_variant_has_the_same_numbers_as_the_turkish_one(key, other):
    tr = json.loads((DEMO_DIR / gen.file_name(key, "tr")).read_text(encoding="utf-8"))
    en = json.loads((DEMO_DIR / gen.file_name(key, other)).read_text(encoding="utf-8"))
    ptr, pen = Project.from_dict(tr), Project.from_dict(en)
    assert ptr.name != pen.name and ptr.notes != pen.notes
    assert ptr.factor_names != pen.factor_names and ptr.response_names != pen.response_names
    for a, b in zip(ptr.factors + ptr.responses, pen.factors + pen.responses):
        assert a.get("low") == b.get("low") and a.get("high") == b.get("high")
    for ra, rb in zip(ptr.worksheet, pen.worksheet):
        va = [ra[n] for n in ptr.factor_names + ptr.response_names]
        vb = [rb[n] for n in pen.factor_names + pen.response_names]
        assert va == vb
        assert all(ra[k] == rb[k] for k in ("run_order", "std_order", "run_type", "exp_name", "include"))
    assert tr["design"] == en["design"] and tr["design_result"] == en["design_result"]
    assert tr["fit"] == en["fit"] and tr["constraints"] == en["constraints"]
    assert [(g["goal"], g["low"], g["target"], g["high"]) for g in tr["goals"].values()] ==            [(g["goal"], g["low"], g["target"], g["high"]) for g in en["goals"].values()]
    d_tr = list(tr["optimizer"]["monte_carlo"]["distributions"].values())
    d_en = list(en["optimizer"]["monte_carlo"]["distributions"].values())
    assert d_tr == d_en


@pytest.mark.parametrize("key", KEYS)
def test_the_german_demo_says_its_data_is_synthetic(key):
    p = Project.load(DEMO_DIR / gen.file_name(key, "de"))
    assert "künstlich" in p.notes and "Veranschaulichung" in p.notes and "nicht aus einem" in p.notes


def test_demos_name_no_product_or_company():
    """Names are generic: only ASCII-folded plain words, none that looks like a brand marker."""
    for key in KEYS:
        for lang in gen.LANGS:
            text = (DEMO_DIR / gen.file_name(key, lang)).read_text(encoding="utf-8")
            assert "®" not in text and "™" not in text and "http" not in text
