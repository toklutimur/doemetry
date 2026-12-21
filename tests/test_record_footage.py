# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The tutorial recorder (``tutorials/record_footage.py``): the dry run drives every scenario through the real GUI and
the on-screen numbers must be the ones ``tutorials/README.md`` promises, in English and in Turkish (``--lang tr``).
The GUI runs in a subprocess (the recorder forces the UI language, which must not leak into the other tests of this
process). No ffmpeg, no network, no TTS."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TUT = ROOT / "tutorials"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rf = _load("record_footage_under_test", TUT / "record_footage.py")
names_guard = _load("forbidden_names_guard", ROOT / "tests" / "test_forbidden_names.py")
SOURCES = [TUT / "record_footage.py", TUT / "footage_script.py", TUT / "motion_graphics.py"]


def num(text: str) -> float:
    return float(text.replace("%", ""))


class Dry(dict):
    """The facts of one dry run, ``lang`` is the ``--lang`` it ran with."""
    lang = "en"


@pytest.fixture(scope="module", params=rf.LANGS)
def dry(request, tmp_path_factory):
    """Every scenario driven through the GUI by ``python tutorials/record_footage.py --all --dry-run [--lang tr]``."""
    out = tmp_path_factory.mktemp(f"dry_{request.param}") / "facts.json"
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    r = subprocess.run([sys.executable, str(TUT / "record_footage.py"), "--all", "--dry-run", "--lang", request.param,
                        "--facts-json", str(out)], capture_output=True, text=True, env=env, cwd=ROOT, timeout=1500)
    assert r.returncode == 0, r.stderr[-3000:]
    facts = Dry(json.loads(out.read_text(encoding="utf-8")))
    facts.lang = request.param
    return facts


# ------------------------------------------------------------------------- known results from the README

def test_all_nine_scenarios_are_driven(dry):
    assert sorted(dry) == sorted(rf.scenarios()) and len(dry) == 9


def test_worksheet_gets_exactly_the_data_csv_rows(dry):
    """The GUI built the very design of ``design.csv`` (seed from ``design.json``) and every data row found its run."""
    for name, d in dry.items():
        f = d["facts"]
        assert f["unmatched_rows"] == 0 and f["unmatched_data"] == 0 and f["design_matches"] is True, name
        assert f["same_run_order"] is True, name   # even the random run order is design.csv's (seed from design.json)
        assert f["refine_checked"] is True, name   # the README numbers assume "Thin the model"
        assert f["ui_lang"] == dry.lang, name      # the app itself ran in the language of --lang


def r2(facts, i=0):
    return num(facts["summary"][i][1])


def test_tablet(dry):
    f = dry["01_tablet"]["facts"]
    assert r2(f) == pytest.approx(0.996, abs=0.001)
    assert [r[0] for r in f["refine"][1:]] == ["WaterTemp*WaterVolume", "WaterVolume*Stirring"]   # thinned: the interaction with stirring stays
    assert f["best"] == {"WaterTemp": ["50"], "WaterVolume": ["300"], "Stirring": ["Yes"]}
    assert num(f["pred"]["DissolveTime"][0]) == pytest.approx(41.7, abs=0.2)


def test_helicopter_screening(dry):
    f = dry["02_helicopter_screening"]["facts"]
    assert r2(f) == pytest.approx(0.976, abs=0.001)
    assert [r[0] for r in f["refine"][1:]] == ["BodyWidth"]   # the only term thinned away


def test_helicopter_ccd(dry):
    f = dry["03_helicopter_ccd"]["facts"]
    assert r2(f) == pytest.approx(0.989, abs=0.001)
    assert num(f["best"]["WingLength"][0]) == pytest.approx(11.2, abs=0.1)
    assert num(f["best"]["BodyLength"][0]) == pytest.approx(5.4, abs=0.1)
    assert num(f["pred"]["FlightTime"][0]) == pytest.approx(2.96, abs=0.02)


def test_catapult(dry):
    f = dry["04_catapult"]["facts"]
    assert r2(f) == pytest.approx(0.997, abs=0.001)
    assert num(f["best"]["PullAngle"][0]) == pytest.approx(137, abs=0.5)
    assert num(f["best"]["BandHole"][0]) == pytest.approx(2.7, abs=0.1)
    assert num(f["best"]["PinPosition"][0]) == pytest.approx(2.4, abs=0.1)
    assert num(f["pred"]["Distance"][0]) == pytest.approx(250, abs=0.5)
    assert 0 < num(f["pof"]) < 10   # Monte Carlo ran (sd 3 deg on the angle): the probability of failure is shown


def test_popcorn(dry):
    f = dry["05_popcorn"]["facts"]
    assert (r2(f, 0), r2(f, 1)) == (pytest.approx(0.993, abs=0.001), pytest.approx(0.998, abs=0.001))
    assert num(f["best"]["Time"][0]) == pytest.approx(177, abs=1)
    assert num(f["best"]["Power"][0]) == pytest.approx(78, abs=0.5)
    assert num(f["best"]["Oil"][0]) == pytest.approx(15, abs=0.1)
    assert num(f["pred"]["PoppedPct"][0]) == pytest.approx(87, abs=0.5)
    assert num(f["pred"]["BurntScore"][0]) == pytest.approx(1.95, abs=0.02)


def test_cookies(dry):
    f = dry["06_cookies"]["facts"]
    assert (r2(f, 0), r2(f, 1)) == (pytest.approx(0.964, abs=0.001), pytest.approx(0.980, abs=0.001))
    assert f["best"]["Fat"] == ["Butter"]
    assert num(f["best"]["Sugar"][0]) == pytest.approx(128, abs=1)
    assert num(f["best"]["OvenTemp"][0]) == pytest.approx(176, abs=1)
    assert num(f["best"]["BakeTime"][0]) == pytest.approx(12.1, abs=0.1)
    assert num(f["pred"]["Diameter"][0]) == pytest.approx(8.0, abs=0.05)
    assert num(f["pred"]["Taste"][0]) == pytest.approx(8.0, abs=0.05)
    assert num(f["best"]["OvenTemp"][0]) * 0.1 + num(f["best"]["BakeTime"][0]) <= 32 + 1e-6   # the constraint held


