# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Start page = Proje Panosu (2.3, rebuilt in 2.8, relaid in 2.9): the hero banner, the two rows of two
panels (quick start | recent projects, templates | factors and responses), the four analysis cards drawn at
once, the tip card and the layout at 1024x700 in every theme. Nothing is repeated on the page: no "Tümünü
gör" pill, no wizard card, no segmented bar, no next-step bar and no credits line (they live in Hakkında).
The six-step stepper, the progress ring and the KPI tiles were dropped in 2.8; the tests below assert the
page carries none of them."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from pathlib import Path  # noqa: E402

from PySide6.QtCore import QPoint, QSettings, Qt  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QBoxLayout, QApplication, QLabel, QWidget  # noqa: E402

from doe_gui import dashboard, engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.dashboard import CARD_SETTINGS, DesignCard  # noqa: E402
from doe_gui.mainwindow import ANALYSIS, OPTIMIZE, START, WORKSHEET, MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.base import fmt  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402
from doe_gui.project import Project  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402
from doe_gui.texts import DASH_ANALYSIS_MODES, DASH_DESIGN_CARDS, OPT_NO_RESULT, PREVIEW_NO_FIT  # noqa: E402
from gui_support import dispose  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def settings_path(tmp_path):
    return str(tmp_path / "settings.ini")


