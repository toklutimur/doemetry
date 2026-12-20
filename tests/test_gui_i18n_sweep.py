# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""No Turkish left in the English and German UI (QA PR 3, item 9). A subprocess (``i18n_sweep_probe.py``:
the language is fixed per process) opens the cake demo of the language, analyses and optimises it, visits
every page and Analysis tab and returns every visible text. None of them may hold a letter only Turkish
uses or a common Turkish word; the project's own data (names, levels, units) is left out. The worksheet
footer said "17 deney." in English, and the intercept row of the coefficient table read "Fixed" (it shared
the key "Sabit" with the held-factor column)."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("PySide6")

ROOT = Path(__file__).resolve().parent.parent
# common Turkish words that are plain ASCII (or nearly), so the letter check alone would miss them
TURKISH_WORDS = re.compile(r"\b(deney|deneyi|sabit|yok|veya|ile|icin|için|hariç|dahil|yanıt|faktör|tasarım|seviye|"
                           r"ortalama|toplam|uyarı|kayıt|sonuç|ayar|hedef|kısıt|sütun|satır)\b", re.IGNORECASE)
TURKISH_LETTERS = {"en": re.compile(r"[çğıöşüÇĞİÖŞÜ]"), "de": re.compile(r"[çğışÇĞİŞ]")}   # German has ö, ü


def _probe(lang: str) -> dict:
    env = {**os.environ, "DOE_LANG": lang, "QT_QPA_PLATFORM": "offscreen", "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, str(ROOT / "tests" / "i18n_sweep_probe.py")], env=env, capture_output=True,
                         text=True, encoding="utf-8", timeout=600)
    assert out.returncode == 0, out.stderr[-2000:]
    line = [ln for ln in out.stdout.splitlines() if ln.startswith("PROBE")][-1]
    return json.loads(line[len("PROBE"):])


@pytest.fixture(scope="module", params=["en", "de"])
def sweep(request):
    return request.param, _probe(request.param)


def test_no_turkish_text_on_any_page(sweep):
    lang, out = sweep
    data = set(out["data"])
    found = sorted({f"{page}: {t[:120]}" for page, texts in out["pages"].items() for t in texts
                    if t not in data and (TURKISH_LETTERS[lang].search(t) or TURKISH_WORDS.search(t))})
    assert not found, "\n".join(found)
    assert all(out["pages"].values()) and not out["messages"]


def test_worksheet_footer_and_intercept_are_translated(sweep):
    lang, out = sweep
    runs, entered, intercept = {"en": ("17 runs.", "Measurements entered:", "Intercept"),
                                "de": ("17 Versuche.", "Eingetragene Messwerte:", "Konstante")}[lang]
    assert out["worksheet_info"].startswith(f"{runs} {entered} ")
    assert intercept in out["pages"]["AnalysisPage"]
    assert "Fixed" not in out["pages"]["AnalysisPage"]
