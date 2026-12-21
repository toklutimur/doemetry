# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""2D motion graphics for the cake explainer video (scenario ``09_cake``), rendered offscreen with QPainter.

    python tutorials/motion_graphics.py --dry-run                 # every scene, every 10th frame, no ffmpeg
    python tutorials/motion_graphics.py --dry-run --lang tr       # the same in Turkish
    python tutorials/motion_graphics.py --still card 9 --out x.png  # one frame of one scene (visual checks)
    python tutorials/motion_graphics.py --render preview.mkv      # silent preview of all scenes (needs ffmpeg)

The narrated video is assembled by ``tutorials/record_footage.py --scenario 09_cake``: the scenes before the
app part, the recorded app, then the recipe card. Scene texts are ``footage_script.EXPLAINER`` (``EXPLAINER_TR`` after ``set_lang("tr")``).

Technique, our choice: QPainter on a QImage (PySide6 and matplotlib are already the app's dependencies; no new
package, no network), 1920x1080 at 30 fps, raw BGRA frames piped to ffmpeg. Colours are the tokens of the app's
default "vivid" theme (``doe_gui.theme``, read only); the maps use the theme's chart colour map. Every number that
is drawn comes from the scenario: the factor ranges from ``design.json``, the bakes from ``data.csv``, the
one-factor-at-a-time tests and the fogged map from the planted truth (``generate.SCENARIOS``), the model maps and
the recipe card from the CLI fit and optimum on that data. Nothing is typed in by hand.

A scene lasts ``LEAD`` + (sentence + ``GAP``) per sentence + ``TAIL`` seconds; animations are keyed to the moment
each sentence starts, so the pictures follow the voice whatever the spoken durations turn out to be.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

TUT = Path(__file__).resolve().parent
ROOT = TUT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from doe.optimize.desirability import Goal, overall_01, total_desirability  # noqa: E402
from doe_gui import theme  # noqa: E402  (colour tokens only: a plain module, no Qt import)


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


gen = _load("tutorial_generate", TUT / "generate.py")
script = _load("footage_script", TUT / "footage_script.py")
cues = _load("tutorial_cues", TUT / "cues.py")

W, H, FPS = 1920, 1080, 30
LEAD = 0.6        # seconds of picture before the first sentence of a scene
TAIL = 0.8        # after the last one (the scene's fade-out lives here)
END_HOLD = 3.0    # the last scene of the video holds this long after its last sentence
GAP = 0.35        # silence between sentences (the recorder's value)
FADE = 0.4
OFAT_LEVELS = 5   # settings tried per knob in the one-at-a-time story (and in "every combination"), our choice
CAKE = TUT / "09_cake"

T = theme.THEMES["vivid"]
CH = theme.CHARTS["vivid"]
GL = theme.GLASS["vivid"]
FONT = theme.UI_FONTS[0]

# ----------------------------------------------------------------------------------------------- language
# Every drawn word lives here, per language ("en" is the default; "tr" is the Turkish video). The numbers never do:
# they come from the scenario (``Facts``) and are only formatted per language (``num``: decimal comma in Turkish).
# Turkish wording follows the README (lezzet = taste, dk = minutes) and the spoken ``footage_script.EXPLAINER_TR``.

LANGS = ("en", "tr")
LABELS = {
    "en": {"Sugar": ("Sugar", "g"), "Butter": ("Butter", "g"), "OvenTemp": ("Oven", "°C"), "BakeTime": ("Bake time", "min")},
    "tr": {"Sugar": ("Şeker", "g"), "Butter": ("Tereyağı", "g"), "OvenTemp": ("Fırın", "°C"), "BakeTime": ("Pişirme", "dk")},
}
TEXT = {
    "en": {
        "hook_title": "What is the best cake recipe?", "synthetic": "Synthetic data · real method",
        "ofat_title": "Changing one thing at a time", "sugar_test": "Sugar test", "oven_test": "Oven test",
        "sub_oven": "oven {v}", "sub_sugar": "sugar {v}", "one_at_a_time": "One at a time",
        "taste_line": "{a}, {b}: taste {t}", "tastiest_cake": "The tastiest cake",
        "legend_taste_lo": "Taste: lower", "legend_taste_hi": "tastier",
        "factors_title": "Four knobs to turn, two things to judge", "taste": "Taste", "height": "Height",
        "taste_sub": "tasting panel score, up to {top}", "height_sub": "measured with a ruler, in cm",
        "design_title": "A designed set of bakes", "axis_sugar": "Sugar →", "axis_oven": "Oven →",
        "axis_butter": "↗ Butter", "every": "Every combination of {n} settings: {every} bakes", "bakes": "{shown} bakes",
        "model_title": "A model learns the pattern", "tastiest": "tastiest", "best_balance": "Best balance",
        "best_line1": "{sugar} sugar · {oven}", "best_line2": "with {butter} butter, {bake}",
        "best_line3": "taste {t} · height {h} cm", "legend_both_lo": "both goals: worse", "legend_both_hi": "better",
        "card_title": "Best cake recipe", "pred_taste": "Predicted taste {t} / {top}",
        "pred_height": "Predicted height {h} cm", "tip": "Bake it once more to confirm",
    },
    "tr": {
        "hook_title": "En iyi kek tarifi nedir?", "synthetic": "Sentetik veri · gerçek yöntem",
        "ofat_title": "Her seferinde tek şeyi değiştirmek", "sugar_test": "Şeker testi", "oven_test": "Fırın testi",
        "sub_oven": "fırın {v}", "sub_sugar": "şeker {v}", "one_at_a_time": "Teker teker",
        "taste_line": "{a}, {b}: lezzet {t}", "tastiest_cake": "En lezzetli kek",
        "legend_taste_lo": "Lezzet: düşük", "legend_taste_hi": "daha lezzetli",
        "factors_title": "Çevrilecek dört düğme, yargılanacak iki şey", "taste": "Lezzet", "height": "Yükseklik",
        "taste_sub": "tadım paneli puanı, en çok {top}", "height_sub": "cetvelle ölçülür, cm",
        "design_title": "Tasarlanmış bir pişirme kümesi", "axis_sugar": "Şeker →", "axis_oven": "Fırın →",
        "axis_butter": "↗ Tereyağı", "every": "{n} ayarın her kombinasyonu: {every} pişirme",
        "bakes": "{shown} pişirme",
        "model_title": "Bir model deseni öğrenir", "tastiest": "en lezzetli", "best_balance": "En iyi denge",
        "best_line1": "{sugar} şeker · {oven}", "best_line2": "{butter} tereyağı, {bake}",
        "best_line3": "lezzet {t} · yükseklik {h} cm", "legend_both_lo": "iki hedef: kötü",
        "legend_both_hi": "daha iyi",
        "card_title": "En iyi kek tarifi", "pred_taste": "Tahmini lezzet {t} / {top}",
        "pred_height": "Tahmini yükseklik {h} cm", "tip": "Doğrulamak için bir kez daha pişirin",
    },
}

BEAT_TEXT = {
    "en": {
        "h_question": "?", "h_tricky": "Tricky answer", "h_best": "Best recipe?", "h_numbers": "Every number…",
        "h_synthetic": "Made up", "h_real": "Real method",
        "o_one": "One thing at a time", "o_usual": "Usual recipe", "o_cool": "Cool oven", "o_sugar": "Only sugar changes",
        "o_sweet": "Sweetest wins", "o_fixed": "Sugar fixed", "o_oven": "Now the oven", "o_pick": "Pick the best",
        "o_thorough": "Thorough?", "o_fog": "Lift the fog", "o_together": "Sugar + heat", "o_browns": "Browns faster",
        "o_best": "Tastiest cake", "o_never": "Never tried!",
        "f_systematic": "Be systematic", "f_four": "{n} knobs", "f_sugar": "", "f_butter": "", "f_oven": "", "f_bake": "",
        "f_range": "Sensible ranges", "f_two": "{n} things to judge", "f_taste": "Taste", "f_panel": "Tasting panel",
        "f_scale": "Score out of {n}", "f_height": "Height", "f_ruler": "Ruler",
        "d_every": "{n} bakes?", "d_hundreds": "Too many!", "d_smart": "A smart set", "d_corners": "Corners",
        "d_sides": "Middle of each side", "d_middle": "Middle recipe", "d_few": "Repeated", "d_count": "{n} cakes",
        "m_results": "{n} results", "m_model": "Model learns", "m_taste": "Taste", "m_height": "Height",
        "m_curves": "Curves", "m_interactions": "Interactions", "m_fog": "Fog is gone", "m_map": "Whole map",
        "m_best": "Best balance", "m_goals": "Both goals", "m_tall": "A tall cake", "m_away": "A little away",
        "m_less": "Less taste", "m_more": "More height", "m_still": "Still tastier",
        "c_card": "Recipe card", "c_balance": "Best balance", "c_taste": "Taste", "c_height": "Height",
        "c_confirm": "Confirm it", "c_enjoy": "Enjoy!",
    },
    "tr": {
        "h_question": "?", "h_tricky": "Zor cevap", "h_best": "En iyi tarif?", "h_numbers": "Her sayı…",
        "h_synthetic": "Uydurma", "h_real": "Gerçek yöntem",
        "o_one": "Teker teker", "o_usual": "Her zamanki tarif", "o_cool": "Serin fırın", "o_sugar": "Yalnız şeker değişir",
        "o_sweet": "En tatlı kazanır", "o_fixed": "Şeker sabit", "o_oven": "Şimdi fırın", "o_pick": "En iyisini seç",
        "o_thorough": "Kapsamlı mı?", "o_fog": "Sisi kaldır", "o_together": "Şeker + ısı", "o_browns": "Daha çabuk kızarır",
        "o_best": "En lezzetli kek", "o_never": "Hiç denenmedi!",
        "f_systematic": "Sistemli olalım", "f_four": "{n} düğme", "f_sugar": "", "f_butter": "", "f_oven": "", "f_bake": "",
        "f_range": "Makul aralıklar", "f_two": "{n} şey yargılanır", "f_taste": "Lezzet", "f_panel": "Tadım paneli",
        "f_scale": "{n} üzerinden", "f_height": "Yükseklik", "f_ruler": "Cetvel",
        "d_every": "{n} pişirme?", "d_hundreds": "Çok fazla!", "d_smart": "Akıllı küme", "d_corners": "Köşeler",
        "d_sides": "Kenar ortaları", "d_middle": "Orta tarif", "d_few": "Tekrarlı", "d_count": "{n} kek",
        "m_results": "{n} sonuç", "m_model": "Model öğrenir", "m_taste": "Lezzet", "m_height": "Yükseklik",
        "m_curves": "Eğriler", "m_interactions": "Etkileşimler", "m_fog": "Sis dağıldı", "m_map": "Bütün harita",
        "m_best": "En iyi denge", "m_goals": "İki hedef", "m_tall": "Yüksek kek", "m_away": "Biraz uzakta",
        "m_less": "Az lezzet", "m_more": "Çok yükseklik", "m_still": "Yine daha lezzetli",
        "c_card": "Tarif kartı", "c_balance": "En iyi denge", "c_taste": "Lezzet", "c_height": "Yükseklik",
        "c_confirm": "Doğrulayın", "c_enjoy": "Afiyet olsun!",
    },
}
LANG = "en"
LABEL = LABELS["en"]


