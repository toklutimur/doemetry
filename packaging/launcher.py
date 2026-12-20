# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""PyInstaller entry script for Doemetry.exe."""

import sys

from doe_gui.app import main

if __name__ == "__main__":
    sys.exit(main())
