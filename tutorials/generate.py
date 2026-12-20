# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Tutorial scenarios: design -> simulated lab results -> fit -> optimise, through the real CLI.

``python tutorials/generate.py``          writes ``tutorials/<nn>_<key>/`` for every scenario
``python tutorials/generate.py --check``  only compares (exit 1 on any difference)

Each folder holds the inputs of the CLI steps (``design.json``, ``fit.json``, ``optimize.json``), the
design it produced (``design.csv``) and ``data.csv``: the design with SYNTHETIC responses. The responses
are a planted "true" model (``truth``, in coded units) plus Gaussian noise from a fixed seed; they exist
to check the app and for scenes where the real experiment is not filmed, not as measurements.
Generated data: never edit the files by hand, change this script and rerun it.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from doe.cli import main as cli_main  # noqa: E402


def cli(*argv) -> None:
    """Run one ``python -m doe`` command in-process (its JSON summary goes to /dev/null)."""
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        code = cli_main([str(a) for a in argv])
    if code:
        raise SystemExit(f"CLI {argv[0]} failed ({code}): {err.getvalue().strip()}")


def coded_value(f: dict, x):
    """Coded value of one factor: -1 .. +1 for a numeric one, -1 / +1 for the first / second of two levels."""
    if f.get("kind") == "categorical":
        return -1.0 if x == f["levels"][0] else 1.0
    return (x - (f["low"] + f["high"]) / 2) / ((f["high"] - f["low"]) / 2)


def truth_value(truth, factors: list, x: dict) -> float:
    """The planted response at the natural-unit point ``x``.

    ``truth`` is a callable of ``x``, or a dict of coded coefficients keyed by the model-term names of
    the CLI ("1", "A", "A*B", "A^2")."""
    if callable(truth):
        return float(truth(x))
    c = {f["name"]: coded_value(f, x[f["name"]]) for f in factors}
    total = 0.0
    for term, b in truth.items():
        v = 1.0
        if term != "1":
            for tok in term.split("*"):
                name, _, power = tok.partition("^")
                v *= c[name] ** (int(power) if power else 1)
        total += b * v
    return total


