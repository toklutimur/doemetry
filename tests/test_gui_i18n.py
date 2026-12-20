# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""UI language (``doe_gui.i18n``) and Düzen > Tercihler.

* the sweep: no user-visible literal in ``doe_gui`` bypasses ``tr()`` (allow-list in ``tests/i18n_scan.py``)
* the catalogues: ``en`` holds exactly the keys the code asks for, with the same placeholders, tags and newlines
* the locale rule, the fallback chain, and exact English texts in a second process (a language is fixed per process)
* Preferences: theme applies, Cancel reverts, a language change is stored and flagged restart-required, the default
  folder starts the Open dialog, the restart command
"""

from __future__ import annotations

import json
import os
import re
import string
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication, QFileDialog  # noqa: E402

import i18n_scan  # noqa: E402
from doe_gui import i18n  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.i18n import de, en  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.preferences import PreferencesDialog  # noqa: E402
from gui_support import dispose  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = {k: v for k, v in i18n_scan.catalogue_keys().items()}


# --- the sweep ------------------------------------------------------------------------------------
def test_no_user_text_literal_bypasses_the_catalogue():
    found = []
    for f in i18n_scan.gui_files():
        for lineno, kind, text, _ in i18n_scan.ui_literals(f, str(f.relative_to(ROOT))):
            found.append(f"{f.name}:{lineno}{kind} {text[:60]!r}")
    assert found == [], "wrap these in tr() (or allow-list them in tests/i18n_scan.py):\n" + "\n".join(found)


def test_the_sweep_goes_red_for_a_new_literal_and_green_when_wrapped(tmp_path):
    bare = tmp_path / "page.py"
    bare.write_text('from PySide6.QtWidgets import QLabel\nlab = QLabel("Merhaba dünya, kaydedildi")\n', encoding="utf-8")
    assert [t for _, _, t, _ in i18n_scan.ui_literals(bare, "doe_gui/page.py")] == ["Merhaba dünya, kaydedildi"]
    fstr = tmp_path / "page2.py"
    fstr.write_text('n = 3\nmsg = f"{n} deney kaydedildi"\n', encoding="utf-8")
    assert [t for _, _, t, _ in i18n_scan.ui_literals(fstr, "doe_gui/page2.py")] == ["{n} deney kaydedildi"]
    wrapped = tmp_path / "page3.py"
    wrapped.write_text('from doe_gui.i18n import tr\nlab = tr("Merhaba dünya, kaydedildi")\n', encoding="utf-8")
    assert i18n_scan.ui_literals(wrapped, "doe_gui/page3.py") == []


def test_every_tr_call_takes_a_plain_string_literal():
    assert KEYS.get("", []) == [], f"tr() needs a literal (the catalogue key): {KEYS.get('')}"


# --- the catalogues -------------------------------------------------------------------------------
def _fields(text: str) -> list[str]:
    return sorted(f"{name or ''}!{conv or ''}:{spec or ''}" for _, name, spec, conv in string.Formatter().parse(text)
                  if name is not None)


_TAGS = re.compile(r"</?[a-zA-Z][^>]*>|&[a-z]+;")


CATALOGUES = {"en": en, "de": de}


@pytest.mark.parametrize("code", CATALOGUES)
def test_tr_and_each_catalogue_hold_the_same_keys(code):
    keys = {k for k in KEYS if k}
    got = set(CATALOGUES[code].STRINGS)
    assert sorted(keys - got) == [], f"missing in {code}.py"
    assert sorted(got - keys) == [], f"stale in {code}.py (no tr() call asks for it)"
    assert len(got) == len(keys)


@pytest.mark.parametrize("code", CATALOGUES)
def test_catalogue_texts_keep_placeholders_tags_and_line_breaks(code):
    bad = []
    for k, v in CATALOGUES[code].STRINGS.items():
        if not v.strip():
            bad.append(("empty", k))
        elif _fields(k) != _fields(v):
            bad.append(("placeholders", k))
        elif sorted(_TAGS.findall(k)) != sorted(_TAGS.findall(v)):
            bad.append(("tags", k))
        elif k.count("\n") != v.count("\n") or k[:len(k) - len(k.lstrip())] != v[:len(v) - len(v.lstrip())] \
                or k[len(k.rstrip()):] != v[len(v.rstrip()):]:
            bad.append(("whitespace", k))
    assert bad == [], bad[:5]


def test_german_is_complete_so_no_key_falls_back_to_english_and_nothing_warns():
    """Part B filled de: every key is translated (a key left identical to English is a typo-sized exception list)."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        keys = {k for k in KEYS if k}
        assert all(i18n.lookup(k, "de") == de.STRINGS[k] for k in keys)
    # a German text must not simply be the English one, except for names, units and abbreviations
    same = [k for k, v in de.STRINGS.items() if v == en.STRINGS[k] and re.search(r"[a-zäöüß]{4}", v)
            and "{" not in v and "<" not in v]
    assert len(same) < 60, same[:10]


