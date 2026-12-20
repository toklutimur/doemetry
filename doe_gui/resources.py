# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Locate bundled data both in a source checkout and in the PyInstaller build.

Frozen (PyInstaller onedir): data files live under ``sys._MEIPASS``; the PyInstaller spec
copies ``examples/*`` to ``examples/``, ``demos/*.doeproj`` to ``demos/`` and ``doe_gui/assets`` to
``doe_gui/assets``. Source checkout: the repository root.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def base_dir() -> Path:
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[1]


def examples_dir() -> Path:
    return base_dir() / "examples"


def demos_dir() -> Path:
    """The illustrative demo projects (``demos/*.doeproj``, made by ``demos/generate.py``): the
    repository's ``demos/`` from source, ``<_MEIPASS>/demos`` in the frozen build (the spec copies
    them there). Read-only in the installed app."""
    return base_dir() / "demos"


def demo_path(key: str, lang: str) -> Path:
    """The demo ``key`` (``cake``, ``synthesis``, ...) in language ``lang`` (``tr`` or ``en``)."""
    return demos_dir() / f"{key}_{lang}.doeproj"


def asset(name: str) -> Path:
    if is_frozen():
        return base_dir() / "doe_gui" / "assets" / name
    return Path(__file__).resolve().parent / "assets" / name


def user_data_dir() -> Path:
    """Per-user folder for the log file (``%LOCALAPPDATA%\\Doemetry``)."""
    from doe_gui import APP_ID

    root = os.environ.get("LOCALAPPDATA") or str(Path.home())
    path = Path(root) / APP_ID
    path.mkdir(parents=True, exist_ok=True)
    return path


def demo_for_language(key: str, lang: str) -> tuple[str, Path]:
    """(language, path) of the demo ``key`` for the UI language ``lang``: that language's file, else the
    English one (a language without demo files falls back per demo)."""
    for code in (lang, "en"):
        p = demo_path(key, code)
        if p.is_file():
            return code, p
    return "en", demo_path(key, "en")


def _settings_file(app_id: str) -> Path:
    from PySide6.QtCore import QSettings

    return Path(QSettings(QSettings.IniFormat, QSettings.UserScope, app_id, app_id).fileName())


def migrate_legacy_settings(new_file: Path | None = None, legacy_file: Path | None = None) -> bool:
    """One-time migration of the settings ini written under the pre-rename app id
    (``LEGACY_APP_ID``) to the current one. Copies only when the new file does not exist yet and never
    deletes the old one; returns True if a file was copied. Never raises."""
    import shutil

    from doe_gui import APP_ID, LEGACY_APP_ID

    try:
        new_file = new_file or _settings_file(APP_ID)
        legacy_file = legacy_file or _settings_file(LEGACY_APP_ID)
        if new_file.exists() or not legacy_file.is_file():
            return False
        new_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(legacy_file, new_file)
        return True
    except OSError:
        return False


def app_settings():
    """The app's own settings (QSettings ini, user scope), migrating the pre-rename file first."""
    from PySide6.QtCore import QSettings

    from doe_gui import APP_ID

    migrate_legacy_settings()
    return QSettings(QSettings.IniFormat, QSettings.UserScope, APP_ID, APP_ID)
