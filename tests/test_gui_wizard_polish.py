# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Design wizard layout fixes (QA PR 3, item 10): the number column headers of the design list sit right
like their cells; why a design is in 'Kriter karşılanmadı' is written on screen (it was a row of dashes,
the reason only in a tooltip); a long formula in the Yanıtlar grid is not cut at 1280 x 780."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings, Qt  # noqa: E402
from PySide6.QtWidgets import QStyle, QStyleOptionViewItem  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.wizard import COLUMNS, SKIP_ROLE  # noqa: E402

FORMULA = "[CuttingSpeed]*[Feed]*[DepthOfCut]"


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


def _pump(app):
    app.processEvents()
    app.processEvents()


def _add(app, grid, name, settings=None):
    n = grid.table.rowCount() - 1
    grid.table.item(n, 0).setText(name)
    _pump(app)
    if settings:
        grid.table.item(n, 4).setText(settings)
        _pump(app)
    return n


def _to_select(app, win, factors, constraint=None):
    wiz = win.new_design()
    wiz.resize(1280, 780)
    wiz.tiles["rsm"].click()
    assert wiz.next(), win.messages
    _add(app, wiz.responses, "Y")
    assert wiz.next(), win.messages
    for name in factors:
        _add(app, wiz.factors, name, "0 – 10")
    if constraint:
        wiz.constraint_check.setChecked(True)
        _pump(app)
        for col, text in constraint:
            wiz.constraint_table.item(0, col).setText(text)
            _pump(app)
    assert wiz.next(), win.messages
    assert win.tasks.wait(60)
    _pump(app)
    return wiz


def _rows(wiz, group: int):
    top = wiz.table.topLevelItem(group)
    return [top.child(k) for k in range(top.childCount())]


def test_number_headers_are_right_aligned(app, win):
    wiz = _to_select(app, win, ["A", "B", "C"])
    head = wiz.table.headerItem()
    for j in range(len(COLUMNS)):
        right = bool(Qt.AlignmentFlag(head.textAlignment(j)) & Qt.AlignRight)
        assert right == (j >= 2), COLUMNS[j]
    cell = _rows(wiz, 0)[0]
    assert all(Qt.AlignmentFlag(cell.textAlignment(j)) & Qt.AlignRight for j in range(2, len(COLUMNS)))


def test_skipped_designs_say_why_on_screen(app, win):
    """Two factors under A + B <= 15: CCF and CCC leave the region, Box-Behnken needs three factors."""
    wiz = _to_select(app, win, ["A", "B"], constraint=((0, "1"), (1, "1"), (3, "15")))
    rows = {r.data(0, SKIP_ROLE): r for r in _rows(wiz, 2) if r.data(0, SKIP_ROLE)}
    assert set(rows) == {"ccf", "ccc", "bbd"}
    for key, row in rows.items():
        assert row.isFirstColumnSpanned()                     # the whole width for the sentence
        assert all(row.text(j) == "" for j in range(1, len(COLUMNS)))   # no row of dashes
        text = row.text(0)
        assert text.endswith(".") and len(text) > 30
        if key in ("ccf", "ccc"):
            assert "Kısıt nedeniyle uygulanamaz: bazı deneyleri kısıtların dışında" in text
        else:
            assert "Uygulanamaz: " in text and "Kısıt" not in text
        assert not wiz.table.visualItemRect(row).isEmpty()   # shown, not only a tooltip


def test_criterion_not_met_reason_is_a_visible_row(app, win):
    wiz = _to_select(app, win, ["A", "B", "C"])
    powers = sorted(c["power"] for c in wiz.candidates["candidates"])
    wiz.min_power.setValue(int(powers[-1]))
    wiz.compute_candidates()
    assert win.tasks.wait(60)
    _pump(app)
    low = [c for c in wiz.candidates["candidates"] if c["group"] == "not_met"]
    assert low
    rows = {r.data(0, Qt.UserRole): r for r in _rows(wiz, 2) if r.data(0, Qt.UserRole)}
    for c in low:
        (why,) = [rows[c["key"]].child(k) for k in range(rows[c["key"]].childCount())]
        assert why.isFirstColumnSpanned() and why.text(0).startswith("Kriter karşılanmadı: ")
        assert "güç" in why.text(0)
        assert not wiz.table.visualItemRect(why).isEmpty()
        assert not why.flags() & Qt.ItemIsSelectable


def _text_room(table, row, col):
    """(text width, room for the text) of a cell as the item delegate lays it out: more text than room is elided."""
    index = table.model().index(row, col)
    opt = QStyleOptionViewItem()
    opt.initFrom(table.viewport())
    opt.rect = table.visualRect(index)
    table.itemDelegate().initStyleOption(opt, index)
    style = table.style()
    rect = style.subElementRect(QStyle.SE_ItemViewItemText, opt, table)
    margin = style.pixelMetric(QStyle.PM_FocusFrameHMargin, None, table) + 1
    return opt.fontMetrics.horizontalAdvance(opt.text), rect.width() - 2 * margin


def test_long_formula_is_fully_visible(app, win):
    wiz = win.new_design()
    wiz.resize(1280, 780)
    wiz.show()
    wiz.tiles["rsm"].click()
    assert wiz.next(), win.messages
    _add(app, wiz.responses, "Ra")
    n = _add(app, wiz.responses, "RemovalRate")
    wiz.responses.table.item(n, 8).setText(FORMULA)      # names factors of the next step: accepted
    _pump(app)
    t = wiz.responses.table
    assert t.item(n, 8).text() == FORMULA and t.item(n, 8).toolTip() == FORMULA
    width, room = _text_room(t, n, 8)
    assert room >= width + 12, (width, room)               # air after the last bracket, not cut at any scale
    assert t.columnViewportPosition(8) + t.columnWidth(8) <= t.viewport().width()
    # an empty Formül column keeps its old width (the other grids' layout does not change)
    t.item(n, 8).setText("")
    _pump(app)
    assert t.columnWidth(8) == 160