def test_lookup_falls_back_de_then_en_then_the_turkish_source():
    assert i18n.lookup("Kapat", "tr") == "Kapat"
    assert i18n.lookup("Kapat", "en") == en.STRINGS["Kapat"] != "Kapat"
    assert i18n.lookup("Bu metin hiçbir katalogda yok", "en") == "Bu metin hiçbir katalogda yok"
    assert i18n.lookup("Bu metin hiçbir katalogda yok", "de") == "Bu metin hiçbir katalogda yok"


def test_available_languages_are_the_three_filled_catalogues():
    assert i18n.available() == ("tr", "en", "de")


# --- the language rule ----------------------------------------------------------------------------
@pytest.mark.parametrize("locale, expected", [("tr_TR", "tr"), ("de_DE", "de"), ("de-AT", "de"), ("en_US", "en"),
                                              ("en_GB", "en"), ("fr_FR", "en"), ("ja_JP", "en"), ("C", "en"),
                                              ("", "en"), (None, "en"), ("tr", "tr")])
def test_default_language_follows_the_os_locale_tr_de_en_else_en(locale, expected):
    assert i18n.default_language(locale) == expected


def test_a_stored_choice_beats_the_locale_and_the_environment_beats_both(tmp_path):
    s = QSettings(str(tmp_path / "a.ini"), QSettings.IniFormat)
    assert i18n.choose_language(s, env={}, locale_name="de_DE") == "de"
    s.setValue("language", "en")
    assert i18n.choose_language(s, env={}, locale_name="de_DE") == "en"
    assert i18n.choose_language(s, env={"DOE_LANG": "tr"}, locale_name="de_DE") == "tr"
    s.setValue("language", "klingon")   # an unknown stored value is ignored
    assert i18n.choose_language(s, env={}, locale_name="tr_TR") == "tr"
    assert i18n.choose_language(s, env={"DOE_LANG": "xx"}, locale_name="fr_FR") == "en"


# --- exact English texts (a second process: the language is fixed per process) ---------------------
def _probe(lang: str) -> dict:
    env = {**os.environ, "DOE_LANG": lang, "QT_QPA_PLATFORM": "offscreen", "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, str(ROOT / "tests" / "i18n_probe.py")], env=env, capture_output=True,
                         text=True, encoding="utf-8", timeout=180)
    assert out.returncode == 0, out.stderr[-2000:]
    line = [ln for ln in out.stdout.splitlines() if ln.startswith("PROBE")][-1]
    return json.loads(line[len("PROBE"):])


@pytest.fixture(scope="module")
def english():
    return _probe("en")


def test_english_menus_toolbar_and_search(english):
    assert english["language"] == "en"
    assert english["menus"] == ["&File", "&Edit", "&Design", "&Analysis", "&Optimisation", "&Report", "&View", "&Help",
                                "About"]            # About is an entry of the bar itself, right after Help
    assert english["edit"] == ["Undo", "Redo", "&Preferences..."]
    assert english["toolbar"] == ["New design", "Open", "Save", "Report"]     # pages open from the sidebar only
    assert english["search"] == "Search commands (Ctrl+Q)"
    assert english["window_title"] == "New project — Doemetry"