def test_cress(dry):
    f = dry["07_cress"]["facts"]
    assert r2(f) == pytest.approx(0.990, abs=0.001)
    assert sorted(r[0] for r in f["refine"][1:]) == ["Light", "SeedCount", "Surface"]   # 3 inert dropped; Water, Temperature, Soak, Cover stay


def test_turning(dry):
    f = dry["08_turning"]["facts"]
    assert r2(f, 0) == pytest.approx(0.999, abs=0.001)
    assert num(f["best"]["CuttingSpeed"][0]) == pytest.approx(300, abs=0.5)
    assert num(f["best"]["Feed"][0]) == pytest.approx(0.094, abs=0.001)
    assert num(f["best"]["DepthOfCut"][0]) == pytest.approx(1.5, abs=0.01)
    assert num(f["pred"]["Ra"][0]) == pytest.approx(0.75, abs=0.01)
    label = "RemovalRate (from formula)" if dry.lang == "en" else "RemovalRate (formülden)"
    removal = f["pred"][label]   # the formula label proves it was not a fitted prediction
    assert num(removal[0]) == pytest.approx(300 * num(f["best"]["Feed"][0]) * 1.5, abs=0.05) == pytest.approx(42.5, abs=0.1)


def test_cake(dry):
    """The app part of the cake video lands on the README 09 numbers (same precision as printed there)."""
    f = dry["09_cake"]["facts"]
    assert (r2(f, 0), r2(f, 1)) == (pytest.approx(0.993, abs=0.001), pytest.approx(0.977, abs=0.001))
    assert [num(f["best"][k][0]) for k in ("Sugar", "Butter", "OvenTemp", "BakeTime")] == [
        pytest.approx(141, abs=0.5), pytest.approx(93, abs=0.5), pytest.approx(188, abs=0.5), pytest.approx(35.7, abs=0.05)]
    assert num(f["pred"]["Taste"][0]) == pytest.approx(7.7, abs=0.05)
    assert num(f["pred"]["Height"][0]) == pytest.approx(6.1, abs=0.05)


