# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The tutorial scenarios (``tutorials/``): reproducible, and the CLI recovers the planted true model."""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from doe.terms import model_matrix

ROOT = Path(__file__).resolve().parents[1]
TUT_DIR = ROOT / "tutorials"

# the generator is a script (tutorials/ is not a package): load it by path
_spec = importlib.util.spec_from_file_location("tutorials_generate", TUT_DIR / "generate.py")
gen = importlib.util.module_from_spec(_spec)
sys.modules["tutorials_generate"] = gen
_spec.loader.exec_module(gen)

KEYS = list(gen.SCENARIOS)

# design type and run count (a closed form of the design) of each scenario
EXPECTED = {"tablet": ("full_factorial", 8 + 3), "helicopter_screening": ("fractional_factorial", 16),
            "helicopter_ccd": ("ccd", 4 + 4 + 4), "catapult": ("ccd", 8 + 6 + 3),
            "popcorn": ("box_behnken", 12 + 3), "cookies": ("d_optimal", 26),
            "cress": ("plackett_burman", 12), "turning": ("box_behnken", 12 + 3),
            "cake": ("ccd", 16 + 8 + 3)}

# terms the fitted (refined) model must keep, and terms it must have dropped, per response
KEEP = {
    "tablet": {"DissolveTime": ["WaterTemp", "WaterVolume", "Stirring", "WaterTemp*Stirring"]},
    "helicopter_screening": {"FlightTime": ["WingLength", "BodyLength", "Paper", "Clip"]},
    "helicopter_ccd": {"FlightTime": ["WingLength", "WingLength^2", "BodyLength^2"]},
    "catapult": {"Distance": ["PullAngle", "BandHole", "PinPosition", "PullAngle*BandHole", "PullAngle^2"]},
    "popcorn": {"PoppedPct": ["Time", "Power", "Oil", "Time*Power", "Time^2", "Power^2"],
                "BurntScore": ["Time", "Power", "Oil", "Time*Power", "Time^2"]},
    "cookies": {"Diameter": ["Fat", "Sugar", "OvenTemp"],
                "Taste": ["Fat", "Sugar", "BakeTime", "OvenTemp*BakeTime", "Sugar^2", "BakeTime^2"]},
    "cress": {"Germination": ["Water", "Temperature", "Soak", "Cover"]},
    "turning": {"Ra": ["Feed", "Feed^2"]},
    "cake": {"Taste": ["Sugar", "Butter", "OvenTemp", "BakeTime", "Sugar*OvenTemp", "OvenTemp*BakeTime",
                       "Sugar^2", "Butter^2", "OvenTemp^2", "BakeTime^2"],
             "Height": ["Sugar", "Butter", "OvenTemp", "BakeTime", "OvenTemp^2", "BakeTime^2"]},
}
DROP = {
    "tablet": {"DissolveTime": ["WaterTemp*WaterVolume", "WaterVolume*Stirring"]},
    "helicopter_screening": {"FlightTime": ["BodyWidth"]},
    "cress": {"Germination": ["Light", "Surface", "SeedCount"]},
    "cake": {"Taste": ["Sugar*Butter", "Sugar*BakeTime", "Butter*OvenTemp", "Butter*BakeTime"],
             "Height": ["Sugar*Butter", "Sugar*OvenTemp", "Sugar*BakeTime", "Butter*OvenTemp", "Butter*BakeTime",
                        "OvenTemp*BakeTime", "Sugar^2", "Butter^2"]},
}


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    """Fit and optimise every committed scenario through the CLI (same entry as ``python -m doe``)."""
    out = {}
    for key in KEYS:
        d, t = TUT_DIR / gen.folder_name(key), tmp_path_factory.mktemp(key)
        gen.cli("fit", "--config", d / "fit.json", "--data", d / "data.csv", "--out", t / "model.json")
        gen.cli("optimize", "--model", t / "model.json", "--config", d / "optimize.json", "--out", t / "result.json")
        out[key] = (json.loads((t / "model.json").read_text(encoding="utf-8")),
                    json.loads((t / "result.json").read_text(encoding="utf-8")))
    return out


def test_scenario_list_is_what_the_tests_expect():
    assert set(KEYS) == set(EXPECTED) == set(KEEP)
    assert sorted(s["order"] for s in gen.SCENARIOS.values()) == list(range(1, 10))
    assert len({EXPECTED[k][0] for k in KEYS}) >= 6   # variety of designs


