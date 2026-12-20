# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Widgets and state of the start page's dashboard (Proje Panosu, 2.3, rebuilt in 2.8): the design
cards and a wrapping grid. Qt only: the start screen must
not import numpy, scipy or the engine (start-up test), so nothing here computes a design or a fit;
the state is read from what the project and the main window already hold.

Painted widgets take every colour from ``theme`` tokens and every size from ``theme.DASH``.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QSizePolicy, QWidget

from doe_gui import icons, theme
from doe_gui.texts import DASH_CARD_SELECTED

CARD_TYPES = ("full_factorial", "box_behnken", "ccd")
# design settings laid over the project's own by a design card: only type, model and variant, so every
# other design key survives (our choice); the wizard's choices for the same
# designs; a full factorial's interaction model is our choice: every two-factor interaction estimable)
CARD_SETTINGS = {"full_factorial": {"type": "full_factorial", "model": "interaction"},
                 "box_behnken": {"type": "box_behnken", "model": "quadratic"},
                 "ccd": {"type": "ccd", "variant": "ccf", "model": "quadratic"}}
CARD_ICONS = {"full_factorial": "screening", "box_behnken": "characterization", "ccd": "rsm"}


def selected_design(project) -> str | None:
    """The design card that matches the project's design: only a generated design counts (the
    default settings of an empty project, an imported worksheet and a design without a card select nothing)."""
    if not project.worksheet or project.design.get("imported"):
        return None
    t = project.design.get("type")
    return t if t in CARD_TYPES else None


# --- widgets ------------------------------------------------------------------------------
class DesignCard(QFrame):
    """A design choice: icon, title and a line of text; hover and selected looks come from the
    stylesheet (``QFrame#designCard``). Click, Enter or Space emits ``chosen(key)``. ``compact`` is the
    template gallery's tile: no body line (it moves to the tooltip), so the card fits a narrow column."""

    chosen = Signal(str)

    def __init__(self, key: str, title: str, body: str, tip: str, parent=None, compact: bool = False):
        super().__init__(parent)
        self.key = key
        self.compact = compact
        self.setObjectName("designCard")
        self.setProperty("selected", False)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(f"{body}\n\n{tip}" if compact else tip)
        self.setAccessibleName(title)
        self.setMinimumWidth(theme.DASH["template_min_w"] if compact else theme.DASH["card_min_w"])
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        lay = QGridLayout(self)
        lay.setContentsMargins(theme.SPACE["md"], theme.SPACE["sm"] + theme.SPACE["xs"], theme.SPACE["md"],
                               theme.SPACE["sm"] + theme.SPACE["xs"])
        lay.setHorizontalSpacing(theme.SPACE["sm"] + theme.SPACE["xs"])
        lay.setVerticalSpacing(theme.SPACE["xs"])
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(theme.DASH["card_icon"], theme.DASH["card_icon"])
        self.icon_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        lay.addWidget(self.icon_label, 0, 0, 2, 1, Qt.AlignTop)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("designTitle")
        self.title_label.setTextFormat(Qt.PlainText)
        self.title_label.setWordWrap(True)
        lay.addWidget(self.title_label, 0, 1)
        self.chip = QLabel(f"✓ {DASH_CARD_SELECTED}")
        self.chip.setObjectName("designChip")
        self.chip.setTextFormat(Qt.PlainText)
        self.chip.setVisible(False)
        lay.addWidget(self.chip, 0, 2, Qt.AlignRight | Qt.AlignTop)
        self.body_label = QLabel(body)
        self.body_label.setObjectName("designBody")
        self.body_label.setTextFormat(Qt.PlainText)
        self.body_label.setWordWrap(True)
        lay.addWidget(self.body_label, 1, 1, 1, 2)
        lay.setColumnStretch(1, 1)
        if compact:
            # a gallery tile: the icon over the centred title, the "selected" chip under it; the sentence
            # moves to the tooltip, so four templates fit one row of a narrow column
            self.body_label.setVisible(False)
            for w in (self.icon_label, self.title_label, self.chip, self.body_label):
                lay.removeWidget(w)
            lay.setColumnStretch(1, 0)
            lay.setColumnStretch(0, 1)
            lay.setRowStretch(0, 1)
            lay.addWidget(self.icon_label, 1, 0, Qt.AlignHCenter)
            self.title_label.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
            lay.addWidget(self.title_label, 2, 0)
            lay.addWidget(self.chip, 3, 0, Qt.AlignHCenter)
            lay.setRowStretch(4, 1)
            self.setMinimumHeight(theme.DASH["template_h"])
        for lab in (self.title_label, self.body_label, self.chip):
            lab.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.restyle()

    @property
    def selected(self) -> bool:
        return bool(self.property("selected"))

    def set_selected(self, on: bool) -> None:
        if on == self.selected:
            return
        self.setProperty("selected", bool(on))
        self.chip.setVisible(bool(on))
        for w in (self, *self.findChildren(QLabel)):   # the descendant rules follow the property
            w.style().unpolish(w)
            w.style().polish(w)
        self.restyle()

    def restyle(self) -> None:
        colour = theme.color("tile_sel_fg") if self.selected else theme.icon_color(CARD_ICONS[self.key])
        size = theme.DASH["card_icon"]
        self.icon_label.setPixmap(icons.pixmap(CARD_ICONS[self.key], colour, size))

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.chosen.emit(self.key)

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.chosen.emit(self.key)
        else:
            super().keyPressEvent(event)


class ReflowGrid(QWidget):
    """Equal-width cells that change their column count with the width (a column change instead of
    a clipped row): as many columns as fit ``min_width``, at most one per widget."""

    def __init__(self, min_width: int, parent=None):
        super().__init__(parent)
        self.min_width = min_width
        self._items: list[QWidget] = []
        self._cols = 0
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(theme.SPACE["sm"] + theme.SPACE["xs"])

    def add(self, widget: QWidget) -> None:
        self._items.append(widget)
        widget.setParent(self)
        self._place(max(self._cols, 1) if self._cols else self._fit(self.width()))

    @property
    def columns(self) -> int:
        return self._cols

    def _fit(self, width: int) -> int:
        gap = self._grid.horizontalSpacing()
        return max(1, min(len(self._items) or 1, (width + gap) // (self.min_width + gap)))

    def _place(self, cols: int) -> None:
        for w in self._items:
            self._grid.removeWidget(w)
        for i, w in enumerate(self._items):
            self._grid.addWidget(w, i // cols, i % cols)
        for c in range(max(cols, self._cols)):
            self._grid.setColumnStretch(c, 1 if c < cols else 0)
        self._cols = cols

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        cols = self._fit(event.size().width())
        if cols != self._cols:
            self._place(cols)

    def minimumSizeHint(self) -> QSize:
        return QSize(self.min_width, super().minimumSizeHint().height())
