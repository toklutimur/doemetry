# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Desirability gauge: a semicircle with a needle (Analiz, 2.4).

Qt only (no numpy, no engine): it shows a number the engine returned (``desirability_01``, 0..1)
and computes nothing. The needle moves through ``anim.animate_value`` (a no-op that sets the end
value at once when animations are off), colours and sizes are tokens (``theme.THEMES``,
``theme.GAUGE``) read at paint time, so a theme switch needs only a repaint.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from doe_gui import anim, theme
from doe_gui.texts import GAUGE_TIP

NO_VALUE = "–"   # the empty state's text (the same dash as charts.NO_VALUE; this module stays Qt-only)


class Gauge(QWidget):
    def __init__(self, parent=None, compact: bool = False, strip: bool = False):
        """``compact``: the smaller gauge (``theme.GAUGE`` ``compact_*``). ``strip`` (implies compact): the
        one-line version beside the Analiz selectors, an arc with the number to its right (``strip_*``), no
        taller than the selector strip so a chart stays above the fold at 1024x700."""
        super().__init__(parent)
        self.strip = strip
        compact = compact or strip
        self.compact = compact
        self.setObjectName("gauge")
        self._target = 0.0    # the value the gauge stands for (the engine's number)
        self._empty = True    # no value yet (no optimum): a dash and no needle, never a real-looking 0.00
        self._shown = 0.0     # where the needle is now (differs from the target while it moves)
        self._anim = None
        self.setMinimumSize(self._size("w"), self._size("h"))
        self.setSizePolicy(QSizePolicy.Preferred if compact else QSizePolicy.Expanding,
                           QSizePolicy.Fixed if compact else QSizePolicy.Preferred)

    def _size(self, axis: str) -> int:
        return theme.GAUGE[("strip_" if self.strip else "compact_" if self.compact else "min_") + axis]

    def _metrics(self) -> tuple[int, int]:
        """(arc thickness, padding) in px for the current size class."""
        g = theme.GAUGE
        if self.strip:
            return g["strip_stroke"], g["strip_pad"]
        return (g["compact_stroke"], g["compact_pad"]) if self.compact else (g["stroke"], g["pad"])

    def value(self) -> float:
        return self._target

    def shown_value(self) -> float:
        return self._shown

    def has_value(self) -> bool:
        """False while the gauge shows its empty state (``set_value(None)`` or a non-finite number)."""
        return not self._empty

    def text(self) -> str:
        """The number the gauge prints: two decimals, or ``NO_VALUE`` in the empty state."""
        return NO_VALUE if self._empty else f"{self._target:.2f}"

    def set_value(self, value: float | None) -> None:
        """Move the needle to ``value`` (0..1; clamped for drawing, the stored value is exact). None or a
        non-finite number is the empty state: no needle, no arc fill, a dash instead of the number."""
        if self._anim is not None:
            self._anim.stop()
            self._anim.deleteLater()
            self._anim = None
        self._empty = value is None or not math.isfinite(float(value))
        value = 0.0 if self._empty else float(value)
        start = self._shown
        self._target = value
        self.setToolTip(GAUGE_TIP.format(self.text()))
        self.setAccessibleName(self.toolTip())
        self._anim = anim.animate_value(self, self._set_shown, value, start=start)
        if self._anim is None:
            self._set_shown(value)

    def _set_shown(self, v: float) -> None:
        self._shown = float(v)
        self.update()

    def sizeHint(self) -> QSize:
        w = self._size("w")
        return QSize(w if self.compact else w + w // 2, self._size("h"))

    def arc_color(self, v: float) -> str:
        """Token colour of the arc at ``v``: low / middle / high third (``theme.GAUGE``)."""
        g = theme.GAUGE
        return theme.color("error" if v < g["warn_below"] else "green" if v >= g["good_from"] else "yellow")

    def paintEvent(self, _event) -> None:
        g = dict(theme.GAUGE)
        g["stroke"], g["pad"] = self._metrics()
        v = min(max(self._shown, 0.0), 1.0)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        if self.strip:
            self._paint_strip(p, g, v, w, h)
            p.end()
            return
        pad = g["pad"] + g["stroke"] // 2
        side = max(20, min(w - 2 * pad, 2 * (h - 2 * pad)))
        rect = QRectF((w - side) / 2, pad + g["stroke"] / 2 + max(0.0, (h - pad * 2 - side / 2) / 2), side, side)
        c = rect.center()
        # track, then the filled part (a 16th of a degree is Qt's arc unit; 0 is 3 o'clock, 180 deg the left end)
        pen = QPen(QColor(theme.color("tile_border")), g["stroke"])
        pen.setCapStyle(Qt.FlatCap)
        p.setPen(pen)
        p.drawArc(rect, 0, 180 * 16)
        if v > 0:
            pen = QPen(QColor(self.arc_color(v)), g["stroke"])
            pen.setCapStyle(Qt.FlatCap)
            p.setPen(pen)
            p.drawArc(rect, 180 * 16, -round(v * 180 * 16))
        # needle: from the hub to the inner edge of the arc
        ang = math.pi * (1.0 - v)
        length = side / 2 - g["stroke"] * 1.3
        tip = QPointF(c.x() + length * math.cos(ang), c.y() - length * math.sin(ang))
        ink = QColor(theme.color("fg_strong"))
        p.setPen(QPen(ink, g["needle"], Qt.SolidLine, Qt.RoundCap))
        if not self._empty:
            p.drawLine(c, tip)
        p.setBrush(ink)
        p.drawEllipse(c, g["hub"], g["hub"])
        font = QFont(self.font())
        font.setPointSizeF(theme.TYPE_PT["title" if self.compact else "display"])
        font.setBold(True)
        p.setFont(font)
        p.setPen(QColor(theme.color("fg_strong")))
        gap = g["compact_value_gap"] if self.compact else 0   # keeps the number clear of the hub dot
        p.drawText(QRectF(c.x() - side / 4, c.y() - side * 0.30 - gap, side / 2, side * 0.18), Qt.AlignCenter,
                   self.text())
        font.setPointSizeF(theme.TYPE_PT["caption"])
        font.setBold(False)
        p.setFont(font)
        p.setPen(QColor(theme.color("muted")))
        below = QRectF(0, c.y() + g["hub"] + 2, w, self.fontMetrics().height() + 2)
        p.drawText(QRectF(rect.left() - g["stroke"], below.top(), 3 * g["stroke"], below.height()), Qt.AlignCenter, "0")
        p.drawText(QRectF(rect.right() - 2 * g["stroke"], below.top(), 3 * g["stroke"], below.height()),
                   Qt.AlignCenter, "1")
        p.end()

    def _paint_strip(self, p: QPainter, g: dict, v: float, w: int, h: int) -> None:
        """One-line gauge: the arc on the left (radius from the height), the number on its right."""
        stroke, pad = g["stroke"], g["pad"]
        side = max(20, 2 * (h - 2 * pad - stroke))
        rect = QRectF(pad + stroke / 2, pad + stroke / 2, side, side)
        c = rect.center()
        pen = QPen(QColor(theme.color("tile_border")), stroke)
        pen.setCapStyle(Qt.FlatCap)
        p.setPen(pen)
        p.drawArc(rect, 0, 180 * 16)
        if v > 0:
            pen = QPen(QColor(self.arc_color(v)), stroke)
            pen.setCapStyle(Qt.FlatCap)
            p.setPen(pen)
            p.drawArc(rect, 180 * 16, -round(v * 180 * 16))
        ang = math.pi * (1.0 - v)
        length = side / 2 - stroke * 1.3
        tip = QPointF(c.x() + length * math.cos(ang), c.y() - length * math.sin(ang))
        ink = QColor(theme.color("fg_strong"))
        p.setPen(QPen(ink, g["needle"], Qt.SolidLine, Qt.RoundCap))
        if not self._empty:
            p.drawLine(c, tip)
        p.setBrush(ink)
        hub = g["strip_hub"]
        p.drawEllipse(c, hub, hub)
        font = QFont(self.font())
        font.setPointSizeF(theme.TYPE_PT["title"])
        font.setBold(True)
        p.setFont(font)
        p.setPen(QColor(theme.color("fg_strong")))
        left = rect.right() + stroke + pad
        p.drawText(QRectF(left, 0, max(0.0, w - left), h), Qt.AlignVCenter | Qt.AlignLeft, self.text())
