# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The cake explainer's motion graphics (``tutorials/motion_graphics.py``): the pictures must say what the data
says. Known results: the planted taste optimum in closed form, the one-factor-at-a-time path computed from the
planted truth, markers at the mapped optimum pixels, the CLI optimum on the recipe card (= the README 09 numbers),
scene timing = narration timing, frame count = duration x 30. Rendered offscreen; no ffmpeg, no network."""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]
TUT = ROOT / "tutorials"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


mg = _load("motion_graphics_under_test", TUT / "motion_graphics.py")
tt = _load("tutorials_test_for_readme", ROOT / "tests" / "test_tutorials.py")
gen = mg.gen


@pytest.fixture(scope="module")
def facts():
    return mg.load_facts()


@pytest.fixture(scope="module")
def r(facts):
    return mg.Renderer(facts)


@pytest.fixture(scope="module")
def scenes():
    return {s.key: s for s in mg.timeline(mg.scene_keys(), mg.estimate_duration, last_hold=mg.END_HOLD)}


def texts(log):
    return [e["text"] for e in log if "text" in e]


def marks(log):
    return {e["mark"]: (e["x"], e["y"]) for e in log if "mark" in e}


# ------------------------------------------------------------------------- the numbers behind the pictures

def test_planted_taste_optimum_is_the_closed_form_stationary_point(facts):
    best = mg.quad_optimum(facts.truth["Taste"], facts.factors)
    # coded (-1/2, 5/12, 3/5, -1/5), solved by hand from the planted coefficients
    assert best == pytest.approx({"Sugar": 125.0, "Butter": 60 + 40 * (1 + 5 / 12), "OvenTemp": 192.0,
                                  "BakeTime": 33.0})
    for f in facts.factors:   # an independent check: the gradient of the planted truth vanishes there
        h = 1e-4 * (f["high"] - f["low"])
        up, dn = dict(best), dict(best)
        up[f["name"]] += h
        dn[f["name"]] -= h
        assert gen.truth_value(facts.truth["Taste"], facts.factors, up) == pytest.approx(
            gen.truth_value(facts.truth["Taste"], facts.factors, dn), abs=1e-9)


def test_one_factor_at_a_time_misses_the_best_cake(facts):
    o = mg.ofat(facts)
    assert [round(s) for s, _, _ in o["sugar_tests"]] == [100, 125, 150, 175, 200]
    assert {ov for _, ov, _ in o["sugar_tests"]} == {160.0}            # the usual recipe: a cool oven
    for s, ov, v in o["sugar_tests"] + o["oven_tests"]:                 # every bar is the planted taste
        x = {**o["held"], "Sugar": s, "OvenTemp": ov}
        assert v == pytest.approx(gen.truth_value(facts.truth["Taste"], facts.factors, x))
    assert o["end"] == {"Sugar": 200.0, "OvenTemp": 180.0}
    assert (o["best"]["Sugar"], o["best"]["OvenTemp"]) == pytest.approx((125.0, 192.0))
    assert o["best_taste"] - o["end_taste"] == pytest.approx(0.6, abs=0.02)   # the taste the trap costs


def test_markers_sit_on_the_mapped_points(r, scenes):
    log = []
    sc = scenes["ofat"]
    img = r.frame(sc, sc.speech_end, log)
    m = marks(log)
    # map rect (300, 190, 700, 700); sugar 100..200 to the right, oven 160..200 upwards
    assert m["truth_best"] == pytest.approx((300 + 700 * 25 / 100, 190 + 700 - 700 * 32 / 40))
    assert m["ofat_end"] == pytest.approx((1000.0, 190 + 350.0))
    assert m["start"] == pytest.approx((650.0, 890.0))
    star = img.pixelColor(round(m["truth_best"][0]), round(m["truth_best"][1]))
    assert star.name() == mg.CH["star"]                               # the star is really drawn there
    dist = np.hypot(m["ofat_end"][0] - m["truth_best"][0], m["ofat_end"][1] - m["truth_best"][1])
    assert dist > 500   # the one-at-a-time end is far from the best cake on screen too


def test_fog_hides_the_best_cake_until_it_is_lifted(r, scenes):
    sc = scenes["ofat"]
    x, y = r.ofat_map.to_screen(125.0, 192.0)
    before = r.frame(sc, sc.starts[2]).pixelColor(round(x), round(y))
    after = r.frame(sc, sc.speech_end).pixelColor(round(x), round(y))
    assert before.name() != mg.CH["star"] and after.name() == mg.CH["star"]
    assert before.lightness() > 200   # pale fog, not the map's colour


def test_model_scene_shows_the_balance_moved_away_from_the_tastiest_spot(r, scenes, facts):
    """The faint star is the taste-only optimum of the OFAT scene, the full star the CLI's two-goal optimum; and what
    the narration says about them is true of the planted truth."""
    log = []
    sc = scenes["model"]
    img = r.frame(sc, sc.speech_end, log)
    m = marks(log)
    o = mg.ofat(facts)
    assert m["taste_only"] == pytest.approx(r.model_map.to_screen(o["best"]["Sugar"], o["best"]["OvenTemp"]))
    assert m["taste_only"] == pytest.approx(r.model_map.to_screen(125.0, 192.0))
    assert m["best"] == pytest.approx(r.model_map.to_screen(facts.best_x["Sugar"], facts.best_x["OvenTemp"]))
    assert np.hypot(m["best"][0] - m["taste_only"][0], m["best"][1] - m["taste_only"][1]) > 80   # visibly apart
    assert img.pixelColor(*map(round, m["best"])).name() == mg.CH["star"]          # the full star
    assert img.pixelColor(*map(round, m["taste_only"])).name() != mg.CH["star"]    # the faint one
    assert "tastiest" in texts(log)
    height = lambda x: gen.truth_value(facts.truth["Height"], facts.factors, x)   # noqa: E731
    balance_taste = mg.taste_truth(facts, facts.best_x)
    assert o["end_taste"] < balance_taste < o["best_taste"]                         # tastier than OFAT, a touch less
    assert o["best_taste"] - balance_taste < 0.5
    assert height(facts.best_x) > height(o["best"])                                 # a bit more height
    assert any("a touch less taste, a bit more height, and still tastier than one at a time" in s
               for s in mg.script.EXPLAINER["model"])


def test_readme_one_at_a_time_story_is_the_renderers(facts):
    import re
    o = mg.ofat(facts)
    text = (ROOT / "tutorials" / "README.md").read_text(encoding="utf-8")
    en = re.search(r"only the sugar \(to (\d+) g\), then only\s+the temperature \(to (\d+) C\), and never reaches the "
                   r"tastiest cake \(about (\d+) g sugar, about (\d+) C\): taste about ([\d.]+) instead of ([\d.]+)\.", text)
    tr = re.search(r"yalnızca şekeri değiştirir \((\d+) g\), sonra\s+yalnızca sıcaklığı \((\d+) °C\) ve en lezzetli keke "
                   r"\(≈ (\d+) g şeker, ≈ (\d+) °C\) hiç ulaşmaz: lezzet ≈ ([\d,]+) yerine ([\d,]+)\.", text)
    want = [round(o["end"]["Sugar"]), round(o["end"]["OvenTemp"]), round(o["best"]["Sugar"]),
            round(o["best"]["OvenTemp"]), round(o["end_taste"], 1), round(o["best_taste"], 1)]
    for found in (en, tr):
        assert found, "README OFAT story not found"
        assert [float(v.replace(",", ".")) for v in found.groups()] == want


def test_model_star_is_the_cli_optimum_and_the_maps_maximum(r, scenes, facts):
    log = []
    sc = scenes["model"]
    r.frame(sc, sc.speech_end, log)
    m = marks(log)
    assert m["best"] == pytest.approx(r.model_map.to_screen(facts.best_x["Sugar"], facts.best_x["OvenTemp"]))
    # the desirability map (computed with doe.optimize) peaks where the CLI put the optimum
    z = r.model_map.z
    i, j = np.unravel_index(np.argmax(z), z.shape)
    n = z.shape[0]
    s, o = facts.factor("Sugar"), facts.factor("OvenTemp")
    peak = (s["low"] + j / (n - 1) * 100, o["high"] - i / (n - 1) * 40)
    assert peak == pytest.approx((facts.best_x["Sugar"], facts.best_x["OvenTemp"]), abs=0.6)
    assert mg.desirability01(facts, facts.best_x) == pytest.approx(float(z.max()), abs=2e-3)


# ------------------------------------------------------------------------- numbers drawn come from the data

def test_recipe_card_shows_the_cli_optimum_which_is_the_readme_optimum(r, scenes, facts):
    log = []
    sc = scenes["card"]
    r.frame(sc, sc.duration - 1 / mg.FPS, log)
    shown = texts(log)
    want = tt.readme_cake_numbers()
    for name, unit in (("Sugar", "g"), ("Butter", "g"), ("OvenTemp", "°C"), ("BakeTime", "min")):
        assert f"{mg.fmt_x(name, facts.best_x[name])} {unit}" in shown, name
        assert float(mg.fmt_x(name, facts.best_x[name])) == want[name], name
    assert f"Predicted taste {want['Taste']:.1f} / 10" in shown
    assert f"Predicted height {want['Height']:.1f} cm" in shown
    assert (round(facts.best_y["Taste"], 1), round(facts.best_y["Height"], 1)) == (want["Taste"], want["Height"])


def test_factor_ranges_and_bake_count_come_from_the_scenario_files(r, scenes, facts):
    log = []
    r.frame(scenes["factors"], scenes["factors"].speech_end, log)
    shown = texts(log)
    assert {"100 – 200 g", "60 – 140 g", "160 – 200 °C", "25 – 45 min"} <= set(shown)
    log = []
    r.frame(scenes["design"], scenes["design"].speech_end, log)
    assert [e["count"] for e in log if "count" in e] == [len(facts.rows)] == [16 + 8 + 3]
    assert f"{len(facts.rows)} bakes" in texts(log)
    assert "Every combination of 5 settings: 625 bakes" in texts(log)


def test_spoken_card_numbers_match_the_drawn_ones(facts):
    words = "zero one two three four five six seven eight nine".split()
    spoken = " ".join(mg.script.EXPLAINER["card"])
    for resp in ("Taste", "Height"):
        a, b = f"{facts.best_y[resp]:.1f}".split(".")
        assert f"{words[int(a)]} point {words[int(b)]}" in spoken, resp


def test_every_text_fits_and_main_labels_are_at_least_36_px(r, scenes):
    for sc in scenes.values():
        for frac in (0.3, 0.6, 0.95):
            log = []
            r.frame(sc, frac * sc.duration, log)
            for e in (e for e in log if "text" in e):
                assert e["fits"], (sc.key, e["text"])
                assert e["px"] >= (36 if e["main"] else 26), (sc.key, e["text"], e["px"])


# ------------------------------------------------------------------------- timing

def test_scene_timing_is_the_narration_timing():
    durs = {s: 1.0 + 0.1 * i for i, s in enumerate(s for k in mg.scene_keys() for s in mg.script.EXPLAINER[k])}
    scs = mg.timeline(["hook", "ofat"], durs.__getitem__, last_hold=mg.END_HOLD)
    hook, ofat = scs
    want = mg.LEAD + sum(durs[s] + mg.GAP for s in mg.script.EXPLAINER["hook"]) + mg.TAIL
    assert hook.duration == pytest.approx(want) and hook.frames == round(want * 30)
    assert ofat.offset == pytest.approx(hook.frames / 30)            # the next scene starts on a frame boundary
    assert ofat.duration == pytest.approx(mg.LEAD + sum(durs[s] + mg.GAP for s in mg.script.EXPLAINER["ofat"])
                                          + mg.END_HOLD)
    st = mg.sentence_times(scs)
    assert [t for _, t, _ in st] == mg.script.EXPLAINER["hook"] + mg.script.EXPLAINER["ofat"]
    first = mg.script.EXPLAINER["hook"][0]
    assert st[0] == pytest.approx((mg.LEAD, first, durs[first]))
    assert st[1][0] == pytest.approx(mg.LEAD + durs[first] + mg.GAP)
    assert st[2][0] == pytest.approx(ofat.offset + mg.LEAD)
    assert mg.GAP == _load("record_footage_for_gap", TUT / "record_footage.py").GAP


def test_frame_count_is_duration_times_30(r):
    sc = mg.timeline(["hook"], lambda s: 0.1)[0]
    sizes = []
    n = mg.render_segment(r, [sc], lambda b: sizes.append(len(b)))
    assert n == len(sizes) == sc.frames == round((mg.LEAD + 2 * (0.1 + mg.GAP) + mg.TAIL) * 30)
    assert set(sizes) == {1920 * 1080 * 4}


def test_explainer_scenes_are_the_script_order():
    assert mg.scene_keys() == ["hook", "ofat", "factors", "design", "model", "card"]
    assert mg.script.EXPLAINER_ORDER.index("app") == 5   # the app part sits between the model and the card


def test_cli_dry_run():
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    p = subprocess.run([sys.executable, str(TUT / "motion_graphics.py"), "--dry-run", "--stride", "90"],
                       capture_output=True, text=True, env=env, cwd=ROOT, timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    assert "dry run ok" in p.stdout and "card: 2 sentences" in p.stdout


# ------------------------------------------------------------------------- Turkish (``--lang tr``)

@pytest.fixture(scope="module")
def mg_tr():
    """A second copy of the module in Turkish: the English one above keeps its language."""
    mod = _load("motion_graphics_turkish_under_test", TUT / "motion_graphics.py")
    mod.set_lang("tr")
    return mod


@pytest.fixture(scope="module")
def tr_scenes(mg_tr):
    return {s.key: s for s in mg_tr.timeline(mg_tr.scene_keys(), mg_tr.estimate_duration, last_hold=mg_tr.END_HOLD)}


@pytest.fixture(scope="module")
def r_tr(mg_tr):
    return mg_tr.Renderer(mg_tr.load_facts())


def test_turkish_scenes_speak_the_turkish_explainer(mg_tr, tr_scenes):
    assert mg.LANG == "en" and mg_tr.LANG == "tr"
    for k, sc in tr_scenes.items():
        assert sc.sentences == mg_tr.script.EXPLAINER_TR[k] != mg_tr.script.EXPLAINER[k], k
    assert [s.key for s in tr_scenes.values()] == mg.scene_keys()
    with pytest.raises(ValueError):
        mg_tr.set_lang("de")


def test_turkish_card_shows_the_cli_optimum_which_is_the_readme_optimum(mg_tr, r_tr, tr_scenes, facts):
    log = []
    sc = tr_scenes["card"]
    r_tr.frame(sc, sc.duration - 1 / mg_tr.FPS, log)
    shown = texts(log)
    want = tt.readme_cake_numbers()
    comma = lambda v: v.replace(".", ",")   # noqa: E731  (Turkish decimal comma)
    for name, unit in (("Sugar", "g"), ("Butter", "g"), ("OvenTemp", "°C"), ("BakeTime", "dk")):
        assert f"{mg_tr.fmt_x(name, facts.best_x[name])} {unit}" in shown, name
        assert float(mg_tr.fmt_x(name, facts.best_x[name]).replace(",", ".")) == want[name], name
    taste, height = comma(f"{want['Taste']:.1f}"), comma(f"{want['Height']:.1f}")
    assert f"Tahmini lezzet {taste} / 10" in shown
    assert f"Tahmini yükseklik {height} cm" in shown
    assert {"Şeker", "Tereyağı", "Fırın", "Pişirme"} <= set(shown)
    assert "En iyi kek tarifi" in shown and "Best cake recipe" not in shown


def test_turkish_numbers_drawn_come_from_the_data_with_a_decimal_comma(mg_tr, r_tr, tr_scenes, facts):
    log = []
    r_tr.frame(tr_scenes["factors"], tr_scenes["factors"].speech_end, log)
    assert {"100 – 200 g", "60 – 140 g", "160 – 200 °C", "25 – 45 dk"} <= set(texts(log))
    log = []
    r_tr.frame(tr_scenes["design"], tr_scenes["design"].speech_end, log)
    assert f"{len(facts.rows)} pişirme" in texts(log) and "5 ayarın her kombinasyonu: 625 pişirme" in texts(log)
    log = []
    sc = tr_scenes["model"]
    r_tr.frame(sc, sc.speech_end, log)
    best = f"lezzet {mg_tr.num(facts.best_y['Taste'])} · yükseklik {mg_tr.num(facts.best_y['Height'])} cm"
    assert best in texts(log) and "," in best and "." not in best
    assert "en lezzetli" in texts(log)
    assert mg.num(7.74) == "7.7" and mg_tr.num(7.74) == "7,7" and mg_tr.num(35.66) == "35,7"   # one rule per language


def test_turkish_every_text_fits_and_main_labels_are_at_least_36_px(r_tr, tr_scenes):
    for sc in tr_scenes.values():
        for frac in (0.3, 0.6, 0.95):
            log = []
            r_tr.frame(sc, frac * sc.duration, log)
            for e in (e for e in log if "text" in e):
                assert e["fits"], (sc.key, e["text"])
                assert e["px"] >= (36 if e["main"] else 26), (sc.key, e["text"], e["px"])


def test_every_english_text_has_a_turkish_one_and_nothing_is_a_number(mg_tr):
    assert mg.TEXT["en"].keys() == mg.TEXT["tr"].keys()
    assert mg.LABELS["en"].keys() == mg.LABELS["tr"].keys()
    for lang in mg.LANGS:   # the texts hold placeholders, never a number: every figure comes from the scenario
        for key, text in mg.TEXT[lang].items():
            assert not re.search(r"\d", text), (lang, key, text)
    for lang in mg.LANGS:
        for name, (label, unit) in mg.LABELS[lang].items():
            assert label and unit and not re.search(r"\d", label + unit), (lang, name)


def test_spoken_turkish_card_numbers_match_the_drawn_ones(facts, mg_tr):
    words = "sıfır bir iki üç dört beş altı yedi sekiz dokuz".split()
    spoken = " ".join(mg_tr.script.EXPLAINER_TR["card"])
    for resp, unit in (("Taste", "yaklaşık"), ("Height", "yaklaşık")):
        a, b = f"{facts.best_y[resp]:.1f}".split(".")
        assert f"{unit} {words[int(a)]} virgül {words[int(b)]}" in spoken, resp


def test_turkish_cli_dry_run():
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    p = subprocess.run([sys.executable, str(TUT / "motion_graphics.py"), "--dry-run", "--lang", "tr", "--stride", "90"],
                       capture_output=True, text=True, env=env, cwd=ROOT, timeout=600)
    assert p.returncode == 0, p.stderr[-2000:]
    assert "dry run ok" in p.stdout and "card: 2 sentences" in p.stdout
