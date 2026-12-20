# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Editable factor and response grids (spreadsheet style), shared by the design wizard (on its
copy of the project) and the Faktörler / Yanıtlar windows (on the open project).

A grid shows one row per item plus an "Ekle..." row: typing a name there adds an item. Below
it: Yeni... / Düzenle... / Sil and a count ("Faktörler: 3"). Errors are listed in red under
the grid (plain text: names come from the user or a file).

``ConstraintGrid`` lists the linear constraints on the experimental region
(``project.constraints``): one coefficient column per quantitative factor, İşaret (≤ / ≥),
Sınır and the inequality as text ("Sıcaklık + 2 × Süre ≤ 200", plain text).

Factors: Ad, Kısaltma, Birim, Tür (Nicel / Nitel), Ayarlar ("40 – 60" for a quantitative
factor, "A, B, C" for a qualitative one: two or more levels separated by commas). Responses: Ad, Kısaltma, Birim, Koşul
(Gerekli / Kritik), Amaç (Yok / Maksimize / Minimize / Hedef), Min, Hedef, Maks; the last
five are the optimisation goal (``project.goals``); Formül makes the response a derived one (its
worksheet column is computed, ``doe.formula``). A formula that does not parse, names something
that is not a quantitative factor or a response, or makes a cycle is refused with a Turkish
message before anything changes. Renames reach the names inside every formula
(``update_formulas``) and the per-response exclusions (``excluded_for``) of the worksheet rows.