def scenarios() -> dict:
    S = {}

    # 1. Effervescent tablet: 2^3 full factorial + centre points. First video: the basics.
    S["tablet"] = dict(
        order=1,
        factors=[{"name": "WaterTemp", "low": 10, "high": 50},
                 {"name": "WaterVolume", "low": 100, "high": 300},
                 {"name": "Stirring", "kind": "categorical", "levels": ["No", "Yes"]}],
        design={"type": "full_factorial", "center_points": 3, "model": "interaction", "seed": 11},
        responses=["DissolveTime"],
        truth={"DissolveTime": {"1": 75, "WaterTemp": -22, "WaterVolume": -4, "Stirring": -12, "WaterTemp*Stirring": 5}},
        noise={"DissolveTime": 3},
        goals={"DissolveTime": {"goal": "minimize", "target": 30, "high": 120}},
    )

    # 2. Paper helicopter screening: 2^(5-1) resolution V, two categorical factors. A linear model:
    #    16 runs with an interaction model would be saturated (16 parameters).
    S["helicopter_screening"] = dict(
        order=2,
        factors=[{"name": "WingLength", "low": 6, "high": 10},
                 {"name": "BodyLength", "low": 6, "high": 10},
                 {"name": "BodyWidth", "low": 3, "high": 5},
                 {"name": "Paper", "kind": "categorical", "levels": ["80g", "120g"]},
                 {"name": "Clip", "kind": "categorical", "levels": ["No", "Yes"]}],
        design={"type": "fractional_factorial", "p": 1, "center_points": 0, "model": "linear", "seed": 5},
        responses=["FlightTime"],
        truth={"FlightTime": {"1": 2.1, "WingLength": 0.35, "BodyLength": -0.12, "Paper": -0.22, "Clip": -0.28,
                              "WingLength*Clip": 0.08}},
        noise={"FlightTime": 0.06},
        goals={"FlightTime": {"goal": "maximize", "low": 1.5, "target": 3.0}},
    )

    # 3. Helicopter follow-up: CCD on the two big knobs, curvature (wings that are too long flutter).
    S["helicopter_ccd"] = dict(
        order=3,
        factors=[{"name": "WingLength", "low": 8, "high": 12}, {"name": "BodyLength", "low": 4, "high": 8}],
        design={"type": "ccd", "variant": "ccc", "alpha": "rotatable", "center_points": 4, "model": "quadratic", "seed": 3},
        responses=["FlightTime"],
        truth={"FlightTime": {"1": 2.9, "WingLength": 0.25, "BodyLength": -0.05, "WingLength^2": -0.22,
                              "BodyLength^2": -0.08, "WingLength*BodyLength": 0.04}},
        noise={"FlightTime": 0.05},
        goals={"FlightTime": {"goal": "maximize", "low": 2.5, "target": 3.2}},
    )

    # 4. Catapult: hit a 250 cm target; face-centred CCD + Monte Carlo robustness on the pull-back angle.
    S["catapult"] = dict(
        order=4,
        factors=[{"name": "PullAngle", "low": 100, "high": 160},
                 {"name": "BandHole", "low": 1, "high": 4},
                 {"name": "PinPosition", "low": 1, "high": 4}],
        design={"type": "ccd", "variant": "ccf", "center_points": 3, "model": "quadratic", "seed": 21},
        responses=["Distance"],
        truth={"Distance": {"1": 230, "PullAngle": 55, "BandHole": 30, "PinPosition": -15, "PullAngle^2": -12,
                            "PullAngle*BandHole": 9}},
        noise={"Distance": 6},
        goals={"Distance": {"goal": "target", "low": 235, "target": 250, "high": 265}},
        opt_extra={"monte_carlo": {"n": 5000, "seed": 1, "residual_noise": True,
                                   "distributions": {"PullAngle": {"type": "normal", "sd": 3}}}},
    )

    # 5. Microwave popcorn: Box-Behnken, two responses that pull against each other.
    S["popcorn"] = dict(
        order=5,
        factors=[{"name": "Time", "low": 120, "high": 240},
                 {"name": "Power", "low": 60, "high": 100},
                 {"name": "Oil", "low": 0, "high": 15}],
        design={"type": "box_behnken", "center_points": 3, "model": "quadratic", "seed": 8},
        responses=["PoppedPct", "BurntScore"],
        truth={"PoppedPct": {"1": 86, "Time": 9, "Power": 7, "Oil": 3, "Time^2": -8, "Power^2": -5, "Time*Power": -4},
               "BurntScore": {"1": 2.5, "Time": 2.0, "Power": 1.4, "Oil": -0.5, "Time*Power": 1.2, "Time^2": 0.8}},
        noise={"PoppedPct": 1.5, "BurntScore": 0.3},
        goals={"PoppedPct": {"goal": "maximize", "low": 75, "target": 95},
               "BurntScore": {"goal": "minimize", "target": 1, "high": 4}},
    )

    # 6. Cookies: D-optimal, a 3-level categorical fat and a linear constraint (hot AND long burns).
    #    26 runs: a full quadratic model with a 3-level factor has 18 parameters, 18 runs would be saturated.
    constraint = {"coefficients": {"OvenTemp": 0.1, "BakeTime": 1}, "type": "<=", "rhs": 32}
    fat_diameter = {"Butter": 0.5, "Margarine": 0.2, "CoconutOil": -0.7}
    fat_taste = {"Butter": 0.6, "Margarine": -0.5, "CoconutOil": -0.1}

    sugar = {"name": "Sugar", "low": 80, "high": 160}
    oven = {"name": "OvenTemp", "low": 160, "high": 200}
    bake = {"name": "BakeTime", "low": 8, "high": 14}
    S["cookies"] = dict(
        order=6,
        factors=[{"name": "Fat", "kind": "categorical", "levels": ["Butter", "Margarine", "CoconutOil"]},
                 sugar, oven, bake],
        design={"type": "d_optimal", "runs": 26, "center_points": 0, "model": "quadratic", "seed": 4,
                "constraints": [constraint]},
        responses=["Diameter", "Taste"],
        truth={"Diameter": lambda x: 7.5 + 0.6 * coded_value(sugar, x["Sugar"]) - 0.3 * coded_value(oven, x["OvenTemp"])
               + fat_diameter[x["Fat"]],
               "Taste": lambda x: 7.4 + 0.4 * coded_value(sugar, x["Sugar"]) - 0.6 * coded_value(sugar, x["Sugar"]) ** 2
               + 0.3 * coded_value(bake, x["BakeTime"]) - 0.9 * coded_value(bake, x["BakeTime"]) ** 2
               - 0.4 * coded_value(oven, x["OvenTemp"]) * coded_value(bake, x["BakeTime"]) + fat_taste[x["Fat"]]},
        noise={"Diameter": 0.2, "Taste": 0.3},
        goals={"Diameter": {"goal": "target", "low": 7, "target": 8, "high": 9},
               "Taste": {"goal": "maximize", "low": 6, "target": 9}},
        opt_extra={"constraints": [constraint]},
        # The D-optimal exchange labels the three symmetric Fat levels differently across numpy/scipy versions
        # (same log-determinant, other level assignment). design.csv is therefore checked structurally and the
        # responses are computed from the design.csv that is on disk.
        structural_design=True,
    )

    # 7. Cress germination: Plackett-Burman screening of 7 factors in 12 runs.
    S["cress"] = dict(
        order=7,
        factors=[{"name": "Water", "low": 5, "high": 15},
                 {"name": "Light", "kind": "categorical", "levels": ["Dark", "Bright"]},
                 {"name": "Temperature", "kind": "categorical", "levels": ["Room", "Warm"]},
                 {"name": "Surface", "kind": "categorical", "levels": ["Cotton", "Napkin"]},
                 {"name": "Soak", "low": 0, "high": 12},
                 {"name": "SeedCount", "low": 20, "high": 60},
                 {"name": "Cover", "kind": "categorical", "levels": ["Open", "Closed"]}],
        design={"type": "plackett_burman", "runs": 12, "center_points": 0, "model": "linear", "seed": 9},
        responses=["Germination"],
        truth={"Germination": {"1": 72, "Water": 9, "Temperature": 7, "Soak": 4, "Cover": 3}},
        noise={"Germination": 2.5},
        goals={"Germination": {"goal": "maximize", "low": 60, "target": 95}},
    )

    # 8. Turning: Box-Behnken on roughness (theoretical Ra ~ f^2 / (32 r)) + a derived response
    #    (metal removal rate) from the formula editor.
    S["turning"] = dict(
        order=8,
        factors=[{"name": "CuttingSpeed", "low": 100, "high": 300},
                 {"name": "Feed", "low": 0.05, "high": 0.25},
                 {"name": "DepthOfCut", "low": 0.5, "high": 1.5}],
        design={"type": "box_behnken", "center_points": 3, "model": "quadratic", "seed": 12},
        responses=["Ra", "RemovalRate"],
        truth={"Ra": lambda x: x["Feed"] ** 2 / (32 * 0.8) * 1000 * 1.15 + 0.35 - 0.0008 * (x["CuttingSpeed"] - 200)
               + 0.08 * x["DepthOfCut"],
               "RemovalRate": lambda x: x["CuttingSpeed"] * x["Feed"] * x["DepthOfCut"]},
        noise={"Ra": 0.06, "RemovalRate": 0.0},
        goals={"Ra": {"goal": "minimize", "target": 0.4, "high": 1.6},
               "RemovalRate": {"goal": "maximize", "low": 10, "target": 50}},
        fit_extra={"derived": {"RemovalRate": "[CuttingSpeed] * [Feed] * [DepthOfCut]"}},
        measured=["Ra"],   # RemovalRate is computed by the app from the formula: no data column
    )

    # 9. Cake (the general-audience explainer video): face-centred CCD on four kitchen knobs, two responses.
    #    Sugar x OvenTemp and OvenTemp x BakeTime interact (more sugar browns sooner; hot and long dries the
    #    crumb), so changing one factor at a time stops short of the best recipe. Face-centred, our choice: every
    #    knob stays inside its home-kitchen range and takes only three settings (low, middle, high); 16 corners +
    #    8 axial + 3 centre = 27 bakes for a 15-parameter quadratic model. Both goals are "maximize" with targets
    #    beyond what the region reaches (taste 10, height 8 cm), our choice: the desirability then never plateaus
    #    and the best recipe is one point, not a flat patch.
    S["cake"] = dict(
        order=9,
        factors=[{"name": "Sugar", "low": 100, "high": 200},
                 {"name": "Butter", "low": 60, "high": 140},
                 {"name": "OvenTemp", "low": 160, "high": 200},
                 {"name": "BakeTime", "low": 25, "high": 45}],
        design={"type": "ccd", "variant": "ccf", "center_points": 3, "model": "quadratic", "seed": 10},
        responses=["Taste", "Height"],
        truth={"Taste": {"1": 7.8, "Sugar": 0.04, "Butter": 0.5, "OvenTemp": 0.35, "BakeTime": 0.12,
                         "Sugar^2": -0.5, "Butter^2": -0.6, "OvenTemp^2": -0.8, "BakeTime^2": -0.9,
                         "Sugar*OvenTemp": -0.9, "OvenTemp*BakeTime": -0.8},
               "Height": {"1": 6.0, "Sugar": 0.2, "Butter": -0.5, "OvenTemp": 0.4, "BakeTime": 0.3,
                          "OvenTemp^2": -0.4, "BakeTime^2": -0.4}},
        noise={"Taste": 0.2, "Height": 0.15},
        goals={"Taste": {"goal": "maximize", "low": 5, "target": 10},
               "Height": {"goal": "maximize", "low": 4, "target": 8}},
    )
    return S


