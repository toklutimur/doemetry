# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Shared page scaffolding: header, hint text, small table helpers."""

from __future__ import annotations

import math
from html import escape

from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPen
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel, QLayout, QPushButton,
                               QScrollArea, QTableWidget, QTableWidgetItem, QTextBrowser, QToolButton, QVBoxLayout,
                               QWidget)

from doe_gui import theme
from doe_gui.texts import PAGE_HELP
from doe_gui.workers import TaskRunner
from doe_gui.i18n import tr


def fmt(v, digits: int = 4) -> str:
    """Compact number text for tables ('' for None/NaN)."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return tr("Evet") if v else tr("Hayır")
    if isinstance(v, (int,)) and not isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        if not math.isfinite(v):
            return "-"
        if v == int(v) and abs(v) < 1e12:
            return str(int(v))
        return f"{v:.{digits}g}"
    return str(v)


def item(text, editable: bool = False, align_right: bool = False) -> QTableWidgetItem:
    it = QTableWidgetItem("" if text is None else str(text))
    flags = Qt.ItemIsSelectable | Qt.ItemIsEnabled
    if editable:
        flags |= Qt.ItemIsEditable
    it.setFlags(flags)
    if align_right:
        it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
    return it


NAME_COL_MAX = 260   # px: a column of long names (65-character names) is capped and elided (QA2 D7)
NAME_TIP_CHARS = 20  # a text cell longer than this carries its full text as tooltip


def name_item(text, editable: bool = False) -> QTableWidgetItem:
    """A table cell holding a (possibly long) name: the full text is also its tooltip, because
    the column may be too narrow (``cap_columns``)."""
    it = item(text, editable=editable)
    if text is not None and len(str(text)) > NAME_TIP_CHARS:
        it.setToolTip(plain_tip(text))
    return it


def cap_columns(table: QTableWidget, limit: int = NAME_COL_MAX, cols=None) -> None:
    """Long names do not push a table (and its pane) wider than ``limit`` per column: such a
    column is fixed at ``limit`` (interactive, the user can widen it), the cell text is elided
    in the middle and the tooltip has it in full. Call after filling; a column whose content
    fits again gets its own resize mode back."""
    header = table.horizontalHeader()
    table.setTextElideMode(Qt.ElideMiddle)
    modes = table.__dict__.setdefault("_capped_modes", {})
    for j in (range(table.columnCount()) if cols is None else cols):
        want = max(table.sizeHintForColumn(j), header.sectionSizeHint(j))
        if want > limit:
            modes.setdefault(j, header.sectionResizeMode(j))
            header.setSectionResizeMode(j, QHeaderView.Interactive)
            table.setColumnWidth(j, limit)
        elif j in modes:
            mode = modes.pop(j)
            header.setSectionResizeMode(j, mode)
            if mode == QHeaderView.Interactive:
                table.resizeColumnToContents(j)


NAME_COMBO_MAX = 240  # px: a combo box of names is never wider (QA2 D7)


def name_combo(combo: QComboBox, chars: int | None = None) -> QComboBox:
    """A combo box of (possibly long) names: at most ``NAME_COMBO_MAX`` wide; with ``chars`` it
    is also sized by that many characters instead of its longest entry (a 65-char name made
    the Optimizasyon pane unreadable). The popup still shows every name in full."""
    combo.setMaximumWidth(NAME_COMBO_MAX)
    if chars is not None:
        combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        combo.setMinimumContentsLength(chars)
    return combo


def fit_name_combo(combo: QComboBox, grow: bool = True) -> None:
    """Call after filling a ``name_combo``: with ``grow`` it is as wide as its longest name needs (the
    frame and arrow included), up to ``NAME_COMBO_MAX``; a longer name is elided and the tooltip holds
    the current name in full. ``grow=False`` (a combo in a crowded row, Optimizasyon's axis bar) only
    keeps the tooltip. Without this a 'minimum contents' combo cut a 16-character name such as
    'Oven temperature' to 'Oven temperat...' although there was room."""
    if grow:
        policy = combo.sizeAdjustPolicy()
        combo.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        wanted = combo.sizeHint().width()
        combo.setSizeAdjustPolicy(policy)
        combo.setMinimumWidth(min(wanted, NAME_COMBO_MAX))
    if not combo.property("nameTip"):
        combo.setProperty("nameTip", True)
        combo.currentTextChanged.connect(lambda text, c=combo: c.setToolTip(plain_tip(text) if text else ""))
    combo.setToolTip(plain_tip(combo.currentText()) if combo.currentText() else "")


def fill_table(table: QTableWidget, headers: list[str], rows: list[list], right_from: int = 1) -> None:
    table.clear()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setRowCount(len(rows))
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            it = item(fmt(v) if not isinstance(v, str) else v, align_right=j >= right_from)
            if isinstance(v, str) and len(v) > NAME_TIP_CHARS:
                it.setToolTip(plain_tip(v))
            table.setItem(i, j, it)
    table.resizeColumnsToContents()
    cap_columns(table)


def plain_label(text: str = "") -> QLabel:
    """A QLabel that never interprets its text as rich text. Every label that can show
    project or imported data (names, units, file paths, engine messages) uses this, so a
    name like '<img src=x>' is displayed literally instead of being rendered as HTML."""
    lab = QLabel(text)
    lab.setTextFormat(Qt.PlainText)
    return lab


class ChipLabel(QLabel):
    """A tinted chip (``QLabel#chip``) whose one line of text is shortened with an ellipsis when the
    chip is narrower than the text, with the full text in the tooltip: a chip sits in a card column,
    so a long text (a demo card's '3 Faktoren · 12 Versuche · Full Fac (2 Stufen)' in the longest
    language, at 1024x700) would otherwise render cut mid-token.

    ``text()`` keeps returning the full text; only the painted copy is elided, so the chip paints
    through the style sheet exactly as a plain label does (pill fill, radius, padding). The width
    the layout asks for is the full text's (``sizeHint``), so a chip that fits is never shortened;
    ``minimumSizeHint`` stays at ``MIN_CHARS`` characters, so the chip never widens its card."""

    MIN_CHARS = 8   # our choice: enough for '3 Fakto…' before the layout must widen the card

    def __init__(self, text: str = "", parent=None):
        super().__init__(parent)
        self.setTextFormat(Qt.PlainText)
        self._full = ""
        self.setText(text)

    def setText(self, text: str) -> None:
        self._full = str(text)
        self.setToolTip(self._full)
        self.setAccessibleName(self._full)
        self._shorten()

    def text(self) -> str:
        return self._full

    def shown_text(self) -> str:
        """The painted copy: the full text, or it elided to the chip's width."""
        return QLabel.text(self)

    def _inner_width(self) -> int:
        """The width left for text inside the chip: its own width less the style sheet's padding."""
        return self.width() - 2 * theme.SURFACE["chip_pad_h"]

    def _shorten(self) -> None:
        room = self._inner_width()
        shown = self._full if room <= 0 else self.fontMetrics().elidedText(self._full, Qt.ElideRight, room)
        if shown != QLabel.text(self):
            QLabel.setText(self, shown)

    def _text_hint(self, text: str) -> QSize:
        hint = super().sizeHint()   # the hint of the painted (possibly elided) copy
        fm = self.fontMetrics()
        chrome = max(0, hint.width() - fm.horizontalAdvance(QLabel.text(self)))   # the style sheet's padding
        return QSize(chrome + fm.horizontalAdvance(text), hint.height())

    def sizeHint(self) -> QSize:
        return self._text_hint(self._full)

    def minimumSizeHint(self) -> QSize:
        floor = "n" * self.MIN_CHARS
        return self._text_hint(self._full if len(self._full) < self.MIN_CHARS else floor)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._shorten()


def cell_combo(table: QTableWidget, row: int, col: int, choices: dict, current, slot) -> QComboBox:
    """Put a combo box in a cell, reusing the existing one (recreating cell widgets on every
    refresh leaves the newest one unpositioned until the next layout pass)."""
    combo = table.cellWidget(row, col)
    if not isinstance(combo, QComboBox) or combo.property("choices") != list(choices):
        combo = QComboBox()
        combo.setProperty("choices", list(choices))
        for key, label in choices.items():
            combo.addItem(label, key)
        combo.currentIndexChanged.connect(slot)
        table.setCellWidget(row, col, combo)
    combo.blockSignals(True)
    combo.setCurrentIndex(max(0, combo.findData(current)))
    combo.blockSignals(False)
    return combo


def plain_tip(text: str) -> str:
    """Tooltip text that shows ``text`` (a project name, a full term) literally: escaped inside
    a paragraph, so Qt renders it as rich text whose only content is the escaped text."""
    return f"<p>{escape(str(text))}</p>"


def elided(text: str, width: int, widget, mode=Qt.ElideMiddle) -> str:
    """``text`` shortened to ``width`` pixels in ``widget``'s font (middle elision keeps the
    start and the end, so two long names that share a beginning stay distinguishable)."""
    return widget.fontMetrics().elidedText(str(text), mode, max(20, int(width)))


def reason_label() -> QLabel:
    """Small grey line under a disabled button saying why it is disabled (plain text)."""
    lab = plain_label()
    lab.setObjectName("reasonText")
    lab.setWordWrap(True)
    lab.setVisible(False)
    return lab


def set_reason(button, label: QLabel | None, reason: str | None, tip: str = "") -> None:
    """Enable ``button`` when ``reason`` is empty; otherwise disable it and show the reason in
    ``label`` and in the tooltip. The tooltip is rich text built with escape(), so a project
    name quoted in a reason can never be rendered as HTML."""
    button.setEnabled(not reason)
    if reason:
        button.setToolTip(tr("<p><b>Şu an kullanılamaz:</b> {0}</p>").format(escape(reason)))
    else:
        button.setToolTip(tip)
    if label is not None:
        label.setText(reason or "")
        label.setVisible(bool(reason))


def set_header_tips(table: QTableWidget, tips: dict) -> None:
    """Tooltips on header cells, by column index (static Turkish texts)."""
    for j, tip in tips.items():
        it = table.horizontalHeaderItem(j)
        if it is not None:
            it.setToolTip(tip)


class ColoredHeader(QHeaderView):
    """Horizontal header that paints chosen sections in theme colours (factor columns
    blue, response columns green). The stylesheet's QHeaderView::section rule would override
    item background roles, so those sections are painted here; the others are left to the
    style. ``roles`` maps a section to a theme token pair prefix ("factor_head",
    "response_head").

    ``groups`` (Experiment Sheet) adds a band row above the column names: ``(caption, first, last,
    role)`` spans of logical sections, ``role`` a token prefix or None for the neutral header colours.
    Each section paints its own slice of the band; the caption is drawn from the start of the span's
    first visible section (kept inside the viewport when the table is scrolled), clipped to the span,
    so it needs no second widget. With no groups the header is exactly the plain one (same size hint)."""

    def __init__(self, parent=None):
        super().__init__(Qt.Horizontal, parent)
        self.roles: dict[int, str] = {}
        self.groups: list[tuple[str, int, int, str | None]] = []
        self.setSectionsClickable(True)

    def set_roles(self, roles: dict[int, str]) -> None:
        self.roles = dict(roles)
        self.viewport().update()

    def set_groups(self, groups) -> None:
        """Set the band spans (an empty list removes the band) and make the header grow or shrink."""
        self.groups = [tuple(g) for g in groups]
        self.updateGeometry()
        self.setMinimumHeight(0)
        self.resize(self.width(), self.sizeHint().height())
        view = self.parentWidget()
        if view is not None and hasattr(view, "updateGeometries"):
            view.updateGeometries()
        self.viewport().update()

    def band_height(self) -> int:
        """Height of the group band (0 without groups)."""
        if not self.groups:
            return 0
        return self.fontMetrics().height() + 2 * theme.TABLE["header_pad_y"] + theme.TABLE["header_border"]

    def sizeHint(self) -> QSize:
        size = super().sizeHint()
        if self.groups:
            size.setHeight(size.height() + self.band_height())
        return size

    def section_colors(self, section: int) -> tuple[str, str] | None:
        from doe_gui import theme

        role = self.roles.get(section)
        if role is None:
            return None
        return theme.color(role), theme.color(role + "_fg")

    def group_of(self, section: int):
        """The band span holding logical ``section``, or None."""
        return next((g for g in self.groups if g[1] <= section <= g[2]), None)

    def group_span(self, group) -> tuple[int, int] | None:
        """(left, right) viewport x of a band span over its visible sections; None when none is shown."""
        shown = [c for c in range(group[1], group[2] + 1) if not self.isSectionHidden(c)]
        if not shown:
            return None
        left = self.sectionViewportPosition(shown[0])
        right = self.sectionViewportPosition(shown[-1]) + self.sectionSize(shown[-1])
        return left, right

    def _paint_band(self, painter, rect: QRect, section: int) -> None:
        from doe_gui import theme

        group = self.group_of(section)
        role = group[3] if group else None
        bg = theme.color(role) if role else theme.color("header")
        fg = theme.color(role + "_fg") if role else theme.color("header_fg")
        painter.save()
        painter.fillRect(rect, QColor(bg))
        painter.setPen(QPen(QColor(theme.color("border")), 1))
        painter.drawLine(rect.bottomLeft(), rect.bottomRight())
        span = self.group_span(group) if group else None
        if span and rect.right() + 1 >= span[1]:
            painter.drawLine(rect.topRight(), rect.bottomRight())
        if group and span:
            painter.setClipRect(rect.intersected(QRect(span[0], rect.y(), span[1] - span[0], rect.height())))
            font = QFont(self.font())
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QColor(fg))
            pad = theme.TABLE["header_pad_x"]
            x = span[0] + pad
            room = max(0, min(span[1], self.viewport().width()) - x - pad)
            painter.drawText(QRect(x, rect.y(), max(room, 1), rect.height()),
                             int(Qt.AlignLeft | Qt.AlignVCenter | Qt.TextSingleLine),
                             self.fontMetrics().elidedText(group[0], Qt.ElideRight, room) if room else "")
        painter.restore()

    def paintSection(self, painter, rect: QRect, section: int) -> None:
        if self.groups and rect.isValid():
            band = self.band_height()
            self._paint_band(painter, QRect(rect.x(), rect.y(), rect.width(), band), section)
            rect = rect.adjusted(0, band, 0, 0)
        colors = self.section_colors(section)
        if colors is None or not rect.isValid():
            super().paintSection(painter, rect, section)
            return
        from doe_gui import theme

        bg, fg = colors
        painter.save()
        painter.fillRect(rect, QColor(bg))
        painter.setPen(QPen(QColor(theme.color("border")), 1))
        painter.drawLine(rect.topRight(), rect.bottomRight())
        painter.drawLine(rect.bottomLeft(), rect.bottomRight())
        font = QFont(self.font())
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(fg))
        text = str(self.model().headerData(section, Qt.Horizontal, Qt.DisplayRole) or "")
        painter.drawText(rect.adjusted(6, 0, -6, 0), int(Qt.AlignCenter | Qt.TextSingleLine), text)
        painter.restore()


