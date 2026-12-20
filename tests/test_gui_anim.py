# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The animation helper (doe_gui/anim.py): a no-op when animations are off (the default on the
offscreen platform, so tests and screenshots are deterministic), a real fade/slide when on, and
the main window fades a document window in through it."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QAbstractAnimation, QPoint, QSettings  # noqa: E402
from PySide6.QtWidgets import QGraphicsOpacityEffect, QLabel  # noqa: E402

from doe_gui import anim, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from gui_support import dispose  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture(autouse=True)
def automatic():
    anim.set_enabled(None)
    yield
    anim.set_enabled(None)


def test_off_by_default_offscreen_and_with_the_switch(app, monkeypatch):
    assert app.platformName() == "offscreen"
    assert not anim.enabled()
    anim.set_enabled(True)
    assert anim.enabled()
    monkeypatch.setenv("DOE_ANIMATIONS", "0")
    assert anim.enabled()            # an explicit set_enabled wins over the environment
    anim.set_enabled(None)
    assert not anim.enabled()
    anim.set_enabled(False)
    assert not anim.enabled()


def test_disabled_helpers_are_no_ops(app):
    anim.set_enabled(False)
    w = QLabel("x")
    w.move(10, 20)
    w.show()
    try:
        assert anim.fade_in(w) is None and w.graphicsEffect() is None
        assert anim.slide_in(w) is None and w.pos() == QPoint(10, 20)
    finally:
        w.close()
        w.deleteLater()


def test_enabled_fade_runs_from_transparent_and_cleans_up(app):
    anim.set_enabled(True)
    w = QLabel("x")
    w.show()
    try:
        a = anim.fade_in(w)
        assert a is not None and a.state() == QAbstractAnimation.Running
        assert a.duration() == theme.MOTION["normal_ms"]
        assert (a.startValue(), a.endValue()) == (0.0, 1.0)
        effect = w.graphicsEffect()
        assert isinstance(effect, QGraphicsOpacityEffect) and effect.opacity() < 1.0
        a.setCurrentTime(a.duration())   # jump to the end: finished, the effect is dropped
        app.processEvents()
        assert w.graphicsEffect() is None
    finally:
        w.close()
        w.deleteLater()


def test_enabled_slide_moves_back_to_its_place(app):
    anim.set_enabled(True)
    w = QLabel("x")
    w.move(30, 40)
    w.show()
    try:
        a = anim.slide_in(w)
        assert a is not None and a.duration() == theme.MOTION["fast_ms"]
        assert a.startValue() == QPoint(30, 40 + theme.MOTION["slide_px"]) and a.endValue() == QPoint(30, 40)
        a.setCurrentTime(a.duration())
        app.processEvents()
        assert w.pos() == QPoint(30, 40)
    finally:
        w.close()
        w.deleteLater()


def test_changing_the_page_fades_it_in_only_when_enabled(app, tmp_path):
    from doe_gui.mainwindow import NOTES, FACTORS

    w = MainWindow(settings=QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat), interactive=False)
    try:
        w.show()
        w.go_to(NOTES)
        assert w.pages[NOTES].graphicsEffect() is None   # off: nothing attached, page fully drawn
        anim.set_enabled(True)
        w.go_to(NOTES)   # the page already shown: nothing changes on screen, so no fade
        assert w.pages[NOTES].graphicsEffect() is None
        w.go_to(FACTORS)   # another page takes the panel: it fades in
        assert isinstance(w.pages[FACTORS].graphicsEffect(), QGraphicsOpacityEffect)
        assert w.stack.currentWidget() is w.pages[FACTORS]
    finally:
        anim.set_enabled(False)
        dispose(w)
