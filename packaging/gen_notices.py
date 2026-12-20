# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Generate THIRD-PARTY-NOTICES.txt (repository root) from the installed packages' own licence files.

    python packaging/gen_notices.py            # (re)write THIRD-PARTY-NOTICES.txt
    python packaging/gen_notices.py --check    # exit 1 if the committed file differs
    python packaging/gen_notices.py --check-bundle <PYZ-00.toc> <_internal dir>   # exit 1 if the build carries
                                               # a third-party package or native file the notices do not list

The file lists every third-party package the frozen app carries (``BUNDLED``: the runtime imports of
``doe``, ``doe_gui`` and their dependencies; build tools such as PyInstaller and pytest are not shipped),
with name, version, licence and the full text of every licence / copying / notice file found in the
installed distribution. Qt's own licence is not in the PySide6 wheels (they hold only the commercial
reference), so the LGPL-3.0 (and the GPL-3.0 it builds on) come from ``packaging/license_texts``.
The output is deterministic (sorted, no timestamps, LF line endings, no trailing blanks) and ends with a
SHA-256 of everything above it. ``--check`` (run by build.ps1) regenerates and compares exactly, so it fails
when an installed package version changed: rerun this script and commit the result after updating the build
environment. ``tests/test_notices.py`` is version independent: it checks the structure and the hash, so a
hand edit fails it on any machine. Stdlib only.
"""

from __future__ import annotations

import hashlib
import re
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "THIRD-PARTY-NOTICES.txt"
TEXTS = Path(__file__).resolve().parent / "license_texts"

# (distribution name, shown name), sorted by shown name below. Qt for Python and its binding generator
# are handled apart (QT_DISTS): their wheels carry no licence text.
BUNDLED = [
    ("contourpy", "contourpy"),
    ("cycler", "cycler"),
    ("et_xmlfile", "et_xmlfile"),
    ("kiwisolver", "kiwisolver"),
    ("matplotlib", "matplotlib"),
    ("numpy", "numpy"),
    ("openpyxl", "openpyxl"),
    ("packaging", "packaging"),
    ("pillow", "Pillow"),
    ("pyparsing", "pyparsing"),
    ("python-dateutil", "python-dateutil"),
    ("scipy", "SciPy"),
]
# listed when installed (over-listing is harmless): python-dateutil before 3 needs six, and 3 or later needs
# tzdata (its zoneinfo database is bundled), matplotlib 3.11 and later need fonttools (matplotlib.dviread)
OPTIONAL = [("fonttools", "fonttools"), ("six", "six"), ("tzdata", "tzdata")]
# Native files the frozen app carries beside the packages (Windows build): (file names in _internal, shown name,
# licence line, licence text file under packaging/license_texts or None for a note). check_bundle() requires
# every entry to be in the build and every loose DLL of the build to be covered by an entry or by LOOSE_OK.
NATIVE = [
    (("python3.dll", "python313.dll"), "CPython runtime", "PSF-2.0 (text: the LICENSE.txt of the installed Python)",
     None),
    (("libcrypto-3.dll", "libssl-3.dll"), "OpenSSL 3 (libcrypto, libssl; used by Python's ssl / hashlib)",
     "Apache-2.0", "Apache-2.0.txt"),
    (("libffi-8.dll",), "libffi (used by Python's ctypes)", "MIT", "libffi-MIT.txt"),
    (("VCRUNTIME140.dll", "VCRUNTIME140_1.dll", "ucrtbase.dll"),
     "Microsoft Visual C++ runtime and Universal C Runtime (vcruntime140*.dll, ucrtbase.dll, api-ms-win-*.dll)",
     "Microsoft redistributable components (not open source)", None),
]
LOOSE_OK = ("base_library.zip",)   # other loose files: *.pyd (stdlib extension modules) and api-ms-win-*.dll (UCRT)

QT_DISTS = [("PySide6", "PySide6 (Qt for Python)"), ("shiboken6", "shiboken6")]
QT_LIBS_DIST = "PySide6_Essentials"   # the wheel that carries the Qt shared libraries the app loads

LICENCE_NAME = re.compile(r"licen[cs]e|copying|notice", re.I)
SKIP_SUFFIX = {".py", ".pyc", ".pyi", ".h", ".hpp", ".c", ".cc", ".cpp", ".pyx", ".pxd", ".so", ".dll", ".pyd",
               ".lib", ".json", ".ttf", ".otf"}
SKIP_NAMES = {"licenseref-qt-commercial.txt"}   # we use Qt under the LGPL, not the commercial terms
RULE = "=" * 78
THIN = "-" * 78
SUM_PREFIX = "Content-SHA256: "   # last line: the hash of everything above it (tests/test_notices.py)


def _dist(name: str):
    try:
        return metadata.distribution(name)
    except metadata.PackageNotFoundError:
        return None


def bundled() -> list[tuple[str, str]]:
    """BUNDLED plus the optional packages this environment has."""
    return BUNDLED + [(d, s) for d, s in OPTIONAL if _dist(d) is not None]


def _python_licence() -> Path:
    return Path(sys.base_prefix) / "LICENSE.txt"


def missing() -> list[str]:
    """Distributions the notices need that are not installed (the freshness test skips on these)."""
    names = [d for d, _ in BUNDLED] + [d for d, _ in QT_DISTS] + [QT_LIBS_DIST]
    gone = [n for n in names if _dist(n) is None]
    return gone + ([] if _python_licence().is_file() else [str(_python_licence())])


def _read(path: Path) -> str:
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return "\n".join(line.rstrip() for line in lines).strip("\n")


def licence_files(dist) -> list[tuple[str, str]]:
    """(path inside the distribution, text) of every licence-like file, sorted by path."""
    out = []
    for f in dist.files or []:
        posix = f.as_posix()
        name = f.name
        if not LICENCE_NAME.search(name) or name.lower() in SKIP_NAMES or Path(name).suffix.lower() in SKIP_SUFFIX:
            continue
        p = Path(dist.locate_file(f))
        if p.is_file():
            out.append((posix, _read(p)))
    return sorted(out)


def _licence_line(dist) -> str:
    md = dist.metadata
    expr = md.get("License-Expression")
    if expr:
        return expr
    lic = " ".join((md.get("License") or "").split())
    if lic and len(lic) <= 60:
        return lic
    classifiers = [c.split("::")[-1].strip() for c in md.get_all("Classifier") or [] if c.startswith("License ::")]
    return "; ".join(sorted(classifiers)) or "see the licence text below"


def _qt_section() -> list[str]:
    qt = _dist(QT_LIBS_DIST)
    lines = [
        RULE,
        f"Qt {qt.version} (shared libraries shipped in {QT_LIBS_DIST} {qt.version})",
        RULE,
        "Licence: LGPL-3.0-only (Qt is offered under LGPL-3.0, GPL-2.0, GPL-3.0 or a commercial licence;",
        "Doemetry uses it under the GNU Lesser General Public License version 3).",
        "Source: https://download.qt.io/official_releases/qt/ and https://code.qt.io/",
        "",
        "LGPL statement. Doemetry uses Qt only through PySide6 (Qt for Python), and loads Qt as dynamically",
        "linked shared libraries (the .dll files in the PySide6 folder under _internal, inside the unpacked",
        "application folder that holds Doemetry.exe). Doemetry does not modify Qt. You may replace those",
        "libraries with a modified version of Qt or PySide6 (binary compatible with the one shipped) and",
        "Doemetry will use it. The",
        "corresponding source code of Qt and PySide6 is available from the addresses above and from",
        "https://code.qt.io/cgit/pyside/pyside-setup.git. The full licence texts follow.",
        "",
        "Qt also contains third-party components (for example image, font and text-shaping libraries) under",
        "their own licences; they are listed in the Qt documentation, \"Licenses Used in Qt\":",
        "https://doc.qt.io/qt-6/licenses-used-in-qt.html",
        "",
        THIN,
        "GNU LESSER GENERAL PUBLIC LICENSE, Version 3 (packaging/license_texts/LGPL-3.0.txt)",
        THIN,
        _read(TEXTS / "LGPL-3.0.txt"),
        "",
        THIN,
        "GNU GENERAL PUBLIC LICENSE, Version 3 (packaging/license_texts/GPL-3.0.txt), incorporated by the LGPL",
        THIN,
        _read(TEXTS / "GPL-3.0.txt"),
        "",
    ]
    for dname, shown in QT_DISTS:
        d = _dist(dname)
        lines += [RULE, f"{shown} {d.version}", RULE,
                  f"Licence: LGPL-3.0-only (chosen from: {d.metadata.get('License-Expression')})",
                  "Source: https://code.qt.io/cgit/pyside/pyside-setup.git",
                  "Licence text: see the LGPL-3.0 and GPL-3.0 texts above.", ""]
    return lines


def _native_section() -> list[str]:
    lines = []
    for files, shown, lic, text in NATIVE:
        lines += [RULE, shown, RULE, f"Licence: {lic}", "Files: " + ", ".join(files)]
        if shown == "CPython runtime":
            lines += [f"Version: {sys.version.split()[0]}", "", THIN, "LICENSE.txt of the Python installation", THIN,
                      _read(_python_licence())]
        elif text:
            lines += ["", THIN, f"packaging/license_texts/{text}", THIN, _read(TEXTS / text)]
        else:
            lines += ["Licence terms: https://visualstudio.microsoft.com/license-terms/ (redistributable files)"]
        lines.append("")
    return lines


def generate() -> str:
    """The whole THIRD-PARTY-NOTICES.txt text (LF line endings, one trailing newline)."""
    lines = [
        "THIRD-PARTY NOTICES",
        "",
        "Doemetry (c) 2026 Fırat Tekmanlı is released under the MIT licence (file LICENSE). The installed",
        "application folder also contains the third-party components below, each under its own licence. This",
        "file is generated by packaging/gen_notices.py from the licence files of the installed packages; do",
        "not edit it by hand.",
        "",
        "Components: " + ", ".join(sorted(["Qt", *(s for _, s in QT_DISTS), *(s for _, s in bundled())],
                                          key=str.lower)),
        "",
    ]
    lines += _qt_section()
    for dname, shown in sorted(bundled(), key=lambda x: x[1].lower()):
        d = _dist(dname)
        lines += [RULE, f"{shown} {d.version}", RULE, f"Licence: {_licence_line(d)}"]
        home = d.metadata.get("Home-page") or next(
            (u.split(",", 1)[1].strip() for u in d.metadata.get_all("Project-URL") or []
             if u.split(",", 1)[0].strip().lower() in ("homepage", "home", "source", "repository")), "")
        if home:
            lines.append(f"Home: {home}")
        files = licence_files(d)
        if not files:
            lines.append("(no licence file is installed with this package)")
        for path, text in files:
            lines += ["", THIN, f"{path}", THIN, text]
        lines.append("")
    lines += _native_section()
    body = "\n".join(lines).rstrip("\n") + "\n"
    return body + "\n" + SUM_PREFIX + hashlib.sha256(body.encode("utf-8")).hexdigest() + "\n"


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def check_bundle(toc: Path, internal: Path) -> list[str]:
    """Problems between a PyInstaller build and the notices (empty = fine). Version independent: it compares
    names, never versions. Every third-party top-level module of the build (PYZ table of contents, directories and
    extension modules of _internal) must belong to an installed distribution the notices list; every native file
    of NATIVE must be in the build and every other loose DLL must be covered."""
    listed = {_norm(d) for d, _ in BUNDLED + OPTIONAL}
    tops = set(re.findall(r"\('([A-Za-z0-9_]+)[.']", toc.read_text(encoding="utf-8", errors="replace")))
    files = {p.name for p in internal.iterdir() if p.is_file()}
    for p in internal.iterdir():
        if p.is_dir() and not p.name.endswith(".dist-info"):
            tops.add(p.name[:-5] if p.name.endswith(".libs") else p.name)
        elif p.suffix == ".pyd":
            tops.add(p.name.split(".")[0])
    first_party = {"doe", "doe_gui", "examples", "demos", "tutorials"}
    owners = metadata.packages_distributions()
    out = []
    for top in sorted(tops - first_party):
        if top in sys.stdlib_module_names or top.startswith(("pyi", "_pyi")) or top in ("base_library", "__future__"):
            continue
        dists = [_norm(d) for d in owners.get(top, [])]
        if not dists:
            out.append(f"{top}: top-level module of the build with no installed distribution (add it to NATIVE or check)")
        elif not any(d in listed or d.startswith(("pyside6", "shiboken6")) for d in dists):
            out.append(f"{top}: bundled from {dists} but missing from the notices (add it to BUNDLED / OPTIONAL)")
    covered = {f for files_, *_ in NATIVE for f in files_}
    for f in sorted(covered - files):
        out.append(f"{f}: in NATIVE but not in the build (remove it from NATIVE)")
    for f in sorted(files):
        if f not in covered and f not in LOOSE_OK and not f.endswith(".pyd") and not f.startswith("api-ms-win-"):
            out.append(f"{f}: loose file in the build not covered by NATIVE")
    return out


def main(argv: list[str]) -> int:
    if "--check-bundle" in argv:
        i = argv.index("--check-bundle")
        problems = check_bundle(Path(argv[i + 1]), Path(argv[i + 2]))
        for p in problems:
            print("notices: " + p, file=sys.stderr)
        return 1 if problems else 0
    gone = missing()
    if gone:
        print("not installed: " + ", ".join(gone), file=sys.stderr)
        return 2
    text = generate()
    if "--check" in argv:
        have = OUT.read_text(encoding="utf-8").replace("\r\n", "\n") if OUT.is_file() else None
        if have != text:
            print(f"{OUT.name} is out of date: run python packaging/gen_notices.py", file=sys.stderr)
            return 1
        return 0
    OUT.write_bytes(text.encode("utf-8"))
    print(f"wrote {OUT} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
