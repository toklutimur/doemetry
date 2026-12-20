# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Experiment Sheet (Phase 2): summary chips and progress, the four views, search / filter / columns, the grouped
header, the run-type pill and status dot, opt-in coded columns, the heatmap steps, the statistics view and the one
analysis panel. Every number shown is compared with the engine (``sheet_summary``, ``coded_columns``,
``worksheet_stats``, ``row_status``); the editing paths are checked against a filtered row list."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

import math  # noqa: E402

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtGui import QGuiApplication, QStandardItemModel  # noqa: E402
from PySide6.QtWidgets import QComboBox, QWidget  # noqa: E402

from gui_support import dispose  # noqa: E402
from doe_gui import engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.pages import worksheet_page as wsp  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.base import ColoredHeader  # noqa: E402
from doe_gui.pages.worksheet_page import WorksheetPage  # noqa: E402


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
    w.go_to(3)
    yield w
    dispose(w)


def sheet(win, app) -> WorksheetPage:
    ws = win.page(WorksheetPage)
    settle(app, 8)
    return ws


def two_gaps(win, ws):
    """One pending run (nothing measured), one partial (Yield only), the others complete: 15 / 1 / 1 of 17."""
    rows = sorted(win.project.worksheet, key=lambda r: r["std_order"])
    rows[2]["Impurity (%)" if "Impurity (%)" in rows[2] else "Impurity"] = None
    names = win.project.response_names
    for n in names:
        rows[5][n] = None
    rows[2][names[1]] = None
    win.mark_dirty()
    ws.refresh()
    return rows


# --- row status (engine) --------------------------------------------------------------------------
def test_row_status_matches_the_summary_classification():
    names = ["A", "B"]
    cases = {"completed": {"A": 1.0, "B": 0.0}, "partial": {"A": 1.0, "B": None}, "pending": {"A": None}}
    for status, row in cases.items():
        assert engine.row_status(row, names) == status
        one = engine.sheet_summary([row], names)
        assert one[status] == 1 and one["total"] == 1
    assert engine.row_status({"A": 1.0}, []) == "pending"   # no responses: pending, as sheet_summary counts
    assert engine.sheet_summary([{"A": 1.0}], [])["pending"] == 1


# --- summary chips and the labelled progress ------------------------------------------------------
def test_chips_and_progress_equal_the_engine_summary(win, app):
    ws = sheet(win, app)
    two_gaps(win, ws)
    p = win.project
    sm = engine.sheet_summary(p.worksheet, p.response_names)
    assert (sm["completed"], sm["partial"], sm["pending"], sm["total"]) == (15, 1, 1, 17)
    for key in ("total", "completed", "partial", "pending"):
        assert ws.chip_values[key].text() == str(sm[key])
    assert ws.chip_values["factors"].text() == str(len(p.factors))
    assert ws.chip_values["responses"].text() == str(len(p.responses))
    assert ws.chip_values["design"].text() == wsp.design_label(p.design)
    assert ws.progress.value() == round(15 / 17 * wsp.PROGRESS_STEPS)
    assert ws.progress_label.text() == "15 / 17 (%88.2)"
    assert ws.progress_caption.text() and not ws.progress.isTextVisible()


def test_summary_follows_an_edit_without_a_refresh(win, app):
    ws = sheet(win, app)
    two_gaps(win, ws)
    j = ws.columns.index(win.project.response_names[0])
    r = next(i for i, row in enumerate(ws.rows) if engine.row_status(row, win.project.response_names) == "pending")
    ws.table.item(r, j).setText("55")
    assert ws.chip_values["pending"].text() == "0" and ws.chip_values["partial"].text() == "2"
    assert ws.progress_label.text().startswith("15 / 17")


def test_empty_sheet_summary_is_zero_and_the_design_chip_is_a_dash(win, app):
    win.project.worksheet = []
    win.refresh_all()
    ws = sheet(win, app)
    assert ws.chip_values["total"].text() == "0" and ws.chip_values["design"].text() == "-"
    assert ws.progress.value() == 0 and ws.progress_label.text() == "0 / 0 (%0)"


