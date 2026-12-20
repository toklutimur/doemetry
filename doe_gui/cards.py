# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Card views of the Faktörler and Yanıtlar windows (Kart Görünümü beside the unchanged table view).

Qt only at import time (``charts`` and ``engine`` are imported by the widgets that draw or compute with
them). The cards never write the project themselves: an edit reads the card's fields back into one item and
goes through ``grids.commit_edit`` with the page's own grid (the same ``edit_problem`` / ``apply`` /
``before`` / ``after`` as a table edit, so the same refusals, notes and undo step). Deleting is the one
exception: ``commit_edit`` derives renames by position, which a shorter list would break, so a delete is
the grid's own ``apply(items, {})`` step.

Painted widgets (``Badge``, ``GlyphIcon``, ``StatusDot``, ``RangeStrip``) read their colours from ``theme`` at
paint time (the accent hues, ``icon_tile``, ``pill_bg`` / ``pill_fg``, ``fg``, ``muted``, ``panel``), so a theme
switch needs no restyling; a card is a raised panel (``panel="true"``, the W1 surface vocabulary) and its row
actions are icon-only tool buttons; the chips reuse the Experiment Sheet's ``sheetChip`` style. View state (which view, which axes) lives in the widgets only: never project data,
never in an undo snapshot.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import (QBoxLayout, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy,
                               QToolButton, QVBoxLayout, QWidget)

from doe_gui import anim, icons, theme
from doe_gui.grids import CONDITIONS, DASH, GOALS, KINDS, read_factor, read_response, commit_edit, pulse_refusal, settings_text
from doe_gui.i18n import tr
from doe_gui.pages.base import FlowLayout, LatestJob, fmt, plain_label
from doe_gui.project import factor_levels, parse_number, same_name
from doe_gui.segmented import SegmentedTabs

NO_VALUE = "—"          # a field the project does not carry (never recomputed)
NARROW_CARD = 780       # px: below it a response card puts its chart under the fields
SPLIT_W = theme.DASH["reflow_w"]   # px: from this page width the design space sits beside the cards


def code_letter(i: int) -> str:
    """Factor code by position: A, B, C ... (X27 and on past Z)."""
    return chr(65 + i) if i < 26 else f"X{i + 1}"