The grid never mutates the project silently: every change calls ``before(label)`` (the main
window's ``record_undo``), applies the items, then ``after()`` (``mark_dirty``).
"""

from __future__ import annotations

import re
import weakref

from PySide6.QtCore import QItemSelectionModel, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import QHBoxLayout, QHeaderView, QPushButton, QTableWidget, QVBoxLayout, QWidget

from doe_gui import anim, theme
from doe_gui.pages.base import ColoredHeader, cell_combo, fmt, item, plain_label, set_reason
from doe_gui.texts import TIPS
from doe_gui.project import (MAX_CONSTRAINTS, MAX_LEVELS, constraint_text, factor_levels, formula_message, pending_names,
                             match_level, parse_number, rename_in, reserved_name, same_name)
from doe_gui.i18n import tr

KINDS = {"continuous": tr("Nicel"), "categorical": tr("Nitel")}
CONDITIONS = {"normal": tr("Gerekli"), "critical": tr("Kritik")}
GOALS = {"none": tr("Yok"), "maximize": tr("Maksimize"), "minimize": tr("Minimize"), "target": tr("Hedef")}
ADD_TEXT = tr("Ekle...")
DASH = "–"
FORMULA_SLACK = 24   # px beyond the text width of the Formül column (ResponseGrid.slack)

FACTOR_TIPS = {
    0: tr("<p><b>Ad</b>: faktörün adı (ör. Sıcaklık). Grafiklerde ve raporda bu ad görünür.</p>"),
    1: tr("<p><b>Kısaltma</b>: kısa ad (ör. Temp). Boş bırakılırsa adın ilk harfleri kullanılır.</p>"),
    2: tr("<p><b>Birim</b>: ör. °C, dk, g. İsteğe bağlı ama raporu okunur kılar.</p>"),
    3: tr("<p><b>Tür</b>: <b>Nicel</b> faktör sayısal bir aralıkta ayarlanır (sıcaklık, süre). "
       "<b>Nitel</b> faktörün iki veya daha fazla adlandırılmış seviyesi vardır "
       "(tedarikçi A / B / C).</p>"),
    4: tr("<p><b>Ayarlar</b>: nicel faktörde alt ve üst değer, ör. <b>40 – 60</b> veya <b>2,5 - 4</b>; "
       "nitel faktörde seviyeler virgülle ayrılarak, ör. <b>A, B</b> veya <b>Su, Etanol, Aseton</b>.</p>"),
}
RESPONSE_TIPS = {
    0: tr("<p><b>Ad</b>: ölçtüğünüz sonucun adı (ör. Verim).</p>"),
    1: tr("<p><b>Kısaltma</b>: kısa ad (ör. Ni%).</p>"),
    2: tr("<p><b>Birim</b>: ör. %, mg/L. İsteğe bağlı.</p>"),
    3: tr("<p><b>Koşul</b>: <b>Kritik</b> yanıt sınırların dışına çıkarsa optimum kabul edilmez.</p>"),
    4: tr("<p><b>Amaç</b>: optimizasyonda yanıtla ne yapılacağı (maksimize, minimize, hedef değer).</p>"),
    5: tr("<p><b>Min</b>: kabul edilebilir en düşük değer.</p>"),
    6: tr("<p><b>Hedef</b>: ulaşmak istediğiniz değer.</p>"),
    7: tr("<p><b>Maks</b>: kabul edilebilir en yüksek değer.</p>"),
    8: TIPS["formula"],
}


def _is_number(v) -> bool:
    try:
        return parse_number(v) is not None
    except ValueError:
        return False


def settings_text(f: dict) -> str:
    if f.get("kind", "continuous") == "categorical":
        return ", ".join(factor_levels(f))
    lo, hi = f.get("low"), f.get("high")
    a = fmt(lo) if not isinstance(lo, str) else lo
    b = fmt(hi) if not isinstance(hi, str) else hi
    return f"{a} {DASH} {b}" if (a or b) else ""


def parse_settings(text: str, kind: str) -> tuple:
    """'40 – 60', '2,5 - 4', '-1 .. 1', '10 to 20' -> (low, high) numbers; 'A, B, C' -> a list
    of levels (2 to ``MAX_LEVELS``, distinct; separators , ; /). Raises ValueError with a
    Turkish message."""
    s = text.strip()
    if kind == "categorical":
        parts = [x.strip() for x in re.split(r"[;,/]", s) if x.strip()]
        if len(parts) < 2:
            raise ValueError(tr(
                                 "Nitel faktörün en az iki seviyesini virgülle ayırarak yazın (ör. A, B, C); girilen: "
                                 "'{text}'.").format(text=text))
        if len(parts) > MAX_LEVELS:
            raise ValueError(tr("Nitel faktör en çok {MAX_LEVELS} seviye alabilir; girilen: {0}.").format(len(parts), MAX_LEVELS=MAX_LEVELS))
        if len(set(parts)) != len(parts):
            raise ValueError(tr("Nitel faktörün seviyeleri birbirinden farklı olmalı; girilen: '{text}'.").format(text=text))
        return parts
    m = re.fullmatch(r"\s*(\S+?)\s*(?:–|—|\.\.|;|\bto\b|\s-\s|(?<=\d)-(?=[\d−-]))\s*(\S+)\s*", s)
    if not m:
        raise ValueError(tr("Ayarları '40 – 60' biçiminde yazın (alt – üst); girilen: '{text}'.").format(text=text))
    try:
        lo, hi = parse_number(m.group(1)), parse_number(m.group(2))
    except ValueError:
        raise ValueError(tr("Ayarlar sayı olmalı (ör. 2,5 – 4); girilen: '{text}'.").format(text=text)) from None
    if lo is None or hi is None:
        raise ValueError(tr("Alt ve üst değeri yazın (ör. 40 – 60); girilen: '{text}'.").format(text=text))
    return lo, hi


ABBR_MAX = 6   # our choice: the length of an automatic abbreviation (a longer name is shortened)


def name_words(name: str) -> list[str]:
    """The words of a factor or response name: split at spaces and punctuation, at a lower-to-upper
    change ('WaterTemp' -> Water, Temp), before the last capital of a capital run that starts a word
    ('pHValue' -> p, H, Value) and between letters and digits ('Faktör12' -> Faktör, 12)."""
    words, cur = [], ""
    for i, ch in enumerate(name):
        if not ch.isalnum():
            if cur:
                words.append(cur)
            cur = ""
            continue
        if cur:
            prev = cur[-1]
            nxt = name[i + 1] if i + 1 < len(name) else ""
            if (ch.isdigit() != prev.isdigit() or ch.isupper() and prev.islower()
                    or ch.isupper() and prev.isupper() and nxt.islower()):
                words.append(cur)
                cur = ""
        cur += ch
    if cur:
        words.append(cur)
    return words


ABBR_STEM = 4   # our choice: the shortest cut of a long one-word name ('Temp', not 'Tem')
# vowels of the Latin-script languages the UI is used in (Turkish, English, German, ...); a leading 'y' is a consonant
_VOWELS = frozenset("aeiouyıöüäâêîôûàáèéìíòóùúëïåæøœ")


def _is_vowel(word: str, i: int) -> bool:
    c = word[i].lower()[:1]   # 'İ'.lower() is two characters
    return c in _VOWELS and not (i == 0 and c == "y")


def _word_cuts(word: str):
    """Readable shortenings of one long word, shortest first: every start of ``word`` that ends in a
    consonant after its first vowel and is ``ABBR_STEM`` to ``ABBR_MAX`` characters long
    ('Temperature' -> Temp, Temper; 'Pressure' -> Pres, Press; 'Sıcaklık' -> Sıcak, Sıcakl)."""
    vowel = False
    for i in range(len(word)):
        if _is_vowel(word, i):
            vowel = True
        elif vowel and ABBR_STEM <= i + 1 <= ABBR_MAX and word[i].isalpha():
            yield word[:i + 1]


def _abbr_forms(words: list[str]):
    """Candidate abbreviations of ``words``, most readable first (see ``default_abbr``)."""
    if len(words) == 1:
        word = words[0]
        if len(word) > ABBR_MAX:
            yield from _word_cuts(word)
        yield word[:ABBR_MAX]
        return
    for k in range(1, max(len(w) for w in words) + 1):
        yield "".join(w if w.isdigit() else (w[0].upper() + w[1:k]) for w in words)


def default_abbr(name: str, taken=()) -> str:
    """The automatic abbreviation of a new item called ``name`` (the user can overwrite it; see
    ``follow_abbr`` for a rename). Our choice, for readable and unique short labels: a one-word name of
    up to ``ABBR_MAX`` characters stays whole ('Feed', 'Yield'); a longer one is cut after a consonant,
    at the first such cut of at least ``ABBR_STEM`` letters, so the label ends where a syllable or a
    word stem does ('Temperature' -> 'Temp', 'Stirring' -> 'Stir', 'Pressure' -> 'Pres', 'Surface' ->
    'Surf', 'Sıcaklık' -> 'Sıcak'); a name of several words (``name_words``) takes the capitalised
    initial of each word and a number whole ('CuttingSpeed' -> 'CS', 'DepthOfCut' -> 'DOC', 'Faktör3'
    -> 'F3'). When that reads like a name or an abbreviation in ``taken`` (compared as ``same_name``
    does: case and Turkish letters folded), a one-word name takes its next longer cut ('Temper'), a
    name of several words one more letter per word ('WaterTemp' beside 'WaterTension' -> 'WaTe'), then
    a number is added ('WT2'; after an underscore when the label already ends in a digit, so 'F1'
    beside 'F12' gives 'F1_2', never a second 'F12'-like 'F13'). A blank name has no abbreviation."""
    if not name.strip():
        return ""
    words = (name_words(name) or [re.sub(r"\s+", "", name)])[:ABBR_MAX]   # a very long name: its first words
    used = [t for t in taken if t]
    first = None
    for form in _abbr_forms(words):
        first = first or form
        if form and not any(same_name(form, t) for t in used):
            return form
    sep = "_" if first[-1:].isdigit() else ""
    n = 2
    while any(same_name(f"{first}{sep}{n}", t) for t in used):
        n += 1
    return f"{first}{sep}{n}"


def taken_labels(project) -> list[str]:
    """Every name and abbreviation of the project's factors and responses (``default_abbr``'s ``taken``)."""
    return [x for d in list(project.factors) + list(project.responses)
            for x in (d.get("name"), d.get("abbr")) if x]


def rename_map(old_items: list[dict], new_items: list[dict]) -> dict[str, str]:
    """``{old name: new name}`` of the rows whose name changed, matched by position (a rename keeps
    its row; ``project.rename_in`` moves the keys all at once, never by looking a name up)."""
    return {o["name"]: n["name"] for o, n in zip(old_items, new_items)
            if o.get("name") and n["name"] and o["name"] != n["name"]}


def _set_refused(widget, on: bool) -> None:
    import shiboken6

    if not shiboken6.isValid(widget) or bool(widget.property("refused")) == on:
        return
    widget.setProperty("refused", "true" if on else "")
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def pulse_refusal(widget) -> None:
    """A refused edit flashes ``widget``'s border in the error colour for one ``MOTION["normal_ms"]``
    (``anim.pulse``; the QSS rule is ``[refused="true"]``). With animations off ``anim.pulse`` returns
    ``None`` after one ``setter(0.0)``: the border simply stays as it was, and the refusal message
    (the actual feedback) is unchanged. Cosmetic only: never touches the project."""
    old = getattr(widget, "_refusal_anim", None)
    if old is not None:
        old.stop()
        old.deleteLater()
        widget._refusal_anim = None

    def setter(phase: float) -> None:
        _set_refused(widget, 0.0 < phase < 1.0)

    ms = theme.MOTION["normal_ms"]
    running = anim.pulse(widget, setter, duration_ms=ms)
    widget._refusal_anim = running
    if running is None:
        return

    def stop() -> None:
        import shiboken6

        if not shiboken6.isValid(widget):
            return
        if getattr(widget, "_refusal_anim", None) is not running:
            return   # a newer pulse replaced (and deleted) this animation: its own timer ends the flash
        widget._refusal_anim = None
        running.stop()
        running.deleteLater()
        _set_refused(widget, False)

    QTimer.singleShot(ms, stop)


def commit_edit(old_items: list[dict], new_items: list[dict], *, edit_problem, before, apply,
                after) -> tuple[tuple[str, str] | None, list[str]]:
    """The widget-free commit sequence of an item table (``ItemGrid.commit``; a card view calls it too).

    ``edit_problem(old, new)`` -> ``(title, text)`` or None; ``before()`` records the undo step;
    ``apply(items, renames)`` changes the project and returns notes; ``after()`` is the change hook.
    Returns ``(refusal, notes)``. A refusal (``(title, text)``) means nothing was called but
    ``edit_problem``; otherwise the project is changed in one ``before`` / ``apply`` / ``after`` step."""
    renames = rename_map(old_items, new_items)
    refused = edit_problem(old_items, new_items)
    if refused:
        return refused, []
    before()
    notes = apply(new_items, renames) or []
    after()
    return None, list(notes)


def name_problem(old_items: list[dict], new_items: list[dict], other_names, kind: str) -> str | None:
    """Why the edited names cannot be taken (Turkish), or None. A renamed or new item may not
    take a reserved column name, the name of another item of the same table, or a name of the
    other table (factor and response names share the worksheet's columns): the edit is
    refused instead of letting two columns carry one name for a moment (QA3 D1/D2)."""
    other = set(other_names)
    other_kind = tr("yanıt") if kind == tr("faktör") else tr("faktör")
    # names the table has already: never "new", whatever row they move to after a row is
    # deleted or inserted (QA4 review: deleting the row above a loaded 'Tür' was refused)
    old_names = [(m.get("name") or "").strip() for m in old_items]
    more_empty = sum(1 for m in new_items if not (m.get("name") or "").strip()) > old_names.count("")
    for i, d in enumerate(new_items):
        name = (d.get("name") or "").strip()
        before = old_names[i] if i < len(old_names) else None
        if not name:
            if before and more_empty:   # an emptied name would orphan its column and data (QA4 D1)
                return (tr(
                            "{0} adı boş bırakılamaz; eski ad ('{before}') geri yazıldı. Silmek için satırı seçip 'Sil' "
                            "düğmesini kullanın.").format(kind.capitalize(), before=before))
            continue
        if name == before:
            continue
        if reserved_name(name) and name not in old_names:
            return tr("'{name}' ayrılmış bir sütun adı; başka bir ad seçin.").format(name=name)
        if name in other:
            return (tr(
                        "'{name}' adı bir {other_kind} için kullanılıyor. Faktör ve yanıt adları birbirinden farklı "
                        "olmalı; başka bir ad seçin.").format(name=name, other_kind=other_kind))
        if any(j != i and (m.get("name") or "").strip() == name for j, m in enumerate(new_items)):
            return tr("'{name}' adı başka bir {kind} için kullanılıyor; başka bir ad seçin.").format(name=name, kind=kind)
        if name in old_names:   # a loaded name: a case-only pair from an older file still opens
            continue
        twin = next((n for n in other if same_name(n, name)), None)
        twin_kind = other_kind
        if twin is None:
            twin_kind = kind
            twin = next(((m.get("name") or "").strip() for j, m in enumerate(new_items)
                         if j != i and same_name((m.get("name") or "").strip(), name)), None)
        if twin is not None:
            return (tr(
                        "'{name}' adı, '{twin}' {twin_kind} adından yalnızca büyük/küçük harf veya Türkçe harflerle "
                        "ayrılıyor; bu ikisi aynı ad sayılır. Başka bir ad seçin.").format(name=name, twin=twin, twin_kind=twin_kind))
    return None


_rename_in = rename_in   # one implementation, shared with the load-time strip (project.strip_names)


def _rename_keys(rows: list[dict], renames: dict) -> None:
    for row in rows:
        _rename_in(row, renames)


def rename_term(text: str, renames: dict) -> str:
    """A model term string with renamed factors ('Time*Catalyst' -> 'Süre*Catalyst', 'Time^2' ->
    'Süre^2'); all renames at once, so swapping two names works."""
    out = []
    for token in str(text).split("*"):
        base, sep, power = token.partition("^")
        name = base.strip()
        out.append(renames.get(name, name) + (sep + power.strip() if sep else ""))
    return "*".join(out)


def _term_factors(text: str) -> set[str]:
    return {t.partition("^")[0].strip() for t in str(text).split("*")}


def _powered(text: str, names: set) -> set[str]:
    """Factors of ``names`` that a term raises to a power >= 2 ('X^2', 'X*X', 'X^2*Y')."""
    seen: dict[str, int] = {}
    for token in str(text).split("*"):
        base, sep, power = token.partition("^")
        base = base.strip()
        try:
            n = int(power.strip()) if sep else 1
        except ValueError:
            n = 2   # an unreadable power is not a plain main effect either
        seen[base] = seen.get(base, 0) + n
    return {b for b, n in seen.items() if n >= 2 and b in names}


CONSTANT_TERMS = ("1", "-1", "const", "constant")


def update_models(p, renames: dict, removed: set) -> list[str]:
    """Per-response term lists (``fit["models"]``, 'Modeli düzenle') follow the factor table:
    a renamed factor is renamed in every term, a term with a removed factor is dropped, and so
    is a square (or higher power) of a qualitative factor, which no model can estimate (QA3 D5;
    the rest of the hand-made model stays; a list left with no term at all falls back to the
    'Model:' setting). Returns a Turkish note per response that lost a power term."""
    models = p.fit.get("models") or {}
    qualitative = {f.get("name") for f in p.factors if f.get("kind", "continuous") == "categorical"}
    notes = []
    for resp, terms in list(models.items()):
        kept, dropped = [], []
        for t in terms:
            if str(t).strip() in CONSTANT_TERMS:
                kept.append(t)
                continue
            if _term_factors(t) & removed:
                continue
            new = rename_term(t, renames)
            if _powered(new, qualitative):
                dropped.append(new)
                continue
            kept.append(new)
        models[resp] = kept
        if dropped:
            notes.append(tr(
                             "'{resp}' modelinden nitel faktörün kare (üs) terimleri çıkarıldı: {0}. Nitel bir faktörün "
                             "karesi tahmin edilemez.").format(', '.join(dropped), resp=resp))
    return notes


def update_formulas(p, renames: dict) -> None:
    """Names inside the derived responses' formulas follow a rename of a factor or a response
    (all renames at once, so a swap works). A removed name stays in the formula: the formula
    then reports it (``Project.formula_problems``) and its column stays empty until it is fixed."""
    if not renames or not any((r.get("formula") or "").strip() for r in p.responses):
        return
    from doe.formula import rename_formula   # lazy: doe imports numpy

    for r in p.responses:
        if (r.get("formula") or "").strip():
            r["formula"] = rename_formula(r["formula"], renames)


# Per project: names of deleted factors / responses that a formula still named when they were deleted.
# Window state, never project data (not in ``vars(project)``, so not saved, not in undo snapshots).
_DELETED_REFS: "weakref.WeakKeyDictionary" = weakref.WeakKeyDictionary()


def seed_deleted_refs(p) -> None:
    """Remember every name a formula of ``p`` uses that is neither a factor nor a response (see
    ``rebound_notes``). Called where a project arrives whole (opened, new, the wizard's copy): its
    formulas passed the full check when they were stored, so a missing name there was deleted, never
    pending (the wizard checks its pending names before Bitir)."""
    known = set(p.factor_names) | set(p.response_names)
    missing = {r for t in p.derived_formulas().values() for r in _formula_refs(t)} - known
    if missing:
        _DELETED_REFS[p] = missing
    else:
        _DELETED_REFS.pop(p, None)


def _formula_refs(text: str) -> list[str]:
    """The names ``text`` uses, in order of first use; none for a formula that does not parse."""
    from doe.formula import FormulaError, references   # lazy: doe imports numpy

    try:
        return references(text)
    except FormulaError:
        return []


def rebound_notes(p, known_before: set, renames: dict, removed=()) -> list[str]:
    """Turkish notes for formulas that name a deleted response or factor whose name a new or
    renamed item took (in this edit or a later one): the formula now uses the new item, silently
    otherwise. ``removed``: the names this edit deleted; one that a formula still names is
    remembered for the project (``_DELETED_REFS``). Only such a name is reported, so a name a
    formula used before it ever existed (the wizard defines the factors after the responses, #43)
    is not: nothing was deleted. A rename's own new name is not reported either (the formulas were
    renamed with it). A remembered name that exists again is forgotten (reported once)."""
    formulas = p.derived_formulas()
    deleted = _DELETED_REFS.get(p, set())
    if removed and formulas:
        named = {r for t in formulas.values() for r in _formula_refs(t)}
        deleted |= set(removed) & named
    known_after = set(p.factor_names) | set(p.response_names)
    targets = set(renames.values())
    notes = []
    for name, text in formulas.items():
        refs = _formula_refs(text)
        taken = [r for r in refs if r in deleted and r not in known_before and r in known_after
                 and r not in targets]
        if taken:
            notes.append(tr(
                             "'{name}' formülü silinmiş bir adı kullanıyordu ({0}); bu ad artık yeni bir faktöre veya "
                             "yanıta ait ve formül onun değerlerini kullanıyor. İstemediyseniz formülü Yanıtlar "
                             "sayfasında düzeltin.").format(', '.join(taken), name=name))
    deleted -= known_after
    if deleted:
        _DELETED_REFS[p] = deleted
    else:
        _DELETED_REFS.pop(p, None)
    return notes


def formula_problem(p, old_items: list[dict], new_items: list[dict], pending: bool = False) -> str | None:
    """Why the formulas of the edited response items cannot be taken (Turkish), or None. Only a
    formula that is new or changed is checked (an existing one broken by a deleted factor is
    shown under the grid, it does not block other edits). ``pending``: names not defined yet are
    accepted (the wizard defines the factors after the responses; it checks them later)."""
    old = {(o.get("name") or "").strip(): (o.get("formula") or "").strip() for o in old_items}
    changed = [d for i, d in enumerate(new_items) if (d.get("formula") or "").strip()
               and (d.get("formula") or "").strip() != (old_items[i].get("formula") or "").strip()
               if i < len(old_items)]
    if not changed:
        return None
    from doe.formula import derived_order

    formulas = {(d.get("name") or "").strip(): d["formula"].strip() for d in new_items
                if (d.get("formula") or "").strip()}
    known = set(p.factor_names) | {(d.get("name") or "").strip() for d in new_items}
    if pending:
        known |= pending_names(formulas)
    qualitative = {f.get("name") for f in p.factors if f.get("kind", "continuous") == "categorical"}
    problems = derived_order(formulas, known, qualitative)[1]
    for d in changed:
        name = (d.get("name") or "").strip()
        if name in problems:
            return (tr("'{name}' formülü kullanılamaz: {0}. Eski formül ({1}) geri yazıldı.").format(formula_message(problems[name]), old.get(name) or tr("yok"), name=name))
    return None


def _level_map(levels: list[str]) -> dict[float, str]:
    """Number -> level text for the levels that read as numbers ('80' and '2,5')."""
    out = {}
    for lev in levels:
        try:
            v = parse_number(lev)
        except ValueError:
            continue
        if v is not None:
            out.setdefault(v, lev)
    return out


def _shown(v) -> str:
    return fmt(v) if not isinstance(v, str) else v


def _convert_kinds(p, old_factors: dict, renames: dict) -> list[str]:
    """Worksheet values follow a factor's kind (QA3 D4), in the same undo step as the edit:
    a qualitative factor's numbers become the level text they equal (80.0 -> '80' for the
    levels '40, 60, 80'), a quantitative factor's numeric texts become numbers ('80' -> 80.0).
    A value that matches no level / is no number is left as it is (the worksheet shows it and
    the fit reports it) and listed in the returned Turkish notes."""
    inverse = {new: old for old, new in renames.items()}
    notes = []
    for f in p.factors:
        name = f.get("name")
        old = old_factors.get(inverse.get(name, name))
        if not name or old is None:
            continue
        kind, old_kind = f.get("kind", "continuous"), old.get("kind", "continuous")
        if kind == "categorical":
            levels = [v.strip() for v in factor_levels(f)]
            changed = kind != old_kind or levels != [v.strip() for v in factor_levels(old)]
            unmatched = set()
            for row in p.worksheet:
                v = row.get(name)
                if isinstance(v, str) and v.strip() in levels:
                    continue
                if isinstance(v, str) or (isinstance(v, (int, float)) and not isinstance(v, bool)):
                    level = match_level(levels, v)   # the rule of typing and import (QA4 D6)
                    if level is not None:
                        row[name] = level
                    elif not isinstance(v, str) or v.strip():
                        unmatched.add(_shown(v).strip())
            if unmatched and changed:
                notes.append(tr(
                                 "'{name}': çalışma tablosundaki şu değerler hiçbir seviyeye uymuyor: {0}. Bu hücreleri "
                                 "seviyelerden biriyle düzeltin.").format(', '.join(sorted(unmatched)[:10]), name=name))
        elif old_kind == "categorical":
            bad = set()
            for row in p.worksheet:
                v = row.get(name)
                if isinstance(v, str):
                    try:
                        row[name] = parse_number(v)
                    except ValueError:
                        bad.add(v.strip())
            if bad:
                notes.append(tr("'{name}': çalışma tablosundaki şu değerler sayı değil: {0}. Bu hücrelere sayı girin.").format(', '.join(sorted(bad)[:10]), name=name))
    return notes


def level_edit(old_f: dict, new_f: dict) -> tuple[dict, list[str]]:
    """What an edit of a qualitative factor's level list means: ``(renames, removed)``, old
    level text -> new text and the old levels that are gone. Our choice:
    * a level text that is in both lists keeps its runs: texts in a comma list have no identity
      but their text, so a reorder ('A, B' -> 'B, A') moves no run and only changes the first
      level, the reference of the coding (the way to choose it);
    * an old level whose slot
      (index) holds a text that was not a level before is renamed to it ('A, B, C' -> 'A, X, C':
      B -> X). Every other old level is removed and every other new text is a new level, so
      '40, 60, 80' -> '40, 80, 100' removes 60 and adds 100 (it does not shift the 80 runs).
    A rename never lands on a level that has runs of its own: a list with a level twice
    ('A, C, C') is refused by ``parse_settings`` before it gets here, and a slot rename only
    takes a text that was not a level. Not both qualitative (a kind switch, ``_convert_kinds``)
    or a list with repeated levels (validation reports it): nothing."""
    none = ({}, [])
    if "categorical" not in {old_f.get("kind", "continuous")} & {new_f.get("kind", "continuous")}:
        return none
    old = [v.strip() for v in factor_levels(old_f)]
    new = [v.strip() for v in factor_levels(new_f)]
    if old == new or len(set(old)) != len(old) or len(set(new)) != len(new):
        return none
    kept, fresh = set(old) & set(new), set(new) - set(old)
    renames = {o: new[i] for i, o in enumerate(old) if o not in kept and i < len(new) and new[i] in fresh}
    return renames, [o for o in old if o not in kept and o not in renames]


def level_edits(p, items: list[dict], renames: dict) -> dict:
    """``{factor name (new): (old levels, level renames, removed levels)}`` for every
    qualitative factor whose level list the edit renames or shortens (``level_edit``)."""
    inverse = {new: old for old, new in renames.items()}
    old_factors = {f.get("name"): f for f in p.factors}
    out = {}
    for f in items:
        name = f.get("name")
        old = old_factors.get(inverse.get(name, name))
        if not name or old is None:
            continue
        lren, removed = level_edit(old, f)
        if lren or removed:
            out[name] = ([v.strip() for v in factor_levels(old)], lren, removed)
    return out


def _apply_level_edits(p, edits: dict) -> list[str]:
    """Worksheet cells and the optimiser's fixed level follow level renames (all at once, one
    pass per row); a removed level's fixed value is cleared. A cell holding a removed level
    keeps its text (our choice, not refused and not cleared: no run data is lost, the run can be
    excluded or set to another level, and ``_convert_kinds`` names the value in its note).
    Returns Turkish notes."""
    notes = []
    for name, (old_levels, lren, removed) in edits.items():
        n = 0
        for row in p.worksheet:
            lv = match_level(old_levels, row.get(name))
            if lv in lren:
                row[name] = lren[lv]
                n += 1
        lim = (p.optimizer.get("limits") or {}).get(name)
        if isinstance(lim, dict) and lim.get("fixed") is not None:
            lv = match_level(old_levels, lim["fixed"])
            if lv in lren:
                lim["fixed"] = lren[lv]
            elif lv in removed:
                del lim["fixed"]
        held = p.optimizer.get("held") or {}
        if held.get(name):   # the sweet spot's held level follows the same way (empty: the optimum)
            lv = match_level(old_levels, held[name])
            if lv in lren:
                held[name] = lren[lv]
            elif lv in removed:
                del held[name]
        if lren and n:   # nothing moved (no runs yet): no message box for a novice naming levels
            pairs = ", ".join(f"{o} → {v}" for o, v in lren.items())
            notes.append(tr(
                             "'{name}' faktörünün seviyeleri yeniden adlandırıldı ({pairs}); çalışma tablosunda {n} hücre "
                             "yeni adı aldı. Geri almak için Düzen → Geri al.").format(name=name, pairs=pairs, n=n))
    return notes


def switch_levels(p, name: str) -> list[str]:
    """Levels for a factor switched Nicel -> Nitel: the distinct numbers of its worksheet column
    when there are 2 to ``MAX_LEVELS`` of them (sorted, as the table shows them), else 'A, B'
    (our choice: the run data stays usable without retyping it)."""
    values = set()
    for row in p.worksheet:
        try:
            v = parse_number(row.get(name))
        except ValueError:
            return ["A", "B"]
        if v is not None:
            values.add(v)
    if 2 <= len(values) <= MAX_LEVELS:
        texts = [fmt(v, 10) for v in sorted(values)]
        if len(set(texts)) < len(texts):   # two numbers alike in 10 digits: full precision
            texts = [repr(v) for v in sorted(values)]
        return texts
    return ["A", "B"]


def switch_range(f: dict) -> tuple:
    """(low, high) for a factor switched Nitel -> Nicel: the smallest and largest numeric level
    when at least two levels are numbers, else -1 and 1."""
    numbers = sorted(_level_map([v.strip() for v in factor_levels(f)]))
    return (numbers[0], numbers[-1]) if len(numbers) >= 2 else (-1, 1)


def apply_factor_items(p, items: list[dict], renames: dict) -> list[str]:
    """Put edited factor items into the project; renamed factors keep their worksheet column,
    optimiser limits, Monte Carlo distribution, constraint coefficients and their terms in the
    per-response models (``update_models``); worksheet values follow a kind switch
    (``_convert_kinds``) and a level rename (``level_edit``), and so does the optimiser's fixed
    level. A name that another factor, a response or a reserved column already has raises
    ValueError (Turkish) before anything changes. Returns Turkish notes for the user (renamed
    levels, values that fit no level, dropped model terms)."""
    problem = name_problem(p.factors, items, p.response_names, tr("faktör"))
    if problem:
        raise ValueError(problem)
    edits = level_edits(p, items, renames)
    known_before = set(p.factor_names) | set(p.response_names)
    old_factors = {f.get("name"): dict(f) for f in p.factors}
    old_names = set(p.factor_names)
    p.factors = items
    removed = old_names - set(renames) - set(p.factor_names)
    notes = update_models(p, renames, removed)
    _rename_keys(p.worksheet, renames)
    update_formulas(p, renames)
    if renames:
        _rename_in(p.optimizer.setdefault("limits", {}), renames)
        _rename_in(p.optimizer["monte_carlo"].setdefault("distributions", {}), renames)
        _rename_in(p.optimizer.setdefault("held", {}), renames)
        for c in p.constraints:
            _rename_in(c.setdefault("coefficients", {}), renames)
    level_notes = _apply_level_edits(p, edits)   # before _convert_kinds: renamed values match
    notes = level_notes + _convert_kinds(p, old_factors, renames) + notes
    # a constraint only takes quantitative factors: a removed factor, or one switched to
    # qualitative, leaves its coefficient column, so its coefficient goes too
    quantitative = {f["name"] for f in p.factors if f.get("kind", "continuous") != "categorical"}
    for c in p.constraints:
        c["coefficients"] = {n: a for n, a in (c.get("coefficients") or {}).items() if n in quantitative}
    # a qualitative factor only takes the fixed Monte Carlo distribution (QA4 D9)
    dists = p.optimizer["monte_carlo"].get("distributions") or {}
    for n in [n for n in dists if n in p.factor_names and n not in quantitative]:
        del dists[n]
    held = p.optimizer.get("held") or {}
    for n in [n for n in held if n not in p.factor_names]:   # a removed factor's held value goes
        del held[n]
    for row in p.worksheet:
        for n in p.factor_names:
            row.setdefault(n, None)
    p.sync_worksheet_columns(removed)
    return notes + rebound_notes(p, known_before, renames, removed)


def apply_response_items(p, items: list[dict], renames: dict, goals: dict | None = None) -> list[str]:
    """Put edited response items (and their goals) into the project; renamed responses keep
    their worksheet column, goal and per-response model (``fit["models"]``). A name that a
    factor, another response or a reserved column already has raises ValueError (Turkish)
    before anything changes."""
    problem = name_problem(p.responses, items, p.factor_names, tr("yanıt"))
    if problem:
        raise ValueError(problem)
    removed = set(p.response_names) - set(renames) - {d.get("name") for d in items}
    known_before = set(p.factor_names) | set(p.response_names)
    p.responses = items
    for r in p.responses:   # stored form of a formula: every name bracketed (doe.formula.canonical)
        if (r.get("formula") or "").strip():
            from doe.formula import canonical

            r["formula"] = canonical(r["formula"])
            r["derived"] = True
        else:
            r.pop("formula", None)
    _rename_keys(p.worksheet, renames)
    update_formulas(p, renames)
    names = set(p.response_names)
    for row in p.worksheet:   # per-response exclusions follow the response (renamed, or dropped with it)
        if row.get("excluded_for"):
            kept = [n for n in (renames.get(x, x) for x in row["excluded_for"]) if n in names]
            if kept:
                row["excluded_for"] = kept
            else:
                del row["excluded_for"]
    if renames:
        _rename_in(p.goals, renames)
        if isinstance(p.fit.get("models"), dict):
            _rename_in(p.fit["models"], renames)   # the response keeps its hand-made model
    for name, g in (goals or {}).items():
        p.goals[name] = g
    names = set(p.response_names)
    for name in [n for n in p.goals if n not in names]:
        del p.goals[name]
    p.sync_worksheet_columns(removed)
    return rebound_notes(p, known_before, renames, removed)


def follow_abbr(project, old: dict, name: str, abbr: str) -> str:
    """The abbreviation of an edited item: when the name changes and the abbreviation equals the
    automatic one of the old name (``default_abbr``), it follows the new name ('Faktör1' / 'F1' renamed
    to 'WaterTemp' gives 'WT'); any other abbreviation, typed or loaded, is kept. Our choice: the
    project file does not record who wrote an abbreviation, so a loaded one that happens to equal the
    automatic one follows a rename too (README says so)."""
    old_name, old_abbr = old.get("name") or "", old.get("abbr") or ""
    if not old_name or name == old_name or abbr != old_abbr:
        return abbr
    taken = taken_labels(project)
    for x in (old_name, old_abbr):
        if x in taken:
            taken.remove(x)
    if old_abbr not in (default_abbr(old_name), default_abbr(old_name, taken)):
        return abbr
    return default_abbr(name, taken)


def read_factor(project, old: dict, name: str, abbr: str, unit: str, kind: str, text: str) -> tuple[dict, str | None]:
    """One factor item from the values of its row (a grid row or a card): ``(item, error)``.
    ``text`` is the Ayarlar text ("40 - 60", "A, B, C"). A kind switch keeps the row usable:
    numbers become levels, levels become a range (the worksheet values follow in
    ``apply_factor_items``: the same undo step)."""
    d = {**old, "name": name, "abbr": follow_abbr(project, old, name, abbr), "unit": unit, "kind": kind}
    if kind != old.get("kind", "continuous"):
        if kind == "categorical":
            lo, hi = old.get("low"), old.get("high")
            d["levels"] = (switch_levels(project, old.get("name"))
                           if (_is_number(lo) or _is_number(hi)) else factor_levels(old))
            d.pop("low", None)
            d.pop("high", None)
        else:
            levels = d.pop("levels", None)
            if not (_is_number(old.get("low")) and _is_number(old.get("high"))):
                d["low"], d["high"] = switch_range({"levels": levels} if levels else old)
        return d, None
    if text == settings_text(old):
        return d, None
    try:
        if kind == "categorical":
            d["levels"] = parse_settings(text, kind)
        else:
            d["low"], d["high"] = parse_settings(text, kind)
    except ValueError as e:
        return d, f"{d['name'] or tr('Faktör')}: {e}"
    return d, None


def read_response(project, old: dict, name: str, abbr: str, unit: str, formula: str, critical: bool,
                  goal: str | None, bounds: dict, goals: dict | None = None) -> tuple[dict, str | None]:
    """One response item from the values of its row (a grid row or a card): ``(item, error)``.
    ``bounds`` maps ``low`` / ``target`` / ``high`` to the typed text; ``goal`` None keeps the stored
    goal. The goal of the row goes into ``goals`` (keyed by its new name) when that dict is given."""
    d = {**old, "name": name, "abbr": follow_abbr(project, old, name, abbr), "unit": unit}
    if formula != (old.get("formula") or "").strip():
        if formula:
            d["formula"] = formula
        else:   # cleared: a measured response again, keeping its last values
            d.pop("formula", None)
            d["derived"] = False
    g = dict(project.goals.get(old.get("name"), {}) or {})
    g.setdefault("weight", 1)
    g["critical"] = critical
    g["goal"] = goal if goal is not None else g.get("goal", "none")
    err = None
    for key in ResponseGrid.BOUNDS:
        text = bounds.get(key, "")
        try:
            g[key] = parse_number(text)
        except ValueError:
            err = tr("{0}: '{text}' bir sayı değil.").format(d['name'] or tr('Yanıt'), text=text)
    if goals is not None and d["name"]:
        goals[d["name"]] = {k: g.get(k) for k in ("goal", "low", "target", "high", "weight", "critical")}
    return d, err


class ItemGrid(QWidget):
    columns: list[str] = []
    tips: dict = {}
    count_text = ""
    name_role = "factor_head"
    undo_label = tr("tablo düzenleme")
    new_prefix = tr("Öğe")

    def __init__(self, project_fn, before=None, after=None, message=None, parent=None):
        super().__init__(parent)
        self.project_fn = project_fn
        self.before = before or (lambda label: None)
        self.after = after or (lambda: None)
        self.message = message or (lambda title, text: None)
        self._loading = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self.table = QTableWidget(0, len(self.columns))
        self.header = ColoredHeader(self.table)
        self.table.setHorizontalHeader(self.header)
        self.table.setHorizontalHeaderLabels(self.columns)
        for j, tip in self.tips.items():
            self.table.horizontalHeaderItem(j).setToolTip(tip)
        self.header.set_roles({0: self.name_role})
        self.header.setSectionResizeMode(QHeaderView.Interactive)
        self.header.setStretchLastSection(False)
        self.table.verticalHeader().setDefaultSectionSize(24)
        self.table.setSelectionBehavior(QTableWidget.SelectItems)
        self.table.itemChanged.connect(self._item_changed)
        self.table.itemSelectionChanged.connect(self._update_buttons)
        lay.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.new_btn = QPushButton(tr("Yeni..."))
        self.new_btn.clicked.connect(self.add_row)
        self.edit_btn = QPushButton(tr("Düzenle..."))
        self.edit_btn.clicked.connect(self.edit_current)
        self.remove_btn = QPushButton(tr("Sil"))
        self.remove_btn.clicked.connect(self.remove_selected)
        for b in (self.new_btn, self.edit_btn, self.remove_btn):
            b.setMinimumWidth(80)
            row.addWidget(b)
        row.addStretch(1)
        self.count = plain_label()
        self.count.setObjectName("countLabel")
        row.addWidget(self.count)
        lay.addLayout(row)
        self.errors = plain_label()
        self.errors.setObjectName("errorText")
        self.errors.setWordWrap(True)
        lay.addWidget(self.errors)

    @property
    def project(self):
        return self.project_fn()

    # subclasses: items(), apply(items, renames, extra), validate(), write_row(i, d), read_row(i, old), new_item(name)
    def refresh(self) -> None:
        self._loading = True
        items = self.items()
        n = len(items)
        self.table.setRowCount(n + 1)
        for i, d in enumerate(items):
            self.write_row(i, d)
        self._write_add_row(n)
        self.table.setVerticalHeaderLabels([str(i) for i in range(1, n + 1)] + ["+"])
        self.table.resizeColumnsToContents()
        for j in range(self.table.columnCount()):
            self.table.setColumnWidth(j, max(self.table.columnWidth(j) + self.slack(j), self.min_width(j)))
        self._loading = False
        self.count.setText(f"{self.count_text}: {n}")
        self.show_errors()
        self._update_buttons()

    def min_width(self, j: int) -> int:
        return 90

    def slack(self, j: int) -> int:
        """Extra pixels on top of column ``j``'s content width (``resizeColumnsToContents`` leaves none)."""
        return 0

    def _write_add_row(self, n: int) -> None:
        it = item(ADD_TEXT, editable=True)
        font = QFont(it.font())
        font.setItalic(True)
        it.setFont(font)
        from doe_gui import theme

        it.setForeground(QBrush(QColor(theme.color("placeholder"))))
        it.setToolTip(tr("Yeni bir satır eklemek için buraya adı yazın."))
        self.table.setItem(n, 0, it)
        for j in range(1, self.table.columnCount()):
            self.table.removeCellWidget(n, j)
            self.table.setItem(n, j, item(""))

    def name_item(self, text: str):
        """The name cell, bold on the factor/response colour."""
        from doe_gui import theme

        it = item(text, editable=True)
        font = QFont(it.font())
        font.setBold(True)
        it.setFont(font)
        it.setBackground(QBrush(QColor(theme.color(self.name_role))))
        it.setForeground(QBrush(QColor(theme.color(self.name_role + "_fg"))))
        return it

    def text(self, i: int, c: int) -> str:
        it = self.table.item(i, c)
        return it.text().strip() if it else ""

    def _update_buttons(self) -> None:
        n = len(self.items())
        rows = {i.row() for i in self.table.selectedIndexes() if i.row() < n}
        set_reason(self.remove_btn, None, None if rows else tr("Silmek için önce tabloda bir satır seçin."),
                   tr("Seçili satırları siler."))
        set_reason(self.edit_btn, None, None if rows else tr("Düzenlemek için önce tabloda bir hücre seçin."),
                   tr("Seçili hücreyi düzenler (çift tıklamakla aynı)."))

    def _item_changed(self, it) -> None:
        if self._loading:
            return
        n = len(self.items())
        if it.row() >= n:
            name = it.text().strip()
            if it.column() == 0 and name and name != ADD_TEXT:
                QTimer.singleShot(0, lambda: self.add_row(name))  # not inside the table's own signal
            else:
                QTimer.singleShot(0, self.refresh)
            return
        self.commit()

    def read_rows(self, old_items: list[dict]) -> tuple[list[dict], list[str], dict]:
        """Every row read back from the widgets: ``(new_items, errors, apply_kwargs)``; the third
        part is handed to ``apply`` (the response grid's goals; no side channel on ``self``)."""
        new_items, errors = [], []
        for i, old in enumerate(old_items):
            d, err = self.read_row(i, old)
            new_items.append(d)
            if err:
                errors.append(err)
        return new_items, errors, {}

    def commit(self) -> None:
        """Read every row back from the widgets and apply it to the project."""
        old_items = self.items()
        new_items, errors, extra = self.read_rows(old_items)
        refused, notes = commit_edit(old_items, new_items, edit_problem=self.edit_problem,
                                     before=lambda: self.before(self.undo_label),
                                     apply=lambda items, renames: self.apply(items, renames, **extra),
                                     after=self.after)
        if refused:
            # refused before anything changes: the cell shows the old name again (QA3 D1/D2)
            self.message(*refused)
            pulse_refusal(self.table)
            QTimer.singleShot(0, self.refresh)
            return
        if errors:
            self.message(tr("Geçersiz değer"), "\n".join(errors))
        if notes:
            self.message(self.notes_title, "\n".join(notes))
        QTimer.singleShot(0, self.refresh)  # never rebuild the table inside its own signal
        self.show_errors()

    notes_title = tr("Tablo güncellendi")
    kind_text = tr("öğe")

    def other_names(self) -> list[str]:
        return []

    def name_problem(self, old_items: list[dict], new_items: list[dict]) -> str | None:
        return name_problem(old_items, new_items, self.other_names(), self.kind_text)

    def edit_problem(self, old_items: list[dict], new_items: list[dict]) -> tuple[str, str] | None:
        """(message title, text) of a refused edit, or None."""
        problem = self.name_problem(old_items, new_items)
        return (tr("Ad kullanılamaz"), problem) if problem else None

    def add_row(self, name: str | None = None) -> None:
        items = self.items()
        typed = bool(name)
        if not name:
            n = len(items) + 1
            used = set(self.project.factor_names + self.project.response_names)
            while f"{self.new_prefix}{n}" in used:
                n += 1
            name = f"{self.new_prefix}{n}"
        problem = self.name_problem(items, items + [self.new_item(name)])
        if problem:
            self.message(tr("Ad kullanılamaz"), problem)
            pulse_refusal(self.table)
            self.refresh()
            return
        self.before(self.undo_label)
        notes = self.apply(items + [self.new_item(name)], {}) or []
        self.after()
        self.refresh()
        if notes:
            self.message(self.notes_title, "\n".join(notes))
        if typed:
            # typed into the 'Ekle...' row: keep going there, nothing highlighted (every name
            # cell looks the same; the cursor moves on to the next empty row)
            self.table.clearSelection()
            self.table.setCurrentCell(len(items) + 1, 0, QItemSelectionModel.NoUpdate)
        else:
            self.table.setCurrentCell(len(items), 0)

    def edit_current(self) -> None:
        it = self.table.currentItem()
        if it is None or it.row() >= len(self.items()):
            return
        if it.flags() & Qt.ItemIsEditable:
            self.table.editItem(it)

    def remove_selected(self) -> None:
        n = len(self.items())
        rows = sorted({i.row() for i in self.table.selectedIndexes() if i.row() < n}, reverse=True)
        if not rows:
            return
        items = self.items()
        for r in rows:
            del items[r]
        self.before(self.undo_label)
        self.apply(items, {})
        self.after()
        self.refresh()

    def show_errors(self) -> None:
        errs = self.validate()
        self.errors.setText("\n".join("• " + e for e in errs))
        self.errors.setVisible(bool(errs))