@pytest.mark.parametrize("key", KEYS)
def test_regenerating_reproduces_the_committed_files(key):
    d = TUT_DIR / gen.folder_name(key)
    committed_design = (d / "design.csv").read_bytes().replace(b"\r\n", b"\n")
    structural = gen.SCENARIOS[key].get("structural_design")
    # a structural scenario computes its responses from the committed design.csv (see generate.py)
    for name, data in gen.render(key, committed_design if structural else None).items():
        assert (d / name).is_file(), f"{d / name} missing: run python tutorials/generate.py"
        if name == "design.csv" and structural:
            assert gen.design_ok(key, committed_design), "design.csv is not a valid design of this scenario"
            continue
        # a checkout with autocrlf turns LF into CRLF: compare line-ending neutral
        assert (d / name).read_bytes().replace(b"\r\n", b"\n") == data, f"{key}/{name} differs"


def test_design_ok_rejects_a_broken_design():
    """The structural check goes red on a violated constraint, a lost run and a worse design."""
    good = gen.fresh_design("cookies")
    assert gen.design_ok("cookies", good)
    lines = good.decode("utf-8").split("\n")
    assert not gen.design_ok("cookies", "\n".join(lines[:-2] + [""]).encode("utf-8"))   # a run less
    cells = lines[1].split(",")
    cells[5], cells[6] = "200.0", "14.0"   # 0.1 * 200 + 14 = 34 > 32
    assert not gen.design_ok("cookies", "\n".join([lines[0], ",".join(cells), *lines[2:]]).encode("utf-8"))
    cells = lines[1].split(",")
    cells[4] = "80.0" if cells[4] != "80.0" else "160.0"   # one run moved: a different information matrix
    assert not gen.design_ok("cookies", "\n".join([lines[0], ",".join(cells), *lines[2:]]).encode("utf-8"))


def test_check_mode_flags_a_changed_file(tmp_path):
    assert gen.main([str(tmp_path)]) == 0
    assert gen.main(["--check", str(tmp_path)]) == 0
    other = tmp_path / gen.folder_name("cookies") / "data.csv"
    other.write_bytes(other.read_bytes().replace(b"0", b"1", 1))
    assert gen.main(["--check", str(tmp_path)]) == 1
    other.write_bytes(gen.render("cookies", (other.parent / "design.csv").read_bytes())["data.csv"])
    assert gen.main([str(tmp_path)]) == 0
    assert gen.main(["--check", str(tmp_path)]) == 0
    victim = tmp_path / gen.folder_name(KEYS[0]) / "data.csv"
    victim.write_bytes(victim.read_bytes().replace(b"0", b"1", 1))
    assert gen.main(["--check", str(tmp_path)]) == 1


@pytest.mark.parametrize("key", KEYS)
def test_design_has_the_expected_type_and_size(key):
    d = TUT_DIR / gen.folder_name(key)
    kind, n = EXPECTED[key]
    assert json.loads((d / "design.json").read_text(encoding="utf-8"))["design"]["type"] == kind
    assert len(read_csv(d / "design.csv")) == n
    data = read_csv(d / "data.csv")
    assert len(data) == n
    for r in data:   # every measured response cell is a finite number
        for resp in gen.SCENARIOS[key].get("measured", gen.SCENARIOS[key]["responses"]):
            assert np.isfinite(float(r[resp]))


@pytest.mark.parametrize("key", KEYS)
def test_refined_model_keeps_the_planted_terms_and_drops_the_inert_ones(key, runs):
    model = runs[key][0]
    for resp, keep in KEEP[key].items():
        names = set(model["responses"][resp]["term_names"])
        assert set(keep) <= names, (key, resp, sorted(set(keep) - names))
        assert not set(DROP.get(key, {}).get(resp, [])) & names, (key, resp, names)
        assert model["responses"][resp]["summary"]["R2"] > 0.9


def test_cress_screening_finds_exactly_the_four_active_factors(runs):
    names = set(runs["cress"][0]["responses"]["Germination"]["term_names"])
    assert names == {"1", "Water", "Temperature", "Soak", "Cover"}


def test_helicopter_screening_drops_body_width(runs):
    names = runs["helicopter_screening"][0]["responses"]["FlightTime"]["term_names"]
    assert "BodyWidth" not in names and {"WingLength", "BodyLength", "Paper", "Clip"} <= set(names)


