# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Every source file carries the two-line licence header (after a shebang / encoding line, before the docstring)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRS = ("doe", "doe_gui", "tests", "packaging", "demos", "examples", "tutorials")
SPDX = "# SPDX-License-Identifier: MIT"
COPYRIGHT = "# Copyright (c) 2026 Fırat Tekmanlı"


def _sources() -> list[Path]:
    return sorted(p for d in DIRS for p in (ROOT / d).rglob("*.py") if "__pycache__" not in p.parts)


def _header_problem(path: Path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    i = 1 if lines and lines[0].startswith("#!") else 0
    if i < len(lines) and re.match(r"#.*coding[:=]", lines[i]):
        i += 1
    if lines[i:i + 2] != [SPDX, COPYRIGHT]:
        return f"{path.as_posix()}: first lines {lines[i:i + 2]!r}"
    return None


def test_every_python_file_has_the_licence_header():
    files = _sources()
    assert len(files) > 100                      # the walk found the tree, not an empty directory
    bad = [m for m in map(_header_problem, files) if m]
    assert not bad, "missing or altered licence header:\n" + "\n".join(bad)


def test_the_header_check_rejects_a_missing_header(tmp_path):
    f = tmp_path / "x.py"
    f.write_text('"""no header"""\n', encoding="utf-8")
    assert _header_problem(f) is not None
    f.write_text(f"#!/usr/bin/env python\n{SPDX}\n{COPYRIGHT}\n\"\"\"ok\"\"\"\n", encoding="utf-8")
    assert _header_problem(f) is None
