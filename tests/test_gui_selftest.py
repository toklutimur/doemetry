# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The --selftest the installer build runs on the frozen exe, run from source: every GUI-vs-CLI
check must hold, so a default that changes only the GUI side (refine) fails here and not first
in packaging/build.ps1."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_selftest_checks_all_pass_from_source(tmp_path):
    out = tmp_path / "selftest.json"
    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
    rc = subprocess.run([sys.executable, "-m", "doe_gui", "--selftest", str(out)], cwd=ROOT, env=env,
                        timeout=300).returncode
    report = json.loads(out.read_text(encoding="utf-8"))
    failed = [k for k, v in report["checks"].items() if not v]
    assert rc == 0 and report["ok"] and not failed and not report["errors"], (failed, report["errors"])