def test_english_start_page(english):
    labels, buttons = english["labels"], english["buttons"]
    for text in ("Start", "Experiment templates", "Quick Start", "Full Factorial", "Box-Behnken",
                 "Central Composite", "Analysis and results", "Recent projects", "Factors and responses",
                 "Example projects", "Cake recipe", "Chemical synthesis", "3D printing",
                 "Coffee brewing", "3 factors · 17 runs · CCC", "4 factors · 27 runs · BBD",
                 "3 factors · 12 runs · Full Fac (2 levels)", "Tip", "Optimisation summary"):
        assert text in labels, text
    assert english["time_format"] == "yyyy-MM-dd HH:mm"    # the recent rows: each language dates its own way
    # what a new project shows: the tip's button and one per demo card; no "See all", no mode bar, no next step
    assert buttons == ["Got it", "Open", "Open", "Open", "Open"]
    assert "See all" not in labels and "Other / Wizard" not in labels
    assert not [t for t in labels if re.search("[ğışİÖÜçöü]", t) and "Fırat" not in t and "Tekmanlı" not in t], \
        "Turkish letters left on the English start page"


def _foreign(html: str) -> str:
    """The About text without what is the same in every language: the author's name, links and tags."""
    return re.sub(r"<[^>]+>|Fırat Tekmanlı|Tekmanlı", " ", html)


def test_english_about_dialog(english):
    text = english["about"]
    assert english["about_title"] == "About Doemetry"
    for part in ("<i>Design. Analyze. Optimize.</i>", "<b>What does it do?</b>", "<b>Developed by:</b> Fırat Tekmanlı",
                 "<b>Source code:</b>", "<b>Licence:</b> MIT", "<b>Citation:</b>",
                 "<b>Method:</b>", "<b>Components:</b> Python ", "<b>Third-party licences:</b>", "<code>THIRD-PARTY-NOTICES.txt</code>", "MLR / PLS", "(R2, Q2)", "D- and I-optimal", "(CCD)"):
        assert part in text, part
    assert not re.search("[ğışİÖÜçöü]", _foreign(text)), "Turkish letters left in the English About text"


@pytest.fixture(scope="module")
def german():
    return _probe("de")


def test_german_menus_toolbar_and_search(german):
    assert german["language"] == "de"
    assert german["menus"] == ["&Datei", "&Bearbeiten", "&Versuchsplan", "&Analyse", "&Optimierung", "Be&richt",
                               "A&nsicht", "&Hilfe", "Info"]
    assert german["edit"] == ["Rückgängig", "Wiederholen", "&Voreinstellungen..."]
    assert german["toolbar"] == ["Neuer Versuchsplan", "Öffnen", "Speichern", "Bericht"]
    assert german["search"] == "Befehl suchen (Strg+Q)"
    assert german["window_title"] == "Neues Projekt — Doemetry"


def test_german_start_page(german):
    labels, buttons = german["labels"], german["buttons"]
    for text in ("Start", "Versuchsvorlagen", "Schnellstart", "Vollfaktoriell",
                 "Box-Behnken", "Zentral zusammengesetzt", "Analyse und Ergebnisse",
                 "Zuletzt verwendete Projekte", "Faktoren und Zielgrößen",
                 "Beispielprojekte", "Kuchenrezept", "Chemische Synthese",
                 "3D-Druck", "Kaffeezubereitung", "3 Faktoren · 17 Versuche · CCC", "4 Faktoren · 27 Versuche · BBD",
                 "3 Faktoren · 12 Versuche · Full Fac (2 Stufen)", "Tipp",
                 "Optimierungsübersicht"):
        assert text in labels, text
    assert german["time_format"] == "dd.MM.yyyy HH:mm"
    assert buttons == ["Verstanden", "Öffnen", "Öffnen", "Öffnen", "Öffnen"]
    assert "Alle anzeigen" not in labels
    turkish = [t for t in labels if re.search("[ğışİ]", t) and "Fırat" not in t and "Tekmanlı" not in t]
    assert not turkish, f"Turkish letters left on the German start page: {turkish}"


