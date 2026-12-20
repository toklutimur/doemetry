# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Repo-wide guard: no git-tracked text file may contain a forbidden name.

The names are kept only as sha256 digests of the lower-cased word (never as text), so this file
cannot leak them. A word token is a maximal run of letters and digits (Unicode, underscore and
punctuation split words); each token is lower-cased and hashed.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FORBIDDEN_SHA256 = frozenset({
    "6fad3f3b5739723f83eba1104ecfc2dbec91bfe9295eef9a48607d9271f0ea3f",
    "f41660b69c19f065f6754bddfddbbdd2db4b9a6cd3854832d3193b0aeef5beac",
    "2ea017282d5f05dd77bfd138ef2fcdcaa77e63b63d17b4625fe54648ce6b0cb3",
    "6c414a1cded861530e7b0eba6c41b4de3804649bb655fe76b716bef978a3f278",
})

_WORD = re.compile(r"[^\W_]+")


def digest(word: str) -> str:
    return hashlib.sha256(word.lower().encode("utf-8")).hexdigest()


def hits_in_text(text: str, digests) -> list[str]:
    """Digests (from ``digests``) of the word tokens of ``text`` (the words themselves are not returned)."""
    return sorted({d for d in map(digest, _WORD.findall(text)) if d in digests})


def read_text_file(path: Path) -> str | None:
    """The file's text, or None for a binary file (a NUL byte or invalid UTF-8)."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def scan(paths, digests, root: Path = ROOT) -> list[tuple[str, str]]:
    """(relative path, digest) of every text file in ``paths`` that holds a token from ``digests``."""
    found = []
    for rel in paths:
        text = read_text_file(root / rel)
        if text is None:
            continue
        found += [(rel, d) for d in hits_in_text(text, digests)]
    return found


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def test_no_tracked_file_holds_a_forbidden_name():
    files = tracked_files()
    assert len(files) > 100   # the listing works (a silent empty listing would pass vacuously)
    # report path and digest only: never echo the word
    assert scan(files, FORBIDDEN_SHA256) == []


def test_guard_can_fail(tmp_path):
    """Self-check with a planted token: the scan must report it, find it in any case and inside
    punctuation, skip binary files and ignore near misses."""
    probe = frozenset({digest("zzforbiddenprobe")})   # a made-up word, only for this self-check
    (tmp_path / "clean.md").write_text("nothing to see here, zzforbiddenprobes and zz_forbidden_probe", encoding="utf-8")
    (tmp_path / "dirty.py").write_text("# note\nx = 'ZzForbiddenProbe-extra'\n", encoding="utf-8")
    (tmp_path / "dotted.txt").write_text("see (zzforbiddenprobe).", encoding="utf-8")
    (tmp_path / "binary.bin").write_bytes(b"\0\1zzforbiddenprobe\2")
    (tmp_path / "latin1.txt").write_bytes("zzforbiddenprobe \xe9".encode("latin-1"))
    names = ["clean.md", "dirty.py", "dotted.txt", "binary.bin", "latin1.txt", "missing.txt"]
    assert scan(names, probe, tmp_path) == [("dirty.py", next(iter(probe))), ("dotted.txt", next(iter(probe)))]
    assert scan(names, FORBIDDEN_SHA256, tmp_path) == []   # the real list does not match the probe


def test_real_digests_are_well_formed_and_not_the_probe():
    assert len(FORBIDDEN_SHA256) == 4
    assert all(re.fullmatch(r"[0-9a-f]{64}", d) for d in FORBIDDEN_SHA256)
    assert digest("zzforbiddenprobe") not in FORBIDDEN_SHA256