@pytest.mark.parametrize("key", [k for k in KEYS if k not in ("cookies", "turning")])
def test_fit_recovers_the_planted_coded_coefficients(key, runs):
    """|b_hat - b| <= 4.5 sigma sqrt((X'X)^-1_jj): the sampling error of least squares, from the known sigma."""
    sc, model = gen.SCENARIOS[key], runs[key][0]
    for resp, truth in sc["truth"].items():
        m = model["responses"][resp]
        terms = [tuple(t) for t in m["terms"]]
        X = model_matrix(np.array(model["design_coded"]), terms, [])
        se = sc["noise"][resp] * np.sqrt(np.diag(np.linalg.inv(X.T @ X)))
        planted = np.array([truth.get(n, 0.0) for n in m["term_names"]])
        err = np.abs(np.array(m["coef"]) - planted)
        assert np.all(err <= 4.5 * se), (key, resp, dict(zip(m["term_names"], err / se)))


@pytest.mark.parametrize("key", KEYS)
def test_fitted_values_follow_the_planted_model_without_bias(key, runs):
    """Fitted values vs the planted truth at the design points: RMS error below 1 sigma (the fit averages noise down),
    and the least-squares slope of fitted on truth within ~1 se of 1, so a ~3 % bias in the coefficients goes red."""
    sc, model = gen.SCENARIOS[key], runs[key][0]
    rows = read_csv(TUT_DIR / gen.folder_name(key) / "data.csv")
    names = [f["name"] for f in sc["factors"]]
    pts = [{n: (r[n] if f.get("kind") == "categorical" else float(r[n])) for n, f in zip(names, sc["factors"])} for r in rows]
    for resp in sc.get("measured", sc["responses"]):
        m = model["responses"][resp]
        truth = sc["truth"][resp]
        if not callable(truth):   # only what the fitted model can express (the screening model has no interaction)
            truth = {t: b for t, b in truth.items() if t in m["term_names"]}
        want = np.array([gen.truth_value(truth, sc["factors"], p) for p in pts])
        fitted = np.array([float(r[resp]) for r in rows]) - np.array(m["residuals"])
        sigma = sc["noise"][resp]
        assert np.sqrt(np.mean((fitted - want) ** 2)) <= 1.0 * sigma, (key, resp)
        slope = float(fitted @ want / (want @ want))
        assert abs(slope - 1) <= max(0.015, sigma / np.sqrt(want @ want)), (key, resp, slope)


@pytest.mark.parametrize("key", KEYS)
def test_optimum_prediction_matches_the_planted_model(key, runs):
    """The model's value at the optimum is the planted model's value there, up to the noise level."""
    sc, (model, res) = gen.SCENARIOS[key], runs[key]
    x = res["x_natural"]
    for resp, truth in sc["truth"].items():
        if resp not in sc.get("measured", sc["responses"]):
            continue   # a derived response is computed by the app, not planted noisy data
        want = gen.truth_value(truth, sc["factors"], x)
        got = res["predicted"][resp]
        assert abs(got - want) <= 3 * sc["noise"][resp], (key, resp, got, want)
    assert 0.0 < res["desirability_01"] <= 1.0
    for f in sc["factors"]:   # the optimum respects every bound
        if f.get("kind") != "categorical":
            assert f["low"] - 1e-9 <= x[f["name"]] <= f["high"] + 1e-9


def test_known_optima_of_the_story_scenarios(runs):
    """The values the tutorial text quotes (README)."""
    x = runs["tablet"][1]["x_natural"]
    assert (x["WaterTemp"], x["WaterVolume"], x["Stirring"]) == (50.0, 300.0, "Yes")
    x = runs["helicopter_ccd"][1]["x_natural"]
    assert abs(x["WingLength"] - 11.2) < 0.4 and abs(x["BodyLength"] - 5.4) < 0.4
    assert abs(runs["catapult"][1]["predicted"]["Distance"] - 250) < 1.0   # the target is hit
    x = runs["cookies"][1]["x_natural"]
    assert x["Fat"] == "Butter" and 0.1 * x["OvenTemp"] + x["BakeTime"] <= 32 + 1e-6   # the constraint holds
    x = runs["turning"][1]["x_natural"]
    assert x["CuttingSpeed"] == 300.0 and x["DepthOfCut"] == 1.5   # speed and depth do not hurt Ra
    # RemovalRate uses only factors: the optimiser evaluates the formula, not a fitted surface
    # (a Box-Behnken fit of the three-factor product would give about 45.3 here; the product is 42.50)
    res = runs["turning"][1]
    assert res["evaluated_from_formula"] == ["RemovalRate"]
    assert res["predicted"]["RemovalRate"] == pytest.approx(
        x["CuttingSpeed"] * x["Feed"] * x["DepthOfCut"], rel=1e-12)


