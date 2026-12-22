# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Narration cues of the cake video (scenario ``09_cake``): which word of which sentence brings which picture.

A cue names an *anchor*, a phrase that occurs exactly once in its sentence, per language (``en`` / ``tr``). The
moment the phrase is spoken is estimated from the sentence's audio duration: the share of the speech that comes before
the anchor (characters, with a pause of a few characters at every punctuation mark) times the duration. The
duration is the real one after the atempo when the narration is cached, an estimate in a dry run, so the pictures
follow the voice in both languages without a word-level timing service. Our choice: the picture starts ``LEAD_IN``
seconds before the word, because the eye needs a moment before the ear.

Two tables: ``EXPLAINER_CUES`` (the motion-graphics scenes, ``motion_graphics.py`` draws them) and ``APP_CUES`` (the
recorded app part, ``record_footage.py`` puts a callout on the named widget). ``tests/test_cues.py`` checks every
anchor in both languages and that every cue has a picture."""

from __future__ import annotations

from dataclasses import dataclass

LEAD_IN = 0.12          # seconds the picture comes before the spoken word
PAUSE = {",": 4, ";": 5, ":": 5, ".": 8, "?": 8, "!": 8, "–": 3}   # characters of speech a punctuation mark is worth


@dataclass(frozen=True)
class Cue:
    id: str
    sent: int          # index of the sentence of the scene / phase
    en: str            # anchor phrase in the English sentence (exactly one occurrence)
    tr: str            # the same in the Turkish sentence

    def anchor(self, lang: str) -> str:
        return self.en if lang == "en" else self.tr


@dataclass(frozen=True)
class AppCue(Cue):
    target: str = ""   # key of ``record_footage.targets``: the widget the callout sits on
    label: str = ""    # key of ``LABELS`` (shown next to the box)
    delay: float = 0.0  # extra seconds before it shows (the widget is not on screen yet at the word)
    life: float = 2.4


def speech_weight(text: str) -> float:
    return len(text) + sum(PAUSE.get(ch, 0) for ch in text)


def fraction(text: str, anchor: str) -> float:
    """Share (0..1) of the sentence's speech that has been spoken when ``anchor`` starts."""
    if text.count(anchor) != 1:
        raise ValueError(f"anchor {anchor!r} occurs {text.count(anchor)} times in {text!r}")
    return speech_weight(text[:text.index(anchor)]) / speech_weight(text)


def moment(start: float, dur: float, text: str, anchor: str) -> float:
    """Seconds (same clock as ``start``) at which the picture of ``anchor`` should begin."""
    return start + max(0.0, dur * fraction(text, anchor) - LEAD_IN)


def times(cues: list[Cue], texts: list[str], starts: list[float], durs: list[float], lang: str) -> dict[str, float]:
    """Cue id -> moment, for the sentences ``texts`` that start at ``starts`` and last ``durs``."""
    return {c.id: moment(starts[c.sent], durs[c.sent], texts[c.sent], c.anchor(lang)) for c in cues}


# ------------------------------------------------------------------------------------------ the explainer scenes
# The ids are what ``motion_graphics.Renderer`` looks up (``Scene.at(id)``); one id, one picture.

