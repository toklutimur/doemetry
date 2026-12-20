# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Shell: menus (with Hakkında beside Yardım on the bar), command search (Ctrl+Q), shortcuts dialog, the sidebar's
project tree and the status bar."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings, Qt  # noqa: E402
from PySide6.QtGui import QKeySequence  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QTableWidget, QToolBar  # noqa: E402

from doe_gui import engine, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import ANALYSIS, FACTORS, NOTES, MainWindow, OPTIMIZE, RESPONSES, START, WORKSHEET  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.base import fmt  # noqa: E402
from doe_gui.shell import clean_text, menu_actions  # noqa: E402
from doe_gui.texts import (MENU_TITLES, SEARCH_NONE, SECTIONS, SHORTCUTS_ACTION, STATUS_EMPTY, STATUS_FIT_NONE,  # noqa: E402
                           STATUS_UNSAVED)
from gui_support import dispose  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    yield w
    dispose(w)


def test_menu_structure_and_every_item_is_connected(win):
    menus = [a for a in win.menuBar().actions() if a.menu() is not None]
    titles = [a.text() for a in menus]
    assert titles == [MENU_TITLES[k] for k in ("file", "edit", "design", "analysis", "optimize", "report", "view",
                                                "help")]
    assert [clean_text(t) for t in titles] == ["Dosya", "Düzen", "Tasarım", "Analiz", "Optimizasyon", "Rapor",
                                               "Görünüm", "Yardım"]
    # the bar itself carries exactly one command after the eight menus (Hakkında, tested below)
    assert win.menuBar().actions() == [*menus, win.about_action]
    items = menu_actions(win.menuBar())
    assert len(items) >= 25
    for label, action in items:
        # a real command: something is listening to it (checkable theme items are connected to triggered)
        assert action.receivers("2triggered(bool)") > 0 or action.receivers("2triggered()") > 0, label
        assert action.text().strip(), label
    labels = [label for label, _ in items]
    assert len(labels) == len(set(labels))
    assert {"Tema: Koyu", "Tema: Açık", "Kısayollar", "Komut ara", "Modeli uydur", "Optimize et",
            "Rapor oluştur (HTML / PDF)", "Örnek projeyi aç", "Hakkında"} <= set(labels)
    # a menu item that is in two menus (the example project) is one command
    assert labels.count("Örnek projeyi aç") == 1


def test_hakkinda_is_on_the_menu_bar_beside_yardim_and_not_inside_it(win, monkeypatch):
    """One click from the bar, and its only home: the Yardım menu no longer lists it; the command search and
    the shortcuts list still see it because ``menu_actions`` reads the bar's own actions too."""
    win.show()
    QApplication.processEvents()
    bar = win.menuBar()
    acts = bar.actions()
    help_menu = next(a for a in acts if a.text() == MENU_TITLES["help"])
    about = win.about_action
    assert about.menu() is None and about.text() == "Hakkında" and about.isEnabled()
    assert acts.index(about) == acts.index(help_menu) + 1 == len(acts) - 1
    # drawn right of Yardım, on the same line, in view
    a, h = bar.actionGeometry(about), bar.actionGeometry(help_menu)
    assert h.right() < a.left() and a.left() - h.right() <= 24 and abs(a.center().y() - h.center().y()) <= 1
    assert bar.rect().contains(a) and a.width() >= bar.fontMetrics().horizontalAdvance("Hakkında")

    def texts(menu):
        out = []
        for x in menu.actions():
            out += texts(x.menu()) if x.menu() is not None else [clean_text(x.text())]
        return out

    for top in acts:
        if top.menu() is not None:
            assert "Hakkında" not in texts(top.menu()), top.text()
            assert about not in top.menu().actions()
    assert [label for label, x in menu_actions(bar) if x is about] == ["Hakkında"]
    # the action opens the About dialog: by a click on the bar, by its trigger and from the command search
    opened = []
    monkeypatch.setattr("doe_gui.about.about_dialog", lambda parent: opened.append(parent))
    QTest.mouseClick(bar, Qt.LeftButton, Qt.NoModifier, a.center())
    assert opened == [win]
    about.trigger()
    assert win.search.run("Hakkında") is True
    assert opened == [win, win, win]


def test_theme_menu_still_switches(win):
    win.theme_actions["light"].trigger()
    assert win.theme_name == "light" and win.theme_choice == "light"
    win.theme_actions["dark"].trigger()
    assert win.theme_name == "dark"


def test_ctrl_q_focuses_search_and_completer_runs_the_chosen_action(win):
    win.show()
    win.activateWindow()
    QApplication.processEvents()
    assert win.search_action.shortcut() == QKeySequence("Ctrl+Q")
    win.search_action.trigger()
    QApplication.processEvents()
    assert win.search.hasFocus() and QApplication.focusWidget() is win.search
    comp = win.search.completer()
    # the completer's model holds the menu actions' texts, matched anywhere in the text
    win.search.setText("optim")
    comp.setCompletionPrefix("optim")
    shown = [comp.completionModel().data(comp.completionModel().index(i, 0))
             for i in range(comp.completionModel().rowCount())]
    assert "Optimize et" in shown and "Optimizasyon" in shown
    win.go_to(START)
    comp.activated[str].emit("Optimizasyon")
    assert win.current_index == OPTIMIZE and win.search.text() == ""
    # a sub-menu item is found by "Tema: ..." and runs the real action
    win.search.run("Tema: Açık")
    assert win.theme_name == "light"
    win.search.run("Tema: Koyu")
    assert win.theme_name == "dark"


