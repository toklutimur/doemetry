# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Doemetry: a desktop GUI (PySide6) on top of the ``doe`` engine.

The GUI never computes statistics itself: every design, fit and optimisation
goes through ``doe`` (see ``doe_gui.engine``), so the numbers equal the CLI's.
"""

__version__ = "2.2.1"
APP_NAME = "Doemetry"     # the name shown in the UI
APP_NAME_EN = "Doemetry"  # the same name for the English contexts (About, README, installer)
APP_ID = "Doemetry"       # technical id: exe, settings, log folder, ProgIds
# Settings location of the releases before the rename; read once to migrate (resources.migrate_legacy_settings).
LEGACY_APP_ID = "DeneyTasarlaVi"
FILE_SUFFIX = ".doeproj"
