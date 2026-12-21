# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The cake video's narration cues (``tutorials/cues.py``) and the pictures keyed to them
(``tutorials/motion_graphics.py``): every cue's anchor is one phrase of its sentence in English and Turkish, its moment
lies inside the sentence's audio window, a picture is on screen while the word is spoken (inside the canvas, clear of
the scene's other texts and of the other pictures), counted numbers are the scenario's, and no intro frame is a still."""

from __future__ import annotations

import hashlib
import importlib.util
import os
import re
import sys
from pathlib import Path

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


mg = _load("motion_graphics_cues_test", TUT / "motion_graphics.py")
cues = mg.cues
script = mg.script


def inter(a, b) -> bool:
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


@pytest.fixture(scope="module")
def facts():
    return mg.load_facts()


@pytest.fixture(scope="module")
def r(facts):
    return mg.Renderer(facts)


@pytest.fixture(autouse=True)
def english():
    mg.set_lang("en")
    yield
    mg.set_lang("en")


def narration(lang: str) -> tuple[dict, dict]:
    return (script.EXPLAINER, script.NARRATION["cake"]) if lang == "en" else \
        (script.EXPLAINER_TR, script.NARRATION_TR["cake"])


@pytest.mark.parametrize("lang", ["en", "tr"])
def test_every_anchor_is_one_phrase_of_its_sentence(lang):
    expl, app = narration(lang)
    n = 0
    for table, src in ((cues.EXPLAINER_CUES, expl), (cues.APP_CUES, app)):
        assert set(table) <= set(src)
        for key, items in table.items():
            for c in items:
                text = src[key][c.sent]
                assert text.count(c.anchor(lang)) == 1, (lang, key, c.id)
                n += 1
    assert n >= 60


def test_every_explainer_sentence_and_app_phase_has_a_cue():
    for key, sents in script.EXPLAINER.items():
        if key == "app":
            continue
        assert {c.sent for c in cues.EXPLAINER_CUES[key]} == set(range(len(sents))), key
    for phase, sents in script.NARRATION["cake"].items():
        if phase in cues.APP_CUES:
            assert {c.sent for c in cues.APP_CUES[phase]} <= set(range(len(sents)))


def test_speech_fraction_is_monotone_and_inside_zero_one():
    text = "One, two. Three four five: six!"
    fr = [cues.fraction(text, w) for w in ("One", "two", "Three", "five", "six")]
    assert fr == sorted(fr) and 0 <= fr[0] < fr[-1] < 1
    with pytest.raises(ValueError):
        cues.fraction(text, "seven")


@pytest.mark.parametrize("lang", ["en", "tr"])
def test_cue_moments_lie_inside_their_sentence_and_in_order(lang):
    mg.set_lang(lang)
    for sc in mg.timeline(mg.scene_keys(), mg.estimate_duration, last_hold=mg.END_HOLD):
        ct = sc.cue_times()
        for c in cues.EXPLAINER_CUES[sc.key]:
            s0, d = sc.starts[c.sent], sc.durs[c.sent]
            assert s0 <= ct[c.id] <= s0 + d, (lang, sc.key, c.id)
        for i in range(len(sc.sentences)) if lang == "en" else []:   # the table lists the English word order
            ts = [ct[c.id] for c in cues.EXPLAINER_CUES[sc.key] if c.sent == i]
            assert ts == sorted(ts), (lang, sc.key, i)


def test_cue_follows_the_real_duration_not_a_guess():
    a = mg.timeline(["ofat"], lambda s: 5.0)[0]
    b = mg.timeline(["ofat"], lambda s: 10.0)[0]
    # the same word comes later in a slower voice: measured from the sentence start it doubles
    assert (b.at("o_fog") - b.starts[2]) == pytest.approx(2 * (a.at("o_fog") - a.starts[2]) + cues.LEAD_IN, abs=1e-6)


def test_beats_and_texts_cover_every_cue_in_both_languages():
    for key, items in cues.EXPLAINER_CUES.items():
        ids = {c.id for c in items}
        assert set(mg.BEATS[key]) == ids, key
    for lang in mg.LANGS:
        assert set(mg.BEAT_TEXT[lang]) == set(mg.BEAT_TEXT["en"])
        for k, v in mg.BEAT_TEXT[lang].items():
            assert not re.search(r"\d", v), (lang, k, v)     # the numbers come from the scenario, never from here
    ids = {c.id for items in cues.EXPLAINER_CUES.values() for c in items}
    assert ids == set(mg.BEAT_TEXT["en"])


@pytest.mark.parametrize("lang", ["en", "tr"])
def test_a_matching_picture_is_on_screen_while_each_word_is_spoken(r, lang):
    mg.set_lang(lang)
    for sc in mg.timeline(mg.scene_keys(), mg.estimate_duration, last_hold=mg.END_HOLD):
        for cid, t0 in sc.cue_times().items():
            log = []
            r.frame(sc, t0 + 0.7, log)
            beats = [e for e in log if "beat" in e]
            mine = [e for e in beats if e["beat"] == cid]
            assert len(mine) == 1, (lang, sc.key, cid)
            x, y, w, h = mine[0]["box"]
            assert 0 <= x and 0 <= y and x + w <= mg.W and y + h <= mg.H, (lang, cid)
            if "label" not in mine[0]:               # an outline round a card: it is meant to sit on its texts
                continue
            for e in beats:
                if e is not mine[0] and "label" in e:
                    assert not inter(mine[0]["box"], e["box"]), (lang, sc.key, cid, e["beat"])
            own = {b["label"] for b in beats if "label" in b}
            for e in log:
                if "text" in e and "beat" not in e and e["text"] not in own:
                    assert not inter(mine[0]["box"], e["box"]), (lang, sc.key, cid, e["text"])


def test_counted_numbers_are_the_scenarios(r, facts):
    sc = {s.key: s for s in mg.timeline(mg.scene_keys(), mg.estimate_duration, last_hold=mg.END_HOLD)}
    want = {"f_four": ("factors", 4), "d_count": ("design", 27), "d_every": ("design", 625), "m_results": ("model", 27),
            "f_scale": ("factors", 10)}
    for cid, (key, n) in want.items():
        assert mg.beat_n(facts, cid) == n
        log = []
        r.frame(sc[key], sc[key].at(cid) + 1.6, log)      # the count has finished by then
        lab = next(e["label"] for e in log if e.get("beat") == cid)
        assert str(n) in lab, (cid, lab)
    assert facts.goals["Taste"]["target"] == 10 and len(facts.rows) == 27


def test_counting_up_starts_below_the_final_number(r, facts):
    sc = mg.timeline(["design"], mg.estimate_duration)[0]
    log = []
    r.frame(sc, sc.at("d_count") + 0.1, log)
    lab = next(e["label"] for e in log if e.get("beat") == "d_count")
    assert int(re.search(r"\d+", lab).group()) < len(facts.rows)


@pytest.mark.parametrize("lang", ["en", "tr"])
def test_no_scene_is_a_still_for_more_than_two_seconds(r, lang):
    mg.set_lang(lang)
    for sc in mg.timeline(mg.scene_keys(), mg.estimate_duration, last_hold=mg.END_HOLD):
        t = 0.0
        while t + 1.0 < sc.speech_end:
            ia, ib = r.frame(sc, t), r.frame(sc, t + 1.0)       # keep the images alive while their bytes are read
            a, b = hashlib.md5(mg.frame_bytes(ia)).digest(), hashlib.md5(mg.frame_bytes(ib)).digest()
            assert a != b, (lang, sc.key, t)
            t += 2.0