def test_german_about_dialog(german):
    text = german["about"]
    assert german["about_title"] == "Über Doemetry"
    for part in ("<b>Was kann die Anwendung?</b>", "<b>Entwickelt von:</b> Fırat Tekmanlı", 
                 "<b>Quellcode:</b>", "<b>Lizenz:</b> MIT", "<b>Zitierweise:</b>", "<b>Methode:</b>",
                 "<b>Komponenten:</b> Python ", "<b>Lizenzen von Drittanbietern:</b>", "<code>THIRD-PARTY-NOTICES.txt</code>", "MLR / PLS", "(R2, Q2)", "D- und I-optimale", "(CCD)"):
        assert part in text, part
    assert not re.search("[ğışİ]", _foreign(text)), "Turkish letters left in the German About text"
    # the reference is quoted as written, the same in every language
    assert "(version 2.2.0). https://github.com/toklutimur/doemetry" in text


def test_a_demo_card_opens_the_german_file_when_the_ui_is_german(german):
    assert german["demo"] == ["cake", "de"]
    d = german["demo_project"]
    assert d["name"] == "Demo: Kuchenrezept (zentral zusammengesetzt, 3 Faktoren)"
    assert d["factors"] == ["Zucker", "Ofentemperatur", "Backzeit"]
    assert d["responses"] == ["Triebhöhe", "Feuchtigkeit", "Geschmackswert"]
    assert d["messages"] == []


def test_a_demo_card_opens_the_english_file_when_the_ui_is_english(english):
    assert english["demo"] == ["cake", "en"]
    assert english["demo_project"]["factors"] == ["Sugar", "Oven temperature", "Baking time"]


def test_turkish_stays_turkish():
    tr_texts = _probe("tr")
    assert tr_texts["menus"] == ["&Dosya", "Dü&zen", "&Tasarım", "&Analiz", "&Optimizasyon", "&Rapor", "&Görünüm",
                                 "&Yardım", "Hakkında"]
    assert tr_texts["buttons"] == ["Anladım", "Aç", "Aç", "Aç", "Aç"] and tr_texts["about_title"] == "Doemetry hakkında"
    assert "<b>Geliştiren:</b> Fırat Tekmanlı" in tr_texts["about"] and "<b>Atıf:</b>" in tr_texts["about"]
    assert tr_texts["edit"][-1] == "&Tercihler..." and tr_texts["time_format"] == "dd.MM.yyyy HH:mm"


# --- Düzen > Tercihler -----------------------------------------------------------------------------
@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


def test_the_menu_entry_and_ctrl_comma_open_preferences(win):
    assert win.preferences_action.shortcut().toString() == "Ctrl+,"
    assert win.preferences_action in win.menuBar().actions()[1].menu().actions()
    from doe_gui.shell import menu_actions

    assert "Tercihler" in [label for label, _ in menu_actions(win.menuBar())]
    assert win.search.run("Tercihler") is True


def test_theme_change_applies_and_the_theme_menu_still_works(win):
    dlg = PreferencesDialog(win)
    dlg.theme.setCurrentIndex(dlg.theme.findData("light"))
    dlg.accept()
    assert win.theme_choice == "light" and win.theme_name == "light"
    assert win.settings.value("theme") == "light"
    win.theme_actions["dark"].trigger()
    assert win.theme_name == "dark"
    dlg2 = PreferencesDialog(win)
    assert dlg2.theme.currentData() == "dark"
    dlg2.reject()


def test_cancel_reverts_everything_even_after_apply(win, tmp_path):
    before = win.preferences_state()
    assert not win.settings.contains("language") and not win.settings.contains("default_dir")
    dlg = PreferencesDialog(win)
    dlg.theme.setCurrentIndex(dlg.theme.findData("light"))
    dlg.language.setCurrentIndex(dlg.language.findData("en"))
    dlg.folder.setText(str(tmp_path))
    dlg.show_tip.setChecked(not dlg.show_tip.isChecked())
    win._store_recent([str(tmp_path / "a.doeproj")])
    dlg2 = PreferencesDialog(win)   # opened after the recent entry: Cancel must keep it
    dlg2.clear_recent.click()
    dlg2.reject()
    assert win.recent_files() == [str(tmp_path / "a.doeproj")]
    dlg.apply()
    assert win.theme_name == "light" and win.default_dir() == tmp_path and win.restart_required
    dlg.reject()
    assert win.theme_choice == before["theme"] and win.theme_name != "light"
    assert win.default_dir() is None and not win.settings.contains("default_dir") or win.settings.value("default_dir") == ""
    assert not win.settings.contains("language") and not win.restart_required
    assert win.start_tip_dismissed() == before["tip_dismissed"]