class FactorGrid(ItemGrid):
    columns = [tr("Ad"), tr("Kısaltma"), tr("Birim"), tr("Tür"), tr("Ayarlar")]
    tips = FACTOR_TIPS
    count_text = tr("Faktörler")
    name_role = "factor_head"
    undo_label = tr("faktör düzenleme")
    new_prefix = tr("Faktör")

    def min_width(self, j: int) -> int:
        return (150, 90, 80, 110, 140)[j]

    def items(self):
        return [dict(f) for f in self.project.factors]

    notes_title = tr("Faktör değişikliği")
    kind_text = tr("faktör")

    def other_names(self):
        return self.project.response_names

    def apply(self, items, renames):
        return apply_factor_items(self.project, items, renames)

    def validate(self):
        return self.project.validate_factors()

    def new_item(self, name):
        return {"name": name, "abbr": default_abbr(name, taken_labels(self.project)), "unit": "", "kind": "continuous",
                "low": -1, "high": 1}

    def write_row(self, i, d):
        self.table.setItem(i, 0, self.name_item(d.get("name", "")))
        self.table.setItem(i, 1, item(d.get("abbr", "") or "", editable=True))
        self.table.setItem(i, 2, item(d.get("unit", "") or "", editable=True))
        cell_combo(self.table, i, 3, KINDS, d.get("kind", "continuous"), lambda *_: self._kind_changed())
        self.table.setItem(i, 4, item(settings_text(d), editable=True))

    def _kind_changed(self) -> None:
        if not self._loading:
            self.commit()

    def read_row(self, i, old):
        combo = self.table.cellWidget(i, 3)
        kind = combo.currentData() if combo else old.get("kind", "continuous")
        return read_factor(self.project, old, self.text(i, 0), self.text(i, 1), self.text(i, 2), kind, self.text(i, 4))