EXPLAINER_CUES: dict[str, list[Cue]] = {
    "hook": [
        Cue("h_question", 0, "simple question", "basit ama"),
        Cue("h_tricky", 0, "tricky answer", "şaşırtıcı"),
        Cue("h_best", 0, "best recipe", "en iyi kek"),
        Cue("h_numbers", 1, "Every number", "her sayı"),
        Cue("h_synthetic", 1, "synthetic", "sentetik"),
        Cue("h_real", 1, "method is real", "yöntem gerçek"),
    ],
    "ofat": [
        Cue("o_one", 0, "one thing at a time", "yalnızca bir şeyi"),
        Cue("o_usual", 0, "usual recipe", "Her zamanki tarifimizle"),
        Cue("o_cool", 0, "cool oven", "serin bir fırınla"),
        Cue("o_sugar", 0, "change only the sugar", "yalnızca şekeri"),
        Cue("o_sweet", 0, "sweetest cake", "en tatlı keki"),
        Cue("o_fixed", 1, "sugar fixed", "şekeri sabitleyip"),
        Cue("o_oven", 1, "oven temperature", "fırın sıcaklığını"),
        Cue("o_pick", 1, "pick the best", "en iyisini seçeriz"),
        Cue("o_thorough", 2, "feels thorough", "Kapsamlı görünüyor"),
        Cue("o_fog", 2, "lift the fog", "sisi kaldıralım"),
        Cue("o_together", 2, "work together", "birlikte çalışır"),
        Cue("o_browns", 2, "browns faster", "daha çabuk kızarır"),
        Cue("o_best", 2, "tastiest cake", "en lezzetli kek"),
        Cue("o_never", 2, "never even tried", "hiç denenmedi"),
    ],
    "factors": [
        Cue("f_systematic", 0, "be systematic", "sistemli olalım"),
        Cue("f_four", 0, "four knobs", "dört düğme"),
        Cue("f_sugar", 0, "sugar", "şeker"),
        Cue("f_butter", 0, "butter", "tereyağı"),
        Cue("f_oven", 0, "oven temperature", "fırın sıcaklığı"),
        Cue("f_bake", 0, "bake time", "pişirme süresi"),
        Cue("f_range", 0, "sensible range", "makul bir aralığı"),
        Cue("f_two", 1, "two things", "iki şey"),
        Cue("f_taste", 1, "how good it tastes", "lezzetin ne kadar iyi"),
        Cue("f_panel", 1, "tasting panel", "tadım paneli"),
        Cue("f_scale", 1, "one to ten", "birden ona"),
        Cue("f_height", 1, "how high it rises", "ne kadar kabardığı"),
        Cue("f_ruler", 1, "measured with a ruler", "cetvelle ölçülüyor"),
    ],
    "design": [
        Cue("d_every", 0, "every combination", "Her kombinasyonu"),
        Cue("d_hundreds", 0, "hundreds of bakes", "yüzlerce pişirme"),
        Cue("d_smart", 0, "smart set", "akıllı bir küme"),
        Cue("d_corners", 0, "corners of the ranges", "aralıkların köşeleri"),
        Cue("d_sides", 0, "middle of each side", "her kenarın ortası"),
        Cue("d_middle", 0, "middle recipe", "orta tarifin"),
        Cue("d_few", 0, "a few times", "birkaç kez"),
        Cue("d_count", 1, "twenty-seven cakes", "yirmi yedi kek"),
    ],
    "model": [
        Cue("m_results", 0, "twenty-seven results", "yirmi yedi sonuçtan"),
        Cue("m_model", 0, "a model learns", "bir model"),
        Cue("m_taste", 0, "taste and", "lezzet ve"),
        Cue("m_height", 0, "height respond", "yüksekliğin"),
        Cue("m_curves", 0, "curves", "eğriler"),
        Cue("m_interactions", 0, "interactions", "etkileşimler"),
        Cue("m_fog", 1, "fog is gone", "Sis dağıldı"),
        Cue("m_map", 1, "whole map", "Bütün haritayı"),
        Cue("m_best", 1, "best balance", "en iyi dengesi"),
        Cue("m_goals", 1, "both goals", "iki hedefin"),
        Cue("m_tall", 2, "tall cake", "Yüksek bir kek"),
        Cue("m_away", 2, "away from the tastiest spot", "en lezzetli noktadan"),
        Cue("m_less", 2, "less taste", "az lezzet"),
        Cue("m_more", 2, "more height", "çok yükseklik"),
        Cue("m_still", 2, "still tastier", "yine de"),
    ],
    "card": [
        Cue("c_card", 0, "recipe card", "tarif kartımız"),
        Cue("c_balance", 0, "best balance", "en iyi dengesi"),
        Cue("c_taste", 0, "predicted taste", "tahmini lezzet"),
        Cue("c_height", 0, "height of about", "yükseklik yaklaşık"),
        Cue("c_confirm", 1, "Bake it once more", "bir kez daha pişirin"),
        Cue("c_enjoy", 1, "enjoy", "afiyet olsun"),
    ],
}

# ------------------------------------------------------------------------------------------ the app recording
# ``target`` keys are resolved by ``record_footage.targets``; ``label`` keys are in ``LABELS`` (``{...}`` is filled
# from the scenario files and, for results, from what the app itself shows).