# --- badge and status ------------------------------------------------------------------------------
def test_run_type_pill_and_status_dot_are_derived_not_stored(win, app):
    ws = sheet(win, app)
    two_gaps(win, ws)
    before = win.project.to_dict()
    kinds = {}
    for r, row in enumerate(ws.rows):
        kinds.setdefault(row["run_type"], []).append(r)
        assert ws.table.item(r, 0).toolTip().endswith(wsp.run_type_label(row["run_type"]))
        status = engine.row_status(row, win.project.response_names)
        assert ws.model.status_of(r) == status
        assert wsp.STATUS_LABELS[status] in ws.table.item(r, 1).toolTip()
    assert {k: len(v) for k, v in kinds.items()} == {"factorial": 8, "axial": 6, "centre": 3}
    assert wsp.run_code("factorial") == wsp.run_type_label("factorial")[:3]
    assert ws.model.pill_color("factorial") != ws.model.pill_color("axial")
    assert ws.model.dot_colors["completed"] != ws.model.dot_colors["pending"]
    assert ws.model.pill_color("no-such-type") == ws.model.pill_colors[""]
    assert ws.table.grab().width() > 0   # the delegates paint without error
    assert win.project.to_dict() == before   # nothing stored per row, nothing changed
    assert ws.columns[:4] == ["std_order", "exp_name", "run_order", "include"]   # no new model column


def test_pill_and_dot_colours_come_from_the_tokens_in_every_theme(win, app):
    for name in theme.NAMES:
        win.set_theme_choice(name)
        ws = sheet(win, app)
        t = theme.tokens(name)
        assert ws.model.pill_text.name() == t["badge_fg"]
        assert ws.model.dot_colors["completed"].name() == t[theme.STATUS_TONE["completed"]]
        assert ws.model.pill_color("axial").name() == t[theme.RUN_TYPE_ACCENT["axial"]]


# --- the four views ----------------------------------------------------------------------------------
def test_view_modes_change_the_content(win, app):
    ws = sheet(win, app)
    assert ws.mode == "table" and ws.view_tabs.count() == 4
    std = [r["std_order"] for r in ws.rows]
    assert std == sorted(std)
    y = ws.columns.index(win.project.response_names[0])
    plain = ws.table.item(0, y).background().color().name()
    ws.set_view_mode("heat")
    assert ws.heat_on and ws.legend.isVisibleTo(ws)
    assert ws.table.item(0, y).background().color().name() != plain or ws.table.item(1, y).background().color().name() != plain
    ws.set_view_mode("order")
    run = [r["run_order"] for r in ws.rows]
    assert run == sorted(run) and [r["std_order"] for r in ws.rows] != std and not ws.legend.isVisibleTo(ws)
    ws.set_view_mode("stats")
    assert ws.stats_table.isVisibleTo(ws) and not ws.table.isVisibleTo(ws)
    ws.set_view_mode("table")
    assert ws.table.isVisibleTo(ws) and not ws.stats_table.isVisibleTo(ws)


# --- heatmap -----------------------------------------------------------------------------------------
def test_heat_step_known_values():
    assert [theme.heat_step(v, 0, 10) for v in (0, 1.99, 2, 5, 8, 9.99, 10)] == [0, 0, 1, 2, 4, 4, 4]
    assert theme.heat_step(-3, 0, 10) == 0 and theme.heat_step(99, 0, 10) == theme.HEAT_STEPS - 1
    assert theme.heat_step(5, 5, 5) is None and theme.heat_step(5, None, 5) is None


def test_heat_bounds_are_the_engine_min_and_max_and_the_extremes_take_the_end_steps(win, app):
    ws = sheet(win, app)
    p = win.project
    ws.set_view_mode("heat")
    stats = {s["name"]: s for s in engine.worksheet_stats(p)}
    for name, (lo, hi) in ws.model.heat_bounds.items():
        assert (lo, hi) == (stats[name]["min"], stats[name]["max"])
    name = p.response_names[0]
    lo, hi = ws.model.heat_bounds[name]
    j = ws.columns.index(name)
    for r, row in enumerate(ws.rows):
        v = row.get(name)
        if v is None or not wsp.included(row):
            continue
        bg = ws.table.item(r, j).background().color().name()
        step = theme.heat_step(v, lo, hi)
        assert bg == theme.heat_colors(step)[0]
        assert ws.table.item(r, j).foreground().color().name() == theme.heat_colors(step)[1]
        if v == lo:
            assert step == 0
        if v == hi:
            assert step == theme.HEAT_STEPS - 1