SCENARIOS = scenarios()
SEED = 7
FILES = ("design.json", "design.csv", "data.csv", "fit.json", "optimize.json")


def folder_name(key: str) -> str:
    return f"{SCENARIOS[key]['order']:02d}_{key}"


def dumps(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def fmt(v: float) -> str:
    return f"{v:.3g}" if abs(v) < 100 else f"{v:.0f}"


def fresh_design(key: str) -> bytes:
    """design.csv as the CLI produces it now (LF-terminated)."""
    sc = SCENARIOS[key]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "design.json").write_text(dumps({"factors": sc["factors"], "design": sc["design"]}), encoding="utf-8")
        cli("design", "--config", tmp / "design.json", "--out", tmp / "design.csv")
        return (tmp / "design.csv").read_bytes().replace(b"\r\n", b"\n")


def design_log_det(key: str, design_csv: bytes) -> float:
    """log det of the information matrix of a design.csv under the scenario's model (D-efficiency up to a constant)."""
    from doe.design.diagnostics import log_det
    from doe.factors import FactorSet
    from doe.terms import expand_model, model_matrix
    sc = SCENARIOS[key]
    fs = FactorSet.from_dicts(sc["factors"])
    rows = list(csv.DictReader(io.StringIO(design_csv.decode("utf-8"))))
    nat = [[r[n] if f.kind == "categorical" else float(r[n]) for n, f in zip(fs.names, fs.factors)] for r in rows]
    terms = expand_model(sc["design"]["model"], len(fs), fs.names, fs.qual)
    return log_det(model_matrix(fs.to_coded(nat), terms, fs.qual))