def set_lang(lang: str) -> None:
    """Choose the language of the drawn texts and of the scene sentences (``explainer``)."""
    global LANG, LABEL
    if lang not in LANGS:
        raise ValueError(f"unknown language {lang!r}; known: {', '.join(LANGS)}")
    LANG, LABEL = lang, LABELS[lang]


def tx(key: str, **kw) -> str:
    """The drawn text ``key`` in the current language, with ``kw`` filled in."""
    return TEXT[LANG][key].format(**kw)


def num(v: float, digits: int = 1) -> str:
    """``v`` to ``digits`` decimals; a decimal comma in Turkish."""
    out = f"{v:.{digits}f}"
    return out.replace(".", ",") if LANG == "tr" else out


def explainer() -> dict:
    """The scene sentences of the current language (``footage_script.EXPLAINER`` / ``EXPLAINER_TR``)."""
    return script.EXPLAINER if LANG == "en" else script.EXPLAINER_TR


# ----------------------------------------------------------------------------------------------- scenario facts

@dataclass
class Facts:
    """Everything the scenes draw: the scenario files, the planted truth and the CLI's fit and optimum."""
    factors: list[dict]
    rows: list[dict]
    truth: dict
    goals: dict
    model: dict          # response -> {term name: coded coefficient} of the refined CLI fit
    r2: dict
    best_x: dict         # the CLI optimum (natural units)
    best_y: dict         # its predictions

    def factor(self, name: str) -> dict:
        return next(f for f in self.factors if f["name"] == name)


def load_facts(folder: Path = CAKE) -> Facts:
    import csv
    design = json.loads((folder / "design.json").read_text(encoding="utf-8"))
    with open(folder / "data.csv", newline="", encoding="utf-8") as fh:
        rows = [{k: (v if k == "run_type" else float(v)) for k, v in r.items()} for r in csv.DictReader(fh)]
    goals = json.loads((folder / "optimize.json").read_text(encoding="utf-8"))["goals"]
    with tempfile.TemporaryDirectory(prefix="doe-mg-") as tmp:
        t = Path(tmp)
        gen.cli("fit", "--config", folder / "fit.json", "--data", folder / "data.csv", "--out", t / "model.json")
        gen.cli("optimize", "--model", t / "model.json", "--config", folder / "optimize.json", "--out", t / "result.json")
        model = json.loads((t / "model.json").read_text(encoding="utf-8"))
        res = json.loads((t / "result.json").read_text(encoding="utf-8"))
    coefs = {r: dict(zip(m["term_names"], m["coef"])) for r, m in model["responses"].items()}
    r2 = {r: m["summary"]["R2"] for r, m in model["responses"].items()}
    key = folder.name.split("_", 1)[1]
    return Facts(design["factors"], rows, gen.SCENARIOS[key]["truth"], goals, coefs, r2,
                 dict(res["x_natural"]), dict(res["predicted"]))


def coded(f: dict, v: float) -> float:
    return gen.coded_value(f, v)


def natural(f: dict, c: float) -> float:
    return (f["low"] + f["high"]) / 2 + c * (f["high"] - f["low"]) / 2


def quad_optimum(coefs: dict, factors: list[dict]) -> dict:
    """Stationary point of a coded quadratic (``{"1", "A", "A*B", "A^2"}`` terms): solves grad = 0 exactly."""
    names = [f["name"] for f in factors]
    k = len(names)
    g = np.zeros(k)
    Hm = np.zeros((k, k))
    for term, b in coefs.items():
        if term == "1":
            continue
        toks = term.split("*")
        if len(toks) == 2:
            i, j = names.index(toks[0]), names.index(toks[1])
            Hm[i, j] += b
            Hm[j, i] += b
        elif toks[0].endswith("^2"):
            i = names.index(toks[0][:-2])
            Hm[i, i] += 2 * b
        else:
            g[names.index(toks[0])] += b
    c = np.linalg.solve(Hm, -g)
    return {n: natural(f, ci) for n, f, ci in zip(names, factors, c)}


def taste_truth(f: Facts, x: dict) -> float:
    return gen.truth_value(f.truth["Taste"], f.factors, x)


def ofat(f: Facts) -> dict:
    """The one-factor-at-a-time story on the planted taste: butter and bake time sit at their best values, the usual
    recipe is the middle sugar in the coolest oven (our choice); first ``OFAT_LEVELS`` sugars are baked and the
    tastiest kept, then as many oven temperatures with that sugar."""
    best = quad_optimum(f.truth["Taste"], f.factors)
    held = {"Butter": best["Butter"], "BakeTime": best["BakeTime"]}
    s, o = f.factor("Sugar"), f.factor("OvenTemp")
    start = {"Sugar": natural(s, 0.0), "OvenTemp": o["low"]}

    def taste(sugar, oven):
        return taste_truth(f, {**held, "Sugar": sugar, "OvenTemp": oven})

    sugars = list(np.linspace(s["low"], s["high"], OFAT_LEVELS))
    t1 = [(v, start["OvenTemp"], taste(v, start["OvenTemp"])) for v in sugars]
    pick1 = max(range(len(t1)), key=lambda i: t1[i][2])
    ovens = list(np.linspace(o["low"], o["high"], OFAT_LEVELS))
    t2 = [(t1[pick1][0], v, taste(t1[pick1][0], v)) for v in ovens]
    pick2 = max(range(len(t2)), key=lambda i: t2[i][2])
    end = t2[pick2]
    return {"held": held, "start": start, "sugar_tests": t1, "sugar_pick": pick1, "oven_tests": t2,
            "oven_pick": pick2, "end": {"Sugar": end[0], "OvenTemp": end[1]}, "end_taste": end[2],
            "best": best, "best_taste": taste_truth(f, best)}


def predict(f: Facts, response: str, x: dict) -> float:
    return gen.truth_value(f.model[response], f.factors, x)


def desirability01(f: Facts, x: dict) -> float:
    goals = [Goal.from_dict(r, g) for r, g in f.goals.items()]
    total, _ = total_desirability(goals, {r: predict(f, r, x) for r in f.goals})
    return overall_01(total)


def fmt_x(name: str, v: float) -> str:
    """How a factor value is printed (the README's precision): whole grams and degrees, minutes to 0.1 (a whole
    number of minutes, such as a range end, without the decimal)."""
    if name == "BakeTime" and abs(v - round(v)) > 1e-9:
        return num(v)
    return f"{v:.0f}"


def with_unit(name: str, v: float) -> str:
    return f"{fmt_x(name, v)} {LABEL[name][1]}"


# ----------------------------------------------------------------------------------------------- timeline

@dataclass
class Scene:
    key: str
    sentences: list[str]
    durs: list[float]
    offset: float = 0.0      # start in its segment, on a frame boundary
    tail: float = TAIL

    @property
    def starts(self) -> list[float]:
        out, t = [], LEAD
        for d in self.durs:
            out.append(t)
            t += d + GAP
        return out

    @property
    def speech_end(self) -> float:
        return LEAD + sum(d + GAP for d in self.durs)

    @property
    def duration(self) -> float:
        return self.speech_end + self.tail

    @property
    def frames(self) -> int:
        return int(round(self.duration * FPS))

    def cue_times(self) -> dict[str, float]:
        """Cue id -> scene time at which its picture begins (``cues.py``: keyed to the spoken word, so it follows the
        real audio durations in either language)."""
        table = cues.EXPLAINER_CUES.get(self.key, [])
        return cues.times(table, self.sentences, self.starts, self.durs, LANG)

    def at(self, cue_id: str) -> float:
        return self.cue_times()[cue_id]

    def sp(self, i: int, t: float, a: float = 0.0, b: float = 1.0) -> float:
        """Progress 0..1 of the window [a, b] (fractions) of sentence ``i`` at scene time ``t``."""
        s, d = self.starts[i], self.durs[i]
        return clamp((t - (s + a * d)) / max(1e-6, (b - a) * d))


def timeline(keys, duration_of: Callable[[str], float], last_hold: float | None = None) -> list[Scene]:
    """The scenes ``keys`` of ``footage_script.EXPLAINER`` back to back; ``last_hold`` replaces the last tail."""
    scenes, frame = [], 0
    for i, k in enumerate(keys):
        sents = list(explainer()[k])
        sc = Scene(k, sents, [float(duration_of(s)) for s in sents], frame / FPS)
        if last_hold is not None and i == len(keys) - 1:
            sc.tail = last_hold
        scenes.append(sc)
        frame += sc.frames
    return scenes


def sentence_times(scenes: list[Scene]) -> list[tuple[float, str, float]]:
    """(start in the segment, text, duration) of every sentence: what the narration mix needs."""
    return [(sc.offset + st, s, d) for sc in scenes for st, s, d in zip(sc.starts, sc.sentences, sc.durs)]


# ----------------------------------------------------------------------------------------------- easing

def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else hi if v > hi else v


def ease(v: float) -> float:                 # ease in-out (cubic)
    v = clamp(v)
    return 4 * v ** 3 if v < 0.5 else 1 - (-2 * v + 2) ** 3 / 2


def ease_out(v: float) -> float:
    v = clamp(v)
    return 1 - (1 - v) ** 3