def test_excluded_cells_stay_grey_in_the_heatmap(win, app):
    ws = sheet(win, app)
    ws.set_included(0, False)
    ws.set_view_mode("heat")
    j = ws.columns.index(win.project.response_names[0])
    grey = ws.model._brushes[0].color().name()
    assert ws.table.item(0, j).background().color().name() == grey


def test_an_edit_in_the_heatmap_moves_the_bounds_without_a_model_reset(win, app):
    ws = sheet(win, app)
    ws.set_view_mode("heat")
    name = win.project.response_names[0]
    j = ws.columns.index(name)
    hi = ws.model.heat_bounds[name][1]
    resets, changed = [], []
    ws.model.modelReset.connect(lambda: resets.append(1))
    ws.model.dataChanged.connect(lambda *a: changed.append(a))
    ws.table.item(0, j).setText(str(hi + 100))
    assert ws.model.heat_bounds[name][1] == hi + 100
    assert changed and not resets


# --- statistics view -----------------------------------------------------------------------------------
def test_statistics_view_equals_the_engine(win, app):
    ws = sheet(win, app)
    two_gaps(win, ws)
    ws.set_view_mode("stats")
    want = engine.worksheet_stats(win.project)
    assert ws.stats_model.rowCount() == len(want) == len(win.project.response_names)
    for r, st in enumerate(want):
        for c, key in enumerate(wsp.STATS_KEYS):
            shown = ws.stats_model.text(r, c)
            v = st[key]
            assert shown == (v if isinstance(v, str) else wsp.fmt(v, 4)), (r, key)
    assert ws.stats_model.text(0, 1) == str(want[0]["n"])


# --- coded columns --------------------------------------------------------------------------------------
def test_coded_columns_are_opt_in_read_only_and_equal_the_engine(win, app):
    ws = sheet(win, app)
    p = win.project
    assert not ws.coded_on and not any(wsp.is_coded(c) for c in ws.columns)
    ws.set_coded(True)
    want = engine.coded_columns(p, ws.rows)
    f0 = p.factor_names[0]
    j = ws.columns.index(wsp.CODED_PREFIX + f0)
    assert ws.columns[j - 1] == f0   # a sibling right after its factor
    for r in range(len(ws.rows)):
        assert ws.table.item(r, j).text() == wsp.fmt(want[r][f0], 4)
    # the natural value is not the coded one (Temperature 40..80 -> -1..+1)
    assert ws.table.item(0, j).text() != ws.table.item(0, j - 1).text()
    assert ws.table.item(0, j).text() == "-1"
    flags = ws.table.item(0, j).flags()
    assert not flags & wsp.Qt.ItemIsEditable
    assert ws.table.item(0, j).background().color().name() == ws.model._derived_brushes[0].color().name()
    # typing, pasting and Delete leave it alone
    before = p.to_dict()
    ws.table.item(0, j).setText("0.5")
    assert p.to_dict() == before
    ws.table.setCurrentCell(0, j)
    QGuiApplication.clipboard().setText("1")
    ws.paste()
    ws.table.selectionModel().select(ws.model.index(0, j), ws.table.selectionModel().SelectionFlag.Select)
    ws.clear_selected()
    assert p.to_dict() == before
    # copy gives the coded value
    assert ws.copy_text(0, j) == "-1"


def test_coded_value_follows_a_factor_edit(win, app):
    ws = sheet(win, app)
    ws.set_coded(True)
    f0 = win.project.factor_names[0]
    j = ws.columns.index(f0)
    ws.table.item(0, j).setText("60")   # the centre of 40 .. 80
    assert ws.table.item(0, j + 1).text() == "0"
    ws.table.item(0, j).setText("")   # a blank factor cell: a blank coded cell, no exception
    assert ws.table.item(0, j + 1).text() == ""


def test_columns_can_be_hidden_and_the_layout_key_follows(win, app):
    ws = sheet(win, app)
    key0 = ws._layout_key
    ws.set_column_hidden("run_order", True)
    assert ws.table.isColumnHidden(ws.columns.index("run_order")) and ws._layout_key != key0
    ws.set_column_hidden("run_order", False)
    assert not ws.table.isColumnHidden(ws.columns.index("run_order"))
    k1 = ws._layout_key
    ws.set_coded(True)
    assert ws._layout_key != k1


