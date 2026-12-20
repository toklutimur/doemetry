# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The scroll fold and the pinned next-step bar (QA item 11): content cut at the bottom of a page's scroll
viewport must not read as covered by the bar, and the Analiz chart captions of the first card row stay
above the fold at the 1400 x 900 reference window."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QPoint, QRect, QSettings  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import charts, engine  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.base import NEXT_GAP  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


def settle(app, n=25):
    for _ in range(n):
        app.processEvents()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.project = engine.example_project()
    engine.simulate_example_responses(w.project)
    w.refresh_all()
    w.show()
    w.resize(1400, 900)
    yield w
    dispose(w)


def rect_in(widget, ref):
    return QRect(widget.mapTo(ref, QPoint(0, 0)), widget.size())


def viewport_rect(page, ref):
    vp = page.scroll.viewport()
    return rect_in(vp, ref)


def fitted_analysis(win, app, size):
    win.resize(*size)
    win.go_to(4)
    ap = win.page(AnalysisPage)
    ap.run_fit()
    assert win.tasks.wait(120)
    ap.wait_charts()
    settle(app, 12)
    ap.scroll.verticalScrollBar().setValue(0)
    settle(app, 4)
    return ap


@pytest.mark.parametrize("size", [(1400, 900), (1024, 700)])
def test_the_next_step_bar_keeps_a_gap_below_the_scroll_fold(win, app, size):
    ap = fitted_analysis(win, app, size)
    assert ap.next_bar.isVisibleTo(ap)
    fold = viewport_rect(ap, win).bottom()
    bar = rect_in(ap.next_bar, win)
    # whatever the page cuts at its fold ends NEXT_GAP px above the bar: nothing reads as lying under it
    assert bar.top() - fold - 1 >= NEXT_GAP, (fold, bar.top())
    for cap in ap.content.findChildren(QLabel, "cardCaption"):
        if cap.isVisibleTo(ap):
            assert not rect_in(cap, win).intersects(bar)


def test_first_row_chart_captions_are_above_the_fold_at_1400(win, app):
    ap = fitted_analysis(win, app, (1400, 900))
    assert ap.grid.columns == 2
    area = viewport_rect(ap, win)
    for card in (ap.surface_canvas.parentWidget(), ap.contour_canvas.parentWidget()):
        cap = card.findChild(QLabel, "cardCaption")
        assert cap is not None and cap.text()
        assert area.contains(rect_in(cap, win)), (rect_in(cap, win), area)
    # the chart keeps its minimum height: the caption is not bought with a clipped plot
    assert ap.surface_canvas.height() >= charts.CHART_MIN_PX


@pytest.mark.parametrize("size", [(1400, 900), (1024, 700)])
def test_start_page_tip_card_is_not_under_a_bar(win, app, size):
    win.resize(*size)
    win.go_to(0)
    sp = win.page(StartPage)
    settle(app, 8)
    assert not sp.next_bar.isVisibleTo(sp)   # the start page is not guided: no bar, so nothing covers the tip
    # an unguided page keeps its layout: no gap above a hidden bar
    assert sp._bottom.contentsMargins().top() == 0
    sp.scroll.ensureWidgetVisible(sp.tip, 0, 0)
    settle(app, 4)
    area = viewport_rect(sp, win)
    assert area.contains(rect_in(sp.tip, win)), (rect_in(sp.tip, win), area)   # the whole card can be seen