APP_CUES: dict[str, list[AppCue]] = {
    "intro": [
        AppCue("a_blank", 0, "blank project", "boş bir projeden", "project_tree", "blank"),
        AppCue("a_wizard", 0, "design wizard", "Tasarım sihirbazını", "wizard", "wizard", life=2.0),
    ],
    "objective": [
        AppCue("a_best", 0, "best settings", "En iyi ayarları", "tiles", "best_settings", life=1.6),
        AppCue("a_goal", 0, "optimization", "optimizasyon", "tile_goal", "optimization", life=2.0),
    ],
    "responses": [
        AppCue("r_two", 0, "two things", "iki şey", "resp_table", "two_responses", life=2.0),
        AppCue("r_taste", 0, "Taste", "Lezzet,", "resp_row0", "taste", life=2.4),
        AppCue("r_height", 0, "height is", "yükseklik santimetre", "resp_row1", "height", life=2.0),
        AppCue("r_max", 0, "as high as possible", "olabildiğince yüksek", "resp_goals", "maximize", life=2.4),
    ],
    "factors": [
        AppCue("f_sugar", 0, "sugar from", "yüz ile iki yüz gram", "fac_range0", "range_Sugar", life=2.4),
        AppCue("f_butter", 0, "butter from", "altmış ile yüz kırk", "fac_range1", "range_Butter", life=2.4),
        AppCue("f_oven", 0, "oven temperature from", "yüz altmış ile iki yüz", "fac_range2", "range_OvenTemp", life=2.4),
        AppCue("f_bake", 0, "bake time from", "yirmi beş ile kırk beş", "fac_range3", "range_BakeTime", life=2.4),
    ],
    "design": [
        AppCue("d_offers", 0, "offers designs", "tasarımlar sunuyor", "cand_table", "offers", life=2.2),
        AppCue("d_pick", 0, "face-centred central composite", "yüzey merkezli merkezi kompozit", "cand_pick",
               "ccd", life=2.2),
        AppCue("d_centre", 0, "baked three times", "üç kez pişirerek", "centre_spin", "centre", life=2.0),
        AppCue("d_count", 1, "twenty-seven bakes", "yirmi yedi pişirme", "design_summary", "bakes", life=1.6),
        AppCue("d_random", 1, "random order", "rastgele sırada", "design_summary", "random", life=1.6),
    ],
    "data": [
        AppCue("w_sheet", 0, "worksheet", "çalışma tablosuna", "ws_table", "worksheet", life=2.0),
        AppCue("w_scores", 0, "taste score and height", "lezzet puanını ve yüksekliğini", "ws_responses", "responses_cols",
               life=2.4),
        AppCue("w_row", 1, "Each row is one cake", "Her satır bir pasta", "ws_row", "one_cake", life=2.2),
        AppCue("w_random", 1, "random order", "rastgele sırayla", "ws_runorder", "run_order", life=2.2),
        AppCue("w_flat", 2, "flat or dry", "yassı ya da kuru", "ws_flat", "flat", life=2.0),
        AppCue("w_tall", 2, "tall and tender", "yüksek ve yumuşak", "ws_tall", "tall", life=2.0),
        AppCue("w_same", 3, "same middle recipe", "aynı orta tarif", "ws_centre_rows", "same_recipe", life=2.4),
        AppCue("w_noise", 3, "how noisy", "ne kadar gürültülü", "ws_centre_resp", "noise", life=2.2),
        AppCue("w_tray", 4, "dropped tray", "tepsiyi düşürmek", "ws_some_row", "dropped", life=1.8),
        AppCue("w_leave", 4, "leave that row out", "o satırı", "ws_some_row", "leave_out", life=2.0),
    ],
    "fit": [
        AppCue("m_fit", 0, "fit the model", "Modeli uyduruyoruz", "fit_btn", "fit", delay=0.5, life=2.2),
        AppCue("m_terms", 0, "terms that matter", "önemli terimleri", "terms_table", "terms", life=2.2),
        AppCue("m_pairs", 0, "two pairs that work together", "birlikte çalışan iki çift", "terms_table", "pairs",
               life=2.4),
        AppCue("m_r2", 1, "R squared", "R kare", "r2_table", "r2", life=3.0),
    ],
    "optimum": [
        AppCue("o_ask", 0, "ask for the recipe", "tarifi istiyoruz", "opt_btn", "optimize", life=2.0),
        AppCue("o_goals", 0, "balances both goals", "iki hedefi dengeleyen", "goal_table", "goals", life=2.2),
        AppCue("o_region", 0, "whole region", "bütün bölgeye", "opt_charts", "region", life=2.4),
        AppCue("o_sugar", 1, "of sugar", "gram şeker", "best_row0", "best_Sugar", life=1.6),
        AppCue("o_butter", 1, "of butter", "gram tereyağı", "best_row1", "best_Butter", life=1.6),
        AppCue("o_oven", 1, "degrees", "derece", "best_row2", "best_OvenTemp", life=1.6),
        AppCue("o_bake", 1, "minutes", "dakika", "best_row3", "best_BakeTime", life=1.6),
    ],
    "outro": [
        AppCue("o_write", 0, "write that down", "not edelim", "best_table", "write_down", life=1.2),
    ],
}