# --- filter and search ----------------------------------------------------------------------------------
def test_select_rows_known_results():
    rows = [{"std_order": i, "run_order": i, "exp_name": f"N{i}", "run_type": t, "include": inc, "Y": y}
            for i, (t, inc, y) in enumerate([("factorial", True, 1.0), ("factorial", False, None),
                                             ("axial", True, 3.0), ("centre", True, None)], 1)]
    pick = lambda **kw: [r["exp_name"] for r in wsp.select_rows(rows, ["Y"], ["exp_name", "Y"], (), **kw)]  # noqa: E731
    assert pick() == ["N1", "N2", "N3", "N4"]
    assert pick(search="n3") == ["N3"]
    assert pick(search="3.0") == [] and pick(search="3") == ["N3"]
    assert pick(types={"factorial"}) == ["N1", "N2"]
    assert pick(types={"factorial", "axial"}, include=True) == ["N1", "N3"]
    assert pick(statuses={"pending"}) == ["N2", "N4"]
    assert pick(statuses={"completed"}, types={"axial"}) == ["N3"]
    assert pick(include=False) == ["N2"]
    assert pick(search="zzz") == []
    assert pick(search="  ") == ["N1", "N2", "N3", "N4"]
    assert pick(search="faktöriyel") == ["N1", "N2"]   # the run-type word is searched too


def test_search_and_filter_rebuild_the_rows(win, app):
    ws = sheet(win, app)
    p = win.project
    assert len(ws.rows) == 17
    ws.set_search("n1")
    assert sorted(r["exp_name"] for r in ws.rows) == sorted(["N1"] + [f"N1{i}" for i in range(0, 8)])
    assert ws.model.rowCount() == 9 and "9 / 17" in ws.counts_label.text()
    ws.set_search("")
    assert len(ws.rows) == 17 and str(17) in ws.counts_label.text()
    ws.set_filter(types={"axial"})
    assert len(ws.rows) == 6 and {r["run_type"] for r in ws.rows} == {"axial"}
    ws.set_filter(types=set(), include=False)
    assert ws.rows == [] or all(not wsp.included(r) for r in ws.rows)
    ws.clear_filters()
    assert len(ws.rows) == 17 and not ws.filtered
    ws.set_search("no run has this text")
    assert ws.rows == [] and ws.model.rowCount() == 0
    ws.clear_filters()
    two_gaps(win, ws)
    ws.set_filter(statuses={"pending"})
    assert len(ws.rows) == 1 and ws.rows[0] is next(
        r for r in p.worksheet if engine.row_status(r, p.response_names) == "pending")


def test_search_box_waits_for_the_last_key(win, app):
    ws = sheet(win, app)
    ws.search_edit.setText("N1")
    assert ws.search == ""   # the timer has not fired
    ws.search_timer.timeout.emit()
    assert ws.search == "N1" and len(ws.rows) == 9


def test_view_state_is_not_project_data(win, app):
    ws = sheet(win, app)
    before, undo = win.project.to_dict(), len(win.undo_stack)
    ws.set_search("N2")
    ws.set_filter(types={"factorial"})
    ws.set_view_mode("order")
    ws.set_coded(True)
    ws.set_column_hidden("exp_name", True)
    ws.clear_filters()
    assert win.project.to_dict() == before and len(win.undo_stack) == undo and not win.dirty