def caption(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setObjectName("cardCaption")
    lab.setTextFormat(Qt.PlainText)
    return lab


def part(widget: QWidget) -> QWidget:
    """A plain container inside a card: transparent, so the card colour shows through (the global
    ``QWidget`` rule would paint the page colour)."""
    widget.setObjectName("cardPart")
    return widget


def field(label_text: str, widget: QWidget) -> QWidget:
    """A small caption over its control as one unit, on the card colour (a compact labelled control)."""
    box = part(QWidget())
    lay = QVBoxLayout(box)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(theme.SPACE["xs"] // 2)
    lay.addWidget(caption(label_text))
    lay.addWidget(widget)
    return box


def _qcolor(token: str) -> QColor:
    return QColor(theme.color(token))


class GlyphIcon(QWidget):
    """A line icon (``icons.DRAW``) on a rounded ``icon_tile`` square: the leading mark of a panel header or a KPI
    chip. Painted from the tokens at paint time (a theme switch repaints it, nothing to restyle); the glyph is in
    ``accent`` (a colour token) or, without one, the icon's own accent."""

    def __init__(self, name: str, accent: str | None = None, parent=None):
        super().__init__(parent)
        self.name, self.accent = name, accent
        self.setFixedSize(theme.SURFACE["tile"], theme.SURFACE["tile"])

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(_qcolor("icon_tile"))
        p.drawRoundedRect(QRectF(self.rect()), theme.SURFACE["tile_radius"], theme.SURFACE["tile_radius"])
        ink = theme.color(self.accent) if self.accent else theme.icon_color(self.name)
        g = theme.SURFACE["tile_icon"]
        p.drawPixmap(QPointF((self.width() - g) / 2, (self.height() - g) / 2), icons.pixmap(self.name, ink, g))


class MetricChip(QFrame):
    """``value`` + ``caption`` in the Experiment Sheet's chip style (``sheetChip``). With an ``icon`` (an
    ``icons.DRAW`` name; ``accent`` a colour token for its glyph) the chip is a KPI tile: the icon tile, then the value
    over its caption."""

    def __init__(self, caption_text: str, value: str = NO_VALUE, parent=None, icon: str | None = None,
                 accent: str | None = None):
        super().__init__(parent)
        self.setObjectName("sheetChip")
        sp = theme.SPACE
        self.value_label = plain_label(value)
        self.value_label.setObjectName("chipValue")
        cap = QLabel(caption_text)
        cap.setObjectName("chipCaption")
        cap.setTextFormat(Qt.PlainText)
        self.caption_label = cap
        if icon is None:
            lay = QHBoxLayout(self)
            lay.setContentsMargins(sp["sm"], sp["xs"] // 2 + 1, sp["sm"] + 2, sp["xs"] // 2 + 1)
            lay.setSpacing(sp["xs"])
            lay.addWidget(self.value_label)
            lay.addWidget(cap)
            self.glyph = None
            return
        self.setProperty("stack", "true")
        self.glyph = GlyphIcon(icon, accent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(sp["sm"], sp["xs"], sp["md"], sp["xs"])
        lay.setSpacing(theme.CARD["kpi_gap"])
        lay.addWidget(self.glyph)
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(self.value_label)
        col.addWidget(cap)
        lay.addLayout(col)

    def set_value(self, text: str) -> None:
        self.value_label.setText(text)
        self.value_label.setToolTip(text)

    def value(self) -> str:
        return self.value_label.text()


class Badge(QWidget):
    """The lettered tile that leads a card (A, B, Y1 ...): the ``icon_tile`` square with the code in the card's
    accent hue (3:1 on the tile, a pair the theme tests prove)."""

    def __init__(self, text: str = "", accent: str = "cyan", parent=None):
        super().__init__(parent)
        self._text, self._accent = text, accent
        self.setFixedSize(theme.CARD["tile"], theme.CARD["tile"])

    def text(self) -> str:
        return self._text

    def accent(self) -> str:
        return self._accent

    def set_text(self, text: str) -> None:
        self._text = text
        self.update()

    def set_accent(self, accent: str) -> None:
        self._accent = accent
        self.update()

    def _font(self) -> QFont:
        f = QFont(self.font())
        f.setBold(True)
        f.setPointSizeF(theme.TYPE_PT["title"])
        return f

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(_qcolor("icon_tile"))
        r = QRectF(self.rect())
        p.drawRoundedRect(r, theme.CARD["tile_radius"], theme.CARD["tile_radius"])
        p.setFont(self._font())
        p.setPen(_qcolor(self._accent))
        p.drawText(r, int(Qt.AlignCenter | Qt.TextSingleLine), self._text)


class StatusDot(QWidget):
    """A dot in the colour of a run status (``theme.status_color``: completed / partial / pending)."""

    SIZE = 10

    def __init__(self, status: str = "pending", tip: str = "", parent=None):
        super().__init__(parent)
        self._status = status
        self.setFixedSize(self.SIZE + 2, self.SIZE + 2)
        self.setToolTip(tip)

    def status(self) -> str:
        return self._status

    def set_status(self, status: str, tip: str | None = None) -> None:
        self._status = status
        if tip is not None:
            self.setToolTip(tip)
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(theme.status_color(self._status)))
        c = QPointF(self.width() / 2, self.height() / 2)
        p.drawEllipse(c, self.SIZE / 2, self.SIZE / 2)


class RangeStrip(QWidget):
    """The coded axis of a quantitative factor: one bar from -1 to +1 in the card's accent, three stops on it (a
    halo in the panel colour), minor ticks between them, the coded values (-1, 0, +1) as small pills above, tied to
    their stop by a hairline, and the natural values (min, centre, max) under them. ``set_range`` takes the
    numbers; the strip draws only what it was given (nothing is recomputed from the project)."""

    HEIGHT = theme.CARD["strip_h"]

    def __init__(self, parent=None, accent: str = "cyan"):
        super().__init__(parent)
        self._low = self._high = None
        self._unit = ""
        self._accent = accent
        self.setMinimumSize(180, self.HEIGHT)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_accent(self, accent: str) -> None:
        self._accent = accent
        self.update()

    def accent(self) -> str:
        return self._accent

    def set_range(self, low, high, unit: str = "") -> None:
        self._low, self._high, self._unit = low, high, unit or ""
        self.update()

    @staticmethod
    def _num(v):
        try:
            return None if v is None else float(parse_number(v))
        except (TypeError, ValueError):
            return None

    def centre(self):
        """The middle value (coded 0), or None while a limit is missing."""
        lo, hi = self._num(self._low), self._num(self._high)
        return None if lo is None or hi is None else (lo + hi) / 2

    def labels(self) -> list[tuple[str, str]]:
        """``[(coded, natural)]`` for -1, 0, +1 as drawn ("—" where a number is missing)."""
        lo, hi = self._num(self._low), self._num(self._high)
        mid = self.centre()
        unit = f" {self._unit}" if self._unit else ""

        def text(v):
            return NO_VALUE if v is None else fmt(v) + unit

        return [("−1", text(lo)), ("0", text(mid)), ("+1", text(hi))]

    def paintEvent(self, event) -> None:
        c = theme.CARD
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        small = QFont(self.font())
        small.setPointSizeF(theme.TYPE_PT["caption"])
        p.setFont(small)
        fm = QFontMetrics(small)
        marks = self.labels()
        pad = max(fm.horizontalAdvance(m[1]) for m in marks) // 2 + 6
        x0, x1 = pad, self.width() - pad
        y = c["code_h"] + c["stop"] + 6               # the axis line
        # the bar: the range itself, in the accent
        p.setPen(Qt.NoPen)
        p.setBrush(_qcolor(self._accent))
        p.drawRoundedRect(QRectF(x0, y - c["track"] / 2, max(0.0, x1 - x0), c["track"]), c["track"] / 2, c["track"] / 2)
        # minor ticks at the quarter points, below the bar
        p.setPen(QPen(_qcolor("panel_border"), 1))
        for q in (0.25, 0.75):
            x = x0 + (x1 - x0) * q
            p.drawLine(QPointF(x, y + c["stop"]), QPointF(x, y + c["stop"] + c["tick"]))
        code_font = QFont(small)
        code_font.setBold(True)
        for i, (coded, natural) in enumerate(marks):
            x = x0 + (x1 - x0) * i / 2
            # the coded value: a pill, tied to its stop by a hairline
            p.setFont(code_font)
            cw = max(c["code_h"], QFontMetrics(code_font).horizontalAdvance(coded) + 12)
            pill = QRectF(x - cw / 2, 0, cw, c["code_h"])
            p.setPen(QPen(_qcolor("field_border"), 1))
            p.drawLine(QPointF(x, pill.bottom()), QPointF(x, y))
            p.setPen(Qt.NoPen)
            p.setBrush(_qcolor("pill_bg"))
            p.drawRoundedRect(pill, c["code_h"] / 2, c["code_h"] / 2)
            p.setPen(_qcolor("pill_fg"))
            p.drawText(pill, int(Qt.AlignCenter | Qt.TextSingleLine), coded)
            # the stop: accent dot with a halo in the panel colour
            p.setPen(QPen(_qcolor("panel"), c["ring"]))
            p.setBrush(_qcolor(self._accent))
            p.drawEllipse(QPointF(x, y), c["stop"], c["stop"])
            p.setFont(small)
            p.setPen(_qcolor("fg"))
            low = QRectF(x - 60, y + c["stop"] + c["tick"] + 2, 120, fm.height() + 2)
            p.drawText(low, int(Qt.AlignHCenter | Qt.AlignTop | Qt.TextSingleLine), natural)


class ChipList(QWidget):
    """The levels of a qualitative factor as wrapping chips (plain text; a long level is elided, its
    full text is the tooltip)."""

    CHIP_CHARS = 24

    def __init__(self, parent=None):
        super().__init__(parent)
        self.flow = FlowLayout(self, spacing=6)
        self._items: list[str] = []

    def items(self) -> list[str]:
        return list(self._items)

    def set_items(self, items) -> None:
        items = [str(x) for x in items]
        if items == self._items:
            return
        self._items = items
        while self.flow.count():
            w = self.flow.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        for text in items:
            chip = plain_label(text if len(text) <= self.CHIP_CHARS else text[:self.CHIP_CHARS - 1] + "…")
            chip.setObjectName("chip")   # the tinted chip of the surface vocabulary (QLabel#chip)
            chip.setToolTip(text)
            self.flow.addWidget(chip)
        self.updateGeometry()


class ViewModeSwitcher(SegmentedTabs):
    """Kart Görünümü | Tablo Görünümü over the two views of one page (a thin ``SegmentedTabs``)."""

    CARDS, TABLE = 0, 1

    def __init__(self, cards_view: QWidget, table_view: QWidget, parent=None):
        super().__init__(parent)
        self.addTab(cards_view, tr("Kart Görünümü"), tr("Her öğe bir kart: alanlar, aralık şeridi ve grafik."))
        self.addTab(table_view, tr("Tablo Görünümü"), tr("Tablo tarzı düzenleme (Excel gibi)."))
        bold = QFont(self.font())
        bold.setBold(True)
        for b in self._buttons:   # the checked segment is bold: room for it, so no letter is clipped
            b.setMinimumWidth(QFontMetrics(bold).horizontalAdvance(b.text()) + 2 * theme.SPACE["lg"])
        self.fade = None   # the running fade of the page just shown (None: animations off)
        self.currentChanged.connect(self._fade_page)

    def _fade_page(self, index: int) -> None:
        """The page just switched to fades in (``anim.fade_in``, ``MOTION["normal_ms"]``). Cosmetic: the
        switch has already happened, so ``None`` (animations off) leaves the identical final state."""
        import shiboken6

        # fade_in uses DeleteWhenStopped: a fade that already finished is a dead C++ object behind a live
        # wrapper, and stop() on it raises. Only a still-valid (so still running) fade is stopped.
        if self.fade is not None and shiboken6.isValid(self.fade):
            self.fade.stop()
        self.fade = anim.fade_in(self.widget(index), duration_ms=theme.MOTION["normal_ms"])

    @property
    def mode(self) -> str:
        return "cards" if self.currentIndex() == self.CARDS else "table"

    def show_mode(self, mode: str) -> None:
        self.setCurrentIndex(self.CARDS if mode == "cards" else self.TABLE)


def _line(text: str = "", width: int = 90, tip: str = "") -> QLineEdit:
    e = QLineEdit(text)
    e.setMinimumWidth(width)
    e.setMaximumWidth(max(width, 220))
    if tip:
        e.setToolTip(tip)
    return e


def inset() -> QFrame:
    """An inner tile of a card (``card="true" inner="true"``: the panel colour inside its own edge)."""
    f = QFrame()
    f.setProperty("card", "true")
    f.setProperty("inner", "true")
    f.setProperty("inset", "true")   # slimmer padding than a stand-alone inner tile
    return f


def _combo(choices: dict, tip: str = "") -> QComboBox:
    c = QComboBox()
    for key, label in choices.items():
        c.addItem(label, key)
    if tip:
        c.setToolTip(tip)
    return c


class ItemCard(QFrame):
    """What a factor card and a response card share: the raised panel, the header (lettered tile, the name as the
    heading over a muted subtitle, icon-only Cogalt / Sil at the right edge) and the "read the fields, commit only
    a real change" step. ``fields()`` is the tuple a card's widgets show now; ``_shown`` is the tuple it was loaded
    with: equal means nothing to commit (a focus change must not become an undo step)."""

    def __init__(self, view: "ItemCardView"):
        super().__init__()
        self.view = view
        self.index = 0
        self._loading = False
        self._shown: tuple = ()
        self._action_theme = None
        self.setProperty("panel", "true")
        self.setProperty("item", "true")
        self.root = QVBoxLayout(self)
        self.root.setSpacing(theme.SPACE["sm"])
        self.head = QHBoxLayout()
        self.head.setSpacing(theme.SPACE["sm"])
        self.badge = Badge("", self.accent)
        self.head.addWidget(self.badge)
        self.name_edit = _line(width=140, tip=self.name_tip)
        self.name_edit.setObjectName("cardName")
        self.name_edit.setPlaceholderText(tr("Ad"))
        self.name_edit.setMaximumWidth(320)
        self.name_edit.setAccessibleName(tr("Ad"))
        self.sub = plain_label()
        self.sub.setObjectName("cardSub")
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(self.name_edit)
        titles.addWidget(self.sub)
        self.head.addLayout(titles)
        self.head.addStretch(1)
        self.dup_btn = self._action(tr("Çoğalt"), self.dup_tip, lambda: self.view.duplicate(self.index))
        self.del_btn = self._action(tr("Sil"), self.del_tip, lambda: self.view.remove(self.index), danger=True)
        self.head.addWidget(self.dup_btn)
        self.head.addWidget(self.del_btn)
        self.root.addLayout(self.head)
        theme.elevate(self)

    @staticmethod
    def _action(text: str, tip: str, slot, danger: bool = False) -> QToolButton:
        """An icon-only row action: no text (the tooltip and the accessible name say it), a square hit area."""
        b = QToolButton()
        b.setObjectName("rowAction")
        b.setToolButtonStyle(Qt.ToolButtonIconOnly)
        b.setFixedSize(theme.CARD["action"], theme.CARD["action"])
        b.setIconSize(QSize(theme.CARD["action_icon"], theme.CARD["action_icon"]))
        b.setToolTip(f"<p><b>{text}</b></p>{tip}" if tip.startswith("<p>") else f"<p><b>{text}</b>: {tip}</p>")
        b.setAccessibleName(text)
        b.setProperty("danger", "true" if danger else "false")
        b.clicked.connect(lambda _=False: slot())
        return b

    def _style_actions(self) -> None:
        """The row action glyphs in the theme's ink (once per theme: a refresh does not redraw them)."""
        if self._action_theme == theme.current():
            return
        self._action_theme = theme.current()
        for btn, name in ((self.dup_btn, "duplicate"), (self.del_btn, "trash")):
            btn.setIcon(icons.icon(name, theme.color("fg"), size=theme.CARD["action_icon"]))

    accent = "cyan"
    name_tip = ""
    dup_tip = ""
    del_tip = ""

    def fields(self) -> tuple:
        raise NotImplementedError

    def build(self, old: dict):
        """``(item, error, apply_kwargs)`` of the card's fields over the stored ``old`` item."""
        raise NotImplementedError

    def _edited(self, *_) -> None:
        if self._loading or self.view.rebuilding or self.fields() == self._shown:
            return
        self.view.commit_card(self.index, self.build)

    def load(self, index: int, item: dict) -> None:
        self._loading = True
        try:
            self.index = index
            self._style_actions()
            theme.elevate(self)   # re-colours the shadow after a theme switch
            self.show_item(index, item)
            self._shown = self.fields()
        finally:
            self._loading = False

    def show_item(self, index: int, item: dict) -> None:
        raise NotImplementedError


class FactorCard(ItemCard):
    """One factor: code letter, name, Tür, Kısaltma, Birim; a quantitative factor shows Min / Merkez /
    Maks and the ``RangeStrip``, a qualitative one its levels (a text field and a ``ChipList``)."""

    accent = "cyan"
    name_tip = tr("<p><b>Ad</b>: faktörün adı (ör. Sıcaklık). Grafiklerde ve raporda bu ad görünür.</p>")
    dup_tip = tr("Bu faktörün bir kopyasını ekler.")
    del_tip = tr("Bu faktörü siler (Düzen → Geri al ile geri gelir).")

    def __init__(self, view: "ItemCardView"):
        super().__init__(view)
        self.kind_combo = _combo(KINDS, tr("Nicel: sayısal aralık. Nitel: adlandırılmış seviyeler."))
        self.abbr_edit = _line(width=70)
        self.unit_edit = _line(width=70)
        meta = FlowLayout(spacing=theme.SPACE["md"])
        meta.addWidget(field(tr("Tür"), self.kind_combo))
        meta.addWidget(field(tr("Kısaltma"), self.abbr_edit))
        meta.addWidget(field(tr("Birim"), self.unit_edit))
        self.root.addLayout(meta)
        # quantitative: Min / Merkez / Maks and the coded axis, together in one inset
        self.numeric = inset()
        nl = QVBoxLayout(self.numeric)
        nl.setSpacing(theme.SPACE["sm"])
        self.low_edit, self.high_edit = _line(width=80), _line(width=80)
        self.centre_edit = _line(width=80)
        self.centre_edit.setReadOnly(True)
        self.centre_edit.setToolTip(tr("Merkez, Min ile Maks'ın ortasıdır (kodlanmış 0)."))
        row = FlowLayout(spacing=theme.SPACE["md"])
        row.addWidget(field(tr("Min"), self.low_edit))
        row.addWidget(field(tr("Merkez"), self.centre_edit))
        row.addWidget(field(tr("Maks"), self.high_edit))
        nl.addLayout(row)
        self.strip = RangeStrip(accent=self.accent)
        nl.addWidget(self.strip)
        self.root.addWidget(self.numeric)
        # qualitative: the levels as text and as chips, in an inset
        self.levels_box = inset()
        ll = QVBoxLayout(self.levels_box)
        ll.setSpacing(theme.SPACE["sm"])
        self.levels_edit = _line(width=240, tip=tr("Seviyeleri virgülle ayırarak yazın (ör. A, B, C)."))
        self.levels_edit.setMaximumWidth(480)
        ll.addWidget(field(tr("Seviyeler"), self.levels_edit))
        self.chips = ChipList()
        ll.addWidget(self.chips)
        self.root.addWidget(self.levels_box)
        for e in (self.name_edit, self.abbr_edit, self.unit_edit, self.low_edit, self.high_edit, self.levels_edit):
            e.editingFinished.connect(self._edited)
        self.kind_combo.currentIndexChanged.connect(self._edited)

    def _kind(self) -> str:
        return self.kind_combo.currentData()

    def _settings(self) -> str:
        if self._kind() == "categorical":
            return self.levels_edit.text().strip()
        return f"{self.low_edit.text().strip()} {DASH} {self.high_edit.text().strip()}"

    def fields(self) -> tuple:
        return (self.name_edit.text().strip(), self.abbr_edit.text().strip(), self.unit_edit.text().strip(),
                self._kind(), self._settings())

    def build(self, old: dict):
        name, abbr, unit, kind, text = self.fields()
        d, err = read_factor(self.view.project, old, name, abbr, unit, kind, text)
        return d, err, {}

    def show_item(self, index: int, item: dict) -> None:
        kind = item.get("kind", "continuous")
        accent = theme.ACCENTS[(index + 1) % len(theme.ACCENTS)]   # a hue per factor, so the cards tell apart
        self.badge.set_accent(accent)
        self.strip.set_accent(accent)
        self.sub.setText(KINDS.get(kind, ""))
        self.badge.set_text(code_letter(index))
        self.name_edit.setText(item.get("name", "") or "")
        self.abbr_edit.setText(item.get("abbr", "") or "")
        self.unit_edit.setText(item.get("unit", "") or "")
        self.kind_combo.setCurrentIndex(self.kind_combo.findData(kind))
        qual = kind == "categorical"
        self.numeric.setVisible(not qual)
        self.levels_box.setVisible(qual)
        if qual:
            levels = factor_levels(item)
            self.levels_edit.setText(settings_text(item))
            self.chips.set_items(levels)
        else:
            lo, hi = item.get("low"), item.get("high")
            self.low_edit.setText(lo if isinstance(lo, str) else fmt(lo))
            self.high_edit.setText(hi if isinstance(hi, str) else fmt(hi))
            self.strip.set_range(lo, hi, item.get("unit", ""))
            mid = self.strip.centre()
            self.centre_edit.setText(NO_VALUE if mid is None else fmt(mid))


class ResponseCard(ItemCard):
    """One response: Y badge, name, Kısaltma, Birim, Koşul, Amaç, Min / Hedef / Maks, Formül and the
    desirability curve (``charts.desirability`` over ``engine.desirability_curve``) in the card."""

    accent = "orange"
    name_tip = tr("<p><b>Ad</b>: ölçtüğünüz sonucun adı (ör. Verim).</p>")
    dup_tip = tr("Bu yanıtın bir kopyasını ekler (amaç ve sınırlarıyla).")
    del_tip = tr("Bu yanıtı siler (Düzen → Geri al ile geri gelir).")
    CHART_H = 170

    def __init__(self, view: "ItemCardView"):
        super().__init__(view)
        from doe_gui import charts

        self.dot = StatusDot("pending")
        self.head.insertWidget(2, self.dot)
        self.abbr_edit = _line(width=70)
        self.unit_edit = _line(width=70)
        self.cond_combo = _combo(CONDITIONS, tr("Kritik yanıt sınırların dışına çıkarsa optimum kabul edilmez."))
        self.goal_combo = _combo(GOALS, tr("Optimizasyonda yanıtla ne yapılacağı."))
        self.low_edit, self.target_edit, self.high_edit = _line(width=70), _line(width=70), _line(width=70)
        self.formula_edit = _line(width=160, tip=tr("Boş: ölçülen yanıt. Dolu: hesaplanan sütun (ör. [A] / [B])."))
        self.formula_edit.setMaximumWidth(320)
        body = QBoxLayout(QBoxLayout.LeftToRight)
        body.setSpacing(theme.SPACE["md"])
        self.body = body
        fields = QVBoxLayout()
        fields.setSpacing(theme.SPACE["sm"])
        meta = FlowLayout(spacing=theme.SPACE["md"])
        meta.addWidget(field(tr("Kısaltma"), self.abbr_edit))
        meta.addWidget(field(tr("Birim"), self.unit_edit))
        meta.addWidget(field(tr("Koşul"), self.cond_combo))
        meta.addWidget(field(tr("Amaç"), self.goal_combo))
        fields.addLayout(meta)
        bounds = FlowLayout(spacing=theme.SPACE["md"])
        bounds.addWidget(field(tr("Min"), self.low_edit))
        bounds.addWidget(field(tr("Hedef"), self.target_edit))
        bounds.addWidget(field(tr("Maks"), self.high_edit))
        fields.addLayout(bounds)
        fields.addWidget(field(tr("Formül"), self.formula_edit))
        fields.addStretch(1)
        body.addLayout(fields, 1)
        self.canvas = charts.ChartCanvas(None, 3.6, 1.9, min_height=self.CHART_H, surface="card")
        self.canvas.setMaximumHeight(self.CHART_H + 30)
        self.canvas.setMinimumWidth(260)
        self.curve_box = inset()   # the desirability curve is an inset panel of the card
        cb = QVBoxLayout(self.curve_box)
        cb.setContentsMargins(0, 0, 0, 0)
        cb.addWidget(self.canvas)
        body.addWidget(self.curve_box, 1)
        self.root.addLayout(body)
        self._plot_key = None
        for e in (self.name_edit, self.abbr_edit, self.unit_edit, self.low_edit, self.target_edit, self.high_edit,
                  self.formula_edit):
            e.editingFinished.connect(self._edited)
        self.cond_combo.currentIndexChanged.connect(self._edited)
        self.goal_combo.currentIndexChanged.connect(self._edited)

    def bounds_text(self) -> dict:
        return {"low": self.low_edit.text().strip(), "target": self.target_edit.text().strip(),
                "high": self.high_edit.text().strip()}

    def fields(self) -> tuple:
        b = self.bounds_text()
        return (self.name_edit.text().strip(), self.abbr_edit.text().strip(), self.unit_edit.text().strip(),
                self.formula_edit.text().strip(), self.cond_combo.currentData() == "critical",
                self.goal_combo.currentData(), b["low"], b["target"], b["high"])

    def build(self, old: dict):
        name, abbr, unit, formula, critical, goal, low, target, high = self.fields()
        goals: dict = {}
        d, err = read_response(self.view.project, old, name, abbr, unit, formula, critical, goal,
                               {"low": low, "target": target, "high": high}, goals)
        return d, err, {"goals": goals}

    def show_item(self, index: int, item: dict) -> None:
        g = self.view.project.goals.get(item.get("name"), {}) or {}
        self.badge.set_accent(theme.ACCENTS[(index + 2) % len(theme.ACCENTS)])
        self.badge.set_text(f"Y{index + 1}")
        unit = item.get("unit", "") or ""
        self.sub.setText(" · ".join(x for x in (unit, CONDITIONS["critical" if g.get("critical") else "normal"]) if x))
        self.name_edit.setText(item.get("name", "") or "")
        self.abbr_edit.setText(item.get("abbr", "") or "")
        self.unit_edit.setText(item.get("unit", "") or "")
        self.formula_edit.setText(item.get("formula", "") or "")
        self.cond_combo.setCurrentIndex(self.cond_combo.findData("critical" if g.get("critical") else "normal"))
        self.goal_combo.setCurrentIndex(self.goal_combo.findData(g.get("goal", "none")))
        for edit, key in ((self.low_edit, "low"), (self.target_edit, "target"), (self.high_edit, "high")):
            edit.setText(fmt(g.get(key)))
        self.plot_curve(item, g)

    def curve(self, goal: dict):
        """``(y, d)`` of the stored goal from ``engine.desirability_curve``, or ``(None, reason)``."""
        from doe_gui import engine

        kind = goal.get("goal", "none")
        if kind not in ("maximize", "minimize", "target"):
            return None, tr("Amaç yok: eğri çizilmez.")
        try:
            return engine.desirability_curve(kind, goal.get("low"), goal.get("target"), goal.get("high")), ""
        except engine.EngineInputError as e:
            return None, str(e)

    def plot_curve(self, item: dict, goal: dict) -> None:
        from doe_gui import charts

        label = self.view.project.label(item.get("name", ""))
        key = (goal.get("goal"), goal.get("low"), goal.get("target"), goal.get("high"), label, theme.current())
        if key == self._plot_key:
            return
        self._plot_key = key
        curve, why = self.curve(goal)
        status = "completed" if curve is not None else "pending"
        self.dot.set_status(status, tr("Amaç ve sınırlar tamam.") if curve is not None else
                            tr("Amaç veya sınırlar eksik: optimizasyona girmez."))
        self.curve_args = None
        if curve is None:
            self.canvas.placeholder(tr("Eğri için bir amaç seçip Min, Hedef ve Maks yazın.")
                                    if goal.get("goal") not in (None, "none") else why)
            self.canvas.setToolTip(why)
            return
        y, d = curve
        self.curve_args = (y, d, label, goal["goal"])
        self.canvas.setToolTip("")
        self.canvas.plot(charts.desirability, y, d, label, goal["goal"])

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        want = QBoxLayout.LeftToRight if self.width() >= NARROW_CARD else QBoxLayout.TopToBottom
        if self.body.direction() != want:
            self.body.setDirection(want)


class ItemCardView(QWidget):
    """A column of cards over the page's grid (``grid``: the same ``FactorGrid`` / ``ResponseGrid`` the
    table view shows). ``refresh`` loads the project's items into the cards (in place when the count is
    unchanged, so focus stays), ``commit_card`` is the only edit path."""

    card_class = ItemCard
    add_text = ""
    add_tip = ""
    refreshed = None   # called after every refresh (the Faktörler page redraws the design space)
    rebuilding = False   # True during ``refresh``: a focus-out of a card being removed commits nothing

    def __init__(self, grid, parent=None):
        super().__init__(parent)
        self.grid = grid
        self.cards: list[ItemCard] = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(theme.SPACE["sm"])
        bar = QHBoxLayout()
        self.add_btn = QPushButton(self.add_text)
        self.add_btn.setProperty("pill", "solid")   # the page's one primary action: W1's solid pill
        self.add_btn.setToolTip(self.add_tip)
        self.add_btn.clicked.connect(self.add_item)
        bar.addWidget(self.add_btn)
        bar.addStretch(1)
        self.count = plain_label()
        self.count.setObjectName("countLabel")
        bar.addWidget(self.count)
        lay.addLayout(bar)
        self.column = QVBoxLayout()
        self.column.setSpacing(theme.SPACE["md"])
        lay.addLayout(self.column)
        self.errors = plain_label()
        self.errors.setObjectName("errorText")
        self.errors.setWordWrap(True)
        lay.addWidget(self.errors)
        lay.addStretch(1)

    @property
    def project(self):
        return self.grid.project

    # --- showing ----------------------------------------------------------------------
    def refresh(self) -> None:
        items = self.grid.items()
        self.rebuilding = True
        try:
            while len(self.cards) > len(items):
                card = self.cards.pop()
                self.column.removeWidget(card)
                card.setParent(None)
                card.deleteLater()
            while len(self.cards) < len(items):
                card = self.card_class(self)
                self.cards.append(card)
                self.column.addWidget(card)
            for i, (card, item) in enumerate(zip(self.cards, items)):
                card.load(i, item)
        finally:
            self.rebuilding = False
        self.count.setText(f"{self.grid.count_text}: {len(items)}")
        errs = self.grid.validate()
        self.errors.setText("\n".join("• " + e for e in errs))
        self.errors.setVisible(bool(errs))
        if self.refreshed is not None:
            self.refreshed()

    def _refresh_all(self) -> None:
        self.grid.refresh()   # the hidden table follows, so switching views shows the same project
        self.refresh()

    # --- editing: one path -------------------------------------------------------------
    def commit_card(self, index: int, build) -> None:
        """Read card ``index`` back through ``build(old) -> (item, error, apply_kwargs)`` and commit it the
        way the table does (``grids.commit_edit`` around the grid's own ``edit_problem`` / ``apply``)."""
        grid = self.grid
        old_items = grid.items()
        if not 0 <= index < len(old_items):
            return
        new_items = [dict(x) for x in old_items]
        new_items[index], error, extra = build(old_items[index])
        refused, notes = commit_edit(old_items, new_items, edit_problem=grid.edit_problem,
                                     before=lambda: grid.before(grid.undo_label),
                                     apply=lambda items, renames: grid.apply(items, renames, **extra),
                                     after=grid.after)
        if refused:
            grid.message(*refused)
            if index < len(self.cards):
                pulse_refusal(self.cards[index])
        else:
            if error:
                grid.message(tr("Geçersiz değer"), error)
            if notes:
                grid.message(grid.notes_title, "\n".join(notes))
        QTimer.singleShot(0, self._refresh_all)   # never rebuild inside the widget's own signal

    def add_item(self) -> None:
        self.grid.add_row()   # the grid's own add: name, undo step, apply, after, refresh
        self.refresh()

    def duplicate(self, index: int) -> None:
        grid = self.grid
        old_items = grid.items()
        if not 0 <= index < len(old_items):
            return
        used = [n for n in grid.project.factor_names + grid.project.response_names]
        base = old_items[index].get("name") or grid.new_prefix
        n = 2
        while any(same_name(f"{base} {n}", u) for u in used):
            n += 1
        copy = {**old_items[index], "name": f"{base} {n}"}
        extra = self._duplicate_extra(old_items[index], copy)
        new_items = old_items + [copy]
        refused, notes = commit_edit(old_items, new_items, edit_problem=grid.edit_problem,
                                     before=lambda: grid.before(grid.undo_label),
                                     apply=lambda items, renames: grid.apply(items, renames, **extra),
                                     after=grid.after)
        if refused:
            grid.message(*refused)
            if index < len(self.cards):
                pulse_refusal(self.cards[index])
        elif notes:
            grid.message(grid.notes_title, "\n".join(notes))
        QTimer.singleShot(0, self._refresh_all)

    def _duplicate_extra(self, old: dict, copy: dict) -> dict:
        return {}

    def remove(self, index: int) -> None:
        grid = self.grid
        items = grid.items()
        if not 0 <= index < len(items):
            return
        del items[index]
        grid.before(grid.undo_label)
        grid.apply(items, {})   # not commit_edit: its positional rename derivation needs equal lists
        grid.after()
        QTimer.singleShot(0, self._refresh_all)


class FactorCardView(ItemCardView):
    card_class = FactorCard
    add_text = tr("Yeni faktör")
    add_tip = tr("Listenin sonuna yeni bir faktör ekler.")


class ResponseCardView(ItemCardView):
    card_class = ResponseCard
    add_text = tr("Yeni yanıt")
    add_tip = tr("Listenin sonuna yeni bir yanıt ekler.")

    def _duplicate_extra(self, old: dict, copy: dict) -> dict:
        g = dict(self.project.goals.get(old.get("name"), {}) or {})
        return {"goals": {copy["name"]: {k: g.get(k) for k in ("goal", "low", "target", "high", "weight", "critical")}}}


class CardsPage(QWidget):
    """The card view's page: the cards, and (Faktörler) the design space beside them from ``SPLIT_W`` wide,
    under them below it (the extra hides in no case; it only moves)."""

    def __init__(self, cards: QWidget, side: QWidget | None = None, parent=None):
        super().__init__(parent)
        self.cards, self.side = cards, side
        self.box = QBoxLayout(QBoxLayout.TopToBottom, self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(theme.SPACE["sm"])
        self.box.addWidget(cards, 3)
        if side is not None:
            side.setMinimumWidth(340)
            self.box.addWidget(side, 2, Qt.AlignTop)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        want = QBoxLayout.LeftToRight if self.side is not None and self.width() >= SPLIT_W else QBoxLayout.TopToBottom
        if self.box.direction() != want:
            self.box.setDirection(want)


class DesignSpaceCard(QFrame):
    """The design's coded points by run type (``charts.design_space`` over ``engine.coded_worksheet``) and
    the Tasarım özeti chips. With more than three factors three selectors pick the axes; ``Görünüm`` picks
    3B or a plane. The summary reads ``project.design`` / ``project.design_result``; a value the project
    does not carry is "—" (nothing is recomputed). The points are computed in a ``LatestJob``."""

    VIEWS = {"3d": tr("3B"), "xy": "X – Y", "xz": "X – Z", "yz": "Y – Z"}
    CHART_H = 240

    def __init__(self, project_fn, parent=None):
        super().__init__(parent)
        from doe_gui import charts

        self.project_fn = project_fn
        self.setProperty("panel", "true")
        lay = QVBoxLayout(self)
        lay.setSpacing(theme.SPACE["sm"])
        head = QHBoxLayout()
        head.setSpacing(theme.SPACE["sm"])
        head.addWidget(GlyphIcon("wizard"))
        title = QLabel(tr("Tasarım uzayı"))
        title.setObjectName("cardTitle")
        head.addWidget(title)
        head.addStretch(1)
        lay.addLayout(head)
        self.chips: dict[str, MetricChip] = {}
        flow = FlowLayout(spacing=theme.SPACE["sm"])
        for key, text, icon in (("design", tr("Tasarım"), "wizard"), ("factors", tr("Faktör"), "factors"),
                                ("runs", tr("Toplam deney"), "worksheet"), ("centre", tr("Merkez noktası"), "responses"),
                                ("alpha", tr("α (eksen)"), "rsm")):
            self.chips[key] = MetricChip(text, icon=icon)
            flow.addWidget(self.chips[key])
        lay.addLayout(flow)
        self.axis_combos = [QComboBox() for _ in range(3)]
        self.view_combo = _combo(self.VIEWS, tr("Noktaların 3B görünümü veya iki eksenli düzlemi."))
        controls = FlowLayout(spacing=theme.SPACE["md"])
        controls.addWidget(field(tr("Görünüm"), self.view_combo))
        self.axis_boxes = []
        for name, combo in zip((tr("X ekseni"), tr("Y ekseni"), tr("Z ekseni")), self.axis_combos):
            box = field(name, combo)
            self.axis_boxes.append(box)
            controls.addWidget(box)
        lay.addLayout(controls)
        self.canvas = charts.ChartCanvas(None, 4.6, 3.0, min_height=self.CHART_H, surface="card")
        box = inset()   # the plot sits in an inset of the panel
        bl = QVBoxLayout(box)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.addWidget(self.canvas)
        lay.addWidget(box)
        theme.elevate(self)
        self._job = LatestJob(self)
        self.points = None        # (pts, kinds, labels, view) of the last drawn chart
        self._loading = False
        self.view_combo.currentIndexChanged.connect(self._controls_changed)
        for c in self.axis_combos:
            c.currentIndexChanged.connect(self._controls_changed)

    # --- summary (project fields only) ---------------------------------------------------
    def summary(self) -> dict:
        from doe_gui import texts

        p = self.project_fn()
        res = p.design_result or {}
        info = res.get("info") or {}
        ws = p.worksheet
        centre = info.get("centre_points")
        if centre is None and ws:
            centre = sum(1 for r in ws if r.get("run_type") == "centre")
        alpha = info.get("alpha")
        design = texts.design_label(p.design) if (res or p.design.get("imported")) else None
        return {"design": design or NO_VALUE, "factors": str(len(p.factors)) if p.factors else NO_VALUE,
                "runs": str(len(ws)) if ws else NO_VALUE,
                "centre": str(int(centre)) if centre is not None and ws else NO_VALUE,
                "alpha": fmt(alpha) if isinstance(alpha, (int, float)) else NO_VALUE}

    # --- axes ----------------------------------------------------------------------------
    def axes(self) -> list[int]:
        k = len(self.project_fn().factors)
        picked = [c.currentData() for c in self.axis_combos[:min(3, k)]]
        return [i for i in picked if i is not None]

    def _fill_axes(self) -> None:
        p = self.project_fn()
        names = [p.label(f["name"]) for f in p.factors]
        k = len(names)
        keep = [c.currentData() for c in self.axis_combos]
        self._loading = True
        try:
            for j, combo in enumerate(self.axis_combos):
                combo.clear()
                for i, n in enumerate(names):
                    combo.addItem(n, i)
                want = keep[j] if keep[j] is not None and keep[j] < k else j
                combo.setCurrentIndex(combo.findData(want) if want < k else -1)
            for j, box in enumerate(self.axis_boxes):
                box.setVisible(k > 3 and j < 3)
            self.view_combo.setEnabled(k >= 3)
        finally:
            self._loading = False

    def _controls_changed(self, *_) -> None:
        if not self._loading:
            self.redraw()

    # --- drawing -------------------------------------------------------------------------
    def refresh(self) -> None:
        theme.elevate(self)   # re-colours the shadow after a theme switch
        self._fill_axes()
        for key, text in self.summary().items():
            self.chips[key].set_value(text)
        self.redraw()

    def redraw(self) -> None:
        from doe_gui import engine

        p = self.project_fn()
        self.points = None
        if not p.worksheet or not p.factors:
            self._job.cancel_pending()
            self.canvas.placeholder(tr("Henüz tasarım yok: önce bir tasarım oluşturun."))
            return
        cols = self.axes() if len(p.factors) > 3 else list(range(len(p.factors)))
        names = [p.factors[i]["name"] for i in cols]   # coded axes: the name, no unit
        view = self.view_combo.currentData() or "3d"
        rows = list(p.worksheet)
        kinds = [str(r.get("run_type") or "factorial") for r in rows]

        def work():
            return engine.coded_worksheet(p, rows=rows)

        def done(coded):
            pts = coded[:, cols]
            self.points = (pts, kinds, names, view)
            from doe_gui import charts

            self.canvas.plot(charts.design_space, pts, kinds, names, view)

        def failed(exc):
            self.canvas.placeholder(str(exc))

        self._job.submit(tr("Tasarım uzayı"), work, done, failed)

    def wait_charts(self, timeout_s: float = 120.0) -> bool:
        return self._job.wait(timeout_s)