def test_search_enter_runs_unique_match_and_unknown_is_reported(win):
    win.go_to(START)
    win.search.setText("faktörler")          # one menu command holds this text: it opens the window
    win.search.returnPressed.emit()
    assert win.current_index == FACTORS and win.search.text() == ""
    win.go_to(START)
    win.search.setText("zzzz-yok")
    win.search.returnPressed.emit()           # no unique hit: nothing runs
    assert win.current_index == START
    win.search.setText("a")                   # many hits: nothing runs either
    win.search.returnPressed.emit()
    assert win.current_index == START
    assert win.search.run("zzzz-yok") is False
    assert win.status_label.text() == SEARCH_NONE


def test_search_does_not_run_a_disabled_action(win):
    win.go_to(START)
    act = win.undo_action
    assert not act.isEnabled()          # nothing to undo in a fresh window
    assert win.search.run("Geri al") is False
    assert win.status_label.text() == SEARCH_NONE


def test_shortcuts_dialog_lists_the_shortcuts(win):
    assert win.shortcuts_action.text() == SHORTCUTS_ACTION
    dlg = win.show_shortcuts()
    table = dlg.findChild(QTableWidget, "shortcutsTable")
    rows = {table.item(r, 0).text(): table.item(r, 1).text() for r in range(table.rowCount())}
    expected = {label: ", ".join(s.toString(QKeySequence.NativeText) for s in a.shortcuts())
                for label, a in menu_actions(win.menuBar()) if a.shortcuts()}
    assert rows == expected and len(rows) >= 6
    assert rows["Komut ara"] == QKeySequence("Ctrl+Q").toString(QKeySequence.NativeText)
    assert "Kaydet" in rows and "Rapor oluştur (HTML / PDF)" in rows
    dlg.deleteLater()


def test_clean_text():
    assert clean_text("&Yeni tasarım (sihirbaz)...") == "Yeni tasarım (sihirbaz)"
    assert clean_text("Çı&kış") == "Çıkış"
    assert clean_text("Ar&&Ge") == "Ar&Ge"


def test_toolbar_is_one_band_and_the_search_sits_in_the_header(win):
    tb = win.toolbar
    assert isinstance(tb, QToolBar) and tb.toolButtonStyle() == Qt.ToolButtonTextUnderIcon
    assert tb.iconSize().width() == theme.SHELL["toolbar_icon"]
    assert win.band.isAncestorOf(win.search) and not tb.isAncestorOf(win.search)
    assert win.search.maximumWidth() == theme.SHELL["search_max"]
    # two groups (project file | report) -> one separator between the 4 buttons
    assert sum(1 for a in tb.actions() if a.isSeparator()) == 1 and len(win.toolbar_actions) == 4
    for name in theme.NAMES:
        ss = theme.stylesheet(name)
        t = theme.THEMES[name]
        assert t["toolbar"] in ss and t["toolbar_end"] in ss
        rule = ss[ss.index("QToolBar {"):].split("}", 1)[0]
        assert t["toolbar"] in rule and t["toolbar_end"] in rule   # the action toolbar keeps its gradient band
        # the menu bar sits on the header band: transparent over ``chrome``
        bar = ss[ss.index("QMenuBar {"):].split("}", 1)[0]
        assert "transparent" in bar and t["chrome_fg"] in bar


def test_the_tree_is_the_project_with_one_flat_row_per_page(win):
    """No stage groups and no factor / response leaves: the project node (it only folds) and, under it, the six
    pages in workflow order, each named once, with the factor / response / run counts in the label."""
    assert win.tree.topLevelItemCount() == 1
    root = win.tree.topLevelItem(0)
    assert root.text(0) == win.project.name == "Yeni proje" and root.data(0, Qt.UserRole) is None
    assert root.font(0).bold()
    assert [root.child(k).text(0) for k in range(root.childCount())] == SECTIONS[1:]   # an empty project: no counts
    assert win.open_example()
    root = win.tree.topLevelItem(0)
    rows = [root.child(k) for k in range(root.childCount())]
    assert root.text(0) == win.project.name and root.isExpanded()
    assert [r.text(0) for r in rows] == ["Faktörler (3)", "Yanıtlar (2)", "Çalışma Tablosu (17)", "Analiz",
                                         "Optimizasyon", "Notlar"]
    assert [r.data(0, Qt.UserRole) for r in rows] == [FACTORS, RESPONSES, WORKSHEET, ANALYSIS, OPTIMIZE, NOTES]
    assert rows == [win.tree_item(i) for i in win.TREE_PAGES]
    assert all(r.childCount() == 0 and not r.icon(0).isNull() for r in rows), "flat: a page row has no children"
    assert win.tree_item(START) is None and win.tree_item(None) is None, "the start page is the home button"
    # the counts follow the project
    win.project.factors.pop()
    win.refresh_all()
    assert win.tree_item(FACTORS).text(0) == "Faktörler (2)"
    # every page row opens its page and becomes the current row; the project node changes nothing
    for i in win.TREE_PAGES:
        win._tree_clicked(win.tree_item(i))
        assert win.current_index == i and win.tree.currentItem() is win.tree_item(i)
        assert not win.nav_home.isChecked()
    win.go_to(ANALYSIS)
    win._tree_clicked(win.tree.topLevelItem(0))
    assert win.current_index == ANALYSIS
    # folding the project node hides the rows and keeps the page
    win.tree.collapseItem(win.tree.topLevelItem(0))
    assert win.tree_item(ANALYSIS).isHidden() is False and not win.tree.topLevelItem(0).isExpanded()
    assert win.current_index == ANALYSIS