def test_cake_explainer_dry_run_renders_every_scene_and_the_card_shows_the_apps_optimum(dry):
    ex = dry["09_cake"]["explainer"]
    assert [k for k, _ in ex["scenes"]] == [k for k in rf.script.EXPLAINER_ORDER if k != "app"]
    assert ex["frame_bytes"] == [1920 * 1080 * 4]
    assert ex["rendered"] == sum(-(-frames // 10) for _, frames in ex["scenes"])   # every 10th frame of each scene
    table = rf.explainer_table(dry.lang)
    assert ex["sentences"] == [s for k in rf.script.EXPLAINER_ORDER if k != "app" for s in table[k]]
    best = dry["09_cake"]["facts"]["best"]   # what the app itself shows at the end of its part
    en = dry.lang == "en"
    comma = (lambda v: v) if en else (lambda v: v.replace(".", ","))   # Turkish prints a decimal comma
    minutes = "min" if en else "dk"
    for name, unit in (("Sugar", "g"), ("Butter", "g"), ("OvenTemp", "°C")):
        assert f"{round(num(best[name][0]))} {unit}" in ex["card"], name
    assert comma(f"{num(best['BakeTime'][0]):.1f}") + f" {minutes}" in ex["card"]
    pred = dry["09_cake"]["facts"]["pred"]
    taste, height = comma(f"{num(pred['Taste'][0]):.1f}"), comma(f"{num(pred['Height'][0]):.1f}")
    assert (f"Predicted taste {taste} / 10" if en else f"Tahmini lezzet {taste} / 10") in ex["card"]
    assert (f"Predicted height {height} cm" if en else f"Tahmini yükseklik {height} cm") in ex["card"]


def test_narration_is_what_the_dry_run_speaks(dry):
    """The same step list, in the phase order, speaks exactly the sentences of ``NARRATION`` (``NARRATION_TR``)."""
    table = rf.narration_table(dry.lang)
    for name, d in dry.items():
        spoken = [s for ph in rf.PHASES for s in table[rf.key_of(name)][ph]]
        assert d["phases"] == list(rf.PHASES) and d["sentences"] == spoken, name


# ------------------------------------------------------------------------- narration

def test_every_scenario_has_narration():
    keys = {rf.key_of(n) for n in rf.scenarios()}
    assert len(keys) == 9 and keys == set(rf.NARRATION)
    for key, phases in rf.NARRATION.items():
        assert list(phases) == list(rf.PHASES), key
        for ph, sentences in phases.items():
            assert sentences and all(s.strip() and len(s) <= 500 for s in sentences), (key, ph)
        spoken = " ".join(x for sents in phases.values() for x in sents).lower()
        early = " ".join(phases["intro"]).lower()
        if key == "cake":   # the cake video opens with the explainer: its hook is the early moment
            spoken += " " + " ".join(s for sents in rf.script.EXPLAINER.values() for s in sents).lower()
            early = " ".join(rf.script.EXPLAINER["hook"]).lower()
        assert "synthetic" in early, key   # said early ...
        assert spoken.count("synthetic") == 1, key   # ... and once


def turkish_sentences() -> list[str]:
    return ([s for ph in rf.script.NARRATION_TR.values() for sents in ph.values() for s in sents]
            + [s for sents in rf.script.EXPLAINER_TR.values() for s in sents])


# Latin-letter words a Turkish voice may meet: the product name, the "R" of "R kare" (read "re kare") and the ordinary
# Turkish word "o" ("that"). Everything else a TTS voice would spell out or mis-read (abbreviations, symbols, digits, units) is rejected below.
TURKISH_LATIN_ALLOWED = {"Doemetry", "R", "o"}
SPELLED_OUT = {"cm", "mm", "ml", "mL", "kg", "dk", "sn", "min", "rpm", "ra", "Ra", "CCD", "CCF", "CCC", "MLR", "PLS",
               "RSM", "DoE", "OFAT", "TTS", "Carlo", "Box", "Behnken", "Plackett", "Burman"}


def test_turkish_narration_has_the_structure_of_the_english():
    en, tr = rf.NARRATION, rf.script.NARRATION_TR
    assert list(tr) == list(en)
    for key in en:
        assert list(tr[key]) == list(rf.PHASES) == list(en[key]), key
        for ph in rf.PHASES:   # one Turkish sentence per English one: each stays on its on-screen step
            assert len(tr[key][ph]) == len(en[key][ph]), (key, ph)
            assert all(s.strip() and len(s) <= 500 for s in tr[key][ph]), (key, ph)
    assert list(rf.script.EXPLAINER_TR) == list(rf.script.EXPLAINER)
    for k, sents in rf.script.EXPLAINER.items():
        assert len(rf.script.EXPLAINER_TR[k]) == len(sents), k


def test_turkish_narration_says_synthetic_early_and_once():
    tr = rf.script.NARRATION_TR
    for key, phases in tr.items():
        spoken = " ".join(x for sents in phases.values() for x in sents).lower()
        early = " ".join(phases["intro"]).lower()
        if key == "cake":   # the explainer's hook comes first
            spoken += " " + " ".join(s for sents in rf.script.EXPLAINER_TR.values() for s in sents).lower()
            early = " ".join(rf.script.EXPLAINER_TR["hook"]).lower()
        assert "sentetik" in early, key
        assert spoken.count("sentetik") == 1, key


def test_turkish_narration_is_written_for_the_ear():
    """No digit, symbol, ellipsis, audio tag or abbreviation a TTS voice would spell out or mis-read."""
    for text in turkish_sentences():
        assert not re.search(r"\d", text), text
        assert not re.search(r"[%°²×/=+<>≤≥≈µ…\[\]()_*#@&]|\.\.", text), text
        for word in (w for w in re.findall(r"[^\W\d_]+", text) if w.isascii()):   # whole words in plain Latin letters
            assert word not in SPELLED_OUT, (word, text)
            if len(word) == 1 or any(ch.isupper() for ch in word[1:]):   # a letter by itself or an acronym
                assert word in TURKISH_LATIN_ALLOWED, (word, text)
        for m in re.finditer(r"\bR\b", text):   # the one allowed letter is only ever "R kare" (or "R karesi")
            assert text[m.end():].startswith(" kare"), text
        assert text == text.strip() and text.endswith((".", "?", "!")), text


def test_turkish_narration_names_the_ui_as_the_turkish_ui_calls_it():
    """The buttons, pages and goals the narration names are the strings of the Turkish source language of the app."""
    ui = (ROOT / "doe_gui" / "texts.py").read_text(encoding="utf-8") + "\n".join(
        p.read_text(encoding="utf-8") for p in (ROOT / "doe_gui" / "pages").glob("*.py"))
    for term in ("Minimize", "Maksimize", "Hedef", "Analiz", "Optimizasyon", "Çalışma Tablosu", "Tarama",
                 "Sistem karakterizasyonu", "Tam faktöriyel", "Kesirli faktöriyel", "Alternatif"):
        assert term in ui, term
    spoken = " ".join(turkish_sentences())
    for term in ("Minimize", "Analiz sayfasında", "Optimizasyon sayfasında", "çalışma tablosu", "sistem karakterizasyonu",
                 "tam faktöriyel", "alternatif grup"):
        assert term in spoken, term


def test_spoken_turkish_numbers_match_the_scenario_numbers():
    """The few facts that are numbers in the Turkish text are the README ones (spot checks, spoken as words)."""
    tr = rf.script.NARRATION_TR
    assert "sıfır virgül dokuz dokuz altı" in " ".join(tr["tablet"]["fit"])     # R2 0.996
    assert "yaklaşık kırk iki saniyede" in " ".join(tr["tablet"]["optimum"])   # 41.7 s
    assert "sıfır virgül dokuz sekiz dokuz" in " ".join(tr["helicopter_ccd"]["fit"])
    assert "iki yüz otuz beşten iki yüz altmış beşe" in " ".join(tr["catapult"]["responses"])
    assert "yüz kırk bir gram şeker, doksan üç gram tereyağı, yüz seksen sekiz derece" in " ".join(tr["cake"]["optimum"])
    assert "yedi virgül yedi" in " ".join(rf.script.EXPLAINER_TR["card"])
    assert "altı virgül bir santimetre" in " ".join(rf.script.EXPLAINER_TR["card"])


def test_narration_and_scripts_pass_the_forbidden_names_guard():
    text = "\n".join([s for ph in rf.NARRATION.values() for sents in ph.values() for s in sents]
                     + [s for sents in rf.script.EXPLAINER.values() for s in sents]
                     + turkish_sentences())
    assert names_guard.hits_in_text(text, names_guard.FORBIDDEN_SHA256) == []
    for p in SOURCES:
        assert names_guard.hits_in_text(p.read_text(encoding="utf-8"), names_guard.FORBIDDEN_SHA256) == [], p.name
    probe = frozenset({names_guard.digest("zzforbiddenprobe")})   # the guard sees a planted word in narration form
    assert names_guard.hits_in_text("Then we say ZzForbiddenProbe aloud.", probe)


# ------------------------------------------------------------------------- text to speech cache

def test_tts_cache_is_per_sentence_and_free_on_a_hit(tmp_path, monkeypatch):
    calls = []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"ID3fake"

    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key-not-real")
    monkeypatch.setattr(rf.urllib.request, "urlopen", lambda req, timeout=0: (calls.append(req), Resp())[1])
    ffmpeg = []

    def fake_ffmpeg(cmd, **kw):
        ffmpeg.append(cmd)
        Path(cmd[-1]).write_bytes(b"ID3fast")

    v = rf.Voice("voice-under-test", cache=tmp_path, run=fake_ffmpeg)
    first = v.synth("Hello there.")
    again = v.synth("Hello there.")
    assert first == again == v.path("Hello there.") and len(calls) == 1 and len(ffmpeg) == 1
    assert v.billed == len("Hello there.")   # the second call is a cache hit
    assert first.read_bytes() == b"ID3fast" and "atempo=1.12" in ffmpeg[0]   # the cached file is the faster one
    v.synth("Another sentence.")
    assert len(calls) == 2 and v.billed == len("Hello there.") + len("Another sentence.")
    req = calls[0]
    assert req.full_url.startswith("https://api.elevenlabs.io/v1/text-to-dialogue?")   # eleven_v4 default
    assert req.get_header("Xi-api-key") == "test-key-not-real"
    # a new tempo reuses the raw synthesis (no characters billed) but writes a new faster file
    v2 = rf.Voice("voice-under-test", cache=tmp_path, tempo=1.2, run=fake_ffmpeg)
    v2.synth("Hello there.")
    assert len(calls) == 2 and v2.billed == 0 and v2.path("Hello there.") != v.path("Hello there.") and "atempo=1.2" in ffmpeg[-1]


def test_tts_cache_key_changes_with_tempo_voice_model_text_and_not_with_the_old_cache():
    base = rf.tts_key("x", "a", "m", 1.12)
    others = {rf.tts_key("x", "a", "m", 1.2), rf.tts_key("x", "b", "m", 1.12), rf.tts_key("x", "a", "n", 1.12),
              rf.tts_key("y", "a", "m", 1.12), rf.tts_key("x", "a", "m")}   # last: the raw synthesis
    assert base not in others and len(others) == 5
    old = __import__("hashlib").sha256(b"a|m|x").hexdigest()[:32]   # the pre-tempo key scheme
    assert old not in others | {base}
    v = rf.Voice("a", "m", cache=Path("c"))
    assert v.raw_path("x") != v.path("x") and v.path("x").name == base + ".mp3"


def test_eleven_v4_request_is_a_one_input_text_to_dialogue_call():
    req = rf.request_for("eleven_v4", "voice-under-test", "Plain text.", "k")
    assert req.full_url == "https://api.elevenlabs.io/v1/text-to-dialogue?output_format=mp3_44100_128"
    assert json.loads(req.data) == {"inputs": [{"text": "Plain text.", "voice_id": "voice-under-test"}],
                                    "model_id": "eleven_v4", "settings": {"stability": 0.5, "similarity": 0.75}}
    old = rf.request_for(rf.LEGACY_MODEL, "voice-under-test", "Plain text.", "k")
    assert "/v1/text-to-speech/voice-under-test?" in old.full_url
    assert json.loads(old.data)["model_id"] == rf.LEGACY_MODEL and "voice_settings" in json.loads(old.data)


def test_voice_defaults_and_no_voice_id_in_the_repo():
    assert rf.DEFAULT_MODEL == "eleven_v4" and rf.DEFAULT_TEMPO == 1.12 and not hasattr(rf, "DEFAULT_VOICE")
    src = (TUT / "record_footage.py").read_text(encoding="utf-8")
    assert '"--voice-id", default=None' in src and '"--model", default=DEFAULT_MODEL' in src
    assert '"--tempo", type=float, default=DEFAULT_TEMPO' in src
    # no 20-character token assigned to a voice id in any tracked text file (the id comes from the environment)
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    leaked = []
    for f in files:
        p = ROOT / f
        if p.suffix in {".py", ".md", ".json", ".txt", ".toml", ".yml", ".yaml", ".cff", ".spec", ".ps1", ".iss"} and p.is_file():
            t = p.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"voice[_-]?id\W{0,4}[\"'][A-Za-z0-9]{20}[\"']", t, re.I):
                leaked.append(f)
    assert leaked == []
    assert re.search(r"voice[_-]?id\W{0,4}[\"'][A-Za-z0-9]{20}[\"']", 'voice_id = "' + "a1B2c3D4e5F6g7H8i9J0" + '"', re.I)


def test_missing_voice_id_and_key_fail_clearly_without_printing_them(tmp_path, monkeypatch):
    monkeypatch.setenv("ELEVENLABS_API_KEY", "secret-key-value")
    with pytest.raises(RuntimeError, match="no voice id") as e:
        rf.Voice("", cache=tmp_path).synth("Hi.")
    assert "secret-key-value" not in str(e.value)
    monkeypatch.delenv("ELEVENLABS_API_KEY")
    with pytest.raises(RuntimeError, match="ELEVENLABS_API_KEY is not set"):
        rf.Voice("some-voice", cache=tmp_path).synth("Hi.")
    env = {k: v for k, v in os.environ.items() if k not in ("ELEVENLABS_VOICE_ID", "ELEVENLABS_API_KEY")}
    r = subprocess.run([sys.executable, str(TUT / "record_footage.py"), "--scenario", "01_tablet"], capture_output=True,
                       text=True, env=env, cwd=ROOT, timeout=300)
    assert r.returncode != 0 and "ELEVENLABS_VOICE_ID" in r.stderr and "Traceback" not in r.stderr


# ------------------------------------------------------------------------- language and join

def test_lang_tr_names_and_fails_cleanly_when_the_turkish_text_is_missing(monkeypatch):
    assert rf.footage_name("en") == "footage.mp4" and rf.footage_name("tr") == "footage_tr.mp4"
    assert rf.joined_path("tr") == TUT / "tr_all.mp4" and rf.joined_path("en") == TUT / "en_all.mp4"
    monkeypatch.setattr(rf.script, "NARRATION_TR", {})
    with pytest.raises(RuntimeError, match="Turkish narration missing for tablet"):
        rf.check_narration(["tablet"], "tr")


def test_lang_picks_the_ui_and_the_narration_table(monkeypatch):
    monkeypatch.setattr(rf.script, "NARRATION_TR", {"tablet": {"intro": ["Merhaba."]}}, raising=False)
    monkeypatch.setattr(rf, "LANG", "tr")
    assert rf.narration_for("tablet") == {"intro": ["Merhaba."]}
    with pytest.raises(RuntimeError, match="Turkish narration missing for cake"):
        rf.narration_for("cake")
    assert rf.narration_for("tablet", "en") is rf.NARRATION["tablet"]
    with pytest.raises(ValueError):
        rf.set_lang("de")


def test_join_builds_one_ffmpeg_call_over_nine_segments_in_order(tmp_path, monkeypatch):
    folders = {f"{i:02d}_k{i}": tmp_path / f"{i:02d}_k{i}" for i in range(1, 10)}
    for f in folders.values():
        f.mkdir()
        (f / "footage_tr.mp4").write_bytes(b"x")
    monkeypatch.setattr(rf, "scenarios", lambda: folders)
    monkeypatch.setattr(rf, "TUT", tmp_path)
    ran = []
    out = rf.join("tr", run=lambda cmd, check: ran.append(cmd))
    cmd = ran[0]
    assert out == tmp_path / "tr_all.mp4" and cmd[-1] == str(out)
    ins = [cmd[i + 1] for i, a in enumerate(cmd) if a == "-i"]
    assert ins == [str(f / "footage_tr.mp4") for f in folders.values()]
    graph = cmd[cmd.index("-filter_complex") + 1]
    assert "concat=n=9:v=1:a=1[v][a]" in graph and graph.count("aresample=48000") == 9
    (folders["05_k5"] / "footage_tr.mp4").unlink()
    with pytest.raises(FileNotFoundError, match="05_k5"):
        rf.join("tr", run=lambda cmd, check: ran.append(cmd))
    assert len(ran) == 1   # nothing was run with a segment missing


# ------------------------------------------------------------------------- recording path

def test_audio_is_mixed_in_at_the_moment_each_sentence_started(tmp_path):
    voice = rf.Voice(cache=tmp_path)
    timing = rf.Timing(sentences=[(100.0, "First.", 1.0), (102.5, "Second.", 1.0)])
    cmd = rf.mux_command(tmp_path / "raw.mkv", timing, voice, 98.0, tmp_path / "out.mp4", 10.0)
    graph = cmd[cmd.index("-filter_complex") + 1]
    assert "adelay=2000:all=1[a1]" in graph and "adelay=4500:all=1[a2]" in graph   # (start - first frame) in ms
    assert str(voice.path("First.")) in cmd and str(voice.path("Second.")) in cmd
    assert "-t" in cmd and cmd[cmd.index("-t") + 1] == "10.000"
    assert cmd.count("libx264") == 1 and "aac" in cmd and "+faststart" in cmd


def test_capture_command_is_the_secondary_monitor_rectangle():
    class G:
        x = staticmethod(lambda: 3840)
        y = staticmethod(lambda: 365)
        width = staticmethod(lambda: 1920)
        height = staticmethod(lambda: 1080)

    cmd = rf.capture_command(G, Path("raw.mkv"))
    assert cmd[cmd.index("-f") + 1] == "gdigrab" and cmd[cmd.index("-offset_x") + 1] == "3840"
    assert cmd[cmd.index("-offset_y") + 1] == "365" and cmd[cmd.index("-video_size") + 1] == "1920x1080"
    assert cmd[cmd.index("-draw_mouse") + 1] == "0" and cmd[cmd.index("-framerate") + 1] == "30"


def test_recording_runs_the_same_scenario_function_as_the_dry_run(tmp_path, monkeypatch):
    """``record`` calls ``run_scenario`` (the dry run's function) with fast=False and mixes what it returns."""
    seen = {}
    timing = rf.Timing(sentences=[(0.0, "One.", 1.0)], phases=list(rf.PHASES))
    timing.end = 12.0

    def runner(folder, fast, geometry, **kw):
        seen.update(folder=folder, fast=fast, sink=kw["sink"], duration_of=kw["duration_of"])
        return {}, timing

    class Proc:
        stdin = type("S", (), {"close": lambda s: None, "write": lambda s, b: None, "flush": lambda s: None})()

        def wait(self, timeout=0):
            return 0

    muxed = []
    voice = rf.Voice(cache=tmp_path)
    folder = tmp_path / "99_fake"
    folder.mkdir()
    out = rf.record(folder, voice, object(), "grab", runner=runner, spawn=lambda cmd, **kw: Proc(),
                    mux=lambda cmd, check: muxed.append(cmd))
    assert out == folder / "footage.mp4" and seen["fast"] is False and seen["sink"] is not None
    assert seen["duration_of"] == voice.duration and muxed and muxed[0][-1] == str(out)
    src = (TUT / "record_footage.py").read_text(encoding="utf-8")
    assert "runner = runner or run_scenario" in src
    # one scenario function and one step list: neither build_steps nor run_steps is called from anywhere else
    assert len(re.findall(r"\bbuild_steps\(run\)", src)) == 1 and len(re.findall(r"\brun_steps\(run, steps", src)) == 1


def test_explained_video_is_explainer_then_app_then_card(tmp_path):
    """``record_explained``: the narrated scenes before the app, the app via ``record`` (shorter hold), the card,
    joined in that order into ``footage.mp4``."""
    rendered, cmds, seen = [], [], {}
    timing = rf.Timing(sentences=[(0.0, "One.", 1.0)], phases=list(rf.PHASES))
    timing.end = 5.0

    def runner(folder, fast, geometry, **kw):
        seen.update(kw)
        return {}, timing

    class Proc:
        stdin = type("S", (), {"close": lambda s: None, "write": lambda s, b: None, "flush": lambda s: None})()

        def wait(self, timeout=0):
            return 0

    voice = rf.Voice(cache=tmp_path)
    voice.duration = lambda text: 2.0
    folder = tmp_path / "09_cake"
    folder.mkdir()
    out = rf.record_explained(folder, voice, object(), "grab", runner=runner, spawn=lambda cmd, **kw: Proc(),
                              mux=lambda cmd, check: cmds.append(cmd),
                              render=lambda scenes, path: rendered.append(([s.key for s in scenes], path)))
    assert out == folder / "footage.mp4"
    assert [keys for keys, _ in rendered] == [["hook", "ofat", "factors", "design", "model"], ["card"]]
    assert seen["hold"] == rf.APP_HOLD and seen["sink"] is not None
    explainer_mux, card_mux, app_mux, concat = cmds
    # the explainer's narration: sentence i starts at LEAD + i * (2 s + GAP) within its scene
    graph = explainer_mux[explainer_mux.index("-filter_complex") + 1]
    assert f"adelay={round((rf.motion().LEAD + 2.0 + rf.GAP) * 1000)}:all=1[a2]" in graph
    ins = [concat[i + 1] for i, a in enumerate(concat) if a == "-i"]
    assert ins == [explainer_mux[-1], app_mux[-1], card_mux[-1]] and concat[-1] == str(out)
    assert "concat=n=3:v=1:a=1[v][a]" in concat[concat.index("-filter_complex") + 1]


def test_recorder_sends_no_os_input():
    """The real mouse and keyboard stay free: no cursor moves, no synthetic OS input, no desktop automation."""
    for p in SOURCES:
        assert forbidden_input_calls(p.read_text(encoding="utf-8")) == [], p.name
    assert forbidden_input_calls("QCursor.setPos(QPoint(1, 2))") and forbidden_input_calls("import pyautogui")
    assert forbidden_input_calls("QTest.mouseMove(w)") and forbidden_input_calls("ctypes.windll.user32.SendInput(1)")


def forbidden_input_calls(text: str) -> list[str]:
    pattern = r"QCursor\s*\.\s*setPos|setPos\(|SetCursorPos|SendInput|mouse_event|keybd_event|pyautogui|pynput|mouseMove|keyboard\.send"
    return re.findall(pattern, text)


def test_generated_footage_is_git_ignored():
    for path in ("tutorials/01_tablet/footage.mp4", "tutorials/.narration_cache/abc.mp3"):
        r = subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT)
        assert r.returncode == 0, path