@pytest.fixture
def win(app, settings_path):
    w = MainWindow(settings=QSettings(settings_path, QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    w.show()
    yield w
    dispose(w)


def _page(w) -> StartPage:
    return w.page(StartPage)


def _fitted(w, app) -> StartPage:
    """The example, fitted and optimised through the pages' own buttons, back on the start page."""
    assert w.open_example()
    w.go_to(ANALYSIS)
    w.page(AnalysisPage).run_fit()
    assert w.tasks.wait(120)
    w.go_to(OPTIMIZE)
    w.page(OptimizePage).run_optimize()
    assert w.tasks.wait(120)
    assert w.fits and w.opt_result
    w.go_to(START)
    sp = w.page(StartPage)
    assert sp.wait_preview()
    for _ in range(8):
        app.processEvents()
    return sp


def _design_only_project() -> Project:
    """The example's factors, responses and design, but no measurement."""
    p = engine.example_project()
    for row in p.worksheet:
        for n in p.response_names:
            row[n] = None
    return p


def test_an_imported_worksheet_selects_no_design_card(win):
    sp = _page(win)
    assert win.open_example()
    assert [k for k, c in sp.design_cards.items() if c.selected] == ["ccd"]
    win.project.design = {**win.project.design, "imported": True}
    win.update_next_steps()
    assert not any(c.selected for c in sp.design_cards.values())



# --- tip card ----------------------------------------------------------------------------------
def test_tip_dismissal_is_an_app_setting_that_survives_a_new_window_and_can_be_brought_back(win, app,
                                                                                        settings_path):
    win.go_to(START)
    sp = _page(win)
    assert sp.tip.isVisibleTo(win) and not win.start_tip_dismissed()
    sp.tip_dismiss.click()
    assert not sp.tip.isVisibleTo(win) and win.start_tip_dismissed()
    assert not win.dirty and not win.undo_stack                 # never project data
    assert "tip" not in str(win.project.to_dict()).lower()
    other = MainWindow(settings=QSettings(settings_path, QSettings.IniFormat), interactive=False)
    try:
        other.resize(1400, 900)
        other.show()
        other.go_to(START)
        assert other.start_tip_dismissed() and not other.page(StartPage).tip.isVisibleTo(other)
        # the way back: Görünüm > Başlangıç ipucunu göster
        assert other.tip_action in other.view_menu.actions() and other.tip_action.text() == "Başlangıç ipucunu göster"
        other.go_to(WORKSHEET)
        other.tip_action.trigger()
        assert other.current_index == START and other.page(StartPage).tip.isVisibleTo(other)
        assert not other.start_tip_dismissed() and not other.dirty
    finally:
        dispose(other)
    third = MainWindow(settings=QSettings(settings_path, QSettings.IniFormat), interactive=False)
    try:
        third.show()
        assert third.page(StartPage).tip.isVisibleTo(third)     # shown again for good
    finally:
        dispose(third)


# --- design cards -------------------------------------------------------------------------------
def _reference(project: Project, key: str) -> Project:
    """What the existing path (the engine on the project with those design settings) gives."""
    ref = Project.from_dict(project.to_dict())
    ref.design = {**ref.design, **CARD_SETTINGS[key]}
    engine.apply_design(ref, engine.generate_design(ref))
    return ref


@pytest.mark.parametrize("key", ["full_factorial", "box_behnken", "ccd"])
def test_a_design_card_gives_the_existing_designs_worksheet_in_one_undo_step(win, key):
    p = _design_only_project()
    p.worksheet = p.worksheet[:2]          # an old, shorter table: every card really changes the project
    win.set_project(p, None)
    win.go_to(START)
    sp = _page(win)
    before = win.project.to_dict()
    ref = _reference(win.project, key)
    steps = len(win.undo_stack)
    sp.design_cards[key].chosen.emit(key)
    assert win.tasks.wait(300)
    assert win.project.worksheet == ref.worksheet and win.project.design["type"] == key
    assert win.project.design == {**ref.design} and win.current_index == WORKSHEET
    assert len(win.undo_stack) == steps + 1 and win.undo_stack[-1][0] == "Tasarım sihirbazı"
    assert win.undo() and win.project.to_dict() == before                  # one undo restores it
    win.go_to(START)
    assert not sp.design_cards[key].selected or key == "ccd"               # the old table's settings were ccd


def test_the_current_designs_card_is_selected_and_has_a_hover_look(win, app):
    sp = _page(win)
    assert not any(c.selected for c in sp.design_cards.values())          # a new project: none
    win.set_project(_design_only_project(), None)
    assert [k for k, c in sp.design_cards.items() if c.selected] == ["ccd"]
    sp.design_cards["box_behnken"].chosen.emit("box_behnken")
    assert win.tasks.wait(300)
    win.go_to(START)
    assert [k for k, c in sp.design_cards.items() if c.selected] == ["box_behnken"]
    assert sp.design_cards["box_behnken"].chip.isVisibleTo(win) and not sp.design_cards["ccd"].chip.isVisibleTo(win)
    # the styles: hover and selected differ from the plain card (stylesheet rules, theme tokens only)
    qss = theme.stylesheet(win.theme_name)
    t = theme.tokens(win.theme_name)
    assert f'QFrame#designCard[selected="true"]' in qss and "QFrame#designCard:hover" in qss
    assert t["tile_sel"] in qss and t["tile_hover"] in qss
    # a project without factors opens the wizard instead of generating
    win.set_project(Project(), None)
    sp.design_cards["ccd"].chosen.emit("ccd")
    assert win.wizard is not None and not win.tasks.busy and not win.project.worksheet
    win.discard_wizard()
    # a design that is none of the three templates (made in the wizard) selects no card
    other = _design_only_project()
    other.design = {**other.design, "type": "d_optimal"}
    win.set_project(other, None)
    assert not any(c.selected for c in sp.design_cards.values())


def test_the_templates_are_the_three_real_designs_and_the_wizard_has_one_home(win, monkeypatch):
    """The gallery holds a card per design it can generate and nothing else: the wizard is the "Yeni tasarım"
    tile (the "Diğer / Sihirbaz" card repeated it), and no header carries a "Tümünü gör" pill."""
    sp = _page(win)
    assert list(sp.design_cards) == list(CARD_SETTINGS) == ["full_factorial", "box_behnken", "ccd"]
    assert [key for key, _, _ in DASH_DESIGN_CARDS] == list(CARD_SETTINGS)
    cards = sp.templates_panel.findChildren(DesignCard)
    assert len(cards) == 3 and len(sp.design_grid.findChildren(DesignCard)) == 3
    assert [c.title_label.text() for c in cards] == ["Tam Faktöriyel", "Box-Behnken", "Merkezi Bileşik"]
    assert sp.findChildren(DesignCard) == cards                        # no design card anywhere else on the page
    texts = [w.text() for kind in (QLabel, QAbstractButton) for w in sp.findChildren(kind)]
    for gone in ("Tümünü gör", "Diğer / Sihirbaz", "Sihirbaz"):
        assert gone not in texts, gone
    assert not sp.templates_panel.findChildren(QAbstractButton)        # the header has no action of its own
    # the wizard's one control on the page: the first quick-start tile
    opened = []
    monkeypatch.setattr(win, "new_design", lambda: opened.append("wizard"))
    sp.tiles["wizard"].click()
    assert opened == ["wizard"]
    win.show()
    assert [b.text() for b in sp.findChildren(QAbstractButton) if "sihirbaz" in b.text().lower()
            and b.isVisibleTo(win)] == ["Yeni tasarım\n(sihirbaz)"]


def test_a_design_card_asks_before_it_replaces_measurements(win, monkeypatch):
    assert win.open_example()
    win.go_to(START)
    sp = _page(win)
    asked = []
    monkeypatch.setattr(win, "confirm", lambda text: asked.append(text) or False)
    before, steps = win.project.to_dict(), len(win.undo_stack)
    sp.design_cards["box_behnken"].chosen.emit("box_behnken")
    assert len(asked) == 1 and "ölçümler" in asked[0]
    assert not win.tasks.busy and win.project.to_dict() == before and len(win.undo_stack) == steps   # "no" changes nothing
    monkeypatch.setattr(win, "confirm", lambda text: asked.append(text) or True)
    sp.design_cards["box_behnken"].chosen.emit("box_behnken")
    assert win.tasks.wait(300) and win.project.design["type"] == "box_behnken"
    assert all(r.get("Yield") is None for r in win.project.worksheet) and len(win.undo_stack) == steps + 1


# --- the dropped progress panel and KPI tiles ---------------------------------------------------
def test_the_page_carries_no_progress_panel_and_no_kpi_tile(win):
    """The mockup has neither, so both were dropped: the counts live in the status bar and in the
    factor / response table, and ``dashboard`` no longer defines the widgets."""
    sp = _page(win)
    assert win.open_example()
    assert not hasattr(sp, "kpis") and not hasattr(sp, "kpi_grid") and not hasattr(sp, "steps")
    for name in ("KpiTile", "Stepper", "Ring", "kpi_values"):
        assert not hasattr(dashboard, name), name
    classes = {type(w).__name__ for w in sp.findChildren(QWidget)}
    assert not classes & {"KpiTile", "Stepper", "Ring"}
    # the same numbers are still shown, in the items table and the status bar
    assert sp.items_table.rowCount() == len(win.project.factors) + len(win.project.responses) == 5


# --- the existing start-screen functions -------------------------------------------------------------
def test_the_start_tiles_and_the_recent_list_still_work(win, tmp_path, monkeypatch):
    sp = _page(win)
    assert list(sp.tiles) == ["wizard", "open", "example"]
    called = []
    monkeypatch.setattr(win, "open_example", lambda: called.append("example") or True)
    monkeypatch.setattr(win, "open_project_dialog", lambda: called.append("open"))
    sp.tiles["example"].click()
    sp.tiles["open"].click()
    assert called == ["example", "open"]
    assert sp.recent_empty.isVisibleTo(win) and not sp.recent.isVisibleTo(win)
    # a saved project becomes a row; the row's menu opens or forgets it, and the panel has no second "open" control
    path = tmp_path / "deneme.doeproj"
    win.project.save(path)
    win._store_recent([str(path)])
    sp.refresh()
    assert sp.recent.isVisibleTo(win) and not sp.recent_empty.isVisibleTo(win)
    assert [r.name_label.text() for r in sp.recent_rows] == ["deneme"]
    assert [a.text() for a in sp.recent_rows[0].menu_button.menu().actions()] == ["Aç", "Listeden kaldır"]
    sp.forget_recent(str(path))
    assert win.recent_files() == [] and sp.recent_empty.isVisibleTo(win)


# --- nothing is repeated on the page ------------------------------------------------------------
def test_no_control_on_the_start_page_repeats_another(win, app):
    """The owner's rule: one control per action, one title per thing. Checked on the page with a fitted,
    optimised project, when every section is on screen."""
    sp = _fitted(win, app)
    assert StartPage.guided is False
    # the holders the page keeps for its API are not on screen
    for hidden in (sp.next_bar, sp.next_btn, sp.next_label, sp.analysis_tabs, sp.help_btn,
                   sp.findChild(QLabel, "pageTitle")):
        assert not hidden.isVisibleTo(win), hidden.objectName()
    assert not hasattr(sp, "credits")
    visible = [b for b in sp.findChildren(QAbstractButton) if b.isVisibleTo(win) and b.text()]
    # every visible button is its own action: the three tiles, the tip's button and one "Aç" per demo card
    names = [b.accessibleName() or b.text() for b in visible]
    assert len(names) == len(set(names)), names
    assert sorted(b.text() for b in visible) == sorted(
        ["Yeni tasarım\n(sihirbaz)", "Proje aç...", "Örnek proje", "Anladım", "Aç", "Aç", "Aç", "Aç"])
    # every panel and card heading is shown once
    heads = [q.text() for q in sp.findChildren(QLabel)
             if q.objectName() in ("panelTitle", "cardTitle", "heroTitle", "tipTitle", "demoTitle", "designTitle")
             and q.isVisibleTo(win)]
    assert len(heads) == len(set(heads)), heads
    assert heads[:5] == ["Doemetry ile deney tasarlayın", "Hızlı Başlangıç", "Son kullanılan projeler",
                         "Deney Şablonları", "Tam Faktöriyel"]
    # a chart card has one title, its header: the figure itself carries none
    for mode, canvas in sp.chart_canvases.items():
        assert [ax.get_title() for ax in canvas.figure.axes if ax.get_title()] == [], mode


# --- "Analiz ve Sonuçlar": four cards at once, the engine's numbers ---------------------------------
def test_the_four_analysis_cards_are_drawn_at_once_with_the_engines_numbers(win, app):
    import numpy as np

    sp = _fitted(win, app)
    p, fits, res = win.project, win.fits, win.opt_result
    ref = engine.run_optimization(p, engine.fit_all(p))             # an independent run of the same steps
    assert res["desirability"] == pytest.approx(ref["desirability"], abs=1e-9)
    assert res["desirability_01"] == pytest.approx(ref["desirability_01"], abs=1e-12)
    assert list(sp.mode_cards) == ["contour", "surface", "pareto", "optimum"] == [m for m, _, _ in DASH_ANALYSIS_MODES]
    assert sp.preview_grid.columns == 4            # one row at 1400 px
    for mode, card in sp.mode_cards.items():
        assert card.isVisibleTo(win) and card.parent() is sp.preview_grid, mode   # all on screen, none in a stack
    assert len({c.y() for c in sp.mode_cards.values()}) == 1
    assert not sp.analysis_tabs.isVisibleTo(win)
    name = next(iter(fits))
    label = p.label(name)
    assert [sp.chart_heads[m].text() for m in sp.chart_cards] == [f"Kontur \u2013 {label}", f"Yüzey \u2013 {label}",
                                                                   f"Pareto \u2013 {label}"]
    for mode in sp.chart_cards:
        assert sp.chart_canvases[mode].isVisibleTo(win) and not sp.chart_notes[mode].isVisibleTo(win), mode
    # contour: the engine's grid over the first two quantitative factors, the others held at the optimum
    fx, fy = [f["name"] for f in p.factors if f.get("kind") != "categorical"][:2]
    X, Y, Z = engine.contour_grid(p, fits, {"x_coded": engine.held_point(p, res)}, name, fx, fy)
    hover = sp.chart_canvases["contour"].figure.doe_hover
    assert np.array_equal(hover["X"], X) and np.array_equal(hover["Y"], Y) and np.array_equal(hover["Z"], Z)
    star = [ln for ln in hover["ax"].lines if ln.get_marker() == "*"]
    assert len(star) == 1
    assert [float(v[0]) for v in star[0].get_data()] == [res["x_natural"][fx], res["x_natural"][fy]]
    # surface: the same grid, drawn in 3D
    ax3 = sp.chart_canvases["surface"].figure.axes[0]
    assert ax3.name == "3d"
    for (lo, hi), grid in ((ax3.get_xlim(), X), (ax3.get_ylim(), Y), (ax3.get_zlim(), Z)):
        span = float(grid.max() - grid.min())           # the axes are scaled to the data, with a small margin
        assert lo <= grid.min() and hi >= grid.max() and (hi - lo) <= 1.2 * span
    # Pareto: one bar per term, |t| as the engine's fitted model gives it, largest first
    rows = engine.pareto_rows(fits[name].model)
    bars = sp.chart_canvases["pareto"].figure.doe_bars
    assert [r.get_width() for r in bars["rects"]] == [r[1] for r in rows["rows"]]
    assert sorted((r[1] for r in rows["rows"]), reverse=True) == [r[1] for r in rows["rows"]]
    crit = [ln for ln in bars["ax"].lines if len(set(ln.get_xdata())) == 1]
    assert len(crit) == 1 and crit[0].get_xdata()[0] == rows["t_crit"]
    # optimum: both scores and the setting, as the engine's optimisation returned them
    assert sp.preview_found.isVisibleTo(win) and not sp.preview_opt_note.isVisibleTo(win)
    assert sp.preview_raw.text() == f"{res['desirability']:.2f}" and sp.preview_01.text() == f"{res['desirability_01']:.2f}"
    assert sp.preview_gauge.value() == res["desirability_01"]
    assert sp.preview_best.text().splitlines() == [f"{p.label(n)}: {fmt(round(float(v), 4))}"
                                                   for n, v in res["x_natural"].items()]
    # show_mode() / mode() still name the active card (shortcuts for tests and the screenshot script)
    for mode in sp.mode_cards:
        sp.show_mode(mode)
        assert sp.mode() == mode and all(c.isVisibleTo(win) for c in sp.mode_cards.values())
    # the worksheet preview sits under the row, inside the same panel
    assert sp.preview_sheet_card.isVisibleTo(win)
    assert sp.preview_sheet_card.mapTo(sp, QPoint(0, 0)).y() >= max(
        c.mapTo(sp, QPoint(0, c.height())).y() for c in sp.mode_cards.values())
    assert sp.preview_rows() == p.worksheet[:theme.DASH["preview_rows"]]


def test_the_analysis_cards_say_what_is_missing_before_a_fit(win, app):
    win.set_project(_design_only_project(), None)
    win.go_to(START)
    sp = _page(win)
    app.processEvents()
    assert sp.preview_section.isVisibleTo(win)
    for mode in sp.chart_cards:
        assert sp.chart_canvases[mode] is None and sp.chart_notes[mode].isVisibleTo(win)
        assert sp.chart_notes[mode].text() == PREVIEW_NO_FIT
    assert sp.preview_opt_note.isVisibleTo(win) and sp.preview_opt_note.text() == OPT_NO_RESULT
    assert not sp.preview_gauge.isVisibleTo(win) and not sp.preview_found.isVisibleTo(win)
    win.set_project(Project(), None)                                   # no worksheet: no section at all
    assert not sp.preview_section.isVisibleTo(win)


# --- layout -------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", theme.NAMES)
def test_the_dashboard_is_usable_at_1024x700(app, tmp_path, name):
    st = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    st.setValue("theme", name)
    w = MainWindow(settings=st, interactive=False)
    try:
        assert w.theme_name == name
        w.resize(1400, 900)
        w.show()
        assert w.open_example()
        w.go_to(START)
        for _ in range(12):
            app.processEvents()
        sp = _page(w)
        sp.wait_preview()
        assert sp.width() >= theme.DASH["reflow_w"]
        assert sp.top_row.direction() == sp.row_b.direction() == QBoxLayout.LeftToRight
        assert sp.design_grid.columns == 3 and sp.tile_grid.columns == 3 and sp.preview_grid.columns == 4
        # row A = quick start | recent, row B = templates | factors and responses: equal heights, shared edges
        quick, recent = (sp.top_row.itemAt(i).widget() for i in range(2))
        designs, items = (sp.row_b.itemAt(i).widget() for i in range(2))
        assert designs is sp.templates_panel and sp.tile_grid.parent() is quick
        assert sp.recent.parent() is recent and sp.items_table.parent() is items
        assert quick.y() == recent.y() and quick.height() == recent.height()
        assert designs.y() == items.y() and designs.height() == items.height()
        assert quick.x() == designs.x() and recent.x() == items.x() and quick.width() == designs.width()
        assert quick.y() < designs.y() < sp.preview_section.y() < sp.tip.y()
        w.resize(1024, 700)
        for _ in range(12):
            app.processEvents()
        assert w.width() <= 1024 and w.height() <= 700
        assert sp.width() < theme.DASH["reflow_w"]
        # both rows flip together below the reflow width: four panels in one column
        assert sp.top_row.direction() == sp.row_b.direction() == QBoxLayout.TopToBottom
        assert quick.y() < recent.y() < designs.y() < items.y() < sp.preview_section.y()
        assert quick.x() == recent.x() == designs.x() == items.x()
        assert 1 <= sp.design_grid.columns <= 3 and 1 <= sp.preview_grid.columns <= 4
        view = sp.scroll.viewport()
        assert not sp.scroll.horizontalScrollBar().isVisible()        # nothing forces a sideways scroll
        for widget in (*sp.design_cards.values(), *sp.mode_cards.values(), *sp.tiles.values(), sp.tip, sp.welcome,
                       sp.preview_sheet_card, sp.items_table):
            left = widget.mapTo(view, QPoint(0, 0)).x()
            assert left >= 0 and left + widget.width() <= view.width(), widget.objectName()
        for c in sp.design_cards.values():      # the gallery's compact cards carry their own minimum
            assert c.width() >= theme.DASH["template_min_w"] - 1
        # the page scrolls to its last line ("Nasıl çalışır?"); it has no 'Sonraki adım' bar, so the
        # scroll area takes the page's whole height
        bar = sp.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())
        app.processEvents()
        last_bottom = sp.howto_steps.mapTo(view, QPoint(0, sp.howto_steps.height())).y()
        assert 0 < last_bottom <= view.height() + 1
        assert not sp.next_bar.isVisibleTo(w)
        assert sp.scroll.mapTo(sp, QPoint(0, sp.scroll.height())).y() >= sp.height() - theme.SPACE["lg"]
    finally:
        dispose(w)


def test_a_narrow_window_wraps_the_cards_into_fewer_columns(win, app):
    sp = _page(win)
    win.open_example()
    win.go_to(START)
    app.processEvents()
    wide = sp.demo_grid.columns
    win.resize(1024, 700)
    for _ in range(12):
        app.processEvents()
    # the demo row spans the page, so a narrower window gives it no more columns; the template gallery
    # sits in the left column, which *gains* width when the two columns stack, so it is only held to
    # fitting the viewport and keeping its cards' minimum width
    assert sp.demo_grid.columns <= wide
    for grid in (sp.design_grid, sp.demo_grid):      # no cell is wider than the viewport
        assert grid.width() <= sp.scroll.viewport().width()
    for c in sp.design_cards.values():
        assert c.width() >= theme.DASH["template_min_w"] - 1


# --- the start-up constraint --------------------------------------------------------------------
def test_the_dashboard_imports_no_numpy_scipy_matplotlib_or_engine():
    import subprocess
    import sys

    code = ("import os, sys; os.environ['QT_QPA_PLATFORM']='offscreen';"
            "from doe_gui.app import make_app; make_app();"
            "from doe_gui.mainwindow import MainWindow; w = MainWindow(); w.show();"
            "from doe_gui.start_page import StartPage; import doe_gui.dashboard;"
            "w.update_next_steps();"
            "print(sorted(m for m in ('matplotlib', 'scipy', 'doe', 'openpyxl', 'numpy', 'doe_gui.engine')"
            " if m in sys.modules))")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "[]"