class ResponseGrid(ItemGrid):
    columns = [tr("Ad"), tr("Kısaltma"), tr("Birim"), tr("Koşul"), tr("Amaç"), tr("Min"), tr("Hedef"), tr("Maks"), tr("Formül")]
    tips = RESPONSE_TIPS
    count_text = tr("Yanıtlar")
    name_role = "response_head"
    undo_label = tr("yanıt düzenleme")
    new_prefix = tr("Yanıt")
    BOUNDS = ("low", "target", "high")

    def min_width(self, j: int) -> int:
        return (150, 90, 70, 100, 110, 70, 70, 70, 160)[j]

    def slack(self, j: int) -> int:
        # a long formula ('[CuttingSpeed]*[Feed]*[DepthOfCut]') sized to its exact text width loses its last
        # glyph to rounding at some fonts and scales (QA PR 3): our choice, 24 px of air for the Formül column
        return FORMULA_SLACK if j == 8 else 0

    def items(self):
        return [dict(r) for r in self.project.responses]

    kind_text = tr("yanıt")

    def other_names(self):
        return self.project.factor_names

    def apply(self, items, renames, goals=None):
        return apply_response_items(self.project, items, renames, goals)

    defer_unknown = False   # the wizard: formulas may name factors that are defined in a later step

    def validate(self):
        return self.project.validate_responses() + self.project.formula_errors(self.defer_unknown)

    def edit_problem(self, old_items, new_items):
        refused = super().edit_problem(old_items, new_items)
        if refused:
            return refused
        problem = formula_problem(self.project, old_items, new_items, self.defer_unknown)
        return (tr("Formül kullanılamaz"), problem) if problem else None

    def new_item(self, name):
        return {"name": name, "abbr": default_abbr(name, taken_labels(self.project)), "unit": ""}

    def write_row(self, i, d):
        g = self.project.goals.get(d.get("name"), {}) or {}
        self.table.setItem(i, 0, self.name_item(d.get("name", "")))
        self.table.setItem(i, 1, item(d.get("abbr", "") or "", editable=True))
        self.table.setItem(i, 2, item(d.get("unit", "") or "", editable=True))
        cell_combo(self.table, i, 3, CONDITIONS, "critical" if g.get("critical") else "normal",
                   lambda *_: self._combo_changed())
        cell_combo(self.table, i, 4, GOALS, g.get("goal", "none"), lambda *_: self._combo_changed())
        for j, key in enumerate(self.BOUNDS, 5):
            self.table.setItem(i, j, item(fmt(g.get(key)), editable=True, align_right=True))
        formula = item(d.get("formula", "") or "", editable=True)
        formula.setToolTip(d.get("formula", "") or "")
        self.table.setItem(i, 8, formula)

    def _combo_changed(self) -> None:
        if not self._loading:
            self.commit()

    def read_rows(self, old_items):
        goals: dict = {}
        new_items, errors = [], []
        for i, old in enumerate(old_items):
            d, err = self.read_row(i, old, goals)
            new_items.append(d)
            if err:
                errors.append(err)
        return new_items, errors, {"goals": goals}

    def read_row(self, i, old, goals=None):
        cond, goal = self.table.cellWidget(i, 3), self.table.cellWidget(i, 4)
        return read_response(self.project, old, self.text(i, 0), self.text(i, 1), self.text(i, 2), self.text(i, 8),
                             bool(cond and cond.currentData() == "critical"), goal.currentData() if goal else None,
                             {key: self.text(i, j) for j, key in enumerate(self.BOUNDS, 5)}, goals)