def test_nav_home_is_lit_only_on_the_start_page(win):
    assert win.nav_home.text() == SECTIONS[START] and win.nav_home.isCheckable()
    assert win.current_index == START and win.nav_home.isChecked() and win.tree.currentItem() is None
    assert win.open_example()            # the worksheet opens
    assert win.current_index == WORKSHEET and not win.nav_home.isChecked()
    for i in range(len(SECTIONS)):
        win.go_to(i)
        assert win.nav_home.isChecked() is (i == START), SECTIONS[i]
        assert (win.tree.currentItem() is None) is (i == START)
    win.go_to(FACTORS)
    win.nav_home.click()
    assert win.current_index == START and win.nav_home.isChecked()
    win.nav_home.click()                 # already there: it stays lit
    assert win.current_index == START and win.nav_home.isChecked()
    # the tree is rebuilt on every project change; the lit place survives it
    win.refresh_all()
    assert win.nav_home.isChecked() and win.tree.currentItem() is None
    win.go_to(OPTIMIZE)
    win.refresh_all()
    assert not win.nav_home.isChecked() and win.tree.currentItem() is win.tree_item(OPTIMIZE)
    # the icon takes the lit pill's ink while lit and the page accent otherwise
    for index, token in ((START, "primary_fg"), (FACTORS, None)):
        win.go_to(index)
        img = win.nav_home.icon().pixmap(20, 20).toImage()
        inks = {img.pixelColor(x, y).name() for x in range(img.width()) for y in range(img.height())
                if img.pixelColor(x, y).alpha() == 255}
        want = theme.color("solid_fg", win.theme_name) if token else theme.icon_color("start", win.theme_name)
        assert inks == {want}, (index, inks)


def test_status_bar_shows_design_runs_and_the_engines_r2(win):
    assert win.status_design.text() == f"Tasarım: {STATUS_EMPTY}"
    assert win.status_runs.text() == f"Deney: {STATUS_EMPTY}"
    assert win.status_fit.text() == STATUS_FIT_NONE
    assert win.open_example()
    assert win.status_design.text() == "Tasarım: CCF" and win.status_runs.text() == "Deney: 17"
    assert win.status_fit.text() == STATUS_FIT_NONE      # nothing fitted yet
    win.go_to(ANALYSIS)
    win.page(AnalysisPage).run_fit()
    assert win.tasks.wait(300)
    ref = engine.fit_all(win.project)
    resp = next(iter(ref))
    s = ref[resp].model.summary
    assert win.status_fit.text() == f"{resp}: R2 {fmt(s['R2'])} · R2 düz. {fmt(s['R2adj'])}"
    assert fmt(s["R2"]) == "0.9958" and fmt(s["R2adj"]) == "0.9932"
    # a project change that clears the fits clears the segment again
    win.set_fits({})
    assert win.status_fit.text() == STATUS_FIT_NONE


def test_status_segments_are_plain_text_and_elide(win):
    win.project.name = "<b>x</b>" * 40
    win._update_title()
    assert win.status_project.textFormat() == Qt.PlainText
    assert win.status_project.minimumSizeHint().width() < win.status_project.sizeHint().width()
    assert win.status_project.text().startswith("<b>x</b>") and win.status_project.toolTip() == win.status_project.text()


@pytest.mark.parametrize("name", theme.NAMES)
def test_unsaved_mark_stays_visible_at_1024x700(app, tmp_path, name):
    st = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    st.setValue("theme", name)
    w = MainWindow(settings=st, interactive=False)
    try:
        w.resize(1024, 700)
        assert w.open_example()
        w.project.name = "Çok uzun bir proje adı " * 4
        w.dirty = True
        w._update_title()
        w.show()
        QApplication.processEvents()
        assert w.status_save.text() == STATUS_UNSAVED
        # never elided: the label gets its full natural width, and the fit segment is still there
        assert w.status_save.width() >= w.status_save.sizeHint().width()
        assert w.status_save.isVisible() and w.status_fit.isVisible()
        assert w.status_project.width() < w.status_project.sizeHint().width()   # the name is what gives way
    finally:
        dispose(w)
