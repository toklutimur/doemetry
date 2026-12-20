# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Small animations: fade and slide a widget in (QPropertyAnimation).

Durations and the slide distance are design tokens (``theme.MOTION``). Animations are cosmetic
and never required: with animations off every helper sets the end state at once and returns
``None``, so the widget looks exactly as if the animation had finished.

Off when any of these holds (``enabled``):
- ``set_enabled(False)`` was called (``set_enabled(None)`` returns to the automatic choice);
- the environment variable ``DOE_ANIMATIONS`` is ``0`` (or ``off``/``false``/``no``);
- the Qt platform is ``offscreen`` (tests, the frozen ``--selftest``, the screenshot script stay
  deterministic: a grab never catches a half-faded page);
- the operating system turned UI effects off (``QApplication.isEffectEnabled(Qt.UI_General)``,
  on Windows the "Show animations" setting).
"""

from __future__ import annotations

import os

from doe_gui import theme

_override: bool | None = None
_OFF = {"0", "off", "false", "no"}


def set_enabled(on: bool | None) -> None:
    """Force animations on or off; ``None``: back to the automatic choice (``enabled``)."""
    global _override
    _override = on


def enabled() -> bool:
    if _override is not None:
        return _override
    if os.environ.get("DOE_ANIMATIONS", "").strip().lower() in _OFF:
        return False
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance()
    if app is None or app.platformName() == "offscreen":
        return False
    return bool(QApplication.isEffectEnabled(Qt.UI_General))


def fade_in(widget, duration_ms: int | None = None):
    """Fade ``widget`` from transparent to opaque. Returns the running animation, or ``None``
    when animations are off. The opacity effect is removed at the end (a widget with a graphics
    effect is painted through an extra pixmap)."""
    if not enabled():
        return None
    from PySide6.QtCore import QEasingCurve, QPropertyAnimation
    from PySide6.QtWidgets import QGraphicsOpacityEffect

    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    anim = QPropertyAnimation(effect, b"opacity", widget)
    anim.setDuration(theme.MOTION["normal_ms"] if duration_ms is None else duration_ms)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.finished.connect(lambda w=widget, e=effect: _drop_effect(w, e))
    anim.start(QPropertyAnimation.DeleteWhenStopped)
    return anim


def slide_in(widget, dx: int = 0, dy: int | None = None, duration_ms: int | None = None):
    """Move ``widget`` to its current position from ``(dx, dy)`` px away (default: ``slide_px``
    from below). Only for a widget that is not managed by a layout during the slide (a layout
    would move it back). Returns the running animation, or ``None`` when animations are off."""
    if not enabled():
        return None
    from PySide6.QtCore import QEasingCurve, QPoint, QPropertyAnimation

    end = widget.pos()
    dy = theme.MOTION["slide_px"] if dy is None else dy
    anim = QPropertyAnimation(widget, b"pos", widget)
    anim.setDuration(theme.MOTION["fast_ms"] if duration_ms is None else duration_ms)
    anim.setStartValue(end + QPoint(dx, dy))
    anim.setEndValue(end)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.start(QPropertyAnimation.DeleteWhenStopped)
    return anim


def animate_value(owner, setter, end: float, duration_ms: int | None = None, start: float = 0.0):
    """Drive ``setter(value)`` from ``start`` to ``end`` (a count-up, a ring sweep). With animations
    off ``setter(end)`` runs at once and ``None`` is returned, so the end state is identical.
    The animation is a child of ``owner`` (a QObject) and stays alive until the caller stops and
    deletes it, so the caller may always call ``stop()`` on what it got back."""
    if not enabled():
        setter(end)
        return None
    from PySide6.QtCore import QEasingCurve, QVariantAnimation

    anim = QVariantAnimation(owner)
    anim.setDuration(theme.MOTION["count_ms"] if duration_ms is None else duration_ms)
    anim.setStartValue(float(start))
    anim.setEndValue(float(end))
    anim.setEasingCurve(QEasingCurve.OutCubic)
    anim.valueChanged.connect(lambda v: setter(float(v)))
    anim.finished.connect(lambda: setter(end))
    anim.start()   # kept until the owner replaces it (the caller stops it and calls deleteLater)
    return anim


def pulse(owner, setter, duration_ms: int | None = None):
    """Loop ``setter(phase)`` with phase 0..1 (the current step's halo). With animations off
    ``setter(0.0)`` runs once (a still halo) and ``None`` is returned."""
    if not enabled():
        setter(0.0)
        return None
    from PySide6.QtCore import QEasingCurve, QVariantAnimation

    anim = QVariantAnimation(owner)
    anim.setDuration(theme.MOTION["pulse_ms"] if duration_ms is None else duration_ms)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.InOutSine)
    anim.setLoopCount(-1)
    anim.valueChanged.connect(lambda v: setter(float(v)))
    anim.start()
    return anim


def _drop_effect(widget, effect=None) -> None:
    import shiboken6

    if not shiboken6.isValid(widget):
        return
    current = widget.graphicsEffect()
    if current is not None and (effect is None or current is effect):
        widget.setGraphicsEffect(None)
