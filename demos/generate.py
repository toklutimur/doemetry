# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Illustrative demo projects: four domains, each in Turkish, English and German.

Usage: python demos/generate.py [--check] [out_dir]
(default out_dir: this folder; ``--check`` writes nothing and exits 1 if a committed file differs)

Every demo is a ``.doeproj`` file that the app opens with Dosya > Aç: factors, responses, a design
made by ``doe``'s own generators (through ``doe_gui.engine``, the path the wizard takes), a filled
worksheet, the fit settings, goals and optimiser settings. The fitted models and the optimum are not
stored (the app recomputes them from the inputs, see ``doe_gui.project``), so opening a demo shows
the Pano, the Analiz charts (3D surface, Pareto, contour) and the Optimizasyon gauge.

The data is synthetic and for illustration only. Each response is a documented closed-form model
in coded units (-1..+1) plus Gaussian noise with a fixed seed, rounded and clipped to a plausible
range (the clip is a safety net: ``tests/test_demos.py`` checks that it never binds). The start page opens
the file of the UI language (Duzen > Tercihler), so each demo ships as three files,
``<name>_tr.doeproj``, ``<name>_en.doeproj`` and ``<name>_de.doeproj``, that differ only in names, units and
text: the numbers are identical.

The files are generated data, like ``doe/design/ff_table.json``: never edit them by hand; change this
script and rerun it. ``app_version`` is left out of the files so that a version bump does not change
them; design diagnostics are rounded to 9 significant digits so that another BLAS gives the same file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from doe_gui import engine  # noqa: E402
from doe_gui.project import Project  # noqa: E402

HERE = Path(__file__).resolve().parent
LANGS = ("tr", "en", "de")
PRECISION = 9   # significant digits kept in design diagnostics / info floats

# A term is a tuple of factor indices with repetition, as in ``doe.terms``: () is the constant,
# (0,) is A, (0, 1) is A*B, (0, 0) is A^2. Coefficients are in coded units.

