# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""AST scan for user-visible text literals that bypass the catalogue (``doe_gui.i18n.tr``).

Used by ``tests/test_gui_i18n.py`` (the sweep, the key-set test) and, as a script, to wrap new literals:

    python tests/i18n_scan.py list [files...]     # print every literal that is not wrapped in tr()
    python tests/i18n_scan.py wrap FILE...        # rewrite them as tr("...") / tr("...").format(...)

A literal counts as user text when ``looks_ui`` says so (letters, and a space, a non-ASCII letter or a
capitalised word; code-like lower-case tokens, dict keys, subscripts, docstrings and HTML/format
scaffolding do not). What is left that is not user text goes into ``ALLOW`` below, per file.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUI = ROOT / "doe_gui"

_TAG = re.compile(r"<[^>]*>|&[a-z]+;|\{[^{}]*\}|%[sd]|\\n")
_NONASCII = re.compile(r"[ÇĞİÖŞÜçğıöşüÄäÖöÜüß€²·–→≤≥±×σαβ…]")


def looks_ui(s: str) -> bool:
    """True when the text reads as words a user sees (see the module text)."""
    t = _TAG.sub(" ", s).replace("&", "").strip(" .…:;!?-")
    if not re.search(r"[^\W\d_]{2,}", t):
        return False
    if re.fullmatch(r"[a-z][A-Za-z0-9_./\-]*", t):
        return False
    if t in TR_LOWER:
        return True
    if _NONASCII.search(t) and re.search(r"[^\W\d_]{2,}", t):
        return True
    if " " in t:
        return True
    return bool(re.fullmatch(r"[A-Z][a-z]+", t))


# lower-case ASCII Turkish words that are user text (looks_ui cannot tell them from code tokens)
TR_LOWER = {"bekliyor", "dosya", "optimizasyon", "optimumda", "proje", "rapor", "tablo", "yok", "uygulanamaz",
            "iyi", "evet", "hayır", "hayir", "boş", "bos"}

# Literals that look like text but are not shown to the user, per file (exact string). "*" = every file.
ALLOW: dict[str, set[str]] = {
    "*": {"Monte Carlo", "Project", "Segoe UI", "DejaVu Sans", "Consolas", "Cascadia Mono", "DejaVu Sans Mono"},
    "engine.py": {"{0} terms is more than {MAX_TERMS}"},
    "charts.py": {"outside lower center", "offset points", "upper left", "lower right", "upper right"},
    "grids.py": {"aeiouyıöüäâêîôûàáèéìíòóùúëïåæøœ"},   # the vowels of the abbreviation rule (default_abbr)
    "app.py": {"Fonts"},
    "__init__.py": {"Doemetry"},
    "resources.py": {"{key}_{lang}.doeproj"},
    "art.py": {"art_{role}.png"},
    # the citation is a reference, quoted as written in every language; the component names are product names
    "about.py": {"Fırat Tekmanlı", "{APP_NAME_EN}: a Design-of-Experiments toolkit and desktop application",
                 "{family}, {0}. ({1}). {2} (version {3}). {4}", "Python", "Qt (PySide6, LGPL)"},
    "mainwindow.py": {"Documents"},
    "report.py": {"pdf painter", "empty pdf", '<html><head><meta charset="utf-8"><title>',
                  ' width="100%" class="t s{size}"', "chart{0}.png", 'src="{name}"'},
    "wizard.py": {"outside the constraints", "step_{state}_fg"},
}
# whole files that hold no user text (internal descriptions, self-test plumbing)
SKIP_FILES = {"theme.py", "selftest.py"}
# a literal inside these assignments is a regex / engine pattern, not text (texts.py)
PATTERN_TARGETS = {"_SKIP", "_PATTERNS", "_FULL"}


def _allowed(rel: str, s: str) -> bool:
    if s.startswith(r"\s") or "(?" in s:   # a regular expression
        return True
    return s in ALLOW["*"] or s in ALLOW.get(Path(rel).name, ())


def _parents(tree: ast.AST) -> dict:
    parents = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            parents[c] = n
    return parents


def _in_pattern_target(n, parents) -> bool:
    """Is ``n`` the first element of a pair inside _SKIP / _PATTERNS / _FULL?"""
    p = parents.get(n)
    if isinstance(p, ast.Tuple) and p.elts and p.elts[0] is n:
        q = parents.get(p)
        while q is not None and not isinstance(q, ast.Assign):
            q = parents.get(q)
        if isinstance(q, ast.Assign):
            return any(isinstance(t, ast.Name) and t.id in PATTERN_TARGETS for t in q.targets)
    return False


def _is_tr_arg(n, parents) -> bool:
    p = parents.get(n)
    return isinstance(p, ast.Call) and isinstance(p.func, ast.Name) and p.func.id == "tr" and p.args and p.args[0] is n


def template(js: ast.JoinedStr, src: str):
    """(template, positional args, keyword names) of an f-string, or None when it is too complex."""
    out, pos, names = [], [], []
    for v in js.values:
        if isinstance(v, ast.Constant):
            out.append(str(v.value).replace("{", "{{").replace("}", "}}"))
            continue
        expr = ast.get_source_segment(src, v.value)
        if expr is None or v.format_spec is not None and not all(isinstance(x, ast.Constant) for x in v.format_spec.values):
            return None
        spec = "".join(str(x.value) for x in v.format_spec.values) if v.format_spec else ""
        conv = {-1: "", 115: "!s", 114: "!r", 97: "!a"}[v.conversion]
        if isinstance(v.value, ast.Name):
            name = v.value.id
            if name not in names:
                names.append(name)
            field = name
        else:
            if expr not in pos:
                pos.append(expr)
            field = str(pos.index(expr))
        out.append("{" + field + conv + (":" + spec if spec else "") + "}")
    return "".join(out), pos, names