def design_ok(key: str, design_csv: bytes) -> bool:
    """Structural check of a design.csv: run count, constraints and D-efficiency equal to a fresh design's."""
    sc = SCENARIOS[key]
    fresh = fresh_design(key)
    rows = list(csv.DictReader(io.StringIO(design_csv.decode("utf-8"))))
    if len(rows) != sc["design"]["runs"] or design_csv.split(b"\n")[0] != fresh.split(b"\n")[0]:
        return False
    for c in sc["design"].get("constraints", []):
        sign = {"<=": 1, ">=": -1}[c["type"]]
        for r in rows:
            if sign * (sum(a * float(r[n]) for n, a in c["coefficients"].items()) - c["rhs"]) > 1e-9:
                return False
    a, b = design_log_det(key, design_csv), design_log_det(key, fresh)
    return abs(a - b) <= 1e-6 * abs(b)


def render(key: str, design_csv: bytes | None = None) -> dict[str, bytes]:
    """The five files of one scenario, as LF-terminated UTF-8 bytes. ``design_csv`` replaces the fresh design
    (responses are then computed from it): used for scenarios with a structural design check."""
    sc = SCENARIOS[key]
    factors, design = sc["factors"], sc["design"]
    names = [f["name"] for f in factors]
    measured = sc.get("measured", sc["responses"])
    if design_csv is None:
        design_csv = fresh_design(key)
    rows = list(csv.DictReader(io.StringIO(design_csv.decode("utf-8"))))
    rng = np.random.default_rng(SEED)
    for r in rows:
        x = {n: (r[n] if f.get("kind") == "categorical" else float(r[n])) for n, f in zip(names, factors)}
        for resp in measured:
            v = truth_value(sc["truth"][resp], factors, x) + rng.normal(0, sc["noise"][resp])
            r[resp] = fmt(v)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    fit = {"factors": factors, "responses": sc["responses"], "model": design.get("model", "interaction"),
           "method": "mlr", "refine": True, **sc.get("fit_extra", {})}
    opt = {"goals": sc["goals"], "scheme": "distance", "bounds": "clip", **sc.get("opt_extra", {})}
    return {"design.json": dumps({"factors": factors, "design": design}).encode("utf-8"),
            "design.csv": design_csv,
            "data.csv": out.getvalue().encode("utf-8"),
            "fit.json": dumps(fit).encode("utf-8"),
            "optimize.json": dumps(opt).encode("utf-8")}


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in args
    args = [a for a in args if a != "--check"]
    target = Path(args[0]) if args else HERE
    bad = 0
    for key in SCENARIOS:
        d = target / folder_name(key)
        keep = None   # a structural scenario keeps a design.csv that passes the check
        if SCENARIOS[key].get("structural_design") and (d / "design.csv").is_file():
            keep = (d / "design.csv").read_bytes().replace(b"\r\n", b"\n")
            if not design_ok(key, keep):
                if check:
                    print(f"differs: {d / 'design.csv'}")
                    bad = 1
                keep = None
        for name, data in render(key, keep).items():
            p = d / name
            if check and name == "design.csv" and keep is not None:
                continue   # checked structurally above
            if check:
                if not p.is_file() or p.read_bytes().replace(b"\r\n", b"\n") != data:
                    print(f"differs: {p}")
                    bad = 1
            else:
                d.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