DEMOS: dict[str, dict] = {
    # --- 1. food: cake recipe, central composite (rotatable, alpha = 1.682), 17 runs -----------------------
    "cake": {
        "design": {"type": "ccd", "variant": "ccc", "model": "quadratic", "center_points": 3, "seed": 101},
        "fit_model": "quadratic",
        "factors": [("sugar", 110, 150), ("oven", 165, 195), ("time", 28, 42)],
        "responses": {
            # rise height (mm): curved optimum in all three factors
            "height": {"seed": 1101, "sigma": 0.8, "decimals": 1, "clip": (20, 90),
                       "truth": {(): 62.0, (0,): 3.0, (1,): 2.5, (2,): 1.5, (0, 0): -5.0, (1, 1): -6.0,
                                 (2, 2): -3.5, (0, 1): 1.2, (1, 2): -1.0}},
            # moisture (%): drier with heat and time
            "moisture": {"seed": 1102, "sigma": 0.4, "decimals": 1, "clip": (10, 45),
                         "truth": {(): 28.0, (0,): -1.2, (1,): -2.8, (2,): -2.2, (1, 1): 0.9, (2, 2): 0.6,
                                   (1, 2): 0.7}},
            # taste panel score (1-10)
            "taste": {"seed": 1103, "sigma": 0.25, "decimals": 1, "clip": (1, 10),
                      "truth": {(): 7.4, (0,): 0.5, (1,): 0.2, (2,): 0.1, (0, 0): -0.9, (1, 1): -0.8,
                                (2, 2): -0.6, (0, 1): -0.3, (0, 2): 0.25}},
        },
        "goals": {"height": ("maximize", 55, 68, None), "moisture": ("target", 22, 27, 32),
                  "taste": ("maximize", 6.5, 8.5, None)},
        "monte_carlo": {"oven": {"type": "normal", "sd": 3.0}, "time": {"type": "triangular", "half_width": 1.5}},
        "tr": {
            "name": "Demo: Kek tarifi (Merkezi Kompozit, 3 faktör)",
            "notes": ("Kek hamurunda şeker miktarının, fırın sıcaklığının ve pişirme süresinin kekin kabarma "
                      "yüksekliğine, nemine ve tadına etkisi. Bu veriler yapaydır ve yalnızca tanıtım amaçlıdır; "
                      "gerçek bir deneyden alınmamıştır."),
            "factors": [("Şeker", "Şek", "g"), ("Fırın sıcaklığı", "Fır", "°C"), ("Pişirme süresi", "Süre", "dk")],
            "responses": [("Kabarma yüksekliği", "Yük", "mm"), ("Nem", "Nem", "%"), ("Tat puanı", "Tat", "puan")],
        },
        "en": {
            "name": "Demo: Cake recipe (central composite, 3 factors)",
            "notes": ("Effect of the sugar amount, the oven temperature and the baking time on a cake's rise "
                      "height, moisture and taste. This data is synthetic and for illustration only; it does "
                      "not come from a real experiment."),
            "factors": [("Sugar", "Sug", "g"), ("Oven temperature", "Ovn", "°C"), ("Baking time", "Time", "min")],
            "responses": [("Rise height", "Hgt", "mm"), ("Moisture", "Moi", "%"), ("Taste score", "Tst", "score")],
        },
        "de": {
            "name": "Demo: Kuchenrezept (zentral zusammengesetzt, 3 Faktoren)",
            "notes": ("Einfluss der Zuckermenge, der Ofentemperatur und der Backzeit auf Triebhöhe, Feuchtigkeit "
                      "und Geschmack eines Kuchens. Diese Daten sind künstlich und dienen nur der Veranschaulichung; "
                      "sie stammen nicht aus einem echten Versuch."),
            "factors": [("Zucker", "Zuc", "g"), ("Ofentemperatur", "Ofn", "°C"), ("Backzeit", "Zeit", "min")],
            "responses": [("Triebhöhe", "Höh", "mm"), ("Feuchtigkeit", "Feu", "%"), ("Geschmackswert", "Gsm", "Punkte")],
        },
    },
    # --- 2. lab: synthesis yield, Box-Behnken, 27 runs ------------------------------------------
    "synthesis": {
        "design": {"type": "box_behnken", "model": "quadratic", "center_points": 3, "seed": 202},
        "fit_model": "quadratic",
        "factors": [("temp", 60, 100), ("ph", 4, 8), ("catalyst", 0.5, 2.5), ("time", 2, 6)],
        "responses": {
            "yield": {"seed": 2201, "sigma": 1.0, "decimals": 1, "clip": (0, 100),
                      "truth": {(): 76.0, (0,): 6.0, (1,): 3.0, (2,): 4.0, (3,): 2.5, (0, 0): -7.0, (1, 1): -6.0,
                                (2, 2): -3.0, (3, 3): -2.5, (0, 1): -2.0, (0, 2): 1.5, (2, 3): 1.0}},
            "purity": {"seed": 2202, "sigma": 0.6, "decimals": 1, "clip": (0, 100),
                       "truth": {(): 93.0, (0,): -2.0, (1,): 1.0, (2,): 0.8, (3,): -1.5, (0, 0): -1.8,
                                 (1, 1): -2.2, (3, 3): -1.0, (0, 3): 1.2}},
        },
        "goals": {"yield": ("maximize", 70, 80, None), "purity": ("maximize", 90, 95, None)},
        "monte_carlo": {"temp": {"type": "normal", "sd": 1.5}, "ph": {"type": "uniform", "half_width": 0.1}},
        "tr": {
            "name": "Demo: Kimyasal sentez verimi (Box-Behnken, 4 faktör)",
            "notes": ("Bir sentez tepkimesinde sıcaklığın, pH değerinin, katalizör oranının ve tepkime süresinin "
                      "verime ve saflığa etkisi. Bu veriler yapaydır ve yalnızca tanıtım amaçlıdır; gerçek bir "
                      "deneyden alınmamıştır."),
            "factors": [("Sıcaklık", "Sıc", "°C"), ("pH", "pH", ""), ("Katalizör", "Kat", "mol%"),
                        ("Süre", "Süre", "sa")],
            "responses": [("Verim", "Ver", "%"), ("Saflık", "Saf", "%")],
        },
        "en": {
            "name": "Demo: Chemical synthesis yield (Box-Behnken, 4 factors)",
            "notes": ("Effect of the temperature, the pH, the catalyst amount and the reaction time on the yield "
                      "and the purity of a synthesis reaction. This data is synthetic and for illustration only; "
                      "it does not come from a real experiment."),
            "factors": [("Temperature", "Tmp", "°C"), ("pH", "pH", ""), ("Catalyst", "Cat", "mol%"),
                        ("Time", "Time", "h")],
            "responses": [("Yield", "Yld", "%"), ("Purity", "Pur", "%")],
        },
        "de": {
            "name": "Demo: Ausbeute einer chemischen Synthese (Box-Behnken, 4 Faktoren)",
            "notes": ("Einfluss der Temperatur, des pH-Werts, der Katalysatormenge und der Reaktionszeit auf "
                      "Ausbeute und Reinheit einer Synthesereaktion. Diese Daten sind künstlich und dienen nur der "
                      "Veranschaulichung; sie stammen nicht aus einem echten Versuch."),
            "factors": [("Temperatur", "Tmp", "°C"), ("pH", "pH", ""), ("Katalysator", "Kat", "mol%"),
                        ("Zeit", "Zeit", "h")],
            "responses": [("Ausbeute", "Aus", "%"), ("Reinheit", "Rei", "%")],
        },
    },
    # --- 3. manufacturing: 3D printing, full factorial 2^3 + centre points, 12 runs -------------
    "printing": {
        "design": {"type": "full_factorial", "model": "interaction", "center_points": 4, "seed": 303},
        "fit_model": "interaction",
        "factors": [("nozzle", 190, 230), ("speed", 40, 80), ("layer", 0.1, 0.3)],
        "responses": {
            # tensile strength (MPa): hotter and slower is stronger; no curvature in the true model
            "tensile": {"seed": 3301, "sigma": 0.5, "decimals": 1, "clip": (5, 80),
                        "truth": {(): 41.0, (0,): 3.0, (1,): -2.4, (2,): 1.6, (0, 1): 1.5, (1, 2): 0.9}},
            # dimensional error (mm): a hot nozzle and a high speed both grow it
            "error": {"seed": 3302, "sigma": 0.008, "decimals": 3, "clip": (0.005, 1.0),
                      "truth": {(): 0.2, (0,): 0.03, (1,): 0.045, (2,): 0.03, (1, 2): 0.015, (0, 1): -0.012}},
        },
        "goals": {"tensile": ("maximize", 38, 46, None), "error": ("minimize", None, 0.1, 0.3)},
        "monte_carlo": {"nozzle": {"type": "normal", "sd": 2.0}, "speed": {"type": "uniform", "half_width": 2.0}},
        "tr": {
            "name": "Demo: 3B baskı mukavemeti (Tam faktöriyel, 3 faktör)",
            "notes": ("3B yazıcıda nozul sıcaklığının, baskı hızının ve katman yüksekliğinin çekme dayanımına ve "
                      "ölçü hatasına etkisi. Bu veriler yapaydır ve yalnızca tanıtım amaçlıdır; gerçek bir "
                      "deneyden alınmamıştır."),
            "factors": [("Nozul sıcaklığı", "Noz", "°C"), ("Baskı hızı", "Hız", "mm/s"),
                        ("Katman yüksekliği", "Kat", "mm")],
            "responses": [("Çekme dayanımı", "Çek", "MPa"), ("Ölçü hatası", "Hata", "mm")],
        },
        "en": {
            "name": "Demo: 3D printing strength (full factorial, 3 factors)",
            "notes": ("Effect of the nozzle temperature, the print speed and the layer height of a 3D printer on "
                      "the tensile strength and the dimensional error. This data is synthetic and for "
                      "illustration only; it does not come from a real experiment."),
            "factors": [("Nozzle temperature", "Noz", "°C"), ("Print speed", "Spd", "mm/s"),
                        ("Layer height", "Lyr", "mm")],
            "responses": [("Tensile strength", "Ten", "MPa"), ("Dimensional error", "Err", "mm")],
        },
        "de": {
            "name": "Demo: Festigkeit im 3D-Druck (vollfaktoriell, 3 Faktoren)",
            "notes": ("Einfluss der Düsentemperatur, der Druckgeschwindigkeit und der Schichthöhe eines 3D-Druckers "
                      "auf die Zugfestigkeit und die Maßabweichung. Diese Daten sind künstlich und dienen nur der "
                      "Veranschaulichung; sie stammen nicht aus einem echten Versuch."),
            "factors": [("Düsentemperatur", "Düs", "°C"), ("Druckgeschwindigkeit", "Gsw", "mm/s"),
                        ("Schichthöhe", "Sch", "mm")],
            "responses": [("Zugfestigkeit", "Zug", "MPa"), ("Maßabweichung", "Abw", "mm")],
        },
    },
    # --- 4. beverage: coffee brewing, face-centred central composite, 27 runs ------
    "coffee": {
        "design": {"type": "ccd", "variant": "ccf", "model": "quadratic", "center_points": 3, "seed": 404},
        "fit_model": "quadratic",
        "factors": [("grind", 400, 700), ("temp", 88, 96), ("time", 150, 270), ("ratio", 55, 75)],
        "responses": {
            # TDS (%): strength of the cup
            "tds": {"seed": 4401, "sigma": 0.015, "decimals": 3, "clip": (0.5, 3.0),
                    "truth": {(): 1.38, (0,): -0.10, (1,): 0.06, (2,): 0.08, (3,): 0.09, (0, 0): -0.05,
                              (1, 1): -0.04, (2, 2): -0.06, (3, 3): -0.05, (0, 2): 0.02}},
            # bitterness score (1-10): rises with heat and time, minimum in between
            "bitter": {"seed": 4402, "sigma": 0.15, "decimals": 2, "clip": (1, 10),
                       "truth": {(): 5.0, (0,): -0.8, (1,): 0.7, (2,): 0.9, (3,): 0.4, (1, 1): 0.35,
                                 (2, 2): 0.4, (1, 2): 0.3}},
        },
        "goals": {"tds": ("target", 1.15, 1.35, 1.45), "bitter": ("minimize", None, 3, 6)},
        "monte_carlo": {"temp": {"type": "normal", "sd": 0.8}, "time": {"type": "triangular", "half_width": 8.0}},
        "tr": {
            "name": "Demo: Kahve demleme (Merkezi Kompozit, 4 faktör)",
            "notes": ("Filtre kahvede öğütme inceliğinin, su sıcaklığının, demleme süresinin ve kahve:su oranının "
                      "çözünmüş madde oranına (TDS) ve acılık puanına etkisi. Bu veriler yapaydır ve yalnızca "
                      "tanıtım amaçlıdır; gerçek bir deneyden alınmamıştır."),
            "factors": [("Öğütme boyutu", "Öğü", "µm"), ("Su sıcaklığı", "Su", "°C"), ("Demleme süresi", "Süre", "sn"),
                        ("Kahve oranı", "Oran", "g/L")],
            "responses": [("TDS", "TDS", "%"), ("Acılık puanı", "Acı", "puan")],
        },
        "en": {
            "name": "Demo: Coffee brewing (central composite, 4 factors)",
            "notes": ("Effect of the grind size, the water temperature, the brew time and the coffee-to-water "
                      "ratio of a filter coffee on the dissolved solids (TDS) and the bitterness score. This "
                      "data is synthetic and for illustration only; it does not come from a real experiment."),
            "factors": [("Grind size", "Grd", "µm"), ("Water temperature", "Tmp", "°C"), ("Brew time", "Time", "s"),
                        ("Coffee ratio", "Rat", "g/L")],
            "responses": [("TDS", "TDS", "%"), ("Bitterness score", "Bit", "score")],
        },
        "de": {
            "name": "Demo: Kaffeezubereitung (zentral zusammengesetzt, 4 Faktoren)",
            "notes": ("Einfluss des Mahlgrads, der Wassertemperatur, der Brühzeit und des Verhältnisses von Kaffee "
                      "zu Wasser bei Filterkaffee auf den Anteil gelöster Stoffe (TDS) und den Bitterkeitswert. "
                      "Diese Daten sind künstlich und dienen nur der Veranschaulichung; sie stammen nicht aus einem "
                      "echten Versuch."),
            "factors": [("Mahlgrad", "Mah", "µm"), ("Wassertemperatur", "Was", "°C"), ("Brühzeit", "Zeit", "s"),
                        ("Kaffeeverhältnis", "Ver", "g/L")],
            "responses": [("TDS", "TDS", "%"), ("Bitterkeitswert", "Bit", "Punkte")],
        },
    },
}