CONSTRAINT_TYPES = {"<=": "≤", ">=": "≥"}


class ConstraintGrid(QWidget):
    """Linear constraints of ``project_fn()``: one row per constraint. Same contract as the item
    grids: every change calls ``before(label)``, changes ``project.constraints``, then
    ``after()``. Names reach the table only as header and item text (plain text)."""

    undo_label = tr("kısıt düzenleme")

    def __init__(self, project_fn, before=None, after=None, message=None, parent=None):
        super().__init__(parent)
        self.project_fn = project_fn
        self.before = before or (lambda label: None)
        self.after = after or (lambda: None)
        self.message = message or (lambda title, text: None)
        self._loading = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self.hint = plain_label(tr("Her satır bir kısıt: katsayı × faktör toplamı ≤ (veya ≥) sınır, gerçek birimlerle. "
                                "Boş katsayı sıfırdır."))
        self.hint.setWordWrap(True)
        lay.addWidget(self.hint)
        self.table = QTableWidget(0, 0)
        self.table.verticalHeader().setDefaultSectionSize(24)
        self.table.itemChanged.connect(self._item_changed)
        self.table.itemSelectionChanged.connect(self._update_buttons)
        lay.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.add_btn = QPushButton(tr("Kısıt ekle"))
        self.add_btn.clicked.connect(self.add_constraint)
        self.remove_btn = QPushButton(tr("Kısıtı sil"))
        self.remove_btn.clicked.connect(self.remove_selected)
        for b in (self.add_btn, self.remove_btn):
            b.setMinimumWidth(80)
            row.addWidget(b)
        row.addStretch(1)
        self.count = plain_label()
        self.count.setObjectName("countLabel")
        row.addWidget(self.count)
        lay.addLayout(row)
        self.errors = plain_label()
        self.errors.setObjectName("errorText")
        self.errors.setWordWrap(True)
        lay.addWidget(self.errors)

    @property
    def project(self):
        return self.project_fn()

    def names(self) -> list[str]:
        """The factors a constraint can take: the quantitative ones, in factor order."""
        return [f["name"] for f in self.project.factors
                if f.get("kind", "continuous") != "categorical" and f.get("name")]

    def refresh(self) -> None:
        self._loading = True
        names, cons = self.names(), self.project.constraints
        t = self.table
        t.clearContents()
        t.setColumnCount(len(names) + 3)
        t.setHorizontalHeaderLabels(names + [tr("İşaret"), tr("Sınır"), tr("Kısıt")])
        t.setRowCount(len(cons))
        t.setVerticalHeaderLabels([str(i) for i in range(1, len(cons) + 1)])
        for i, c in enumerate(cons):
            coefs = c.get("coefficients") or {}
            for j, n in enumerate(names):
                t.setItem(i, j, item(fmt(coefs[n]) if n in coefs else "", editable=True, align_right=True))
            cell_combo(t, i, len(names), CONSTRAINT_TYPES, c.get("type", "<="),
                       lambda _=0, row=i: self._type_changed(row))
            t.setItem(i, len(names) + 1, item(fmt(c.get("rhs", 0)), editable=True, align_right=True))
            t.setItem(i, len(names) + 2, item(constraint_text(c, names)))
        t.resizeColumnsToContents()
        for j in range(len(names) + 2):
            t.setColumnWidth(j, max(t.columnWidth(j), 70))
        self._loading = False
        self.count.setText(tr("Kısıtlar: {0}").format(len(cons)))
        self.show_errors()
        self._update_buttons()

    def _update_buttons(self) -> None:
        n = len(self.project.constraints)
        rows = {i.row() for i in self.table.selectedIndexes() if i.row() < n}
        full = n >= MAX_CONSTRAINTS
        no_factor = not self.names()
        set_reason(self.add_btn, None,
                   tr("En çok {MAX_CONSTRAINTS} kısıt girilebilir.").format(MAX_CONSTRAINTS=MAX_CONSTRAINTS) if full else
                   (tr("Kısıt için önce en az bir nicel faktör tanımlayın.") if no_factor else None),
                   tr("Yeni bir doğrusal kısıt satırı ekler."))
        set_reason(self.remove_btn, None, None if rows else tr("Silmek için önce tabloda bir kısıt seçin."),
                   tr("Seçili kısıtları siler."))

    def add_constraint(self) -> None:
        if len(self.project.constraints) >= MAX_CONSTRAINTS or not self.names():
            return
        self.before(self.undo_label)
        self.project.constraints.append({"coefficients": {}, "type": "<=", "rhs": 0.0})
        self.after()
        self.refresh()
        self.table.setCurrentCell(len(self.project.constraints) - 1, 0)

    def remove_selected(self) -> None:
        cons = self.project.constraints
        rows = sorted({i.row() for i in self.table.selectedIndexes() if i.row() < len(cons)}, reverse=True)
        if not rows:
            return
        self.before(self.undo_label)
        for r in rows:
            del cons[r]
        self.after()
        self.refresh()

    def _type_changed(self, row: int) -> None:
        cons = self.project.constraints
        combo = self.table.cellWidget(row, len(self.names()))
        if self._loading or row >= len(cons) or combo is None or combo.currentData() == cons[row].get("type"):
            return
        self.before(self.undo_label)
        cons[row]["type"] = combo.currentData()
        self.after()
        QTimer.singleShot(0, self.refresh)

    def _item_changed(self, it) -> None:
        if self._loading:
            return
        cons, names = self.project.constraints, self.names()
        r, c = it.row(), it.column()
        if r >= len(cons) or c == len(names) or c > len(names) + 1:
            return
        try:
            v = parse_number(it.text())
        except ValueError:
            self.message(tr("Geçersiz değer"), tr("'{0}' bir sayı değil.").format(it.text()))
            QTimer.singleShot(0, self.refresh)
            return
        self.before(self.undo_label)
        if c < len(names):
            coefs = cons[r].setdefault("coefficients", {})
            if v in (None, 0.0):
                coefs.pop(names[c], None)
            else:
                coefs[names[c]] = v
        else:
            cons[r]["rhs"] = 0.0 if v is None else v
        self.after()
        QTimer.singleShot(0, self.refresh)  # never rebuild the table inside its own signal

    def show_errors(self) -> None:
        errs = self.project.validate_constraints()
        self.errors.setText("\n".join("• " + e for e in errs))
        self.errors.setVisible(bool(errs))