class FakeStage:
    """A clock that only moves when the runner waits; records the pace each act ran at and what filled the time."""
    fast = False

    def __init__(self):
        self.t, self.pace, self.paces, self.drifted = 0.0, 1.0, [], 0.0

    def now(self):
        return self.t

    def drift(self, seconds):
        self.drifted += seconds
        self.t += seconds

    wait = drift


def pace_of(sentence_seconds: float, acts: int) -> list[float]:
    st = FakeStage()
    run = type("R", (), {"st": st})()
    step = rf.Step("x", ["s"], [lambda _b: st.paces.append(st.pace)] * acts)
    rf.run_steps(run, [step], lambda _s: sentence_seconds)
    assert st.drifted == pytest.approx(sentence_seconds + rf.GAP)   # the phase lasts exactly as long as its speech
    return st.paces


def test_acts_move_at_the_pace_their_slot_allows():
    assert set(pace_of(5.65, 2)) == {1.0}                        # slot 3.0 s >= 2.8 s: natural speed
    assert pace_of(3.15, 2) == [pytest.approx(1.75 / rf.ACT_NATURAL)] * 2   # slot 1.75 s: slowed to fit
    assert set(pace_of(0.65, 10)) == {0.3}                       # slot 0.1 s: never faster than the floor


def test_act_starts_follow_the_spoken_word_where_tied_and_are_even_otherwise():
    """Known values: four acts over 8 s start at 0, 2, 4, 6; tying act 2 to a word at 1.0 s pulls the untied act 1
    back to 1.0 s and leaves act 3 on its share; an unknown cue (no callouts in the run) changes nothing."""
    step = rf.Step("x", ["s"], [None] * 4, {2: "w"})
    assert rf.act_starts(step, 8.0, {}) == [0.0, 2.0, 4.0, 6.0]
    assert rf.act_starts(step, 8.0, {"other": 0.5}) == [0.0, 2.0, 4.0, 6.0]
    assert rf.act_starts(step, 8.0, {"w": 1.0}) == [0.0, 1.0, 1.0, 6.0]
    assert rf.act_starts(step, 8.0, {"w": 7.0}) == [0.0, 2.0, 7.0, 7.0]   # never before the act it follows
    assert rf.act_starts(rf.Step("x", ["s"], [None] * 2, {1: "w"}), 8.0, {"w": 99.0}) == [0.0, 8.0]


