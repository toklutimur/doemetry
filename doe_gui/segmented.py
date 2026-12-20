# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Segmented sub-tabs: a row of joined buttons over a stack of pages (Analiz, 2.4).

Qt only. Colours and shape are the stylesheet's (``QPushButton#segment``, tile tokens); the pages
sit in a ``QStackedWidget`` whose hidden pages do not count for the size (a tall chart grid on
one tab must not make the ANOVA table's tab as tall).
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QPushButton, QSizePolicy, QStackedWidget,
                               QVBoxLayout, QWidget)

from doe_gui import theme


class SegmentedTabs(QWidget):
    currentChanged = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(theme.SPACE["sm"])
        self.bar = QFrame()
        self.bar.setObjectName("segmentBar")
        self._bar_lay = QHBoxLayout(self.bar)
        self._bar_lay.setContentsMargins(0, 0, 0, 0)
        self._bar_lay.setSpacing(0)
        self._bar_lay.addStretch(1)
        lay.addWidget(self.bar)
        self.stack = QStackedWidget()
        lay.addWidget(self.stack, 1)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: list[QPushButton] = []
        self._group.idClicked.connect(self.setCurrentIndex)

    def addTab(self, page: QWidget, text: str, tip: str = "") -> int:
        index = self.stack.addWidget(page)
        button = QPushButton(text)
        button.setObjectName("segment")
        button.setCheckable(True)
        button.setToolTip(tip)
        # the checked segment is drawn in the style sheet's semi-bold: reserve that width, or the selected
        # text is cut at its last letter (the size hint is measured with the regular weight)
        bold = QFont(button.font())
        bold.setWeight(QFont.DemiBold)
        button.setMinimumWidth(QFontMetrics(bold).horizontalAdvance(text) + 2 * theme.SPACE["md"] + theme.SPACE["sm"])
        self._group.addButton(button, index)
        self._bar_lay.insertWidget(len(self._buttons), button)
        self._buttons.append(button)
        for i, b in enumerate(self._buttons):   # joined buttons: only the outer corners are round
            b.setProperty("edge", "first" if i == 0 else "last" if i == len(self._buttons) - 1 else "mid")
            b.style().unpolish(b)
            b.style().polish(b)
        if index == 0:
            button.setChecked(True)
        self._sync()
        return index

    def count(self) -> int:
        return self.stack.count()

    def widget(self, index: int) -> QWidget:
        return self.stack.widget(index)

    def tab_text(self, index: int) -> str:
        return self._buttons[index].text()

    def currentIndex(self) -> int:
        return self.stack.currentIndex()

    def setCurrentIndex(self, index: int) -> None:
        if not 0 <= index < self.stack.count():
            return
        changed = index != self.stack.currentIndex()
        self.stack.setCurrentIndex(index)
        self._buttons[index].setChecked(True)
        self._sync()
        if changed:
            self.currentChanged.emit(index)

    def _sync(self) -> None:
        """Only the current page asks for room: the others are ``Ignored`` in the size policy."""
        for i in range(self.stack.count()):
            page = self.stack.widget(i)
            policy = QSizePolicy.Preferred if i == self.stack.currentIndex() else QSizePolicy.Ignored
            page.setSizePolicy(policy, policy)
        self.stack.updateGeometry()