def ease_back(v: float) -> float:            # overshoots a little, then settles
    v = clamp(v)
    c1 = 1.70158
    return 1 + (c1 + 1) * (v - 1) ** 3 + c1 * (v - 1) ** 2


def prog(t: float, a: float, b: float) -> float:
    return clamp((t - a) / max(1e-6, b - a))


# ----------------------------------------------------------------------------------------------- painting

def qc(hexcol: str, alpha: float = 1.0):
    from PySide6.QtGui import QColor
    c = QColor(hexcol)
    c.setAlphaF(clamp(alpha))
    return c


def ensure_app():
    """A Qt application for fonts and painting (an existing one is reused)."""
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        if os.environ.get("QT_QPA_PLATFORM") == "offscreen" and sys.platform == "win32":
            # the offscreen platform has no font database of its own on Windows (as in doe_gui.app.make_app)
            os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"))
        app = QApplication([sys.argv[0]])
    return app


class Canvas:
    """A QPainter on one frame plus a log of what was drawn (texts with their pixel size, marker positions), which
    the tests read: the numbers on screen and where the markers sit are checked against the data."""

    def __init__(self, img, log: list | None = None):
        from PySide6.QtGui import QPainter
        self.img = img
        self.p = QPainter(img)
        self.p.setRenderHint(QPainter.Antialiasing, True)
        self.p.setRenderHint(QPainter.TextAntialiasing, True)
        self.p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        self.log = log if log is not None else []

    def end(self):
        self.p.end()

    def font(self, px: int, bold: bool = False):
        from PySide6.QtGui import QFont
        f = QFont(FONT)
        f.setPixelSize(int(px))
        f.setWeight(QFont.Bold if bold else QFont.Normal)
        return f

    def text(self, x, y, w, h, s: str, px: int, color: str = None, bold: bool = False, align: str = "center",
             alpha: float = 1.0, main: bool = True) -> None:
        """Text in the box; shrinks (never below 24 px) if it would not fit, and logs the size it was drawn at."""
        from PySide6.QtCore import QRectF, Qt
        from PySide6.QtGui import QFontMetricsF
        if alpha <= 0.01:
            return
        while px > 24:
            fm = QFontMetricsF(self.font(px, bold))
            if fm.horizontalAdvance(s) <= w and fm.height() <= h + 2:
                break
            px -= 1
        fm = QFontMetricsF(self.font(px, bold))
        flags = {"center": Qt.AlignCenter, "left": Qt.AlignLeft | Qt.AlignVCenter,
                 "right": Qt.AlignRight | Qt.AlignVCenter}[align]
        self.p.setFont(self.font(px, bold))
        self.p.setPen(qc(color or T["fg_strong"], alpha))
        self.p.drawText(QRectF(x, y, w, h), int(flags), s)
        self.log.append({"text": s, "px": px, "main": main, "fits": fm.horizontalAdvance(s) <= w + 0.5,
                         "box": (x, y, w, h)})

    def mark(self, name: str, x: float, y: float) -> None:
        self.log.append({"mark": name, "x": x, "y": y})

    def card(self, x, y, w, h, alpha: float = 1.0, radius: float = 26, fill: str = None) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QPen
        p = self.p
        p.setPen(QPen(qc(T["card_shadow"], 0.0), 0))
        for i, a in ((14, 0.10), (8, 0.12), (3, 0.14)):
            p.setBrush(qc(T["panel_shadow"], a * alpha))
            p.drawRoundedRect(QRectF(x - i * 0.3, y + i * 0.6, w + i * 0.6, h + i * 0.4), radius + i, radius + i)
        p.setBrush(qc(fill or T["card"], 0.96 * alpha))
        p.setPen(QPen(qc(T["card_border"], alpha), 2))
        p.drawRoundedRect(QRectF(x, y, w, h), radius, radius)

    def star(self, cx, cy, r, fill: str, alpha: float = 1.0, edge: str | None = None, edge_w: float = 3) -> None:
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QPen, QPolygonF
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append(QPointF(cx + rr * math.cos(a), cy + rr * math.sin(a)))
        self.p.setBrush(qc(fill, alpha))
        self.p.setPen(QPen(qc(edge, alpha), edge_w) if edge else QPen(qc(fill, 0.0), 0))
        self.p.drawPolygon(QPolygonF(pts))