# --- the editing paths against a filtered row list (settled decision 1) -----------------------------------
def test_edit_paste_copy_and_exclude_address_the_filtered_rows(win, app):
    ws = sheet(win, app)
    p = win.project
    ws.set_filter(types={"axial"})
    axial = [r for r in p.worksheet if r["run_type"] == "axial"]
    assert len(ws.rows) == 6 and all(ws.rows[i] in axial for i in range(6))
    name = p.response_names[0]
    j = ws.columns.index(name)
    # selected_cells: positions in the filtered list
    ws.table.setCurrentCell(2, j)
    assert (2, j) in ws.table.selected_cells()
    # copy_text: the filtered row's own value
    row = ws.rows[2]
    assert ws.copy_text(2, j) == wsp.fmt(row[name], 10) or float(ws.copy_text(2, j)) == row[name]
    # edit: lands in that project row, not in row 2 of the whole sheet
    whole2 = sorted(p.worksheet, key=lambda r: (r["std_order"], r["run_order"]))[2]
    old = whole2[name]
    ws.table.item(2, j).setText("77.5")
    assert row[name] == 77.5 and whole2[name] == old
    # paste: a block of two values goes to the first two shown rows from the current cell
    ws.table.setCurrentCell(0, j)
    QGuiApplication.clipboard().setText("11\n12")
    ws.paste()
    assert (ws.rows[0][name], ws.rows[1][name]) == (11.0, 12.0)
    # toggle_excluded_for: the filtered row, only that response
    ws.table.setCurrentCell(3, j)
    ws.table.selectionModel().select(ws.model.index(3, j), ws.table.selectionModel().SelectionFlag.ClearAndSelect)
    assert ws.toggle_excluded_for()
    assert ws.rows[3].get("excluded_for") == [name]
    assert all(r.get("excluded_for") != [name] for r in p.worksheet if r is not ws.rows[3])
    # Dahil/Hariç on a filtered row
    ws.set_included(1, False)
    assert ws.rows[1]["include"] is False
    assert sum(1 for r in p.worksheet if r.get("include") is False) == 1


def test_edit_emits_data_changed_and_never_resets_the_model(win, app):
    ws = sheet(win, app)
    resets, changed = [], []
    ws.model.modelReset.connect(lambda: resets.append(1))
    ws.model.dataChanged.connect(lambda *a: changed.append(a))
    j = ws.columns.index(win.project.response_names[0])
    ws.table.item(1, j).setText("61.25")
    assert changed and not resets
    ws.set_included(2, False)
    assert not resets
    ws.refresh()
    assert resets   # only refresh() resets


def test_an_edit_does_not_rebuild_a_filtered_list_under_the_user(win, app):
    ws = sheet(win, app)
    two_gaps(win, ws)
    ws.set_filter(statuses={"pending"})
    j = ws.columns.index(win.project.response_names[0])
    ws.table.item(0, j).setText("5")
    assert len(ws.rows) == 1   # stays until the next refresh; the chips already say 0 pending
    assert ws.chip_values["pending"].text() == "0"
    ws.refresh()
    assert ws.rows == []


def test_selection_is_kept_over_a_filter_change(win, app):
    ws = sheet(win, app)
    ws.table.setCurrentCell(4, 4)
    ws.set_search("N")
    assert ws.table.currentRow() == 4 and ws.table.currentColumn() == 4
    ws.set_search("N1")   # 9 rows: still in range
    assert ws.table.currentRow() == 4
    ws.set_filter(types={"centre"})   # 3 rows: clamped
    assert 0 <= ws.table.currentRow() < 3


# --- grouped header -------------------------------------------------------------------------------------
def test_grouped_header_has_captions_and_grows_only_with_groups(win, app):
    ws = sheet(win, app)
    p = win.project
    n_f, n_r = len(p.factors), len(p.responses)
    caps = [(g[0], g[1], g[2]) for g in ws.header.groups]
    assert caps == [("Deney", 0, 3), ("Faktörler", 4, 3 + n_f), ("Yanıtlar", 4 + n_f, 3 + n_f + n_r)]
    plain = ColoredHeader()
    plain.setModel(QStandardItemModel(2, 3))
    base = plain.sizeHint().height()
    assert base > 0
    assert plain.band_height() == 0 and plain.sizeHint().height() == base
    plain.set_groups([("X", 0, 1, None)])
    assert plain.sizeHint().height() == base + plain.band_height() and plain.band_height() > 0
    plain.set_groups([])
    assert plain.sizeHint().height() == base
    # the pinned section colours are unchanged
    assert ws.header.section_colors(4) == (theme.color("factor_head"), theme.color("factor_head_fg"))
    assert ws.header.section_colors(4 + n_f)[0] == theme.color("response_head")
    assert ws.header.section_colors(1) is None
    ws.set_coded(True)
    assert [(g[0], g[1], g[2]) for g in ws.header.groups][1] == ("Faktörler", 4, 3 + 2 * n_f)
    ws.set_column_hidden("Time", True) if "Time" in ws.columns else None
    span = ws.header.group_span(ws.header.groups[1])
    assert span is not None and span[1] > span[0]