def ui_literals(path: Path, rel: str | None = None):
    """[(lineno, kind, text, node)] of the user-text literals in ``path`` that are not inside ``tr()``.
    kind is 'S' (plain string) or 'F' (f-string, text = its template)."""
    rel = rel or str(path)
    if Path(rel).name in SKIP_FILES:
        return []
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    parents = _parents(tree)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            p = parents.get(n)
            if isinstance(p, ast.Expr) or isinstance(p, ast.JoinedStr) or isinstance(p, ast.FormattedValue):
                continue
            if isinstance(p, ast.Dict) and n in p.keys:
                continue
            if isinstance(p, ast.Subscript) or isinstance(p, ast.arg) or _is_tr_arg(n, parents):
                continue
            if _in_pattern_target(n, parents) or _allowed(rel, n.value):
                continue
            if looks_ui(n.value):
                out.append((n.lineno, "S", n.value, n))
        elif isinstance(n, ast.JoinedStr):
            # only the outermost f-string; one nested in an expression is handled on the next pass
            p = parents.get(n)
            while p is not None and not isinstance(p, ast.JoinedStr):
                p = parents.get(p)
            if p is not None:
                continue
            tpl = template(n, src)
            text = tpl[0] if tpl else "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values)
            if looks_ui(text) and not _allowed(rel, text):
                out.append((n.lineno, "F", text, n))
    return sorted(out, key=lambda x: (x[0], x[3].col_offset))


def _offsets(src: str):
    """Absolute character offset of every line start (ast columns are UTF-8 byte offsets)."""
    starts, pos = [], 0
    for line in src.splitlines(keepends=True):
        starts.append(pos)
        pos += len(line)
    return starts


def _abs(src_lines, starts, lineno, col):
    line = src_lines[lineno - 1]
    return starts[lineno - 1] + len(line.encode("utf-8")[:col].decode("utf-8"))


def _quote(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def _chunks(text: str, width: int = 92):
    """Split a long template at spaces into pieces for an implicit concatenation."""
    if len(text) <= width:
        return [text]
    parts, cur = [], ""
    for w in re.findall(r"\S+\s*|\s+", text):
        if len(cur) + len(w) > width and cur:
            parts.append(cur)
            cur = ""
        cur += w
    if cur:
        parts.append(cur)
    return parts


def wrap_file(path: Path, rel: str | None = None) -> int:
    """Rewrite the literals found by ``ui_literals`` as ``tr(...)`` calls; returns how many."""
    src = Path(path).read_text(encoding="utf-8")
    found = ui_literals(path, rel)
    # drop literals nested inside another literal found (f-string inside f-string expr)
    lines = src.splitlines(keepends=True)
    starts = _offsets(src)
    edits = []
    for lineno, kind, text, node in found:
        a = _abs(lines, starts, node.lineno, node.col_offset)
        b = _abs(lines, starts, node.end_lineno, node.end_col_offset)
        if kind == "S":
            edits.append((a, b, "tr(" + src[a:b] + ")"))
            continue
        tpl = template(node, src)
        if tpl is None:
            print(f"  SKIP complex f-string at {path}:{lineno}", file=sys.stderr)
            continue
        text, pos, names = tpl
        indent = " " * (node.col_offset + 4)
        chunks = _chunks(text)
        lit = ("\n" + indent).join(_quote(c) for c in chunks)
        if len(chunks) > 1:
            lit = "\n" + indent + lit
        args = list(pos) + [f"{n}={n}" for n in names]
        call = "tr(" + lit + ")"
        if args:
            call += ".format(" + ", ".join(args) + ")"
        edits.append((a, b, call))
    # an edit nested inside another one would corrupt the text: keep the outer one, redo on the next pass
    edits.sort()
    kept, last_end = [], -1
    for e in edits:
        if e[0] >= last_end:
            kept.append(e)
            last_end = e[1]
    for a, b, new in sorted(kept, reverse=True):
        src = src[:a] + new + src[b:]
    if kept:
        src = _ensure_import(src)
        Path(path).write_text(src, encoding="utf-8", newline="\n")
    return len(kept)


def _ensure_import(src: str) -> str:
    if re.search(r"^from doe_gui\.i18n import .*\btr\b", src, re.M):
        return src
    tree = ast.parse(src)
    last = None
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            last = n
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            break
    lines = src.splitlines(keepends=True)
    at = last.end_lineno if last else 0
    lines.insert(at, "from doe_gui.i18n import tr\n")
    return "".join(lines)


def gui_files() -> list[Path]:
    return sorted(p for p in GUI.rglob("*.py") if "i18n" not in p.parts)


if __name__ == "__main__":
    cmd, files = sys.argv[1], [Path(a) for a in sys.argv[2:]] or gui_files()
    total = 0
    for f in files:
        if cmd == "list":
            for lineno, kind, text, _ in ui_literals(f):
                print(f"{f.name}:{lineno}{kind}| {text[:100]!r}")
                total += 1
        else:
            k = wrap_file(f)
            total += k
            if k:
                print(f"{f.name}: {k}")
    print(total)


def catalogue_keys() -> dict[str, list[str]]:
    """{turkish source text: ['file:line', ...]} of every ``tr("literal")`` call in doe_gui (the keys the
    catalogues must hold). A ``tr`` argument that is not a plain string literal is reported under ''."""
    keys: dict[str, list[str]] = {}
    for f in gui_files():
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "tr":
                a = n.args[0] if n.args else None
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    keys.setdefault(a.value, []).append(f"{f.name}:{n.lineno}")
                else:
                    keys.setdefault("", []).append(f"{f.name}:{n.lineno}")
    return keys
