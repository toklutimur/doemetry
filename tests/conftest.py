# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Pin the UI language for the whole test session: the tests assert Turkish texts and must not depend on
the OS locale or on the developer's stored setting (``doe_gui.i18n``: the environment variable wins)."""

import os

os.environ["DOE_LANG"] = "tr"
