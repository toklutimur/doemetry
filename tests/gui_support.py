# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Teardown helpers shared by the GUI tests.

Tests run without an event loop, so ``deleteLater()`` never fires on its own: every closed main
window (with its pages, charts and wizard) stayed alive until the end of the session, and every
later theme switch or style polish walked all of them. ``dispose`` deletes a window at once and
flushes the other deferred deletes (message boxes, dialogs) posted during the test.
"""

from __future__ import annotations

import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent


def flush_deletes() -> None:
    """Run the pending ``deleteLater()`` calls now."""
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)


def dispose(win) -> None:
    """Finish the window's jobs, close it without the save question and delete it now."""
    if win is None or not shiboken6.isValid(win):
        flush_deletes()
        return
    win.tasks.wait(60)
    win.discard_wizard()
    win.dirty = False
    win.close()
    shiboken6.delete(win)
    flush_deletes()


def aurora_image(win):
    """The window background a glass theme paints (``shell.paint_aurora``) at the window's size, with nothing on
    it: no panel, no widget. A test composites a panel's fill over these pixels (``theme.over``) to know what a
    translucent surface must show at a given point. None for a theme with a flat shell."""
    from PySide6.QtWidgets import QWidget

    from doe_gui import shell, theme

    spec = theme.glass(win.theme_name)
    if spec is None:
        return None
    row = win.band.brand_row
    bottom = row.mapTo(win, row.rect().bottomLeft()).y() + 1   # as MainWindow.paintEvent places the band

    class Canvas(QWidget):
        def paintEvent(self, event):   # noqa: N802 (Qt name)
            shell.paint_aurora(self, spec, bottom)

    canvas = Canvas()
    canvas.resize(win.size())
    image = canvas.grab().toImage()
    canvas.deleteLater()
    return image