LABELS: dict[str, dict[str, str]] = {
    "en": {
        "blank": "Blank project", "wizard": "Design wizard", "best_settings": "Best settings", "optimization": "Optimization",
        "two_responses": "Two things to measure", "taste": "Taste: panel score", "height": "Height: cm",
        "maximize": "Maximize both", "offers": "Designs on offer", "ccd": "Face-centred CCD",
        "centre": "Centre points: {centre}", "bakes": "{runs} bakes", "random": "Random order",
        "worksheet": "Worksheet", "responses_cols": "Taste and height go here", "one_cake": "One row = one cake",
        "run_order": "Random run order", "flat": "Flat or dry", "tall": "Tall and tender",
        "same_recipe": "Same recipe, {centre} times", "noise": "How noisy is the tasting?", "dropped": "Dropped tray",
        "leave_out": "Leave the row out", "fit": "Fit the model", "terms": "Terms that matter",
        "pairs": "Pairs that work together", "r2": "R²: {r2}", "optimize": "Optimize", "goals": "Both goals",
        "region": "The whole region", "write_down": "The recipe",
        "range_Sugar": "Sugar {Sugar_low} to {Sugar_high} g", "range_Butter": "Butter {Butter_low} to {Butter_high} g",
        "range_OvenTemp": "Oven {OvenTemp_low} to {OvenTemp_high} °C",
        "range_BakeTime": "Bake {BakeTime_low} to {BakeTime_high} min",
        "best_Sugar": "Sugar {best_Sugar} g", "best_Butter": "Butter {best_Butter} g",
        "best_OvenTemp": "Oven {best_OvenTemp} °C", "best_BakeTime": "Bake {best_BakeTime} min",
    },
    "tr": {
        "blank": "Boş proje", "wizard": "Tasarım sihirbazı", "best_settings": "En iyi ayarlar", "optimization": "Optimizasyon",
        "two_responses": "Ölçülecek iki şey", "taste": "Lezzet: panel puanı", "height": "Yükseklik: cm",
        "maximize": "İkisi de maksimum", "offers": "Sunulan tasarımlar", "ccd": "Yüzey merkezli MKT",
        "centre": "Merkez noktası: {centre}", "bakes": "{runs} pişirme", "random": "Rastgele sıra",
        "worksheet": "Çalışma tablosu", "responses_cols": "Lezzet ve yükseklik buraya", "one_cake": "Bir satır = bir pasta",
        "run_order": "Rastgele deney sırası", "flat": "Yassı ya da kuru", "tall": "Yüksek ve yumuşak",
        "same_recipe": "Aynı tarif, {centre} kez", "noise": "Tadım ne kadar gürültülü?", "dropped": "Düşen tepsi",
        "leave_out": "Satırı dışarıda bırak", "fit": "Modeli uydur", "terms": "Önemli terimler",
        "pairs": "Birlikte çalışan çiftler", "r2": "R²: {r2}", "optimize": "Optimize et", "goals": "İki hedef",
        "region": "Bütün bölge", "write_down": "Tarif",
        "range_Sugar": "Şeker {Sugar_low} – {Sugar_high} g", "range_Butter": "Tereyağı {Butter_low} – {Butter_high} g",
        "range_OvenTemp": "Fırın {OvenTemp_low} – {OvenTemp_high} °C",
        "range_BakeTime": "Pişirme {BakeTime_low} – {BakeTime_high} dk",
        "best_Sugar": "Şeker {best_Sugar} g", "best_Butter": "Tereyağı {best_Butter} g",
        "best_OvenTemp": "Fırın {best_OvenTemp} °C", "best_BakeTime": "Pişirme {best_BakeTime} dk",
    },
}
