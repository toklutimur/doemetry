# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""UI language infrastructure: the catalogue lookup ``tr`` and the choice of the language.

The user interface texts are written in Turkish in the source (the source language, ``tr``). A text is
looked up by its Turkish wording: ``tr("Kapat")`` returns "Kapat" in Turkish, "Close" in English. The
other languages are catalogues, one module each (``en.py``, ``de.py``) holding ``STRINGS = {turkish: text}``.
``de`` falls back to ``en`` per missing key, ``en`` to the Turkish source (``tests/test_gui_i18n.py`` lists
what is missing and fails when ``tr`` and ``en`` differ).

The language is fixed for the life of the process (a change in Preferences applies on restart), so module
level texts such as ``texts.TIPS`` are resolved once at import: nothing here is live.

Choice, first match wins: the environment variable ``DOE_LANG`` (tests, support), the stored app setting
``language`` (QSettings, the same file the main window uses), else the OS locale if it is Turkish, German or
English, else English. Nothing here imports numpy or the engine.
"""

from __future__ import annotations

import importlib
import os

LANGS = ("tr", "en", "de")
LANG_NAMES = {"tr": "Türkçe", "en": "English", "de": "Deutsch"}   # each language in its own name
SOURCE = "tr"
FALLBACK = "en"
ENV_VAR = "DOE_LANG"
SETTING_KEY = "language"

_lang: str | None = None
_catalogues: dict[str, dict[str, str]] = {}


def default_language(locale_name: str | None) -> str:
    """The language for an OS locale name ('tr_TR', 'de-AT', 'en_US', 'fr_FR', '' ...): Turkish,
    German or English by the language part, else English."""
    code = (locale_name or "").replace("-", "_").split("_")[0].split(".")[0].lower()
    return code if code in LANGS else FALLBACK


def system_locale_name() -> str:
    from PySide6.QtCore import QLocale

    return QLocale.system().name()


def app_settings():
    """The app's own settings file (the one ``MainWindow`` uses by default)."""
    from doe_gui.resources import app_settings as _app_settings

    return _app_settings()


def normalize(value) -> str | None:
    """A stored or typed language value as one of ``LANGS``, or None for anything else."""
    v = str(value or "").strip().lower()
    return v if v in LANGS else None


def stored_language(settings=None) -> str | None:
    """The language stored in the app settings, or None (never chosen, or an unknown value)."""
    settings = settings if settings is not None else app_settings()
    return normalize(settings.value(SETTING_KEY, ""))


def choose_language(settings=None, env=None, locale_name: str | None = None) -> str:
    """The language to start with (see the module text). All inputs are injectable for tests."""
    env = os.environ if env is None else env
    forced = normalize(env.get(ENV_VAR))
    if forced:
        return forced
    stored = stored_language(settings)
    if stored:
        return stored
    return default_language(system_locale_name() if locale_name is None else locale_name)


def language() -> str:
    """The active UI language (resolved on first use, then fixed)."""
    global _lang
    if _lang is None:
        _lang = choose_language()
    return _lang


def set_language(code: str) -> None:
    """Force the language for this process (tests; the app picks it once at start-up)."""
    global _lang
    _lang = normalize(code) or FALLBACK


def catalogue(code: str) -> dict[str, str]:
    """``{turkish source text: text in the language}`` (empty for the source language)."""
    if code == SOURCE:
        return {}
    if code not in _catalogues:
        _catalogues[code] = dict(importlib.import_module(f"doe_gui.i18n.{code}").STRINGS)
    return _catalogues[code]


def available() -> tuple[str, ...]:
    """The languages Preferences offers: the source language and every catalogue that has entries (a
    language still being translated stays hidden until its catalogue is filled)."""
    return tuple(c for c in LANGS if c == SOURCE or catalogue(c))


def lookup(text: str, code: str) -> str:
    """``text`` in language ``code``: the catalogue entry, then English, then the Turkish source."""
    if code == SOURCE:
        return text
    got = catalogue(code).get(text)
    if got:
        return got
    if code != FALLBACK:
        got = catalogue(FALLBACK).get(text)
        if got:
            return got
    return text


def tr(text: str) -> str:
    """The UI text for the Turkish source ``text`` in the active language."""
    lang = _lang if _lang is not None else language()
    if lang == SOURCE:
        return text
    return lookup(text, lang)