def test_a_language_change_is_stored_and_flagged_restart_required(win):
    dlg = PreferencesDialog(win)
    assert dlg.note.isHidden() and dlg.restart_btn.isHidden()        # nothing pending yet
    assert [dlg.language.itemData(i) for i in range(dlg.language.count())] == list(i18n.available())
    dlg.language.setCurrentIndex(dlg.language.findData("en"))
    assert not dlg.note.isHidden() and not dlg.restart_btn.isHidden()
    assert not win.settings.contains("language") and not win.restart_required   # nothing stored before Apply
    dlg.accept()
    assert win.settings.value("language") == "en" and i18n.stored_language(win.settings) == "en"
    assert win.restart_required is True
    assert i18n.language() == "tr"                                    # no live retranslation
    assert win.menuBar().actions()[0].text() == "&Dosya"
    dlg2 = PreferencesDialog(win)
    assert dlg2.language.currentData() == "en" and not dlg2.note.isHidden()
    dlg2.language.setCurrentIndex(dlg2.language.findData("tr"))
    assert dlg2.note.isHidden()
    dlg2.accept()
    assert win.restart_required is False


def test_the_default_folder_starts_the_open_and_save_dialogs(win, tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(lambda *a, **k: (seen.append(a[2]), ("", ""))[1]))
    folder = tmp_path / "projeler"
    folder.mkdir()
    win.open_project_dialog()
    assert Path(seen[-1]) == Path.home() / "Documents" or seen[-1] == str(win._last_dir())
    dlg = PreferencesDialog(win)
    dlg.folder.setText(str(folder))
    dlg.accept()
    win.open_project_dialog()
    assert Path(seen[-1]) == folder
    assert win.default_save_path("Deney", "proje", ".doeproj") == folder.absolute() / "Deney.doeproj"
    # a folder that was deleted since falls back to the last used one
    folder.rmdir()
    assert win.default_dir() is None and win.browse_dir() == win._last_dir()


def test_a_missing_default_folder_is_refused_in_the_dialog(win, tmp_path):
    dlg = PreferencesDialog(win)
    dlg.folder.setText(str(tmp_path / "yok"))
    dlg.accept()
    assert dlg.result() == 0 and not dlg.error.isHidden() and str(tmp_path / "yok") in dlg.error.text()
    assert not win.settings.contains("default_dir") or win.settings.value("default_dir") == ""


def test_restart_command_and_restart_now(win, tmp_path, monkeypatch):
    prog, args = MainWindow.restart_command()
    assert prog == sys.executable and args[-2:] == ["-m", "doe_gui"]
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert MainWindow.restart_command("a.doeproj") == (sys.executable, ["a.doeproj"])
    monkeypatch.undo()
    started = []
    monkeypatch.setattr(MainWindow, "start_detached", staticmethod(lambda p, a: (started.append((p, a)), True)[1]))
    assert win.restart_now() is True
    assert started == [(sys.executable, ["-m", "doe_gui"])] and win._restarting
    # a failed start keeps the window open
    win2_state = win._restarting
    win._restarting = False
    monkeypatch.setattr(MainWindow, "start_detached", staticmethod(lambda p, a: False))
    assert win.restart_now() is False and not win._restarting and win2_state
    QApplication.processEvents()


@pytest.mark.parametrize("code", ["en", "de"])
def test_worksheet_headers_of_each_language_map_to_the_run_columns(code):
    """An exported sheet reopened later (any UI language) must read its own headers."""
    from doe_gui.project import header_key
    cat = CATALOGUES[code].STRINGS
    want = {"Deney No": "std_order", "Deney Adı": "exp_name", "Çalışma Sırası": "run_order",
            "Dahil/Hariç": "include", "Tür": "run_type"}
    for tr_text, key in want.items():
        assert header_key(cat[tr_text]) == key, (code, cat[tr_text])