def test_group_caption_is_drawn_in_the_first_visible_section_of_its_span(win, app):
    ws = sheet(win, app)
    first = ws.columns.index(win.project.factor_names[0])
    ws.set_column_hidden(win.project.factor_names[0], True)
    left = ws.header.group_span(ws.header.groups[1])[0]
    assert left == ws.header.sectionViewportPosition(first + 1)   # the span starts at the first shown section
    img = ws.header.grab().toImage()
    assert img.width() > 0 and ws.header.height() == ws.header.sizeHint().height()


# --- no per-row widgets ----------------------------------------------------------------------------------
def test_no_widget_lives_in_a_cell_in_any_view(win, app):
    ws = sheet(win, app)
    for mode in ("table", "heat", "order"):
        ws.set_view_mode(mode)
        ws.set_coded(mode == "heat")
        assert [w for w in ws.table.viewport().findChildren(QWidget)] == []
        for r in range(ws.model.rowCount()):
            for c in range(ws.model.columnCount()):
                assert ws.table.indexWidget(ws.model.index(r, c)) is None
    assert ws.table.parentWidget() is ws.table_card and ws.stats_table.parentWidget() is ws.table_card
    assert len(ws.table.findChildren(QComboBox)) <= 1   # at most the one open Dahil/Hariç editor, never one per row


# --- the analysis panel -------------------------------------------------------------------------------------
def test_panel_is_hidden_below_the_reflow_width_and_behind_a_toggle(win, app):
    ws = sheet(win, app)
    assert not ws.panel_on and not ws.panel_btn.isChecked() and not ws.rail.isVisibleTo(ws)   # collapsed by default
    ws.panel_btn.setChecked(True)
    assert ws.rail.isVisibleTo(ws)
    win.resize(1024, 700)
    settle(app, 15)
    assert not ws.rail.isVisible() and ws.width() < theme.DASH["reflow_w"]
    win.resize(1400, 900)
    settle(app, 15)
    assert ws.rail.isVisible()
    ws.panel_btn.setChecked(False)
    assert not ws.rail.isVisible()
    ws.panel_btn.setChecked(True)
    assert ws.rail.isVisible()


def test_panel_empty_state_fit_button_and_return_to_empty_after_an_edit(win, app):
    ws = sheet(win, app)
    ws.set_panel(True)
    rail = ws.rail
    assert not win.fits and rail.empty.isVisibleTo(rail) and rail.fit_btn.isEnabled() and rail.canvas is None
    rail.fit_btn.click()   # the one explicit action: the same engine.fit_all job as the Analiz page
    win.tasks.wait(120)
    settle(app, 20)
    assert win.fits and not rail.empty.isVisibleTo(rail) and rail.canvas is not None
    assert [rail.resp_combo.itemData(i) for i in range(rail.resp_combo.count())] == list(win.fits)
    for mode in range(3):   # contour, surface, pareto
        rail.tabs.setCurrentIndex(mode)
        rail.wait_charts()
        settle(app, 10)
        assert rail.canvas.isVisibleTo(rail)
    j = ws.columns.index(win.project.response_names[0])
    ws.table.item(0, j).setText("50")   # an edit clears the fits
    assert not win.fits and rail.empty.isVisibleTo(rail) and not rail.canvas.isVisibleTo(rail)


def test_panel_never_fits_by_itself(win, app):
    ws = sheet(win, app)
    ws.refresh()
    settle(app, 10)
    win.tasks.wait(5)
    assert not win.fits


def test_panel_shows_existing_fits_and_the_fit_reason_when_it_cannot_fit(win, app):
    win.go_to(4)
    win.page(AnalysisPage).run_fit()
    win.tasks.wait(120)
    win.go_to(3)
    settle(app, 20)
    ws = sheet(win, app)
    ws.set_panel(True)
    ws.rail.wait_charts()
    assert win.fits and ws.rail.canvas is not None and not ws.rail.empty.isVisibleTo(ws.rail)
    win.project.worksheet = []
    win.mark_dirty()
    win.refresh_all()
    settle(app, 10)
    assert ws.rail.empty.isVisibleTo(ws.rail) and not ws.rail.fit_btn.isEnabled() and ws.rail.reason.text()