def test_a_tied_act_gets_the_time_until_the_next_act_as_its_budget():
    st = FakeStage()
    run = type("R", (), {"st": st})()
    budgets = []
    step = rf.Step("x", ["s"], [budgets.append] * 2)
    rf.run_steps(run, [step], lambda _s: 5.65)
    assert budgets == [pytest.approx(3.0)] * 2   # untied: the even share, as before


def test_a_callout_waits_while_another_one_holds_its_target():
    """Known times: "terms" is shown at 10 s for 2.2 s; "pairs" on the same target waits until 12.2 s, a callout on
    another target never waits, and a callout already shown is never held back."""
    terms = rf.Callout("m_terms", "fit", "terms_table", "terms", 8.0, 2.2, shown_at=10.0)
    pairs = rf.Callout("m_pairs", "fit", "terms_table", "pairs", 9.5, 2.4)
    other = rf.Callout("m_r2", "fit", "r2_table", "r2", 9.5, 3.0)
    every = [terms, pairs, other]
    assert rf.target_taken(every, pairs, 10.5) and rf.target_taken(every, pairs, 12.2)
    assert not rf.target_taken(every, pairs, 12.3) and not rf.target_taken(every, other, 10.5)
    assert not rf.target_taken(every, terms, 10.5)
    assert not rf.target_taken(every, pairs, 9.9)   # before the other one is shown, the target is free