def truth_value(truth: dict, coded: np.ndarray) -> np.ndarray:
    """The noise-free response of every coded row: the sum of coefficient * product of the factors."""
    y = np.zeros(len(coded))
    for term, c in truth.items():
        y += c * np.prod([coded[:, i] for i in term], axis=0) if term else c
    return y


def _round_floats(obj, digits: int = PRECISION):
    """Floats rounded to ``digits`` significant digits (other values unchanged), recursively."""
    if isinstance(obj, dict):
        return {k: _round_floats(v, digits) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round_floats(v, digits) for v in obj]
    if isinstance(obj, float) and obj != 0.0:
        return float(f"{obj:.{digits - 1}e}")
    return obj


def build_project(key: str, lang: str) -> Project:
    """The demo ``key`` in ``lang`` as a ``Project``: design from ``doe``, simulated responses, goals."""
    spec, txt = DEMOS[key], DEMOS[key][lang]
    p = Project()
    p.name, p.notes, p.example = txt["name"], txt["notes"], False
    p.factors = [{"name": n, "abbr": a, "unit": u, "kind": "continuous", "low": lo, "high": hi}
                 for (n, a, u), (_, lo, hi) in zip(txt["factors"], spec["factors"])]
    p.responses = [{"name": n, "abbr": a, "unit": u} for n, a, u in txt["responses"]]
    p.design.update(spec["design"])
    p.fit.update({"model": spec["fit_model"], "method": "mlr", "cv": "loo", "refine": False})
    result = engine.generate_design(p)
    for row in result["rows"]:   # tidy natural values (the CCD axial points are irrational)
        for name in p.factor_names:
            row[name] = round(row[name], 4)
    result["diagnostics"] = _round_floats(result["diagnostics"])
    result["info"] = _round_floats(result["info"])
    engine.apply_design(p, result)
    fs = engine.factor_set(p)
    coded = engine.coded_worksheet(p, fs, p.worksheet)
    for (_, rspec), (rname, _, _) in zip(spec["responses"].items(), txt["responses"]):
        rng = np.random.default_rng(rspec["seed"])
        y = truth_value(rspec["truth"], coded) + rng.normal(0.0, rspec["sigma"], len(coded))
        lo, hi = rspec["clip"]
        y = np.round(np.clip(y, lo, hi), rspec["decimals"])
        for row, v in zip(p.worksheet, y):
            row[rname] = float(v)
    rkeys = list(spec["responses"])
    names = dict(zip(rkeys, p.response_names))
    fnames = dict(zip((f[0] for f in spec["factors"]), p.factor_names))
    # goal tuples are (goal, low, target, high); unused limits are None
    p.goals = {names[k]: {"goal": g[0], "low": g[1], "target": g[2], "high": g[3], "weight": 1, "critical": False}
               for k, g in spec["goals"].items()}
    p.optimizer["monte_carlo"] = {"enabled": True, "n": 5000, "seed": 1, "residual_noise": True,
                                  "distributions": {fnames[k]: d for k, d in spec["monte_carlo"].items()}}
    return p


def render(key: str, lang: str) -> str:
    """The exact text of the demo file (``Project.save`` without ``app_version``)."""
    d = build_project(key, lang).to_dict()
    d.pop("app_version", None)
    return json.dumps(d, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def file_name(key: str, lang: str) -> str:
    return f"{key}_{lang}.doeproj"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    rest = [a for a in argv if a != "--check"]
    out = Path(rest[0]) if rest else HERE
    out.mkdir(parents=True, exist_ok=True)
    bad = 0
    for key in DEMOS:
        for lang in LANGS:
            path = out / file_name(key, lang)
            text = render(key, lang)
            if check:
                same = path.is_file() and path.read_bytes().replace(b"\r\n", b"\n") == text.encode("utf-8")
                print(("ok      " if same else "DIFFERS ") + path.name)
                bad += not same
            else:
                path.write_bytes(text.encode("utf-8"))
                print(f"wrote {path}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