def test_catapult_carries_a_monte_carlo_robustness_check(runs):
    res = runs["catapult"][1]
    assert any("fail" in k or k == "monte_carlo" for k in res)


def test_turning_derived_response_comes_from_the_formula():
    d = TUT_DIR / gen.folder_name("turning")
    assert "RemovalRate" not in read_csv(d / "data.csv")[0]
    assert json.loads((d / "fit.json").read_text(encoding="utf-8"))["derived"] == {
        "RemovalRate": "[CuttingSpeed] * [Feed] * [DepthOfCut]"}


def test_truth_value_closed_form():
    """3 + 2 a - a b + 0.5 b^2 with a coded +1 (a = 2) and b coded -1 ('n') = 3 + 2 + 1 + 0.5."""
    f = [{"name": "a", "low": 0, "high": 2}, {"name": "b", "kind": "categorical", "levels": ["n", "y"]}]
    truth = {"1": 3.0, "a": 2.0, "a*b": -1.0, "b^2": 0.5}
    assert gen.truth_value(truth, f, {"a": 2.0, "b": "n"}) == 6.5
    assert gen.truth_value(truth, f, {"a": 1.0, "b": "y"}) == 3.5


def test_data_is_declared_synthetic():
    text = (TUT_DIR / "README.md").read_text(encoding="utf-8").lower()
    assert "synthetic" in text and "sentetik" in text


def test_cake_refined_model_is_exactly_the_planted_one(runs):
    """The explainer video says the model "keeps only the terms that matter": for the cake that is every planted term
    (both interactions, the four squares) and nothing else."""
    model = runs["cake"][0]
    for resp, truth in gen.SCENARIOS["cake"]["truth"].items():
        assert set(model["responses"][resp]["term_names"]) == set(truth), resp


def readme_cake_numbers() -> dict:
    """The optimum the English half of ``tutorials/README.md`` promises for 09_cake (its "Expected" line)."""
    import re
    text = (TUT_DIR / "README.md").read_text(encoding="utf-8").split("# English", 1)[1]
    sec = text.split("## 9. Cake recipe", 1)[1].split("\n## ", 1)[0]
    line = " ".join(sec.split("**Expected on the synthetic data:**", 1)[1].split())
    m = re.search(r"R2 about ([\d.]+) / ([\d.]+)\..*Optimum about ([\d.]+) g sugar, ([\d.]+) g butter, ([\d.]+) C, "
                  r"([\d.]+) min -> taste about ([\d.]+), height about ([\d.]+) cm", line)
    assert m, line
    keys = ("R2_Taste", "R2_Height", "Sugar", "Butter", "OvenTemp", "BakeTime", "Taste", "Height")
    return dict(zip(keys, map(float, m.groups())))


def test_cake_readme_optimum_is_what_the_cli_finds(runs):
    """Every number of the README's 09 "Expected" line, at the precision it is printed with."""
    model, res = runs["cake"]
    want = readme_cake_numbers()
    assert model["responses"]["Taste"]["summary"]["R2"] == pytest.approx(want["R2_Taste"], abs=5e-4)
    assert model["responses"]["Height"]["summary"]["R2"] == pytest.approx(want["R2_Height"], abs=5e-4)
    x, y = res["x_natural"], res["predicted"]
    for name in ("Sugar", "Butter", "OvenTemp"):   # printed as whole numbers
        assert round(x[name]) == want[name], name
    assert round(x["BakeTime"], 1) == want["BakeTime"]
    assert (round(y["Taste"], 1), round(y["Height"], 1)) == (want["Taste"], want["Height"])
    # an interior optimum: the response surface design found a point no corner or face of the region holds
    for f in gen.SCENARIOS["cake"]["factors"]:
        assert f["low"] < x[f["name"]] < f["high"], f["name"]