def test_the_painter_shows_two_same_target_callouts_one_after_the_other(monkeypatch):
    """The paint path itself (not only ``target_taken``): "terms" and "pairs" are both due on one target that is on
    screen. The first frame shows "terms" only; "pairs" waits until the terms callout has lived its 2.2 s."""
    import types
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QRect
    from PySide6.QtGui import QFont, QImage, QPainter
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    monkeypatch.setattr(rf, "resolve_target", lambda _run, _key: rf.Target([QRect(100, 100, 300, 200)]))
    monkeypatch.setattr(rf, "callout_label", lambda _run, key: key)
    monkeypatch.setattr(rf, "_chip_font", lambda _win: QFont())
    terms = rf.Callout("m_terms", "fit", "terms_table", "terms", 8.0, 2.2)
    pairs = rf.Callout("m_pairs", "fit", "terms_table", "pairs", 9.5, 2.4)
    clock = {"t": 10.0}
    st = types.SimpleNamespace(callouts=[terms, pairs], fast=False, geometry=QRect(0, 0, 1280, 720), run=object(),
                               win=None, now=lambda: clock["t"])
    img = QImage(1280, 720, QImage.Format_ARGB32)
    for t, want in ((10.0, (10.0, None)), (11.0, (10.0, None)), (12.3, (10.0, 12.3))):
        clock["t"] = t
        p = QPainter(img)
        rf._paint_callouts(st, p)
        p.end()
        assert (terms.shown_at, pairs.shown_at) == want, (t, terms.shown_at, pairs.shown_at)