class FlowLayout(QLayout):
    """A row of controls that wraps onto more lines when the page is narrow (QA2 D6: the Analiz
    control row forced a 1098 px minimum width). Items added with ``add_right`` stay at the right
    end of the last line, as after an ``addStretch`` in a QHBoxLayout; when everything fits on
    one line the result looks like that QHBoxLayout. Items of a line are centred vertically."""

    def __init__(self, parent=None, spacing: int = 6):
        super().__init__(parent)
        self._left: list = []
        self._right: list = []
        self._spacing = spacing
        self.setContentsMargins(0, 0, 0, 0)

    # QLayout interface
    def addItem(self, item) -> None:
        self._left.append(item)

    def add_right(self, widget) -> None:
        self.addChildWidget(widget)
        from PySide6.QtWidgets import QWidgetItem

        self._right.append(QWidgetItem(widget))
        self.invalidate()

    def _items(self) -> list:
        return self._left + self._right

    def count(self) -> int:
        return len(self._items())

    def itemAt(self, i: int):
        items = self._items()
        return items[i] if 0 <= i < len(items) else None

    def takeAt(self, i: int):
        if 0 <= i < len(self._left):
            return self._left.pop(i)
        j = i - len(self._left)
        if 0 <= j < len(self._right):
            return self._right.pop(j)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._place(QRect(0, 0, width, 0), apply=False)

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._place(rect, apply=True)

    def sizeHint(self) -> QSize:
        items = [it for it in self._items() if not it.isEmpty()]
        w = sum(it.sizeHint().width() for it in items) + self._spacing * max(0, len(items) - 1)
        h = max((it.sizeHint().height() for it in items), default=0)
        m = self.contentsMargins()
        return QSize(w + m.left() + m.right(), h + m.top() + m.bottom())

    def minimumSize(self) -> QSize:
        w = max((it.minimumSize().width() for it in self._items() if not it.isEmpty()), default=0)
        h = max((it.minimumSize().height() for it in self._items() if not it.isEmpty()), default=0)
        m = self.contentsMargins()
        return QSize(w + m.left() + m.right(), h + m.top() + m.bottom())

    # layout
    def _lines(self, items: list, width: int) -> list[list]:
        lines, line, used = [], [], 0
        for it in items:
            w = it.sizeHint().width()
            if line and used + self._spacing + w > width:
                lines.append(line)
                line, used = [], 0
            used += (self._spacing if line else 0) + w
            line.append(it)
        if line:
            lines.append(line)
        return lines

    def _place(self, rect: QRect, apply: bool) -> int:
        m = self.contentsMargins()
        r = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        width = max(1, r.width())
        left = [it for it in self._left if not it.isEmpty()]
        right = [it for it in self._right if not it.isEmpty()]

        def span(items):
            return sum(it.sizeHint().width() for it in items) + self._spacing * max(0, len(items) - 1)

        left_lines = self._lines(left, width)
        right_lines = self._lines(right, width)
        rows = []   # (items aligned left, items aligned right)
        one_line = len(right_lines) == 1 and left_lines and right_lines
        if one_line and span(left_lines[-1]) + 3 * self._spacing + span(right_lines[0]) <= width:
            rows = [(ln, []) for ln in left_lines[:-1]] + [(left_lines[-1], right_lines[0])]
        else:
            rows = [(ln, []) for ln in left_lines] + [([], ln) for ln in right_lines]
        y = r.y()
        for lft, rgt in rows:
            h = max(it.sizeHint().height() for it in lft + rgt)
            if apply:
                x = r.x()
                for it in lft:
                    sh = it.sizeHint()
                    it.setGeometry(QRect(QPoint(x, y + (h - sh.height()) // 2), sh))
                    x += sh.width() + self._spacing
                x = r.x() + width - span(rgt)
                for it in rgt:
                    sh = it.sizeHint()
                    it.setGeometry(QRect(QPoint(x, y + (h - sh.height()) // 2), sh))
                    x += sh.width() + self._spacing
            y += h + self._spacing
        return max(0, y - self._spacing - r.y()) + m.top() + m.bottom()


def labelled(label: QLabel | None, widget, spacing: int = 6) -> QWidget:
    """A label and its control as one unit, so a FlowLayout never wraps between them."""
    box = QWidget()
    lay = QHBoxLayout(box)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(spacing)
    if label is not None:
        lay.addWidget(label)
    lay.addWidget(widget)
    return box


NEXT_GAP = theme.SPACE["sm"]   # px between the scroll viewport's bottom edge and the next-step bar


class PageScroll(QScrollArea):
    """Scroll area of a page. The content gets the viewport's size, or its minimum size where
    that is larger (then a scroll bar shows). Not ``widgetResizable``: with a height-for-width
    layout inside (FlowLayout), QScrollArea would size the content to its *preferred* height
    and scroll at every window size."""

    def __init__(self):
        super().__init__()
        self.setWidgetResizable(False)
        self.viewport().installEventFilter(self)

    def setWidget(self, widget) -> None:
        super().setWidget(widget)
        widget.installEventFilter(self)

    def eventFilter(self, obj, event) -> bool:
        if event.type() in (QEvent.Resize, QEvent.LayoutRequest) and (obj is self.viewport() or obj is self.widget()):
            if obj is self.widget():
                QTimer.singleShot(0, self, self.fit)   # bound to self: dropped once the page is deleted
            else:
                self.fit()
        return False

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.fit()

    def fit(self) -> None:
        w = self.widget()
        if w is None or w.layout() is None:
            return
        lay = w.layout()
        vp = self.viewport().size()
        width = max(vp.width(), lay.minimumSize().width())
        min_h = lay.minimumHeightForWidth(width) if lay.hasHeightForWidth() else lay.minimumSize().height()
        size = QSize(width, max(vp.height(), min_h))
        if w.size() != size:
            w.resize(size)


class _WrapHeight(QObject):
    def eventFilter(self, obj, event) -> bool:
        if event.type() in (QEvent.Resize, QEvent.LayoutRequest) and obj.layout() is not None:
            lay = obj.layout()
            h = lay.totalHeightForWidth(obj.width()) if lay.hasHeightForWidth() else lay.totalMinimumSize().height()
            if h > 0 and obj.minimumHeight() != h:
                obj.setMinimumHeight(h)
        return False


def keep_wrapped_height(widget: QWidget) -> QWidget:
    """Keep ``widget`` at least as tall as its word-wrapped content at its current width. A
    QSplitter or QScrollArea does not ask for height-for-width, so wrapped labels (a long
    'Hata olasılığı' line) were cut at a narrow window (QA2 D6)."""
    f = _WrapHeight(widget)
    widget.installEventFilter(f)
    widget._wrap_filter = f
    return widget


def card_frame(stage: str | None = None, title: str = "", note: str = "") -> tuple[QFrame, QVBoxLayout]:
    """A card (``card="true"``, optional workflow ``stage``) with an optional title line and caption
    under it; returns the frame and its layout for the content (2.5 card language: the same look as the
    Analiz and Proje Panosu cards, tokens only)."""
    frame = QFrame()
    frame.setProperty("card", "true")
    if stage:
        frame.setProperty("stage", stage)
    lay = QVBoxLayout(frame)
    lay.setSpacing(theme.SPACE["xs"])
    if title:
        head = QLabel(title)
        head.setObjectName("cardTitle")
        head.setTextFormat(Qt.PlainText)
        lay.addWidget(head)
    if note:
        cap = QLabel(note)
        cap.setObjectName("cardCaption")
        cap.setTextFormat(Qt.PlainText)
        cap.setWordWrap(True)
        lay.addWidget(cap)
    return frame, lay


class LatestJob:
    """Engine calls that draw a chart (the contour / surface grids) run in a ``TaskRunner`` of their
    own: off the UI thread, but without the window lock and the status-bar progress bar a full job
    brings (a combo box change must not grey the page out). Only the newest request is applied; an
    older result that arrives later is dropped (the user already asked for something else)."""

    def __init__(self, owner):
        self.runner = TaskRunner(owner)
        self._token = 0

    def submit(self, label: str, fn, on_done, on_error) -> int:
        self._token += 1
        token = self._token

        def done(result):
            if token == self._token:
                on_done(result)

        def failed(exc):
            if token == self._token:
                on_error(exc)

        return self.runner.run(label, fn, done, failed)

    def cancel_pending(self) -> None:
        """Forget the running request (its result will be dropped)."""
        self._token += 1

    @property
    def busy(self) -> bool:
        return self.runner.busy

    def wait(self, timeout_s: float = 120.0) -> bool:
        return self.runner.wait(timeout_s)


class BasePage(QWidget):
    title = ""
    hint = ""
    guided = True   # False: no "Sonraki adım" bar (a page whose own content already offers that step)

    def __init__(self, main):
        super().__init__()
        self.main = main
        self._loading = False
        # the page content sits in a scroll area: no page can force the main window wider or
        # taller than the screen (QA2 D6); at normal sizes no scroll bar shows
        shell = QVBoxLayout(self)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        self.scroll = PageScroll()
        self.scroll.setObjectName("pageScroll")
        self.scroll.setFrameShape(QFrame.NoFrame)
        shell.addWidget(self.scroll)
        self.content = QWidget()
        self.content.setObjectName("pageContent")
        self.scroll.setWidget(self.content)
        outer = QVBoxLayout(self.content)
        outer.setContentsMargins(18, 14, 18, 8)   # + the 'Sonraki adım' bar below the scroll area
        outer.setSpacing(8)
        top = QHBoxLayout()
        head = QLabel(self.title)
        head.setObjectName("pageTitle")
        head.setVisible(False)   # the shell's tab names the page; the label stays for its accent and for tests
        top.addWidget(head)
        top.addStretch(1)
        # page actions next to the title: in view at any window size and costing no height
        self.title_actions = QHBoxLayout()
        self.title_actions.setSpacing(8)
        top.addLayout(self.title_actions)
        top.addSpacing(8)
        self.help_btn = QToolButton()
        self.help_btn.setText("?")
        self.help_btn.setObjectName("helpButton")
        self.help_btn.setToolTip(tr("Bu sayfa için kısa yardım (F1)"))
        self.help_btn.setCheckable(True)
        self.help_btn.toggled.connect(self.show_help)
        self.help_btn.setVisible(False)   # one help button per screen: the band's "?" (F1) toggles this panel
        top.addWidget(self.help_btn)
        outer.addLayout(top)
        if self.hint:
            h = QLabel(self.hint)
            h.setObjectName("pageHint")
            h.setWordWrap(True)
            outer.addWidget(h)
        self.help_panel = QFrame()
        self.help_panel.setObjectName("helpPanel")
        hp = QHBoxLayout(self.help_panel)
        hp.setContentsMargins(10, 6, 6, 6)
        self.help_text = QTextBrowser()
        self.help_text.setObjectName("helpBrowser")
        self.help_text.setHtml(PAGE_HELP.get(type(self).__name__, ""))  # static text, no project data
        self.help_text.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        hp.addWidget(self.help_text, 1)
        close = QToolButton()
        close.setText("✕")
        close.setToolTip(tr("Yardımı kapat"))
        close.clicked.connect(lambda: self.help_btn.setChecked(False))
        hp.addWidget(close, 0, Qt.AlignTop)
        self.help_panel.setVisible(False)
        outer.addWidget(self.help_panel)
        self.body = QVBoxLayout()
        self.body.setSpacing(8)
        outer.addLayout(self.body, 1)

        self.next_bar = QFrame()
        self.next_bar.setObjectName("nextStep")
        nb = QHBoxLayout(self.next_bar)
        nb.setContentsMargins(12, 6, 8, 6)
        self.next_label = plain_label()
        self.next_label.setWordWrap(True)
        nb.addWidget(self.next_label, 1)
        self.next_btn = QPushButton()
        self.next_btn.setObjectName("nextButton")
        self.next_btn.setCursor(Qt.PointingHandCursor)
        self.next_btn.clicked.connect(self._go_next)
        nb.addWidget(self.next_btn)
        self._next_target: int | str | None = None
        # outside the scroll area: the next step stays in view when a low window scrolls the page. A gap
        # (NEXT_GAP, set in update_next_step) above a shown bar: content cut at the scroll fold must not read as
        # covered by the bar; an unguided page (no bar) keeps its layout.
        self._bottom = bottom = QVBoxLayout()
        bottom.setContentsMargins(18, 0, 18, 12)
        bottom.addWidget(self.next_bar)
        shell.addLayout(bottom)

    @property
    def project(self):
        return self.main.project

    def show_help(self, on: bool = True) -> None:
        self.help_panel.setVisible(on)
        if self.help_btn.isChecked() != on:
            self.help_btn.setChecked(on)
        self._fit_help()

    def _fit_help(self) -> None:
        """Height of the help text = its content, at most 40 % of the page (then it scrolls)."""
        if self.help_panel.isHidden():
            return
        self.content.layout().activate()
        doc = self.help_text.document()
        doc.setTextWidth(max(200, self.help_text.viewport().width()))
        need = int(doc.size().height()) + 2 * self.help_text.frameWidth() + 2
        self.help_text.setFixedHeight(min(need, max(80, int(self.height() * 0.4))))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit_help()

    def update_next_step(self) -> None:
        text, target, button = self.main.next_step(self)
        self.next_label.setText(tr("Sonraki adım: ") + text)
        self._next_target = target
        self.next_btn.setText(button)
        # the bar says what comes next; the step itself has one home (the sidebar, the toolbar or the page's own
        # button), so the bar does not repeat it as a second button
        self.next_btn.setVisible(False)
        self.next_bar.setVisible(self.guided)
        self._bottom.setContentsMargins(18, NEXT_GAP if self.guided else 0, 18, 12)

    def _go_next(self) -> None:
        if self._next_target == "wizard":
            self.main.open_wizard()
        elif self._next_target is not None:
            self.main.go_to(self._next_target)
        else:
            self.main.export_report_dialog()

    def on_show(self) -> None:
        """Called when the user navigates to the page (not on refresh or undo) (override)."""

    def refresh(self) -> None:
        """Rebuild the widgets from the project (override)."""