def background():
    """The vivid theme's glass wash with its glows (drawn once, reused by every frame)."""
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QBrush, QImage, QLinearGradient, QPainter, QRadialGradient
    img = QImage(W, H, QImage.Format_RGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    g = QLinearGradient(0, 0, W, H)
    for pos, col in GL["wash"]:
        g.setColorAt(pos, qc(col))
    p.fillRect(img.rect(), QBrush(g))
    for gx, gy, r, col, a in GL["glows"]:
        rg = QRadialGradient(QPointF(gx * W, gy * H), r * W)
        rg.setColorAt(0.0, qc(col, a * 0.55))
        rg.setColorAt(1.0, qc(col, 0.0))
        p.fillRect(img.rect(), QBrush(rg))
    p.fillRect(img.rect(), qc("#ffffff", 0.35))   # lighter: the scenes sit on it as on the app's page panel
    p.setPen(Qt.NoPen)
    p.end()
    return img


# ---- small illustrations (all colours are theme tokens)

def draw_cake(c: Canvas, cx: float, base: float, w: float, alpha: float = 1.0, candle: float = 0.0, t: float = 0.0,
              rise: float = 1.0) -> None:
    """A two-layer sponge with cream and berries; ``rise`` scales the height (the height ruler uses it)."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QPainterPath, QPen
    p = c.p
    h = w * 0.52 * rise
    x0 = cx - w / 2
    p.setPen(QPen(qc(T["border"], alpha), 0))
    p.setBrush(qc(T["card"], alpha))                       # plate
    p.drawEllipse(QRectF(cx - w * 0.62, base - w * 0.06, w * 1.24, w * 0.14))
    p.setPen(QPen(qc(T["yellow"], 0.55 * alpha), max(1.5, w * 0.006)))
    layers = [(T["heat_3"], 0.42), (T["heat_4"], 0.12), (T["heat_3"], 0.42)]
    y = base
    for col, frac in layers:
        hh = h * 0.82 * frac
        p.setBrush(qc(col, alpha))
        p.drawRoundedRect(QRectF(x0, y - hh, w, hh), w * 0.03, w * 0.03)
        y -= hh
    top = y
    path = QPainterPath()                                   # cream with drips
    ct = top - h * 0.16
    path.moveTo(x0 - w * 0.02, ct + h * 0.06)
    path.quadTo(cx, ct - h * 0.08, x0 + w * 1.02, ct + h * 0.06)
    n = 7
    for i in range(n, -1, -1):
        xx = x0 + w * 1.02 - (w * 1.04) * (n - i) / n
        dy = h * (0.20 + 0.12 * ((i * 37) % 5) / 4)
        path.lineTo(xx, top + dy * (0.6 + 0.4 * (i % 2)))
    path.closeSubpath()
    p.setBrush(qc(T["card"], alpha))
    p.setPen(QPen(qc(T["border"], alpha), max(1.5, w * 0.004)))
    p.drawPath(path)
    p.setPen(QPen(qc(T["pink"], 0.0), 0))
    for i in range(5):                                      # berries
        bx = x0 + w * (0.18 + 0.16 * i)
        p.setBrush(qc(T["pink"], alpha))
        p.drawEllipse(QPointF(bx, ct - h * 0.02), w * 0.035, w * 0.035)
    if candle > 0:
        cw, chh = w * 0.045, w * 0.22 * candle
        p.setBrush(qc(T["violet"], alpha))
        p.drawRoundedRect(QRectF(cx - cw / 2, ct - h * 0.04 - chh, cw, chh), cw * 0.3, cw * 0.3)
        fl = 1.0 + 0.12 * math.sin(t * 13) + 0.06 * math.sin(t * 29)
        fy = ct - h * 0.04 - chh - w * 0.05 * fl
        p.setBrush(qc(T["heat_3"], alpha * candle))
        p.drawEllipse(QPointF(cx, fy), w * 0.028, w * 0.05 * fl)
        p.setBrush(qc(T["orange"], alpha * candle))
        p.drawEllipse(QPointF(cx, fy + w * 0.012), w * 0.014, w * 0.028 * fl)


def draw_icon(c: Canvas, name: str, cx: float, cy: float, s: float, alpha: float = 1.0, t: float = 0.0) -> None:
    """Sugar bowl, butter block, thermometer, clock (``s`` = size in px)."""
    from PySide6.QtCore import QPointF, QRectF, Qt
    from PySide6.QtGui import QPen
    p = c.p
    pen = QPen(qc(T["fg"], alpha), max(2.0, s * 0.045))
    pen.setCapStyle(Qt.RoundCap)
    if name == "Sugar":
        p.setPen(QPen(qc(T["border"], alpha), 2))
        p.setBrush(qc(T["card"], alpha))
        for i, (dx, dy) in enumerate(((-0.18, -0.12), (0.05, -0.2), (0.2, -0.08), (-0.05, -0.02))):
            p.drawRoundedRect(QRectF(cx + dx * s - s * 0.1, cy + dy * s - s * 0.1, s * 0.2, s * 0.2), 3, 3)
        p.setPen(pen)
        p.setBrush(qc(T["violet"], alpha))
        p.drawChord(QRectF(cx - s * 0.42, cy - s * 0.3, s * 0.84, s * 0.7), 180 * 16, 180 * 16)
    elif name == "Butter":
        p.setPen(pen)
        p.setBrush(qc(T["heat_2"], alpha))
        p.drawRoundedRect(QRectF(cx - s * 0.4, cy - s * 0.16, s * 0.8, s * 0.36), s * 0.05, s * 0.05)
        p.setBrush(qc(T["cyan"], alpha))
        p.drawRoundedRect(QRectF(cx - s * 0.4, cy + s * 0.02, s * 0.8, s * 0.18), s * 0.04, s * 0.04)
    elif name == "OvenTemp":
        lvl = 0.55 + 0.15 * math.sin(t * 1.7)
        p.setPen(pen)
        p.setBrush(qc(T["card"], alpha))
        p.drawRoundedRect(QRectF(cx - s * 0.08, cy - s * 0.42, s * 0.16, s * 0.62), s * 0.08, s * 0.08)
        p.setBrush(qc(T["orange"], alpha))
        p.drawEllipse(QPointF(cx, cy + s * 0.27), s * 0.15, s * 0.15)
        p.setPen(QPen(qc(T["orange"], alpha), s * 0.07, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(cx, cy + s * 0.2), QPointF(cx, cy + s * 0.2 - s * 0.55 * lvl))
    elif name == "BakeTime":
        p.setPen(pen)
        p.setBrush(qc(T["card"], alpha))
        p.drawEllipse(QPointF(cx, cy), s * 0.38, s * 0.38)
        a = t * 1.2
        p.drawLine(QPointF(cx, cy), QPointF(cx + s * 0.26 * math.sin(a), cy - s * 0.26 * math.cos(a)))
        p.setPen(QPen(qc(T["pink"], alpha), max(2.0, s * 0.04), Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(cx, cy), QPointF(cx + s * 0.18 * math.sin(a / 12), cy - s * 0.18 * math.cos(a / 12)))


def mini_cake(c: Canvas, cx: float, cy: float, s: float, alpha: float = 1.0) -> None:
    """A tiny cake glyph for a design point (``s`` = width)."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QPen
    p = c.p
    p.setPen(QPen(qc(T["fg"], 0.55 * alpha), 1.5))
    p.setBrush(qc(T["heat_3"], alpha))
    p.drawRoundedRect(QRectF(cx - s / 2, cy - s * 0.18, s, s * 0.42), s * 0.08, s * 0.08)
    p.setBrush(qc(T["card"], alpha))
    p.drawRoundedRect(QRectF(cx - s * 0.54, cy - s * 0.34, s * 1.08, s * 0.2), s * 0.08, s * 0.08)
    p.setPen(QPen(qc(T["pink"], 0.0), 0))
    p.setBrush(qc(T["pink"], alpha))
    p.drawEllipse(QPointF(cx, cy - s * 0.4), s * 0.09, s * 0.09)


# ---- maps

def _cmap_lut():
    from matplotlib import colormaps
    return (np.asarray(colormaps[CH["cmap"]](np.linspace(0, 1, 256)))[:, :3] * 255).astype(np.uint8)


class MapView:
    """A banded colour map of ``fn(x, y)`` over two factors' ranges, drawn into ``rect`` (x, y, w, h).
    ``to_screen`` is the one mapping from natural units to pixels (x right, y up)."""

    BANDS = 12

    def __init__(self, fx: dict, fy: dict, rect, fn, n: int = 240):
        self.fx, self.fy, self.rect = fx, fy, rect
        xs = np.linspace(fx["low"], fx["high"], n)
        ys = np.linspace(fy["high"], fy["low"], n)        # first row = top of the map
        self.z = np.array([[fn(x, y) for x in xs] for y in ys])
        self.lo, self.hi = float(self.z.min()), float(self.z.max())
        self._img = None

    def to_screen(self, xv: float, yv: float) -> tuple[float, float]:
        x, y, w, h = self.rect
        return (x + (xv - self.fx["low"]) / (self.fx["high"] - self.fx["low"]) * w,
                y + h - (yv - self.fy["low"]) / (self.fy["high"] - self.fy["low"]) * h)

    def image(self):
        from PySide6.QtGui import QImage
        if self._img is None:
            u = (self.z - self.lo) / max(1e-12, self.hi - self.lo)
            band = np.minimum((u * self.BANDS).astype(int), self.BANDS - 1)
            lut = _cmap_lut()
            idx = ((band + 0.5) / self.BANDS * 255).astype(int)
            rgb = lut[idx].astype(np.float32)
            edge = np.zeros(band.shape, bool)                  # contour lines where the band changes
            edge[:, :-1] |= band[:, :-1] != band[:, 1:]
            edge[:-1, :] |= band[:-1, :] != band[1:, :]
            line = np.array([int(CH["contour_line"][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
            rgb[edge] = rgb[edge] * 0.45 + line * 0.55
            hh, ww = band.shape
            bgra = np.empty((hh, ww, 4), np.uint8)
            bgra[..., 0], bgra[..., 1], bgra[..., 2] = rgb[..., 2], rgb[..., 1], rgb[..., 0]
            bgra[..., 3] = 255
            self._buf = np.ascontiguousarray(bgra)
            self._img = QImage(self._buf.data, ww, hh, 4 * ww, QImage.Format_RGB32).copy()
        return self._img

    def draw(self, c: Canvas, alpha: float = 1.0, ticks: bool = True, px: int = 32, titles: bool = True) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QPen
        x, y, w, h = self.rect
        p = c.p
        p.setOpacity(clamp(alpha))
        p.drawImage(QRectF(x, y, w, h), self.image())
        p.setOpacity(1.0)
        p.setBrush(qc(T["card"], 0.0))
        p.setPen(QPen(qc(T["fg"], 0.6 * alpha), 2))
        p.drawRect(QRectF(x, y, w, h))
        if not ticks:
            return
        for v in (self.fx["low"], (self.fx["low"] + self.fx["high"]) / 2, self.fx["high"]):
            sx, _ = self.to_screen(v, self.fy["low"])
            c.text(sx - 60, y + h + 10, 120, 40, fmt_x(self.fx["name"], v), px, T["fg"], main=False, alpha=alpha)
        for v in (self.fy["low"], (self.fy["low"] + self.fy["high"]) / 2, self.fy["high"]):
            _, sy = self.to_screen(self.fx["low"], v)
            c.text(x - 104, sy - 20 - (10 if v == self.fy["low"] else 0), 88, 40, fmt_x(self.fy["name"], v), px, T["fg"], align="right", main=False,
                   alpha=alpha)
        if titles:
            n, u = LABEL[self.fx["name"]]
            c.text(x, y + h + 44, w, 48, f"{n} ({u}) →", 36, T["fg_strong"], bold=True, alpha=alpha)
            n, u = LABEL[self.fy["name"]]
            p.save()
            from PySide6.QtCore import QPointF
            p.translate(QPointF(x - 150, y + h / 2))
            p.rotate(-90)
            c.text(-w / 2, -24, w, 48, f"{n} ({u}) →", 36, T["fg_strong"], bold=True, alpha=alpha)
            p.restore()


def fog(c: Canvas, rect, alpha: float, holes: list[tuple[float, float, float]]) -> None:
    """A light fog over a map with clear holes (x, y, radius) where a cake was actually baked."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QImage, QPainter, QRadialGradient, QBrush
    if alpha <= 0.002:
        return
    x, y, w, h = rect
    layer = QImage(int(w), int(h), QImage.Format_ARGB32_Premultiplied)
    layer.fill(qc(T["bg"], 0.0))
    q = QPainter(layer)
    q.setRenderHint(QPainter.Antialiasing, True)
    q.fillRect(layer.rect(), qc(T["bg"], 0.96 * alpha))
    q.setPen(qc(T["bg"], 0.0))
    for i in range(7):                                   # drifting cloud texture
        q.setBrush(qc(T["border"], 0.35 * alpha))
        q.drawEllipse(QPointF((i * 157) % w, (i * 233) % h), w * 0.22, h * 0.12)
    q.setCompositionMode(QPainter.CompositionMode_DestinationOut)
    for hx, hy, r in holes:
        g = QRadialGradient(QPointF(hx - x, hy - y), r)
        g.setColorAt(0.0, qc("#000000", 1.0))
        g.setColorAt(0.7, qc("#000000", 1.0))
        g.setColorAt(1.0, qc("#000000", 0.0))
        q.setBrush(QBrush(g))
        q.drawEllipse(QPointF(hx - x, hy - y), r, r)
    q.end()
    c.p.drawImage(QRectF(x, y, w, h), layer)


def title(c: Canvas, s: str, t: float, alpha: float = 1.0) -> None:
    a = ease_out(prog(t, 0.05, 0.6)) * alpha
    c.text(100, 52 + 20 * (1 - a), W - 200, 90, s, 60, T["fg_strong"], bold=True, alpha=a)


def pill(c: Canvas, cx: float, y: float, s: str, px: int, alpha: float, fill: str = None, fg: str = None) -> None:
    from PySide6.QtCore import QRectF
    from PySide6.QtGui import QFontMetricsF, QPen
    if alpha <= 0.01:
        return
    w = QFontMetricsF(c.font(px, True)).horizontalAdvance(s) + 2 * px
    h = px * 1.8
    c.p.setPen(QPen(qc(T["card"], 0.0), 0))
    c.p.setBrush(qc(fill or T["solid"], alpha))
    c.p.drawRoundedRect(QRectF(cx - w / 2, y, w, h), h / 2, h / 2)
    c.text(cx - w / 2, y, w, h, s, px, fg or T["solid_fg"], bold=True, alpha=alpha)


# ----------------------------------------------------------------------------------------------- narration beats
# One picture per cue of ``cues.EXPLAINER_CUES``: it pops in at the spoken word (``Scene.at``), stays a moment, leaves.
# kind: "chip" a card with a coloured dot, "word" big letters dropping in one by one, "count" a chip whose number counts
# up to the scenario's value, "frame" a pulsing outline round a part of the scene. ``pos`` is a centre (x, y) for chips
# and words, (x, y, w, h) for frames, None = the next free slot of the scene (``SLOTS``).

BEAT_LIFE = 2.6
BEATS = {
    "hook": {
        "h_question": ("word", "pink", (230, 600)), "h_tricky": ("chip", "violet", (1560, 250)),
        "h_best": ("chip", "orange", (640, 250)), "h_numbers": ("chip", "cyan", (560, 235)),
        "h_synthetic": ("chip", "pink", (1360, 235)), "h_real": ("chip", "primary", (960, 330)),
    },
    "ofat": {
        "o_one": ("chip", "violet", (650, 235)), "o_usual": ("chip", "orange", (800, 800)),
        "o_cool": ("chip", "cyan", (440, 800)), "o_sugar": ("chip", "pink", None), "o_sweet": ("chip", "orange", None),
        "o_fixed": ("chip", "pink", None), "o_oven": ("chip", "orange", None), "o_pick": ("chip", "primary", None),
        "o_thorough": ("chip", "cyan", None), "o_fog": ("chip", "violet", (650, 540)), "o_together": ("chip", "pink", None),
        "o_browns": ("chip", "orange", None), "o_best": ("chip", "primary", (475, 420)), "o_never": ("chip", "pink", (475, 250)),
    },
    "factors": {
        "f_systematic": ("chip", "violet", (960, 596)), "f_four": ("count", "primary", (1600, 596)),
        "f_sugar": ("frame", "pink", "card0"), "f_butter": ("frame", "orange", "card1"),
        "f_oven": ("frame", "violet", "card2"), "f_bake": ("frame", "cyan", "card3"),
        "f_range": ("chip", "primary", (960, 596)),
        "f_two": ("count", "primary", (960, 596)), "f_taste": ("frame", "pink", "taste"),
        "f_panel": ("chip", "orange", (330, 960)), "f_scale": ("count", "violet", (800, 960)),
        "f_height": ("frame", "cyan", "height"), "f_ruler": ("chip", "cyan", (1250, 800)),
    },
    "design": {
        "d_every": ("count", "violet", (380, 255)), "d_hundreds": ("chip", "pink", (1540, 255)),
        "d_smart": ("chip", "primary", (960, 255)), "d_corners": ("chip", "pink", (380, 255)),
        "d_sides": ("chip", "orange", (960, 255)), "d_middle": ("chip", "cyan", (1540, 215)),
        "d_few": ("chip", "violet", (1540, 310)), "d_count": ("count", "primary", (960, 255)),
    },
    "model": {
        "m_results": ("count", "primary", (650, 560)), "m_model": ("chip", "violet", (650, 650)),
        "m_taste": ("chip", "pink", (1280, 190)), "m_height": ("chip", "cyan", (1660, 190)),
        "m_curves": ("chip", "orange", (1280, 600)), "m_interactions": ("chip", "pink", (1660, 600)),
        "m_fog": ("chip", "violet", (650, 540)), "m_map": ("chip", "primary", (650, 640)),
        "m_best": ("chip", "orange", (650, 250)), "m_goals": ("chip", "primary", (1470, 590)),
        "m_tall": ("chip", "cyan", (900, 250)), "m_away": ("chip", "violet", (900, 250)),
        "m_less": ("chip", "pink", (1280, 590)), "m_more": ("chip", "cyan", (1660, 590)),
        "m_still": ("chip", "orange", (900, 250)),
    },
    "card": {
        "c_card": ("chip", "violet", (290, 200)), "c_balance": ("chip", "orange", (290, 290)),
        "c_taste": ("chip", "pink", (290, 380)), "c_height": ("chip", "cyan", (290, 470)),
        "c_confirm": ("chip", "primary", (290, 470)), "c_enjoy": ("chip", "pink", (290, 380)),
    },
}
SLOTS = {"ofat": [(1330, 902), (1700, 902)]}
FRAMES = {   # the parts of a scene a "frame" beat outlines
    "factors": {"card0": (92, 182, 416, 396), "card1": (532, 182, 416, 396), "card2": (972, 182, 416, 396),
                "card3": (1412, 182, 416, 396), "taste": (92, 612, 856, 386), "height": (972, 612, 856, 386)},
}


def beat_n(f: Facts, cue_id: str) -> int | None:
    """The scenario number a counting beat shows (never typed in: it comes from the files)."""
    return {"f_four": len(f.factors), "f_two": len(f.goals), "f_scale": int(float(f.goals["Taste"]["target"])),
            "d_every": OFAT_LEVELS ** len(f.factors), "d_count": len(f.rows), "m_results": len(f.rows)}.get(cue_id)


def beat_slots(sc: Scene) -> dict[str, tuple[float, float]]:
    """Centres of the chips that have no fixed place: round-robin over the scene's free slots, in cue order."""
    spec, slots, out, k = BEATS.get(sc.key, {}), SLOTS.get(sc.key, []), {}, 0
    ct = sc.cue_times()
    for cid in sorted(spec, key=lambda i: ct[i]):
        if spec[cid][2] is None:
            out[cid] = slots[k % len(slots)]
            k += 1
    return out


def beat_box(c: Canvas, text: str, px: int, kind: str) -> tuple[float, float]:
    from PySide6.QtGui import QFontMetricsF
    if kind == "word":
        px = 150
    fm = QFontMetricsF(c.font(px, True))
    return fm.horizontalAdvance(text) + (px * 2.6 if kind != "word" else px * 0.2), (px * 1.8 if kind != "word" else px * 1.3)


def draw_beats(c: Canvas, r: "Renderer", sc: Scene, t: float) -> None:
    """Every beat of ``sc`` alive at time ``t``: pop in (with a ring), hold, shrink out."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QPen
    spec = BEATS.get(sc.key, {})
    if not spec:
        return
    ct, slots = sc.cue_times(), beat_slots(sc)
    for cid, (kind, col, pos) in spec.items():
        age = t - ct[cid]
        if age < 0 or age > BEAT_LIFE:
            continue
        pin, pout = ease_back(prog(age, 0.0, 0.38)), 1 - ease(prog(age, BEAT_LIFE - 0.4, BEAT_LIFE))
        a = clamp(pin * 1.2) * pout
        colour = T[col]
        n = beat_n(r.f, cid)
        if kind == "frame":
            x, y, w, h = FRAMES[sc.key][pos]
            pulse = 1 + 0.015 * math.sin(age * 9)
            grow = 14 * (1 - ease_out(prog(age, 0, 0.3))) + 3 * math.sin(age * 9)
            c.p.setBrush(qc(colour, 0.0))
            c.p.setPen(QPen(qc(colour, a), 9))
            c.p.drawRoundedRect(QRectF(x - grow, y - grow, w + 2 * grow, h + 2 * grow), 30, 30)
            c.log.append({"beat": cid, "box": (x, y, w, h)})
            continue
        label = BEAT_TEXT[LANG][cid]
        shown = label.format(n=n) if n is not None else label
        if kind == "count":
            shown = label.format(n=round(n * ease_out(prog(age, 0.0, 1.1))))
        full = label.format(n=n) if n is not None else label
        px = 150 if kind == "word" else 42
        bw, bh = beat_box(c, full, 38, kind)
        x, y = pos if pos is not None and not isinstance(pos, str) else slots[cid]
        x = clamp(x, 40 + bw / 2, W - 40 - bw / 2)
        scale = max(0.01, pin) * (1 + 0.04 * math.sin(age * 8) * (1 - prog(age, 0, 1)))
        p = c.p
        p.save()
        p.translate(QPointF(x, y))
        p.scale(scale, scale)
        p.rotate(-3 * (1 - ease_out(prog(age, 0, 0.5))))
        p.translate(QPointF(-x, -y))
        if kind == "word":
            from PySide6.QtCore import Qt
            p.setFont(c.font(px, True))
            from PySide6.QtGui import QFontMetricsF
            fm = QFontMetricsF(c.font(px, True))
            cx0 = x - fm.horizontalAdvance(shown) / 2
            for i, ch in enumerate(shown):
                drop = ease_back(prog(age, 0.06 * i, 0.06 * i + 0.4))
                p.setPen(qc(colour, a * clamp(drop * 2)))
                p.drawText(QPointF(cx0, y + px * 0.35 + 60 * (1 - drop)), ch)
                cx0 += fm.horizontalAdvance(ch)
        else:
            ring = prog(age, 0.0, 0.5)
            if ring < 1:
                p.setBrush(qc(colour, 0.0))
                p.setPen(QPen(qc(colour, 0.6 * (1 - ring) * pout), 5))
                p.drawEllipse(QPointF(x, y), bw / 2 * (0.6 + 0.9 * ring), bh / 2 * (0.6 + 0.9 * ring))
            c.card(x - bw / 2, y - bh / 2, bw, bh, a, radius=bh / 2)
            p.setBrush(qc(colour, a))
            p.setPen(QPen(qc(colour, 0.0), 0))
            p.drawEllipse(QPointF(x - bw / 2 + bh * 0.5, y), bh * 0.17, bh * 0.17)
            c.text(x - bw / 2 + bh * 0.8, y - bh / 2, bw - bh * 1.1, bh, shown, 38, T["fg_strong"], bold=True,
                   align="left", alpha=a)
        p.restore()
        c.log.append({"beat": cid, "box": (x - bw / 2, y - bh / 2, bw, bh), "label": shown, "n": n})


def ambient(c: Canvas, t: float) -> None:
    """Soft drifting dots behind every scene, so no frame is ever still."""
    from PySide6.QtCore import QPointF
    c.p.setPen(qc(T["card"], 0.0))
    for i, col in enumerate(("primary", "pink", "orange", "cyan", "violet", "yellow") * 3):
        x = (W * ((i * 0.137 + 0.05 * t * (1 + i % 3) * 0.2) % 1.0))
        y = H * (0.15 + 0.75 * ((i * 0.311) % 1.0)) + 40 * math.sin(t * 0.8 + i)
        c.p.setBrush(qc(T[col], 0.10))
        c.p.drawEllipse(QPointF(x, y), 26 + 14 * (i % 3), 26 + 14 * (i % 3))


def wipe(c: Canvas, t: float) -> None:
    """A coloured band sweeping across as a scene starts: a transition instead of a bare fade."""
    k = prog(t, 0.0, 0.55)
    if k >= 1:
        return
    x = -700 + (W + 1400) * ease(k)
    for i, col in enumerate(("primary", "pink", "orange")):
        c.p.fillRect(int(x - 80 * i), 0, 120, H, qc(T[col], 0.85 * (1 - k)))


# ----------------------------------------------------------------------------------------------- scenes

class Renderer:
    """Draws any frame of the explainer from the facts; maps are computed once."""

    def __init__(self, facts: Facts):
        ensure_app()
        self.f = facts
        self.bg = background()
        self.o = ofat(facts)
        s, o = facts.factor("Sugar"), facts.factor("OvenTemp")
        held = self.o["held"]
        self.ofat_map = MapView(s, o, (300, 190, 700, 700),
                                lambda a, b: taste_truth(facts, {**held, "Sugar": a, "OvenTemp": b}))
        bx = facts.best_x
        slice_x = lambda a, b: {**bx, "Sugar": a, "OvenTemp": b}   # noqa: E731
        self.model_map = MapView(s, o, (300, 190, 700, 700), lambda a, b: desirability01(facts, slice_x(a, b)))
        self.taste_map = MapView(s, o, (1130, 240, 300, 300), lambda a, b: predict(facts, "Taste", slice_x(a, b)), 120)
        self.height_map = MapView(s, o, (1510, 240, 300, 300), lambda a, b: predict(facts, "Height", slice_x(a, b)),
                                  120)

    def frame(self, sc: Scene, t: float, log: list | None = None):
        from PySide6.QtGui import QImage
        img = self.bg.copy()
        c = Canvas(img, log)
        ambient(c, t)
        getattr(self, f"scene_{sc.key}")(c, sc, t)
        draw_beats(c, self, sc, t)
        fade = min(ease(prog(t, 0.0, FADE)), 1.0 if sc.key == "card" else ease(prog(sc.duration - t, 0.0, FADE)))
        if fade < 1.0:
            c.p.setOpacity(1.0 - fade)
            c.p.drawImage(0, 0, self.bg)
            c.p.setOpacity(1.0)
        wipe(c, t)
        bar = clamp(t / sc.speech_end)                       # the scene's progress line: never a still screen
        c.p.fillRect(0, H - 14, W, 14, qc(T["border"], 0.9))
        c.p.fillRect(0, H - 14, int(W * bar), 14, qc(T["primary"]))
        c.end()
        assert img.format() == QImage.Format_RGB32 and img.bytesPerLine() == 4 * W
        return img

    # -- 1. hook
    def scene_hook(self, c: Canvas, sc: Scene, t: float) -> None:
        title(c, tx("hook_title"), t)
        grow = ease_back(prog(t, 0.3, 1.4))
        if grow > 0:
            draw_cake(c, 960, 800, 500 * grow, candle=ease_out(prog(t, 1.2, 2.0)), t=t)
        for i, name in enumerate(LABEL):   # the four knobs float beside the cake, never over it
            appear = ease_back(prog(t, 1.4 + 0.25 * i, 2.2 + 0.25 * i))
            x = (420 if i % 2 == 0 else 1500) + 18 * math.sin(t * 0.9 + i)
            y = (430 if i < 2 else 760) + 16 * math.sin(t * 1.3 + 2 * i)
            c.p.setPen(qc(T["border"], 0.0))
            c.p.setBrush(qc(T["card"], 0.95 * appear))
            from PySide6.QtCore import QPointF
            c.p.drawEllipse(QPointF(x, y), 70 * appear, 70 * appear)
            draw_icon(c, name, x, y, 96 * appear, appear, t)
        b = ease_out(sc.sp(1, t, 0.0, 0.25))
        pill(c, 960, 935 + 30 * (1 - b), tx("synthetic"), 40, b)

    # -- 2. one factor at a time
    def scene_ofat(self, c: Canvas, sc: Scene, t: float) -> None:
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QPen
        title(c, tx("ofat_title"), t)
        m, o = self.ofat_map, self.o
        m.draw(c, ease_out(prog(t, 0.2, 0.8)))
        p1 = [m.to_screen(sg, ov) for sg, ov, _ in o["sugar_tests"]]
        p2 = [m.to_screen(sg, ov) for sg, ov, _ in o["oven_tests"]]
        n = len(p1)
        lift = ease(sc.sp(2, t, 0.18, 0.42))
        # which tests are done: sentence 0 bakes the sugars, sentence 1 the ovens
        done1 = [sc.sp(0, t, 0.30 + 0.11 * i, 0.36 + 0.11 * i) for i in range(n)]
        done2 = [sc.sp(1, t, 0.12 + 0.13 * i, 0.18 + 0.13 * i) for i in range(n)]
        holes = [(x, y, 64 * ease_out(d)) for (x, y), d in zip(p1 + p2, done1 + done2) if d > 0]
        fog(c, m.rect, 1.0 - lift, holes)
        # the path: start -> along sugar -> pick -> along the oven
        pen = QPen(qc(T["orange"]), 6)
        c.p.setPen(pen)
        sx0, sy0 = m.to_screen(o["start"]["Sugar"], o["start"]["OvenTemp"])
        k1 = sum(done1)
        if k1 > 0:   # the line grows from the first sugar tried to the last one tried so far
            xs = [x for x, _ in p1]
            c.p.drawLine(QPointF(xs[0], sy0), QPointF(xs[0] + (xs[-1] - xs[0]) * clamp(k1 / (n - 1)), sy0))
        k2 = sum(done2)
        if k2 > 0:
            pk = p1[o["sugar_pick"]]
            ys = [y for _, y in p2]
            c.p.drawLine(QPointF(pk[0], ys[0]), QPointF(pk[0], ys[0] + (ys[-1] - ys[0]) * clamp(k2 / (n - 1))))
        for (x, y), d in zip(p1 + p2, done1 + done2):
            if d > 0:
                c.p.setPen(QPen(qc(T["fg_strong"]), 3))
                c.p.setBrush(qc(T["card"]))
                c.p.drawEllipse(QPointF(x, y), 13 * ease_back(d), 13 * ease_back(d))
        st = ease_out(sc.sp(0, t, 0.08, 0.2))
        if st > 0:
            c.p.setPen(QPen(qc(T["card"], st), 4))
            c.p.setBrush(qc(T["cyan"], st))
            c.p.drawEllipse(QPointF(sx0, sy0), 20, 20)
            c.mark("start", sx0, sy0)
        pick = ease_back(sc.sp(1, t, 0.82, 0.95))
        ex, ey = m.to_screen(o["end"]["Sugar"], o["end"]["OvenTemp"])
        if pick > 0:
            c.p.setPen(QPen(qc(T["orange"]), 7))
            c.p.setBrush(qc(T["card"], 0.0))
            c.p.drawEllipse(QPointF(ex, ey), 30 * pick, 30 * pick)
            c.mark("ofat_end", ex, ey)
        star = ease_back(sc.sp(2, t, 0.45, 0.6))
        bx, by = m.to_screen(o["best"]["Sugar"], o["best"]["OvenTemp"])
        if star > 0:
            pulse = 1 + 0.08 * math.sin(t * 5)
            c.star(bx, by, 36 * star * pulse, CH["star"], edge=CH["marker_edge"])
            c.mark("truth_best", bx, by)
        # right panel: the two series of test bakes, then the comparison
        self._tests(c, 1080, 190, tx("sugar_test"), tx("sub_oven", v=with_unit('OvenTemp', o['start']['OvenTemp'])),
                    o["sugar_tests"], 0, "Sugar", done1, sc.sp(0, t, 0.85, 0.95), o["sugar_pick"],
                    ease_out(sc.sp(0, t, 0.15, 0.3)) * (1 - lift))
        self._tests(c, 1080, 550, tx("oven_test"), tx("sub_sugar", v=with_unit('Sugar', o['end']['Sugar'])),
                    o["oven_tests"], 1, "OvenTemp", done2, sc.sp(1, t, 0.82, 0.95), o["oven_pick"],
                    ease_out(sc.sp(1, t, 0.0, 0.12)) * (1 - lift))
        cmp_a = ease_out(sc.sp(2, t, 0.55, 0.7))
        if cmp_a > 0:
            y0 = 380 + 40 * (1 - cmp_a)
            c.card(1080, y0, 740, 330, cmp_a)
            c.p.setPen(QPen(qc(T["orange"], cmp_a), 7))
            c.p.setBrush(qc(T["card"], 0.0))
            c.p.drawEllipse(QPointF(1130, y0 + 85), 22, 22)
            c.text(1170, y0 + 30, 620, 52, tx("one_at_a_time"), 40, bold=True, align="left", alpha=cmp_a)
            c.text(1170, y0 + 82, 620, 48, tx("taste_line", a=with_unit('Sugar', o['end']['Sugar']),
                                              b=with_unit('OvenTemp', o['end']['OvenTemp']), t=num(o['end_taste'])),
                   36, T["fg"], align="left", alpha=cmp_a)
            c.star(1130, y0 + 225, 26, CH["star"], cmp_a, edge=CH["marker_edge"])
            c.text(1170, y0 + 170, 620, 52, tx("tastiest_cake"), 40, bold=True, align="left", alpha=cmp_a)
            c.text(1170, y0 + 222, 620, 48, tx("taste_line", a=with_unit('Sugar', o['best']['Sugar']),
                                               b=with_unit('OvenTemp', o['best']['OvenTemp']), t=num(o['best_taste'])),
                   36, T["fg"], align="left", alpha=cmp_a)
        lg = ease_out(prog(t, 0.4, 1.0))
        self._legend(c, 1080, 940, 740, tx("legend_taste_lo"), tx("legend_taste_hi"), lg)

    def _tests(self, c: Canvas, x, y, head, sub, tests, axis, name, done, pick_p, pick_i, alpha) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QPen
        if alpha <= 0.01:
            return
        w, h = 740, 320
        c.card(x, y, w, h, alpha)
        c.text(x + 30, y + 16, 330, 50, head, 40, bold=True, align="left", alpha=alpha)
        c.text(x + 360, y + 16, w - 390, 50, sub, 36, T["muted"], align="right", alpha=alpha)
        allv = [v for _, _, v in self.o["sugar_tests"] + self.o["oven_tests"]]
        lo, hi = min(allv) - 0.4, max(allv)
        n = len(tests)
        bw = (w - 60) / n
        for i, (sg, ov, v) in enumerate(tests):
            d = ease_out(done[i])
            if d <= 0:
                continue
            bh = 150 * (v - lo) / (hi - lo) * d
            bx = x + 30 + i * bw + 18
            win = i == pick_i and pick_p > 0
            c.p.setPen(QPen(qc(T["card"], 0.0), 0))
            c.p.setBrush(qc(T["orange"] if win else T["button_pressed"], alpha))
            c.p.drawRoundedRect(QRectF(bx, y + 250 - bh, bw - 36, bh), 8, 8)
            c.text(bx - 12, y + 250 - bh - 44, bw - 12, 40, f"{v:.1f}", 32, T["fg_strong"], bold=win, alpha=alpha * d,
                   main=False)
            c.text(bx - 14, y + 258, bw - 8, 40, with_unit(name, sg if axis == 0 else ov), 30, T["fg"],
                   alpha=alpha * d, main=False)

    def _legend(self, c: Canvas, x, y, w, lo_txt, hi_txt, alpha) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QLinearGradient, QBrush
        if alpha <= 0.01:
            return
        lut = _cmap_lut()
        g = QLinearGradient(x + 230, 0, x + w - 160, 0)
        for i in range(0, 256, 32):
            r, gg, b = lut[i]
            g.setColorAt(i / 255, qc(f"#{r:02x}{gg:02x}{b:02x}", alpha))
        r, gg, b = lut[255]
        g.setColorAt(1.0, qc(f"#{r:02x}{gg:02x}{b:02x}", alpha))
        c.text(x, y, 220, 50, lo_txt, 32, T["fg"], align="right", alpha=alpha, main=False)
        c.p.fillRect(QRectF(x + 240, y + 12, w - 410, 26), QBrush(g))
        c.text(x + w - 160, y, 160, 50, hi_txt, 32, T["fg"], align="left", alpha=alpha, main=False)

    # -- 3. factors and responses
    def scene_factors(self, c: Canvas, sc: Scene, t: float) -> None:
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QPen
        title(c, tx("factors_title"), t)
        for i, f in enumerate(self.f.factors):
            a = ease_out(sc.sp(0, t, 0.08 + 0.13 * i, 0.25 + 0.13 * i))
            if a <= 0:
                continue
            x, y = 100 + i * 440, 190 + 50 * (1 - a)
            c.card(x, y, 400, 380, a)
            draw_icon(c, f["name"], x + 200, y + 95, 110, a, t)
            c.text(x + 20, y + 170, 360, 56, LABEL[f["name"]][0], 46, bold=True, alpha=a)
            c.text(x + 20, y + 230, 360, 52, f"{fmt_x(f['name'], f['low'])} – {with_unit(f['name'], f['high'])}",
                   40, T["violet"], bold=True, alpha=a)
            tx0, tx1, ty = x + 50, x + 350, y + 320           # the knob sweeping its range
            c.p.setPen(QPen(qc(T["border"], a), 10))
            c.p.drawLine(QPointF(tx0, ty), QPointF(tx1, ty))
            k = 0.5 + 0.45 * math.sin(t * 1.3 + i * 1.1)
            c.p.setPen(QPen(qc(T["primary"], a), 10))
            c.p.drawLine(QPointF(tx0, ty), QPointF(tx0 + (tx1 - tx0) * k, ty))
            c.p.setPen(QPen(qc(T["card"], a), 4))
            c.p.setBrush(qc(T["primary_end"], a))
            c.p.drawEllipse(QPointF(tx0 + (tx1 - tx0) * k, ty), 17, 17)
        # the two responses
        taste_top = float(self.f.goals["Taste"]["target"])
        h_top = float(self.f.goals["Height"]["target"])
        a = ease_out(sc.sp(1, t, 0.0, 0.15))
        if a > 0:
            x, y = 100, 620 + 40 * (1 - a)
            c.card(x, y, 840, 370, a)
            c.text(x + 30, y + 20, 780, 60, tx("taste"), 46, bold=True, align="left", alpha=a)
            c.text(x + 30, y + 80, 780, 48, tx("taste_sub", top=f"{taste_top:.0f}"), 36, T["muted"],
                   align="left", alpha=a)
            fill = 0.5 + 0.5 * ease_out(sc.sp(1, t, 0.1, 0.5))
            for i in range(int(taste_top)):
                on = i < fill * taste_top * (0.75 + 0.05 * math.sin(t * 2))
                c.star(x + 75 + i * 76, y + 245, 32, CH["star"] if on else T["border"], a, edge=T["card"])
        b = ease_out(sc.sp(1, t, 0.45, 0.6))
        if b > 0:
            x, y = 980, 620 + 40 * (1 - b)
            c.card(x, y, 840, 370, b)
            c.text(x + 30, y + 20, 460, 60, tx("height"), 46, bold=True, align="left", alpha=b)
            c.text(x + 30, y + 80, 460, 48, tx("height_sub"), 36, T["muted"], align="left", alpha=b)
            rise = 0.55 + 0.25 * ease_out(sc.sp(1, t, 0.55, 0.9)) + 0.03 * math.sin(t * 2.2)
            draw_cake(c, x + 250, y + 335, 230, b, rise=rise)
            rx, ry0, ry1 = x + 560, y + 340, y + 50              # the ruler: 0 .. the height target
            c.p.setPen(QPen(qc(T["yellow"], b), 2))
            c.p.setBrush(qc(T["heat_2"], b))
            c.p.drawRoundedRect(QRectF(rx, ry1 - 10, 90, ry0 - ry1 + 20), 6, 6)
            for k in range(int(h_top) + 1):
                yy = ry0 - (ry0 - ry1) * k / h_top
                c.p.setPen(QPen(qc(T["fg"], b), 3))
                c.p.drawLine(QPointF(rx, yy), QPointF(rx + (40 if k % 2 == 0 else 24), yy))
                if k % 2 == 0:
                    c.text(rx + 100, yy - 18, 80, 36, f"{k}", 30, T["fg"], align="left", alpha=b, main=False)

    # -- 4. the designed bakes
    def scene_design(self, c: Canvas, sc: Scene, t: float) -> None:
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QPen
        title(c, tx("design_title"), t)
        bt = self.f.factor("BakeTime")
        levels = [bt["low"], natural(bt, 0.0), bt["high"]]
        s = 260
        dx, dy = 0.42 * s, 0.30 * s
        cubes_a = ease_out(sc.sp(0, t, 0.05, 0.25))
        origins = []
        for j, lv in enumerate(levels):
            cx = 380 + j * 580
            ox, oy = cx - (s + dx) / 2, 560 + (s + dy) / 2 - 20
            origins.append((ox, oy))
            if cubes_a <= 0:
                continue
            P = lambda a, b, cc: QPointF(ox + (a + 1) / 2 * s + (b + 1) / 2 * dx,   # noqa: E731
                                         oy - (cc + 1) / 2 * s - (b + 1) / 2 * dy)
            c.p.setPen(QPen(qc(T["violet"], 0.55 * cubes_a), 3))
            for a0, b0, c0, a1, b1, c1 in _cube_edges():
                c.p.drawLine(P(a0, b0, c0), P(a1, b1, c1))
            c.text(cx - 220, oy + 30, 440, 52, f"{LABEL['BakeTime'][0]} {with_unit('BakeTime', lv)}", 40,
                   T["fg_strong"], bold=True, alpha=cubes_a)
            if j == 0:
                c.text(ox, oy + 2, s, 38, tx("axis_sugar"), 26, T["muted"], alpha=cubes_a, main=False)
                c.p.save()
                c.p.translate(ox - 22, oy - s / 2)
                c.p.rotate(-90)
                c.text(-s / 2, -19, s, 38, tx("axis_oven"), 26, T["muted"], alpha=cubes_a, main=False)
                c.p.restore()
                c.text(ox + s + dx / 2 - 10, oy - dy / 2 - 34, 160, 38, tx("axis_butter"), 26, T["muted"], align="left",
                       alpha=cubes_a, main=False)
        order = {"factorial": 0, "axial": 1, "centre": 2}   # corners, middles of the sides, the middle recipe
        rows = sorted(self.f.rows, key=lambda r: (order[r["run_type"]], r["run_order"]))
        windows = {0: (0.38, 0.62), 1: (0.62, 0.8), 2: (0.8, 0.95)}
        groups = {g: [r for r in rows if order[r["run_type"]] == g] for g in windows}
        shown = 0
        stacked: dict = {}
        fs = [self.f.factor(n) for n in ("Sugar", "Butter", "OvenTemp")]

        def where(r):
            return (int(round(coded(bt, r["BakeTime"]))) + 1,) + tuple(round(coded(f, r[f["name"]]), 3) for f in fs)
        repeats: dict = {}
        for r in rows:
            repeats[where(r)] = repeats.get(where(r), 0) + 1
        for g, rs in groups.items():
            a0, a1 = windows[g]
            for i, r in enumerate(rs):
                d = ease_back(sc.sp(0, t, a0 + (a1 - a0) * i / len(rs), a0 + (a1 - a0) * (i + 1) / len(rs)))
                if d <= 0:
                    continue
                shown += 1
                j = int(round(coded(bt, r["BakeTime"]))) + 1
                a, b, cc = (coded(f, r[f["name"]]) for f in fs)
                ox, oy = origins[j]
                px = ox + (a + 1) / 2 * s + (b + 1) / 2 * dx
                py = oy - (cc + 1) / 2 * s - (b + 1) / 2 * dy
                key = where(r)
                k = stacked.get(key, 0)
                stacked[key] = k + 1
                mini_cake(c, px, py - 18 * k, 52 * d)          # repeats stack up like a pile of cakes
                if k and k + 1 == repeats[key]:
                    c.text(px - 104, py - 18 * k - 24, 70, 40, f"×{k + 1}", 32, T["fg_strong"], bold=True,
                           main=False)
        every = OFAT_LEVELS ** len(self.f.factors)
        a = ease_out(sc.sp(0, t, 0.0, 0.12))
        c.text(160, 830, 1600, 56, tx("every", n=OFAT_LEVELS, every=every), 42, T["muted"],
               alpha=a)
        strike = ease(sc.sp(0, t, 0.25, 0.38))
        if strike > 0:
            from PySide6.QtGui import QFontMetricsF
            wtxt = QFontMetricsF(c.font(42)).horizontalAdvance(tx("every", n=OFAT_LEVELS, every=every))
            c.p.setPen(QPen(qc(T["pink"]), 6))
            c.p.drawLine(QPointF(960 - wtxt / 2, 858), QPointF(960 - wtxt / 2 + wtxt * strike, 858))
        if shown:
            pop = 1 + 0.08 * math.sin(t * 6) * sc.sp(1, t, 0.0, 0.4) * (1 - sc.sp(1, t, 0.6, 1.0))
            c.text(460, 895, 1000, 100, tx("bakes", shown=shown), int(76 * pop), T["big_value"], bold=True)
            c.log.append({"count": shown})

    # -- 5. the model
    def scene_model(self, c: Canvas, sc: Scene, t: float) -> None:
        from PySide6.QtCore import QPointF, Qt
        from PySide6.QtGui import QPen
        title(c, tx("model_title"), t)
        f = self.f
        m = self.model_map
        m.draw(c, ease_out(prog(t, 0.1, 0.6)))
        reveal = ease(sc.sp(0, t, 0.25, 0.9))
        fog(c, m.rect, 1.0 - reveal, [])
        for mm, name, a0 in ((self.taste_map, tx("taste"), 0.35), (self.height_map, tx("height"), 0.6)):
            a = ease_out(sc.sp(0, t, a0, a0 + 0.2))
            if a <= 0:
                continue
            x, y, w, h = mm.rect
            c.text(x, y - 60, w, 52, name, 40, bold=True, alpha=a)
            mm.draw(c, a, ticks=False)
        ghost = ease_out(sc.sp(2, t, 0.05, 0.3))
        if ghost > 0:   # the taste-only optimum (the OFAT scene's star), faint: the balance moved away from it
            gx, gy = m.to_screen(self.o["best"]["Sugar"], self.o["best"]["OvenTemp"])
            bx, by = m.to_screen(f.best_x["Sugar"], f.best_x["OvenTemp"])
            c.p.setPen(QPen(qc(CH["marker_edge"], 0.9 * ghost), 4, Qt.DashLine))
            c.p.drawLine(QPointF(gx, gy), QPointF(gx + (bx - gx) * ghost, gy + (by - gy) * ghost))
            c.star(gx, gy, 30, CH["star"], 0.45 * ghost, edge=CH["marker_edge"])
            pill(c, gx, gy - 110, tx("tastiest"), 36, ghost)
            c.mark("taste_only", gx, gy)
        star = ease_back(sc.sp(1, t, 0.3, 0.5))
        if star > 0:
            pulse = 1 + 0.08 * math.sin(t * 5)
            for mm, r in ((m, 38), (self.taste_map, 20), (self.height_map, 20)):
                x, y = mm.to_screen(f.best_x["Sugar"], f.best_x["OvenTemp"])
                c.star(x, y, r * star * pulse, CH["star"], edge=CH["marker_edge"])
                c.mark("best" if mm is m else f"best_{'taste' if mm is self.taste_map else 'height'}", x, y)
        a = ease_out(sc.sp(1, t, 0.45, 0.6))
        if a > 0:
            x, y = 1130, 620 + 30 * (1 - a)
            c.card(x, y, 680, 330, a)
            c.text(x + 30, y + 20, 620, 56, tx("best_balance"), 44, T["big_value"], bold=True, align="left", alpha=a)
            c.text(x + 30, y + 86, 620, 50, tx("best_line1", sugar=with_unit('Sugar', f.best_x['Sugar']),
                                               oven=with_unit('OvenTemp', f.best_x['OvenTemp'])),
                   40, bold=True, align="left", alpha=a)
            c.text(x + 30, y + 146, 620, 48, tx("best_line2", butter=with_unit('Butter', f.best_x['Butter']),
                                                bake=with_unit('BakeTime', f.best_x['BakeTime'])),
                   36, T["fg"], align="left", alpha=a)
            c.text(x + 30, y + 220, 620, 50, tx("best_line3", t=num(f.best_y['Taste']), h=num(f.best_y['Height'])),
                   40, T["fg_strong"], bold=True, align="left", alpha=a)
        self._legend(c, 1130, 965, 680, tx("legend_both_lo"), tx("legend_both_hi"), ease_out(sc.sp(0, t, 0.8, 1.0)))

    # -- 7. the recipe card
    def scene_card(self, c: Canvas, sc: Scene, t: float) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QLinearGradient, QBrush, QPen
        f = self.f
        a = ease_out(prog(t, 0.1, 0.7))
        y0 = 110 + 60 * (1 - a)
        x0, w, h = 560, 1200, 860
        c.card(x0, y0, w, h, a, radius=34)
        g = QLinearGradient(x0, 0, x0 + w, 0)
        g.setColorAt(0.0, qc(T["primary"], a))
        g.setColorAt(1.0, qc(T["primary_end"], a))
        c.p.setPen(QPen(qc(T["card"], 0.0), 0))
        c.p.setBrush(QBrush(g))
        c.p.drawRoundedRect(QRectF(x0, y0, w, 130), 34, 34)
        c.p.fillRect(QRectF(x0, y0 + 90, w, 40), QBrush(g))
        c.text(x0 + 40, y0 + 20, w - 80, 90, tx("card_title"), 62, T["primary_fg"], bold=True, alpha=a)
        for i, name in enumerate(LABEL):
            r = ease_out(sc.sp(0, t, 0.05 + 0.08 * i, 0.15 + 0.08 * i))
            if r <= 0:
                continue
            y = y0 + 170 + i * 100
            draw_icon(c, name, x0 + 100, y + 40, 72, r, t)
            c.text(x0 + 170, y + 8, 520, 64, LABEL[name][0], 46, T["fg"], align="left", alpha=r)
            c.text(x0 + 640, y + 8, 500, 64, with_unit(name, f.best_x[name]), 52, T["big_value"], bold=True,
                   align="right", alpha=r)
            c.p.setPen(QPen(qc(T["border"], r), 2))
            c.p.drawLine(int(x0 + 60), int(y + 88), int(x0 + w - 60), int(y + 88))
        pr = ease_out(sc.sp(0, t, 0.5, 0.65))
        if pr > 0:
            y = y0 + 590
            top = float(f.goals["Taste"]["target"])
            c.text(x0 + 60, y, w - 120, 64, tx("pred_taste", t=num(f.best_y['Taste']), top=f"{top:.0f}"), 48,
                   T["fg_strong"], bold=True, align="left", alpha=pr)
            c.text(x0 + 60, y + 80, w - 120, 64, tx("pred_height", h=num(f.best_y['Height'])), 48,
                   T["fg_strong"], bold=True, align="left", alpha=pr)
            n = int(top)
            for i in range(n):
                on = i + 0.5 <= f.best_y["Taste"]
                c.star(x0 + w - 90 - (n - 1 - i) * 44, y + 32, 19, CH["star"] if on else T["border"], pr)
        cake = ease_back(prog(t, 0.3, 1.3))
        if cake > 0:
            draw_cake(c, 290, 820, 360 * cake, candle=ease_out(prog(t, 1.0, 1.8)), t=t)
        tip = ease_out(sc.sp(1, t, 0.0, 0.3))
        pill(c, x0 + w / 2, y0 + h - 100, tx("tip"), 36, tip, fill=T["pill_bg"], fg=T["pill_fg"])


def _cube_edges():
    out = []
    for a in (-1, 1):
        for b in (-1, 1):
            out.append((a, b, -1, a, b, 1))
            out.append((a, -1, b, a, 1, b))
            out.append((-1, a, b, 1, a, b))
    return out


# ----------------------------------------------------------------------------------------------- output

def frame_bytes(img) -> bytes:
    return bytes(img.constBits())


def render_segment(r: Renderer, scenes: list[Scene], write: Callable[[bytes], None], stride: int = 1,
                   log: list | None = None) -> int:
    """Every frame (or every ``stride``-th) of the scenes, back to back; returns the number of frames written."""
    n = 0
    for sc in scenes:
        for i in range(0, sc.frames, stride):
            write(frame_bytes(r.frame(sc, i / FPS, log)))
            n += 1
    return n


def ffmpeg_command(out: Path) -> list[str]:
    """Raw BGRA frames on stdin -> a near-lossless intermediate (the recorder adds the voice and re-encodes)."""
    return ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
            "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "12", "-pix_fmt", "yuv420p", str(out)]


def render_video(r: Renderer, scenes: list[Scene], out: Path, spawn=subprocess.Popen) -> int:
    proc = spawn(ffmpeg_command(out), stdin=subprocess.PIPE)
    try:
        n = render_segment(r, scenes, proc.stdin.write)
    finally:
        proc.stdin.close()
        proc.wait(timeout=600)
    if proc.returncode:
        raise RuntimeError(f"ffmpeg failed ({proc.returncode}) writing {out}")
    return n


def estimate_duration(text: str) -> float:
    return max(1.0, len(text.split()) / 2.6)


def scene_keys() -> list[str]:
    return [k for k in script.EXPLAINER_ORDER if k != "app"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="render every scene in memory (no ffmpeg)")
    ap.add_argument("--stride", type=int, default=10, help="dry run: render every N-th frame")
    ap.add_argument("--still", nargs=2, metavar=("SCENE", "SECONDS"), help="write one frame of one scene")
    ap.add_argument("--render", type=Path, metavar="OUT.mkv", help="silent preview of all scenes (needs ffmpeg)")
    ap.add_argument("--out", type=Path, default=Path("frame.png"))
    ap.add_argument("--lang", choices=LANGS, default="en", help="language of the drawn texts and scene sentences")
    a = ap.parse_args(argv)
    set_lang(a.lang)
    if a.dry_run or a.still:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    if not (a.dry_run or a.still or a.render):
        ap.error("give --dry-run, --still SCENE SECONDS or --render OUT.mkv")
    facts = load_facts()
    r = Renderer(facts)
    scenes = timeline(scene_keys(), estimate_duration, last_hold=END_HOLD)
    if a.still:
        sc = next(s for s in scenes if s.key == a.still[0])
        r.frame(sc, float(a.still[1])).save(str(a.out))
        print(f"{a.out}: {sc.key} at {float(a.still[1]):.2f} s of {sc.duration:.2f} s")
    elif a.render:
        if shutil.which("ffmpeg") is None:
            ap.error("ffmpeg not found")
        n = render_video(r, scenes, a.render)
        print(f"{a.render}: {n} frames, {n / FPS:.1f} s")
    else:
        sink = []
        n = render_segment(r, scenes, lambda b: sink.append(len(b)), stride=max(1, a.stride))
        assert all(b == W * H * 4 for b in sink)
        for sc in scenes:
            print(f"{sc.key}: {len(sc.sentences)} sentences, {sc.duration:.2f} s, {sc.frames} frames")
        print(f"dry run ok: {n} frames rendered (every {a.stride}th), total {sum(s.frames for s in scenes)} frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())