def test_results_are_on_screen_when_the_sentence_names_them(dry):
    """The fit and the optimisation start on the words "fit the model" / "ask for the recipe" (EN and TR), and the
    terms, pairs and region callouts appear only once the fit / optimisation result exists: their targets stay empty
    while the Analysis / Optimisation page shows its placeholders (after the page change, before the click)."""
    d = dry["09_cake"]
    acts = {a["phase"]: a["starts"] for a in d["acts"]}
    word = {c["id"]: c["t0"] - next(x.delay for cs in rf.cues.APP_CUES.values() for x in cs if x.id == c["id"])
            for c in d["cues"]}
    assert acts["fit"][1] == pytest.approx(word["m_fit"]) and acts["optimum"][2] == pytest.approx(word["o_ask"])
    assert acts["data"][1] == pytest.approx(word["w_sheet"])
    assert acts["fit"][1] < word["m_terms"] and acts["optimum"][2] < word["o_region"]
    shown = {c["id"]: c for c in d["callouts"]}
    for cid in ("m_terms", "m_pairs", "m_r2"):     # fit acts: go (1), fit (2)
        assert shown[cid]["after_acts"] == 2, (dry.lang, cid, shown[cid]["after_acts"])
    assert shown["o_region"]["after_acts"] == 3, (dry.lang, shown["o_region"]["after_acts"])   # go, mc, optimise
    assert shown["m_fit"]["after_acts"] == 1 and shown["o_goals"]["after_acts"] == 1   # on screen before the click
    # the other scenarios carry no callouts: their acts keep the even share of the phase
    for name, other in dry.items():
        if name != "09_cake":
            for a in other["acts"]:
                s = a["starts"]
                assert all(b - x == pytest.approx(s[1] - s[0]) for x, b in zip(s, s[1:])), (name, a)


def test_idle_time_is_filled_with_cursor_movement_not_a_still_screen():
    src = (TUT / "record_footage.py").read_text(encoding="utf-8")
    assert src.count("st.drift(") == 2 and "st.wait(max(0.0, phase_start" not in src


def test_temp_settings_pin_the_default_theme(tmp_path):
    src = (TUT / "record_footage.py").read_text(encoding="utf-8")
    assert 'settings.setValue("theme", "vivid")' in src


# ------------------------------------------------------------------------- narration callouts over the app (09_cake)

def test_every_app_cue_is_scheduled_inside_its_sentence(dry):
    """Each ``APP_CUES`` cue gets a moment inside the sentence that says its words (EN and TR)."""
    got = {c["id"]: c for c in dry["09_cake"]["cues"]}
    want = [c for cs in rf.cues.APP_CUES.values() for c in cs]
    assert sorted(got) == sorted(c.id for c in want) and len(want) >= 30
    for c in want:
        g = got[c.id]
        assert g["start"] <= g["t0"] <= g["end"], (dry.lang, c.id, g)


def _inside(inner, outer) -> bool:
    x, y, w, h = inner
    ox, oy, ow, oh = outer
    return ox <= x and oy <= y and x + w <= ox + ow and y + h <= oy + oh


def test_every_callout_lands_on_its_visible_widget(dry):
    """Each outline lies inside the target widget's own (unclipped) geometry and inside its window, and the widget
    really under the outline's centre is the target (or a child of it): not hidden behind another widget."""
    shown = {c["id"]: c for c in dry["09_cake"]["callouts"]}
    missing = [c.id for cs in rf.cues.APP_CUES.values() for c in cs if c.id not in shown]
    assert not missing, (dry.lang, missing)
    for cid, c in shown.items():
        assert c["rects"] and c["on_target"], (cid, c)
        for r in c["rects"]:
            assert r[2] > 4 and r[3] > 4, (cid, c)
            assert _inside(r, c["widget_rect"]) and _inside(r, c["window"]), (cid, c)


def test_factor_range_callouts_wait_for_the_typed_range(dry):
    """The range callout shows on the range cell of its own factor, once the range is typed in (not on an empty cell)."""
    shown = {c["id"]: c for c in dry["09_cake"]["callouts"]}
    design = json.loads((TUT / "09_cake" / "design.json").read_text(encoding="utf-8"))
    for i, (f, cid) in enumerate(zip(design["factors"], ("f_sugar", "f_butter", "f_oven", "f_bake"))):
        assert shown[cid]["cells"] == [[i, 4, f"{f['low']:g} \u2013 {f['high']:g}"]], (cid, shown[cid]["cells"])


def test_a_range_counts_as_typed_only_when_it_is_the_scenario_range():
    """The settings cell shows "-1 – 1" as soon as the factor name is typed: that default must not bring the callout."""
    fac = {"name": "BakeTime", "low": 25, "high": 45}
    assert rf.range_typed("25 \u2013 45", fac) and rf.range_typed("25 - 45", fac)
    assert not rf.range_typed("-1 \u2013 1", fac) and not rf.range_typed("", fac) and not rf.range_typed("25", fac)
    assert rf.range_typed("8,5 \u2013 12", {"low": 8.5, "high": 12})   # Turkish decimal comma
    assert rf.range_typed("a, b", {"kind": "categorical", "levels": ["a", "b"]})


def test_chips_keep_clear_of_the_rows_and_headers_of_their_view(dry):
    """The label chip never covers a row or a header of the table it points into (nor its own target), and stays on
    the recorded screen; a table target always finds free space (no fallback placement)."""
    from PySide6.QtCore import QRectF
    for c in dry["09_cake"]["callouts"]:
        chip = QRectF(*c["chip"])
        assert _inside(c["chip"], c["screen"]), c
        if c["view"] is None:
            continue
        assert c["rows"] and c["chip_how"] != "fallback", c
        if c["chip_how"] in ("right_of_rows", "below_rows"):   # free space inside the view stays inside it
            assert _inside(c["chip"], c["viewport"]), c
        for o in c["rows"] + c["heads"] + c["rects"]:
            assert not chip.intersects(QRectF(*o)), (c["id"], c["chip_how"], o)


