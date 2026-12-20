# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Decorative artwork of the "Canlı" theme (2.8): PNGs in ``doe_gui/assets``, one per role (``ROLES``,
``art_<role>.png``). Two roles are placed in the window: ``hero``, the strip behind the right side of the
start page's banner (``start_page.HeroBanner``), and ``sidebar``, the scene under the project tree
(``MainWindow.art_sidebar``). Both files are drawn by ``packaging/make_art.py`` (deterministic; a test
reproduces them). The ``ribbon`` and ``empty`` files ship too, but no widget places them. Qt only, no
colour of its own: the files carry their own colours and every size comes from ``theme.CHROME`` /
``theme.DASH`` / ``theme.SHELL``.

Art is theme-bound (``ART_SET``): only ``vivid`` has a set ("neon"), so ``studio``, ``dark`` and
``light`` look exactly as they did - ``pixmap`` returns a null pixmap there and ``ArtLabel`` hides
itself. Art is decoration: it never carries information, never reacts to a click and is dropped in a
narrow window (``DASH["reflow_w"]``), so nothing is lost when it is not drawn.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QPixmapCache
from PySide6.QtWidgets import QLabel, QSizePolicy

from doe_gui import theme
from doe_gui.resources import asset

# theme -> art set (None: the theme shows no art). The names of the files are "art_<role>.png".
ART_SET: dict[str, str | None] = {"vivid": "neon", "light": None, "dark": None, "studio": None}
ROLES = ("hero", "sidebar", "ribbon", "empty")


def enabled(theme_name: str | None = None) -> bool:
    """True when the current (or named) theme has an art set. (``theme.normalize(None)`` is the
    *default* theme, not the applied one, so an unnamed call asks ``theme.current()``.)"""
    name = theme.normalize(theme_name) if theme_name else theme.current()
    return ART_SET.get(name) is not None


def path(role: str) -> Path:
    """The file of ``role`` (``hero``, ``sidebar``, ``ribbon``, ``empty``); it may not exist."""
    return asset(f"art_{role}.png")


def pixmap(role: str, width: int, dpr: float = 1.0) -> QPixmap:
    """``role`` scaled to ``width`` logical pixels for a display with ``dpr`` device pixels per logical
    one (the pixmap carries that ratio, so Qt draws it at ``width`` and keeps the detail). A null
    pixmap when the theme has no art, the role is unknown or the file is missing - every caller must
    cope with that. Scaled pixmaps are kept in Qt's global ``QPixmapCache``."""
    if not enabled() or role not in ROLES or width <= 0:
        return QPixmap()
    key = f"doe_art:{role}:{int(width)}:{round(float(dpr), 2)}"
    cached = QPixmapCache.find(key)
    if cached is not None and not cached.isNull():
        return cached
    source = QPixmap(str(path(role)))
    if source.isNull():
        return QPixmap()
    px = source.scaledToWidth(max(1, int(round(width * dpr))), Qt.SmoothTransformation)
    px.setDevicePixelRatio(dpr)
    QPixmapCache.insert(key, px)
    return px


class ArtLabel(QLabel):
    """A decorative image that follows its box: it rescales on every resize and hides itself when the
    theme has no art, the file is missing or the room is narrower than ``DASH["reflow_w"]`` scaled by
    ``share`` (the page drops its decoration before it drops content). ``setVisible`` is never called
    from outside: ``refresh()`` decides."""

    def __init__(self, role: str, max_width: int, share: float = 1.0, parent=None):
        super().__init__(parent)
        self.role = role
        self.max_width = max_width
        self.share = share
        self.setObjectName("art")
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.setAccessibleName("")   # decoration: screen readers skip it
        self.refresh()

    def _room(self) -> int:
        """The width the label may use: its own, else the maximum (before the first layout pass)."""
        return self.width() if self.width() > 1 else self.max_width

    def refresh(self) -> None:
        """Re-read the pixmap for the current theme, width and device pixel ratio."""
        page = self.window().width() if self.window() is not None else 0
        wide = page == 0 or page >= theme.DASH["reflow_w"] * self.share
        px = pixmap(self.role, min(self._room(), self.max_width), self.devicePixelRatioF()) if wide else QPixmap()
        if px.isNull():
            self.clear()
            self.setVisible(False)
            return
        self.setPixmap(px)
        height = round(px.height() / px.devicePixelRatio())
        if self.height() != height or self.minimumHeight() != height:   # no resize loop
            self.setFixedHeight(height)
        self.setVisible(True)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.refresh()