def test_place_chip_prefers_free_space_beside_the_rows():
    """Known geometry: rows fill the left half of a 1000 x 600 view, a header on top. The chip of row 2 goes right of
    the rows on row 2's line; with the rows over the full width it goes below the last row; with no room anywhere it
    falls back."""
    from PySide6.QtCore import QRect
    screen = QRect(0, 0, 1000, 600)
    rows = [QRect(0, 30 + 30 * i, 500, 30) for i in range(5)]
    heads = [QRect(0, 0, 1000, 30)]
    box, how = rf.place_chip([QRect(200, 90, 100, 30)], rows, heads, screen, 200, 46)
    assert how == "right_of_rows" and box.left() == 518 and box.center().y() == 105
    wide = [QRect(0, 30 + 30 * i, 1000, 30) for i in range(5)]
    box, how = rf.place_chip([QRect(200, 90, 100, 30)], wide, heads, screen, 200, 46)
    assert how == "below_rows" and box.top() == 198 and box.left() == 200
    # free space right of the rows, but the chip would stick out of a 600 px viewport: below the rows instead
    box, how = rf.place_chip([QRect(200, 90, 100, 30)], rows, heads, screen, 200, 46, inside=QRect(0, 30, 600, 570))
    assert how == "below_rows" and box.top() == 198
    full = [QRect(0, 30 + 30 * i, 1000, 30) for i in range(19)]
    box, how = rf.place_chip([QRect(200, 90, 100, 30)], full, heads, screen, 200, 46)
    assert how == "fallback"


def test_centre_callouts_mark_every_centre_run(dry):
    """"Three of the rows are the same middle recipe": the outline covers three distinct worksheet rows, the centre
    runs of design.json (not the first centre row three times)."""
    design = json.loads((TUT / "09_cake" / "design.json").read_text(encoding="utf-8"))
    n = design["design"]["center_points"]
    shown = {c["id"]: c for c in dry["09_cake"]["callouts"]}
    for cid in ("w_same", "w_noise"):
        rows = [cell[0] for cell in shown[cid]["cells"]]
        assert len(rows) == len(set(rows)) == n == 3, (cid, shown[cid]["cells"])


def test_row_callouts_scroll_their_rows_into_view():
    """In the 1080p recording the sheet shows about 16 of its 27 rows, and the centre runs sit at the bottom: the due
    callout scrolls them in (``reveal``) instead of never showing. Known geometry: 30 rows, a 200 px high table."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QTableWidget
    app = QApplication.instance() or QApplication([])
    t = QTableWidget(30, 3)
    t.resize(300, 200)
    t.show()
    app.processEvents()
    assert rf._cells(t, [24, 25, 26], [0]).rects == []            # scrolled out: nothing to outline
    got = rf._cells(t, [24, 25, 26], [0], reveal=True)
    assert len(got.rects) == 3 and len({r.y() for r in got.rects}) == 3
    t.close()


def test_the_fill_holds_while_a_row_callout_needs_other_rows():
    """The fill step types row by row and would scroll the outlined centre rows out again: it waits while a live
    row callout keeps the sheet on rows that do not include its cell, and goes on at once when the cell is in view."""
    import types
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QTableWidget
    app = QApplication.instance() or QApplication([])
    t = QTableWidget(30, 3)
    t.resize(300, 200)
    t.show()
    app.processEvents()
    clock = {"t": 0.0, "ticks": 0}
    st = types.SimpleNamespace(
        now=lambda: clock["t"],
        live_row_callouts=lambda: ["w_same"] if clock["t"] < 2.0 else [],
        reveal_callouts=lambda: rf._cells(t, [24, 25, 26], [0], reveal=True),
        tick=lambda: (clock.__setitem__("t", clock["t"] + 0.5), clock.__setitem__("ticks", clock["ticks"] + 1)))
    rf._hold_for_callouts(st, t, 25, 0)            # the cell is among the revealed rows: no wait
    assert clock["ticks"] == 0
    rf._hold_for_callouts(st, t, 2, 0)             # row 2 cannot share the view with rows 24-26: wait out the callout
    assert clock["ticks"] == 4 and clock["t"] == 2.0
    clock["t"] = 0.0
    rf._hold_for_callouts(st, t, 2, 0, limit=1.0)  # never longer than the limit
    assert clock["t"] == 1.0
    t.close()


def test_r2_callout_shows_the_r2_column_only(dry):
    """The R2 chip carries exactly the R2 column of the fit summary (one value per response), not R2adj, Q2, validity
    or reproducibility, which sit in the same table."""
    d = dry["09_cake"]
    head, rows = d["facts"]["summary_header"], d["facts"]["summary"]
    c = head.index("R2")
    want = rf.cues.LABELS[dry.lang]["r2"].format(r2=" / ".join(r[c] for r in rows))
    got = next(x for x in d["callouts"] if x["id"] == "m_r2")
    assert got["label"] == want and len(rows) == 2, (got["label"], want)
    others = {r[k] for r in rows for k in range(2, 6)} - {r[c] for r in rows}
    assert not any(o in got["label"] for o in others if o), got["label"]
    if got["view"] is not None:   # the summary table is on screen: the outline sits on its R2 column
        assert {cell[1] for cell in got["cells"]} == {got["r2_col"]}, got
    else:                          # otherwise the status bar, which carries R2 of the shown response
        assert got["widget"] == "ElidedLabel", got


def test_callout_labels_carry_the_scenario_numbers(dry):
    shown = {c["id"]: c["label"] for c in dry["09_cake"]["callouts"]}
    assert all("{" not in v and "}" not in v for v in shown.values())
    design = json.loads((TUT / "09_cake" / "design.json").read_text(encoding="utf-8"))
    for f, cid in zip(design["factors"], ("f_sugar", "f_butter", "f_oven", "f_bake")):
        assert f"{f['low']:g}" in shown[cid] and f"{f['high']:g}" in shown[cid], cid
    best = dry["09_cake"]["facts"]["best"]
    for name, cid in (("Sugar", "o_sugar"), ("Butter", "o_butter"), ("OvenTemp", "o_oven"), ("BakeTime", "o_bake")):
        assert best[name][0].replace(",", ".") .rstrip("0").rstrip(".") in shown[cid].replace(",", "."), (cid, shown[cid])
