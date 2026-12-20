# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Main window (workbench): the header band (brand row, menu row), a short toolbar of file commands, the
sidebar (home button, project tree) on the left and one page at a time under the tab that names it on the
right; file handling, undo/redo and background jobs."""

from __future__ import annotations

import copy
import importlib
import os
from pathlib import Path

import shiboken6
from PySide6.QtCore import QEvent, QRect, QSettings, QSize, Qt
from PySide6.QtGui import QAction, QActionGroup, QIcon, QKeySequence, QPixmap
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QMainWindow,
                               QMenuBar, QMessageBox, QProgressBar, QPushButton, QSizePolicy,
                               QSplitter, QStackedWidget, QTextBrowser, QToolBar, QToolButton, QTreeWidget, QTreeWidgetItem,
                               QVBoxLayout, QWidget)

from doe_gui import APP_NAME, FILE_SUFFIX, __version__, anim, art, i18n, icons, theme
from doe_gui.preferences import PREF_MENU
from doe_gui.pages.base import NAME_TIP_CHARS, fmt, plain_label, plain_tip
from doe_gui.project import Project, safe_file_name
from doe_gui.resources import app_settings, asset
from doe_gui.shell import BrandBand, CommandSearch, DecorSlot, ElidedLabel, NavButton, paint_aurora, shortcuts_dialog
from doe_gui.start_page import StartPage
from doe_gui.texts import (BAND_WARNINGS, BAND_WARNINGS_NONE, BAND_WARNINGS_TIP, DASH_TIP_SHOW_ACTION, DEMO_CALC_FAILED, DEMO_DONE, DEMO_OPEN_FAILED, DEMO_RUNNING, MENU_TITLES, MODEL_RESTORED, RESTORE_FAILED, RESTORE_WARNINGS, RESULTS_RESTORED, QUICKSTART_HTML, SECTIONS, SHORTCUTS_ACTION, STATUS_CANCELLED,
                           STATUS_DESIGN, STATUS_EMPTY, STATUS_FIT, STATUS_FIT_NONE, STATUS_NOT_SAVED_YET,
                           STATUS_RUNS, STATUS_STOPPING, STATUS_SAVED, STATUS_UNSAVED, THEME_CHOICE_LABELS,
                           THEME_CHOICE_TIPS, THEME_MENU, TIPS, design_label, error_message)
from doe_gui.i18n import tr

MAX_RECENT = 8
MAX_UNDO = 100
TREE_MIN_WIDTH = 160   # px of the Proje tree, never less (QA2 D6)
# the glyphs of the header band's three round buttons: a warning sign, a question mark and a gear
BAND_WARNINGS_GLYPH = "\u26a0"
BAND_HELP_GLYPH = "?"
BAND_GEAR_GLYPH = "\u2699"
PROGRESS_STEPS = 1000  # resolution of the status-bar progress bar
# Pages, built on first use: only the start screen exists at start-up, so the window
# appears before matplotlib, scipy and the engine are imported (cold start of the frozen app).
PAGE_CLASSES = [("doe_gui.start_page", "StartPage"), ("doe_gui.pages.factors_page", "FactorsPage"),
                ("doe_gui.pages.factors_page", "ResponsesPage"), ("doe_gui.pages.worksheet_page", "WorksheetPage"),
                ("doe_gui.pages.analysis_page", "AnalysisPage"), ("doe_gui.pages.optimize_page", "OptimizePage"),
                ("doe_gui.pages.notes_page", "NotesPage")]
PAGE_INDEX = {name: i for i, (_, name) in enumerate(PAGE_CLASSES)}
PAGE_ICONS = ["start", "factors", "responses", "worksheet", "analysis", "optimize", "notes"]
START, FACTORS, RESPONSES, WORKSHEET, ANALYSIS, OPTIMIZE, NOTES = range(len(PAGE_CLASSES))
FILE_FILTER = tr("{APP_NAME} projesi (*{FILE_SUFFIX});;Tüm dosyalar (*)").format(APP_NAME=APP_NAME, FILE_SUFFIX=FILE_SUFFIX)


_ATOMS = frozenset((str, int, float, bool, type(None)))


def copy_state(state: dict) -> dict:
    """A copy of a project's ``vars()`` for the undo stack and the stale-result check. Worksheet
    rows that hold only scalars are copied with ``dict()`` (scalars are immutable), everything
    else with ``deepcopy``: a 5000 x 33 worksheet copies in milliseconds instead of a second
    (QA3 D7). Snapshots are compared with ``==``."""
    out = {}
    for k, v in state.items():
        if k == "worksheet" and isinstance(v, list):
            out[k] = [dict(r) if isinstance(r, dict) and all(type(x) in _ATOMS for x in r.values())
                      else copy.deepcopy(r) for r in v]
        else:
            out[k] = copy.deepcopy(v)
    return out


class MainWindow(QMainWindow):
    def __init__(self, settings: QSettings | None = None, interactive: bool = True):
        super().__init__()
        from doe_gui.workers import TaskRunner

        self.settings = settings or app_settings()
        self.interactive = interactive  # False in tests/self-test: dialogs are recorded, not shown
        self.restart_required = False   # a language change waits for a restart (Düzen > Tercihler)
        self._restarting = False        # closing for a restart: no second "save?" question
        self.messages: list[tuple[str, str]] = []
        self.answers: list[str] = []    # non-interactive answers to ``choose`` (tests), first one first
        self.project = Project()
        self.path: Path | None = None
        self._disk_stamp = None         # (mtime_ns, size) of self.path when opened or last saved
        self.dirty = False
        self.fits = None
        self.opt_result = None
        # (key, lang) of an opened demo project (``open_demo``): window state, never project data; it
        # shows the synthetic-data tag on the Pano and ends with the next new/opened project
        self.demo: tuple[str, str] | None = None
        self.tasks = TaskRunner(self)
        self.stale_results = 0
        # the reopen restore (restore_results / the demo's fit): while it runs, opening another project stays
        # possible and cancels it silently; one started while a cancelled worker still returns waits for it
        self._restoring = False
        self._pending_restore: tuple[Project, object] | None = None
        self.wizard = None
        # undo/redo: snapshots of the project's inputs (label, state); see record_undo()
        self.undo_stack: list[tuple[str, dict]] = []
        self.redo_stack: list[tuple[str, dict]] = []
        self.last_report: Path | None = None
        # the colour theme is an app setting (Görünüm > Tema), never project data
        self.theme_choice = theme.normalize_choice(self.settings.value("theme", theme.DEFAULT_CHOICE))
        self.theme_name = theme.ensure(QApplication.instance(), self.theme_choice)
        self._reset_baseline()
        self.tasks.busy_changed.connect(self._busy)
        self.tasks.progress_changed.connect(self._progress)
        self.tasks.stopped.connect(self._run_pending_restore)
        icon = asset("doemetry.png")
        if icon.is_file():
            self.setWindowIcon(QIcon(str(icon)))
        # the header band (brand, menu bar, window actions) is the window's menu widget; ``menuBar`` below keeps
        # returning the real QMenuBar that lives inside it
        self._menu_bar = QMenuBar()
        self.band = BrandBand(self._menu_bar, QPixmap(str(icon)) if icon.is_file() else None)
        self.setMenuWidget(self.band)
        self.pages: list = [None] * len(PAGE_CLASSES)
        self.current_index: int | None = None

        # sidebar (home, the project's pages, artwork) | the page panel under its one tab
        self.setObjectName("shell")
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setObjectName("shellSplitter")
        tree_panel = QFrame()
        tree_panel.setObjectName("treePanel")
        self.tree_panel = tree_panel
        tv = QVBoxLayout(tree_panel)
        pad = theme.SPACE["sm"]
        tv.setContentsMargins(pad, pad, pad, 0)
        tv.setSpacing(theme.SPACE["xs"] // 2)
        self.nav_buttons: list[NavButton] = []

        def nav(text: str, icon: str, slot, checkable: bool = False) -> NavButton:
            b = NavButton(text, icon, checkable)
            b.clicked.connect(lambda _=False: slot())
            self.nav_buttons.append(b)
            return b

        self.nav_home = nav(SECTIONS[START], "start", lambda: self.go_to(START), True)
        tv.addWidget(self.nav_home)
        self.tree_title = QLabel(tr("Projeler"))
        self.tree_title.setObjectName("treeTitle")
        tv.addWidget(self.tree_title)
        self.tree = QTreeWidget()
        self.tree.setObjectName("projectTree")
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(theme.SHELL["tree_indent"])   # a flat list: the page names keep their width
        # long names are shortened in the middle (two names sharing a start stay apart) and
        # carry the full text as a plain tooltip, as in the tables (QA3 D10)
        self.tree.setTextElideMode(Qt.ElideMiddle)
        self.tree.setIconSize(QSize(theme.SHELL["tree_icon"], theme.SHELL["tree_icon"]))
        self.tree.itemClicked.connect(self._tree_clicked)
        self.tree.itemActivated.connect(self._tree_clicked)
        tv.addWidget(self.tree, 1)
        # nothing below the tree repeats it: analysis, optimisation, the report and the preferences each have
        # exactly one visible home (the tree, the toolbar, the band's gear)
        # the theme's sidebar artwork under the navigation (hidden in a theme without an art set and in a
        # narrow window, ``art.ArtLabel``); it bleeds to the panel's edges. It sits in a slot that asks for no
        # minimum height, so the art never sets the window's smallest size: a sidebar too short for the tree and
        # the art drops the art (``_fit_sidebar``)
        self.art_sidebar = art.ArtLabel("sidebar", theme.SHELL["sidebar_w"])
        self.art_sidebar.setAlignment(Qt.AlignHCenter | Qt.AlignBottom)
        self.art_slot = DecorSlot(self.art_sidebar)
        art_row = QVBoxLayout()
        art_row.setContentsMargins(-pad, 0, -pad, 0)
        art_row.addWidget(self.art_slot)
        tv.addLayout(art_row)
        tree_panel.installEventFilter(self)   # its height decides whether the art has room
        # never collapsed or squeezed by a wide page (QA2 D6): names stay readable at 1024 px. The minimum is the
        # tree's own (the panel adds its padding around it)
        self.tree.setMinimumWidth(TREE_MIN_WIDTH)
        self.splitter.addWidget(tree_panel)
        # one page at a time under one tab that names it: a page is never listed (or opened) twice
        area = QWidget()
        area.setObjectName("pageArea")
        av = QVBoxLayout(area)
        av.setContentsMargins(0, 0, 0, 0)
        av.setSpacing(0)
        tabs = QHBoxLayout()
        tabs.setContentsMargins(theme.SPACE["md"], 0, 0, 0)
        self.page_tab = QToolButton()
        self.page_tab.setObjectName("pageTab")
        self.page_tab.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.page_tab.setFocusPolicy(Qt.NoFocus)
        self.page_tab.setAttribute(Qt.WA_TransparentForMouseEvents)   # a label in the shape of a tab, not a control
        tabs.addWidget(self.page_tab)
        tabs.addStretch(1)
        av.addLayout(tabs)
        panel = QFrame()
        panel.setObjectName("pagePanel")
        pv = QVBoxLayout(panel)
        pv.setContentsMargins(1, 1, 1, 1)
        self.stack = QStackedWidget()
        self.stack.setObjectName("pageStack")
        pv.addWidget(self.stack)
        av.addWidget(panel, 1)
        self.splitter.addWidget(area)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setSizes([theme.SHELL["sidebar_w"], 1400 - theme.SHELL["sidebar_w"]])
        body = QWidget()
        body.setObjectName("shellBody")
        bl = QVBoxLayout(body)
        gap = theme.SHELL["shell_gap"]
        bl.setContentsMargins(gap, gap // 2, gap, gap // 2)
        bl.addWidget(self.splitter)
        self.setCentralWidget(body)

        # status bar: project and save state | design, runs, fit | messages ... progress | version
        self.status_project = ElidedLabel()  # the project name is user data (plain text, shortened when narrow)
        self.status_project.setObjectName("statusProject")
        self.status_save = plain_label()   # the save state never elides: the unsaved mark stays visible
        self.status_save.setObjectName("statusSegment")
        # design type, number of runs and the fit's R2 / adjusted R2, read from the project and the
        # engine's fits (never computed here); "-" while there is nothing to show
        self.status_design = plain_label()
        self.status_design.setObjectName("statusSegment")
        self.status_runs = plain_label()
        self.status_runs.setObjectName("statusSegment")
        self.status_fit = ElidedLabel(min_chars=22)
        self.status_fit.setObjectName("statusSegment")
        self.status_label = ElidedLabel()   # an ellipsis (not a hard clip) when narrow; the tooltip holds the full text
        # long status texts must not widen the window; the message area never shrinks below a readable width
        self.status_label.setMinimumWidth(theme.SHELL["status_message_min"])
        self.status_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setMaximumWidth(160)
        self.progress.setTextVisible(False)
        self.progress.setVisible(False)
        self.progress.setObjectName("jobProgress")
        # İptal: stops the running engine job; the project stays as it was (TaskRunner.cancel)
        self.cancel_button = QPushButton(tr("İptal"))
        self.cancel_button.setObjectName("cancelJob")
        self.cancel_button.setToolTip(TIPS["cancel_job"])
        self.cancel_button.setShortcut(QKeySequence(Qt.Key_Escape))   # active only while visible
        self.cancel_button.clicked.connect(self.cancel_job)
        self.cancel_button.setVisible(False)
        self.status_version = QLabel(f"{APP_NAME} {__version__}")
        self.status_version.setObjectName("statusVersion")
        bar = self.statusBar()
        bar.setSizeGripEnabled(False)
        gap = theme.SHELL["shell_gap"]   # room for the rounded panel a glass theme paints behind the bar
        bar.setContentsMargins(gap, 0, gap, theme.SPACE["xs"])
        bar.addWidget(self.status_project)
        bar.addWidget(self.status_save)
        for seg in (self.status_design, self.status_runs, self.status_fit):
            bar.addWidget(seg)
        bar.addWidget(self.status_label, 1)
        bar.addPermanentWidget(self.progress)
        bar.addPermanentWidget(self.cancel_button)
        bar.addPermanentWidget(self.status_version)
        self._build_menus()
        self._build_toolbar()
        self.pages[START] = StartPage(self)
        self._restyle()
        self.refresh_all()
        self.go_to(START)
        self.resize(1400, 900)

    # --- a low window ------------------------------------------------------------
    def resizeEvent(self, event) -> None:   # noqa: N802 (Qt name)
        super().resizeEvent(event)
        self._fit_toolbar()

    def eventFilter(self, obj, event) -> bool:   # noqa: N802 (Qt name)
        if obj is self.tree_panel and event.type() == QEvent.Resize:
            self._fit_sidebar()
        return super().eventFilter(obj, event)

    def _fit_toolbar(self) -> None:
        """A window lower than ``SHELL["compact_h"]`` gives the height to its page: the toolbar's labels move
        beside smaller icons (one short row). The commands, their order and their texts stay the same."""
        compact = self.height() < theme.SHELL["compact_h"]
        style = Qt.ToolButtonTextBesideIcon if compact else Qt.ToolButtonTextUnderIcon
        if self.toolbar.toolButtonStyle() != style:
            px = theme.SHELL["toolbar_icon_compact" if compact else "toolbar_icon"]
            self.toolbar.setIconSize(QSize(px, px))
            self.toolbar.setToolButtonStyle(style)

    def _fit_sidebar(self) -> None:
        """The sidebar art is decoration: it is shown only while the panel holds the home button, the title,
        every row of the tree and the art at its full width. The check reads the panel's height and the art
        file's own size, never whether the art is shown, so it cannot flip back and forth."""
        tv = self.tree_panel.layout()
        m = tv.contentsMargins()
        rows = 1 + len(self.TREE_PAGES)
        px = art.pixmap("sidebar", theme.SHELL["sidebar_w"])   # null in a theme without an art set
        art_h = 0 if px.isNull() else round(px.height() / px.devicePixelRatio())
        row_h = max(self.tree.sizeHintForRow(0), self.tree.iconSize().height())
        need = (m.top() + m.bottom() + self.nav_home.sizeHint().height() + self.tree_title.sizeHint().height()
                + rows * row_h + 2 * self.tree.frameWidth() + art_h
                + 3 * tv.spacing())
        self.art_slot.setVisible(self.tree_panel.height() >= need)

    def paintEvent(self, event) -> None:   # noqa: N802 (Qt name)
        """A glass theme paints its aurora behind the translucent panels; the dark top ends under the brand row."""
        spec = theme.glass(self.theme_name)
        if spec is None:
            return super().paintEvent(event)
        bottom = self.band.brand_row.mapTo(self, self.band.brand_row.rect().bottomLeft()).y() + 1
        gap = theme.SHELL["shell_gap"]
        bar = self.statusBar().geometry().adjusted(gap, 0, -gap, -theme.SPACE["xs"])
        # the menu row and the toolbar share one panel (the toolbar is the card inside it)
        row = self.band.menu_row
        top = row.mapTo(self, row.rect().topLeft()).y() + theme.SPACE["xs"] // 2
        tb = self.toolbar.geometry()
        head = QRect(gap // 2, top, self.width() - gap, tb.bottom() + gap // 2 - top)
        paint_aurora(self, spec, bottom, (head, bar))

    # --- menus and toolbar ------------------------------------------------------
    def menuBar(self) -> QMenuBar:   # noqa: N802 (Qt name): QMainWindow.menuBar would build a second bar beside the band
        return self._menu_bar

    def _action(self, text: str, slot, key=None, project: bool = False, icon: str | None = None,
                replaces: bool = False) -> QAction:
        """``replaces``: the action replaces the open project, so it stays enabled during the reopen restore."""
        a = QAction(text, self)
        a.setProperty("replaces", replaces)
        if key is not None:
            a.setShortcut(key)
        a.triggered.connect(lambda _=False, s=slot: s())
        if project:
            self.project_actions.append(a)  # replaces or rebuilds the project: disabled while a job runs
        if icon:
            a.setData(icon)
        return a

    def _build_menus(self) -> None:
        self.project_actions: list[QAction] = []
        bar = self.menuBar()
        m = bar.addMenu(MENU_TITLES["file"])
        self.new_action = self._action(tr("&Yeni tasarım (sihirbaz)..."), self.new_design, QKeySequence.New, True, "wizard",
                                       replaces=True)
        self.open_action = self._action(tr("&Aç..."), self.open_project_dialog, QKeySequence.Open, True, "open",
                                        replaces=True)
        self.save_action = self._action(tr("&Kaydet"), self.save_project, QKeySequence.Save, icon="save")
        self.example_action = self._action(tr("Örnek projeyi aç"), self.open_example, None, True, "example",
                                           replaces=True)
        for a in (self.new_action, self.open_action, self.save_action,
                  self._action(tr("Farklı kaydet..."), self.save_project_as, QKeySequence.SaveAs), self.example_action):
            m.addAction(a)
        self.recent_menu = m.addMenu(tr("Son kullanılanlar"))
        m.addSeparator()
        # Ctrl+Q belongs to the command search; a platform whose Quit key is Ctrl+Q gets Ctrl+Shift+Q
        quit_key = QKeySequence(QKeySequence.Quit)
        quit_key = QKeySequence("Ctrl+Shift+Q") if quit_key == QKeySequence("Ctrl+Q") else quit_key
        m.addAction(self._action(tr("Çı&kış"), self.close, quit_key))
        e = bar.addMenu(MENU_TITLES["edit"])
        self.undo_action = self._action(tr("Geri al"), self.undo, QKeySequence.Undo)
        self.redo_action = QAction(tr("Yinele"), self)
        self.redo_action.setShortcuts([QKeySequence("Ctrl+Y"), QKeySequence("Ctrl+Shift+Z")])
        self.redo_action.triggered.connect(lambda: self.redo())
        e.addAction(self.undo_action)
        e.addAction(self.redo_action)
        e.addSeparator()
        self.preferences_action = self._action(PREF_MENU, self.show_preferences, QKeySequence("Ctrl+,"))
        e.addAction(self.preferences_action)
        self._update_undo_actions()
        # the pages as actions: the Tasarım / Analiz / Optimizasyon / Rapor / Görünüm menus
        # list the ones that belong to them (an action may sit in several menus)
        self.window_actions = []
        for i, name in enumerate(SECTIONS):
            self.window_actions.append(self._action(name, lambda i=i: self.go_to(i), icon=PAGE_ICONS[i]))
        d = bar.addMenu(MENU_TITLES["design"])
        self.wizard_action = self._action(tr("Tasarım sihirbazı (bu projeyi düzenle)..."), self.open_wizard, None, True,
                                          "wizard")
        d.addAction(self.wizard_action)
        self.constraint_action = self._action(tr("Deney bölgesi kısıtı ekle"), self.add_constraint)
        d.addAction(self.constraint_action)
        d.addSeparator()
        for i in (FACTORS, RESPONSES, WORKSHEET):
            d.addAction(self.window_actions[i])
        an = bar.addMenu(MENU_TITLES["analysis"])
        self.fit_action = self._action(tr("Modeli uydur"), lambda: self._press(ANALYSIS, "fit_btn"), icon="analysis")
        self.warnings_action = self._action(BAND_WARNINGS, self.show_model_warnings)
        self.warnings_action.setToolTip(BAND_WARNINGS_TIP)
        an.addAction(self.window_actions[ANALYSIS])
        an.addAction(self.fit_action)
        an.addAction(self.warnings_action)
        op = bar.addMenu(MENU_TITLES["optimize"])
        self.run_opt_action = self._action(tr("Optimize et"), lambda: self._press(OPTIMIZE, "opt_btn"), icon="optimize")
        op.addAction(self.window_actions[OPTIMIZE])
        op.addAction(self.run_opt_action)
        r = bar.addMenu(MENU_TITLES["report"])
        self.report_action = self._action(tr("Rapor oluştur (HTML / PDF)..."), self.export_report_dialog,
                                          QKeySequence("Ctrl+R"), icon="report")
        r.addAction(self.report_action)
        r.addAction(self.window_actions[NOTES])
        v = bar.addMenu(MENU_TITLES["view"])
        self.view_menu = v
        for a in self.window_actions:
            v.addAction(a)
        v.addSeparator()
        self.theme_menu = v.addMenu(THEME_MENU)
        self.theme_group = QActionGroup(self)
        self.theme_group.setExclusive(True)
        self.theme_actions: dict[str, QAction] = {}
        for choice in theme.CHOICES:
            a = QAction(THEME_CHOICE_LABELS[choice], self)
            a.setCheckable(True)
            a.setChecked(choice == self.theme_choice)
            a.setToolTip(THEME_CHOICE_TIPS[choice])
            a.setStatusTip(THEME_CHOICE_TIPS[choice])
            a.triggered.connect(lambda _=False, c=choice: self.set_theme_choice(c))
            self.theme_group.addAction(a)
            self.theme_menu.addAction(a)
            self.theme_actions[choice] = a
        self.theme_menu.setToolTipsVisible(True)
        v.addSeparator()
        self.tip_action = self._action(DASH_TIP_SHOW_ACTION, self.show_start_tip)   # the dashboard's tip card
        v.addAction(self.tip_action)
        h = bar.addMenu(MENU_TITLES["help"])
        self.search_action = self._action(tr("Komut ara"), self.focus_search, QKeySequence("Ctrl+Q"))
        self.page_help_action = self._action(tr("Bu sayfa için yardım"), self.toggle_page_help, QKeySequence.HelpContents)
        self.shortcuts_action = self._action(SHORTCUTS_ACTION, self.show_shortcuts)
        h.addAction(self.search_action)
        h.addAction(self.page_help_action)
        h.addAction(self.shortcuts_action)
        h.addAction(self._action(tr("Hızlı başlangıç"), self.show_quickstart))
        h.addAction(self.example_action)
        # Hakkında sits beside Yardım on the menu bar itself (one click, and its only home)
        self.about_action = self._action(tr("Hakkında"), self.show_about)
        bar.addAction(self.about_action)
        # window-level actions on the header band: the same actions as the Düzen menu (no second command)
        for a in (self.undo_action, self.redo_action):
            self.band.add_action(a)
        # the three round buttons: model warnings (with the notification dot), the window's help and
        # the preferences - each one an action that already lives in a menu
        self.band_warnings = self.band.add_icon_action(self.warnings_action, BAND_WARNINGS_GLYPH)
        self.band_help = self.band.add_icon_action(self.page_help_action, BAND_HELP_GLYPH)
        self.band_preferences = self.band.add_icon_action(self.preferences_action, BAND_GEAR_GLYPH)
        self._rebuild_recent_menu()

    def _press(self, index: int, button: str) -> None:
        """Menu commands that press a page's own button (Modeli uydur, Optimize et): the page
        opens first, a disabled button stays disabled and shows its reason there."""
        self.go_to(index)
        getattr(self.pages[index], button).click()

    def _build_toolbar(self) -> None:
        tb = QToolBar(tr("Araç çubuğu"))
        tb.setObjectName("mainToolbar")
        tb.setMovable(False)
        px = theme.SHELL["toolbar_icon"]
        tb.setIconSize(QSize(px, px))
        tb.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.toolbar = tb
        self.toolbar_actions: list[QAction] = []

        def big(a: QAction) -> QAction:
            a.setProperty("big_icon", True)   # drawn at the toolbar size by _restyle
            return a

        new = big(self._action(tr("Yeni tasarım"), self.new_design, None, True, "wizard", replaces=True))
        open_ = big(self._action(tr("Aç"), self.open_project_dialog, None, True, "open", replaces=True))
        save = big(self._action(tr("Kaydet"), self.save_project, icon="save"))
        # commands only: a page is opened from the sidebar (and, for the keyboard, the menus and the search)
        report = big(self._action(tr("Rapor"), self.export_report_dialog, icon="report"))
        self.toolbar_report = report
        groups = [(new, open_, save), (report,)]
        for g, acts in enumerate(groups):
            if g:
                tb.addSeparator()
            for a in acts:
                tb.addAction(a)
                self.toolbar_actions.append(a)
        tips = {new: tr("Yeni bir deney tasarımı: sihirbaz amaç, yanıtlar, faktörler ve tasarım seçimini sorar (Ctrl+N)."),
                open_: tr("Kayıtlı bir projeyi (.doeproj) aç (Ctrl+O)."), save: tr("Projeyi kaydet (Ctrl+S)."),
                report: tr("Rapor oluştur (HTML / PDF, Ctrl+R).")}
        for a, tip in tips.items():
            a.setToolTip(tip)
        spacer = QWidget()
        spacer.setObjectName("toolbarSpacer")
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        tb.addWidget(spacer)
        self.search = CommandSearch(self.menuBar(), notify=self.status)
        self.search.setMaximumWidth(theme.SHELL["search_max"])
        self.search.setMinimumWidth(theme.SHELL["search_wide"])
        self.band.add_search(self.search)    # the band carries the search (2.8); Ctrl+Q still focuses it
        self.addToolBar(Qt.TopToolBarArea, tb)

    def focus_search(self) -> None:
        """Ctrl+Q: the command search takes the keyboard."""
        self.search.reload()
        self.search.setFocus(Qt.ShortcutFocusReason)
        self.search.selectAll()

    def show_shortcuts(self) -> QDialog:
        """Yardım > Kısayollar: the menu commands with a shortcut (shown modally when interactive)."""
        dlg = shortcuts_dialog(self.menuBar(), self)
        if self.interactive:
            dlg.exec()
            dlg.deleteLater()
        return dlg

    # --- theme --------------------------------------------------------------
    def set_theme_choice(self, choice: str) -> str:
        """Görünüm > Tema: store the choice (an app setting) and apply its theme live: palette,
        stylesheet, icons, the colours pages write into cells and every open chart. The project,
        its undo/redo stacks and the unsaved mark are left alone. Returns the theme shown."""
        import sys
        from contextlib import nullcontext

        choice = theme.normalize_choice(choice)
        self.theme_choice = choice
        self.settings.setValue("theme", choice)
        self.settings.sync()
        for c, a in self.theme_actions.items():
            a.setChecked(c == choice)
        name = theme.resolve(choice, QApplication.instance())
        if name == self.theme_name and QApplication.instance().property("doe_theme") == name:
            return name
        charts = sys.modules.get("doe_gui.charts")   # loaded only once a chart page was built
        hold = charts.hold_refits() if charts is not None else nullcontext()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            with hold:
                self.theme_name = theme.apply(QApplication.instance(), name)
                self._restyle()
                self._repaint_pages()
                if charts is not None:
                    for canvas in self.findChildren(charts.ChartCanvas):
                        canvas.restyle(stale_only=True)
        finally:
            QApplication.restoreOverrideCursor()
        return self.theme_name

    def _repaint_pages(self) -> None:
        """Rebuild what pages coloured themselves (cell brushes, header colours, tile icons) from
        the project as it is; ``refresh`` only reads the project, it never records an undo step."""
        self.refresh_all()
        if self.current_index is not None:
            self._set_current(self.current_index)   # the page tab's icon in the new accent shade

    def _restyle(self) -> None:
        """Icons, the band, the sidebar and the window background in the theme's tokens (when the window is
        built and after a theme switch, ``set_theme_choice``)."""
        for a in self.findChildren(QAction):
            if isinstance(a.data(), str) and a.data() in icons.DRAW:
                size = theme.SHELL["toolbar_icon"] if a.property("big_icon") else icons.SIZE
                a.setIcon(icons.icon(a.data(), theme.icon_color(a.data(), self.theme_name), size=size))
        self.toolbar.setStyleSheet(theme.toolbar_card_qss(self.theme_name))   # a floating card in a graded theme
        self.band.restyle()
        for b in self.nav_buttons:
            b.restyle(self.theme_name)
        self.update()   # the window's own background (the aurora of a glass theme)
        self.art_sidebar.refresh()
        self._fit_sidebar()
        if self.pages[START] is not None:
            self.pages[START].restyle()

    def _rebuild_recent_menu(self) -> None:
        self.recent_menu.clear()
        files = self.recent_files()
        if not files:
            a = self.recent_menu.addAction(tr("(boş)"))
            a.setEnabled(False)
        for f in files:
            a = self.recent_menu.addAction(f.replace("&", "&&"))   # '&' is a mnemonic marker (QA3 D9)
            a.triggered.connect(lambda _=False, path=f: self.open_project(path))
        if self.pages[START] is not None:
            self.pages[START].refresh()

    # --- sidebar --------------------------------------------------------------------
    TREE_PAGES = (FACTORS, RESPONSES, WORKSHEET, ANALYSIS, OPTIMIZE, NOTES)

    def _update_tree(self) -> None:
        """The project's pages under its name, in workflow order, with the factor / response / run counts.
        A page node opens its page (``UserRole`` = page index); the project node only folds. The start page is the
        "Başlangıç" button above the tree."""
        p = self.project
        self.tree.clear()
        name = self.theme_name

        def node(parent, text: str, icon: str, color: str, index=None, bold: bool = False):
            it = QTreeWidgetItem(parent, [text])   # item text is plain text
            it.setIcon(0, icons.icon(icon, color))
            it.setData(0, Qt.UserRole, index)
            if bold:
                f = it.font(0)
                f.setBold(True)
                it.setFont(0, f)
            return it

        root = node(self.tree, p.name or tr("Adsız"), "open", theme.icon_color("start", name), None, True)
        self._tree_tip(root)
        counts = {FACTORS: len(p.factors), RESPONSES: len(p.responses), WORKSHEET: len(p.worksheet)}
        for i in self.TREE_PAGES:
            label = SECTIONS[i]
            if counts.get(i):
                label += f" ({counts[i]})"
            node(root, label, PAGE_ICONS[i], theme.icon_color(PAGE_ICONS[i], name), i)
        self.tree.expandAll()
        self._select_tree(self.current_index)

    def tree_item(self, index) -> QTreeWidgetItem | None:
        """The tree node that opens page ``index`` (None for the start page: its button is ``nav_home``)."""
        root = self.tree.topLevelItem(0)
        if root is None or index is None:
            return None
        for k in range(root.childCount()):
            if root.child(k).data(0, Qt.UserRole) == index:
                return root.child(k)
        return None

    @staticmethod
    def _tree_tip(it: QTreeWidgetItem) -> None:
        if len(it.text(0)) > NAME_TIP_CHARS:
            it.setToolTip(0, plain_tip(it.text(0)))

    def _select_tree(self, index) -> None:
        target = self.tree_item(index)
        self.tree.blockSignals(True)
        self.tree.setCurrentItem(target)   # None (the start page) clears the selection: ``nav_home`` is lit instead
        self.tree.blockSignals(False)
        self.nav_home.setChecked(index == START)

    def _tree_clicked(self, it, _col=0) -> None:
        index = it.data(0, Qt.UserRole)
        if isinstance(index, int):
            self.go_to(index)

    # --- pages ----------------------------------------------------------------------
    def go_to(self, index) -> None:
        """Show page ``index`` (see PAGE_CLASSES). Each page exists once and is reached from one place, the tree."""
        if not isinstance(index, int) or not 0 <= index < len(PAGE_CLASSES):
            return
        page = self._page_at(index)
        opened = self.stack.currentWidget() is not page
        if self.stack.indexOf(page) < 0:
            self.stack.addWidget(page)
            page.setEnabled(not self.tasks.busy)
        self.stack.setCurrentWidget(page)
        if opened:   # the page changes: fade it in (a no-op with animations off)
            anim.fade_in(page)
        self._set_current(index)
        page.refresh()
        page.on_show()
        page.update_next_step()

    def _set_current(self, index: int) -> None:
        self.current_index = index
        self._select_tree(index)
        self.page_tab.setText(SECTIONS[index])
        self.page_tab.setIcon(icons.icon(PAGE_ICONS[index], theme.icon_color(PAGE_ICONS[index], self.theme_name)))

    def current_page(self):
        return self.pages[self.current_index] if self.current_index is not None else None

    def _page_at(self, index: int):
        if self.pages[index] is None:
            module, name = PAGE_CLASSES[index]
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                page = getattr(importlib.import_module(module), name)(self)
                head = page.findChild(QLabel, "pageTitle")
                if head is not None:   # the bar beside the title in the page's accent (theme.PAGE_ACCENT)
                    head.setProperty("accent", theme.PAGE_ACCENT.get(PAGE_ICONS[index], "violet"))
                page.setParent(self)  # a child of the window from the start (hidden until go_to)
                page.hide()
                self.pages[index] = page
                page.refresh()
            finally:
                QApplication.restoreOverrideCursor()
        return self.pages[index]

    def page(self, cls):
        """The page instance of class ``cls`` (built on first use)."""
        return self._page_at(PAGE_INDEX[cls.__name__])

    def built(self, name: str):
        """The page called ``name`` if it was already built, else None."""
        return self.pages[PAGE_INDEX[name]]

    def page_by_name(self, name: str):
        return self._page_at(PAGE_INDEX[name])

    def refresh_all(self) -> None:
        for p in self.pages:
            if p is not None:
                p.refresh()
        self._update_title()
        self._update_tree()
        self.update_next_steps()

    def mark_dirty(self, invalidate: bool = True, force: bool = False) -> None:
        """After a change of the project: take the undo step, mark it unsaved and (``invalidate``)
        drop the fits and the optimum. A call after an action that changed nothing (Delete on an
        empty cell, a refused value) does none of this (QA4 D11); ``force`` is for undo/redo,
        which compare against the state they restored. Derived responses (a ``formula``) are
        recomputed first, so a new input value and the derived values it changes are one undo
        step (a project without a formula returns at once)."""
        self.project.recompute_derived()
        if not self._capture_undo() and not force:
            return
        self.dirty = True
        if invalidate:
            self.fits = None
            self.opt_result = None
        self._update_title()
        self._update_tree()
        self.update_next_steps()

    # --- guidance: next step, page help ------------------------------------------
    def update_next_steps(self) -> None:
        for p in self.pages:
            if p is not None:
                p.update_next_step()
        reason = self.report_reason()
        self.report_action.setEnabled(not reason)
        if hasattr(self, "toolbar_report"):
            self.toolbar_report.setEnabled(not reason)
        self._update_warning_dot()

    # --- model warnings (the band's bell) -------------------------------------------------
    def model_warnings(self) -> list[str]:
        """The engine's warnings for the open project and its fits; empty while nothing is fitted (the
        engine is imported only once a fit exists, so the start page stays light)."""
        if not self.fits:
            return []
        from doe_gui import engine

        return list(engine.model_warnings(self.project, self.fits))

    def _update_warning_dot(self) -> None:
        if hasattr(self, "band_warnings"):
            self.band_warnings.set_dot(bool(self.model_warnings()))

    def show_model_warnings(self) -> None:
        """The bell: the engine's model warnings as plain text (one line each), or a line saying there
        are none. Plain text: every warning can name a response or a cell of the project."""
        lines = self.model_warnings()
        box = QMessageBox(self)
        box.setWindowTitle(BAND_WARNINGS)
        box.setIcon(QMessageBox.Warning if lines else QMessageBox.Information)
        box.setTextFormat(Qt.PlainText)
        box.setText("\n\n".join(lines) if lines else BAND_WARNINGS_NONE)
        box.exec()

    def next_step(self, page=None) -> tuple[str, int | str | None, str]:
        """(Turkish text, window index / "wizard" / None for 'make the report', button text) for
        the first thing the project still lacks. The pages show it as text only."""
        p = self.project
        here = PAGE_INDEX.get(type(page).__name__) if page is not None else None

        def go(text: str, index: int):
            return text, index, "" if index == here else tr("{0} sayfasını aç →").format(SECTIONS[index])

        if not p.factors:
            return (tr("Yeni tasarım sihirbazını başlatın: amaç, yanıtlar, faktörler ve tasarım adım adım seçilir."),
                    "wizard", tr("Yeni tasarım sihirbazı →"))
        if p.validate_factors():
            return go(tr("Faktör tablosunun altındaki kırmızı uyarıları düzeltin."), FACTORS)
        if not p.responses:
            return go(tr("Yanıtlar sayfasında ölçeceğiniz sonuçları tanımlayın (veya sihirbazı kullanın)."), RESPONSES)
        if p.validate_responses():
            return go(tr("Yanıt tablosunun altındaki kırmızı uyarıları düzeltin."), RESPONSES)
        if not p.worksheet:
            return (tr("Tasarım sihirbazında bir tasarım seçip 'Bitir'e basın: çalışma tablosu oluşturulur."),
                    "wizard", tr("Tasarım sihirbazı →"))
        if not any(p.numeric_count(n) >= 2 for n in p.response_names):
            return go(tr("Deneyleri Çalışma Sırası'na göre yapın ve ölçtüğünüz değerleri çalışma tablosunun yeşil "
                      "başlıklı yanıt sütunlarına girin (eksikler boş kalabilir)."), WORKSHEET)
        if self.fits is None:
            return go(tr("Analiz sayfasında 'Modeli uydur' düğmesine basın."), ANALYSIS)
        if not any((p.goals.get(n) or {}).get("goal", "none") != "none" for n in p.response_names):
            return go(tr("Optimizasyon sayfasında en az bir yanıt için amaç seçin (Maksimize / Minimize / Hedef)."),
                      OPTIMIZE)
        if self.opt_result is None:
            return go(tr("Optimizasyon sayfasında 'Optimize et' düğmesine basın."), OPTIMIZE)
        return (tr("Sonuçlar hazır: raporu oluşturun (HTML / PDF) ve projeyi kaydedin (Ctrl+S)."), None,
                tr("Rapor oluştur..."))

    def toggle_page_help(self) -> None:
        page = self.current_page()
        if page is not None:
            page.show_help(not page.help_panel.isVisible())

    # --- report ------------------------------------------------------------
    def report_reason(self) -> str | None:
        """Why a report cannot be made yet (None when it can)."""
        if not self.project.factors or self.project.validate_factors():
            return tr("Rapor için önce geçerli faktörler tanımlayın (Yeni tasarım sihirbazı).")
        return None

    def export_report_dialog(self) -> bool:
        reason = self.report_reason()
        if reason:
            self.show_message(tr("Rapor oluşturulamadı"), reason)
            return False
        start = str(self.default_save_path(tr("{0} - rapor").format(self.project.name) if self.project.name else "", tr("rapor"), ".pdf"))
        path, flt = QFileDialog.getSaveFileName(self, tr("Rapor oluştur"), start,
                                                tr("PDF belgesi (*.pdf);;Web sayfası (*.html)"))
        if not path:
            return False
        if not path.lower().endswith((".pdf", ".html", ".htm")):
            path += ".html" if "html" in flt else ".pdf"
        return self.export_report(path)

    def export_report(self, path) -> bool:
        """Write the report (HTML or PDF, by suffix) for the current project, fits and optimum.
        The charts and HTML (several seconds of matplotlib) are built in the worker thread on a
        snapshot; the file is written in the UI thread. Returns True when the job started;
        ``self.last_report`` is the written path once it finished."""
        reason = self.report_reason()
        if reason:
            self.show_message(tr("Rapor oluşturulamadı"), reason)
            return False
        from doe_gui import report

        path = Path(path)
        opt_page = self.built("OptimizePage")
        view = opt_page.report_view() if opt_page is not None else {}
        snapshot, fits, opt = Project.from_dict(self.project.to_dict()), self.fits, self.opt_result
        self.last_report = None

        def done(built):
            # the file is written here, in the UI thread (QTextDocument layout), in small steps with
            # the event loop running between them (the window stays responsive; the pages
            # stay locked until the last page is written)
            self.status(tr("Rapor dosyası yazılıyor..."))
            try:
                self.last_report = yield from report.save_report_steps(*built, path)
            except Exception as e:  # noqa: BLE001 - shown as a Turkish message
                self.show_error(tr("Rapor oluşturulamadı"), e)
                return
            self.status(tr("Rapor kaydedildi: {path}").format(path=path))
            self.update_next_steps()   # the dashboard's Raporla step is done now

        return self.run_job(tr("Rapor hazırlanıyor..."), lambda: report.build_report(snapshot, fits, opt, view),
                            done, lambda e: self.show_error(tr("Rapor oluşturulamadı"), e))

    def set_fits(self, fits) -> None:
        self.fits = fits
        self.opt_result = None
        self._update_status_segments()
        for name, method in (("AnalysisPage", "show_results"), ("OptimizePage", "show_result")):
            page = self.built(name)
            if page is not None:
                getattr(page, method)()
        self._refresh_overview()
        self.update_next_steps()

    def set_opt_result(self, res) -> None:
        self.opt_result = res
        self.page_by_name("OptimizePage").show_result()
        analysis = self.built("AnalysisPage")
        if analysis is not None:
            analysis.show_optimum()
        self._refresh_overview()
        self.update_next_steps()

    def _refresh_overview(self) -> None:
        notes = self.built("NotesPage")
        if notes is not None:
            notes.refresh()

    def _update_title(self) -> None:
        name = self.project.name or tr("Adsız")
        self.setWindowTitle(f"{name}{' *' if self.dirty else ''} — {APP_NAME}")
        state = STATUS_UNSAVED if self.dirty else (STATUS_SAVED if self.path else STATUS_NOT_SAVED_YET)
        self.status_project.setText(name)
        self.status_save.setText(state)
        self._update_status_segments()

    def _update_status_segments(self) -> None:
        """Design type, number of runs and the first fitted response's R2 / adjusted R2: values the
        project and the engine's fit already hold (``summary['R2']``, ``summary['R2adj']``)."""
        p = self.project
        has_design = bool(p.worksheet) or bool(p.design.get("imported"))
        self.status_design.setText(STATUS_DESIGN.format(design_label(p.design) if has_design else STATUS_EMPTY))
        self.status_runs.setText(STATUS_RUNS.format(len(p.worksheet) if p.worksheet else STATUS_EMPTY))
        if self.fits:
            resp, fr = next(iter(self.fits.items()))
            s = fr.model.summary
            self.status_fit.setText(STATUS_FIT.format(resp, fmt(s["R2"]), fmt(s["R2adj"])))
        else:
            self.status_fit.setText(STATUS_FIT_NONE)

    def _busy(self, busy: bool, label: str) -> None:
        """While a job runs, the pages (all editing) and every 'replace the project' action are
        locked; the sidebar stays usable so the user can look around. The reopen restore locks less:
        the start page, the recent list and the open/new actions stay usable, and using them cancels
        the restore (``set_project``)."""
        if not busy:
            self._restoring = False
        restoring = busy and self._restoring
        self.progress.setVisible(busy)
        self.cancel_button.setVisible(busy)
        if busy:
            self.progress.setRange(0, 0)   # indeterminate until the job reports a fraction
        for i, page in enumerate(self.pages):
            if page is not None:
                page.setEnabled(not busy or (restoring and i == START))
        for a in self.project_actions:
            a.setEnabled(not busy or (restoring and bool(a.property("replaces"))))
        self.recent_menu.setEnabled(not busy or restoring)
        self._update_undo_actions()
        if busy:
            self.status(label)

    def _progress(self, fraction: float) -> None:
        self.progress.setRange(0, PROGRESS_STEPS)
        self.progress.setValue(int(round(PROGRESS_STEPS * min(max(fraction, 0.0), 1.0))))

    def cancel_job(self) -> bool:
        """İptal: stop the running job. Its result never reaches the project (engine jobs work on
        snapshots and the late result is dropped), so the project is exactly as before the run."""
        if not self.tasks.cancel():
            return False
        self.status(STATUS_CANCELLED)
        return True

    def editing_enabled(self) -> bool:
        """False while a background job runs (the pages are locked)."""
        return all(p.isEnabled() for p in self.pages if p is not None)

    def _state_key(self) -> dict:
        """A copy of the project's content to compare with later (``==``; QA3 D7: a JSON dump of
        a 5000-row worksheet took a second on every job start and finish)."""
        return copy_state(vars(self.project))

    def run_job(self, label: str, fn, on_done, on_error, on_cancel=None) -> bool:
        """Run ``fn`` in the background; apply its result only if the project is still the
        same object with the same content as when the job started (and ``self.fits`` is the
        same object). Otherwise the result is dropped with a status note: results computed from
        an older state must never be shown as the current project's numbers."""
        if self.tasks.busy:
            self.status(tr("Bir hesaplama sürüyor; bitmesini bekleyin."))
            return False
        if self.tasks.stopping:
            self.status(STATUS_STOPPING)
            return False
        project, key, fits = self.project, self._state_key(), self.fits

        def stale() -> bool:
            return self.project is not project or self.fits is not fits or self._state_key() != key

        def done(result):
            if not shiboken6.isValid(self):
                return  # the window was deleted while the job ran: nothing left to show it in
            if stale():
                self.status(tr("Hesaplama sürerken proje değişti; sonuç kullanılmadı. Lütfen yeniden çalıştırın."))
                self.stale_results += 1
                return
            return on_done(result)   # a generator continues in the UI thread (TaskRunner)

        def failed(exc):
            if not shiboken6.isValid(self):
                return
            if stale():
                self.status(tr("Hesaplama sürerken proje değişti; sonuç kullanılmadı."))
                self.stale_results += 1
                return
            on_error(exc)

        self.tasks.run(label, fn, done, failed, on_cancel)
        return True

    def _refuse_while_busy(self, replacing: bool = False) -> bool:
        """Show 'a calculation is running' and return True while a job runs. ``replacing``: the caller
        replaces the open project, which the reopen restore does not block (``set_project`` cancels it)."""
        if self.tasks.busy and not (replacing and self._restoring):
            self.show_message(APP_NAME, tr("Bir hesaplama sürüyor. Bitince yeniden deneyin."))
            return True
        return False

    def status(self, text: str) -> None:
        self.status_label.setText(text)

    # --- undo / redo -----------------------------------------------------------
    def _snapshot(self) -> dict:
        return copy_state(vars(self.project))

    def _reset_baseline(self) -> None:
        self._baseline = self._snapshot()
        self._pending_undo: tuple[str, str | None] | None = None
        self._last_merge: str | None = None

    def record_undo(self, label: str, merge: str | None = None) -> None:
        """Name the change about to be made (call just before it). The step itself is taken by
        ``mark_dirty``: EVERY change of the project's inputs since the previous step becomes
        an undo step, named or not, so an undo can never silently revert an edit that was not
        part of the step it names. Consecutive edits with the same ``merge`` key (typing a
        name, spinning a setting) form one step."""
        self._pending_undo = (label, merge)

    def _capture_undo(self) -> bool:
        """Take the pending undo step if the project changed since the last one; True if it did."""
        state = self._snapshot()
        if state == self._baseline:
            self._pending_undo = None
            return False
        label, merge = self._pending_undo or (tr("değişiklik"), None)
        self._pending_undo = None
        if not (merge and merge == self._last_merge and self.undo_stack):
            self.undo_stack.append((label, self._baseline))
            del self.undo_stack[:-MAX_UNDO]
        self.redo_stack.clear()
        self._last_merge = merge
        self._baseline = state
        self._update_undo_actions()
        return True

    def _step(self, source: list, target: list, verb: str) -> bool:
        if self._refuse_while_busy():
            return False
        self._capture_undo()  # an edit not yet followed by mark_dirty is a step of its own
        current = self._snapshot()
        while source and source[-1][1] == current:  # a recorded edit that changed nothing
            source.pop()
        if not source:
            self._update_undo_actions()
            return False
        label, state = source.pop()
        target.append((label, current))
        self.project.__dict__.update(copy_state(state))
        self._reset_baseline()
        # fits depend on the data and the model settings only; the optimum also on the goals
        changed = {k for k in state if state[k] != current.get(k)}
        if changed & {"factors", "responses", "worksheet", "fit"}:
            self.mark_dirty(force=True)
        else:
            self.mark_dirty(invalidate=False, force=True)
            if changed & {"goals", "optimizer"}:
                self.opt_result = None
        self.refresh_all()
        self._update_undo_actions()
        self.status(f"{verb}: {label}")
        return True

    def undo(self) -> bool:
        return self._step(self.undo_stack, self.redo_stack, tr("Geri alındı"))

    def redo(self) -> bool:
        return self._step(self.redo_stack, self.undo_stack, tr("Yinelendi"))

    def clear_undo(self) -> None:
        self.undo_stack.clear()
        self.redo_stack.clear()
        self._update_undo_actions()

    def _update_undo_actions(self) -> None:
        if not hasattr(self, "undo_action"):
            return
        busy = self.tasks.busy
        for action, stack, verb in ((self.undo_action, self.undo_stack, tr("Geri al")),
                                    (self.redo_action, self.redo_stack, tr("Yinele"))):
            action.setEnabled(bool(stack) and not busy)
            action.setText(f"{verb}: {stack[-1][0]}" if stack else verb)

    # --- dialogs (recorded instead of shown when not interactive) -----------------
    def show_message(self, title: str, text: str) -> None:
        self.messages.append((title, text))
        if self.interactive:
            box = self._box(QMessageBox.Warning, title, text)
            box.exec()
            box.deleteLater()

    def _box(self, icon, title: str, text: str) -> QMessageBox:
        """Message box with plain-text content (messages quote user and file data); in front of
        the wizard while it is open."""
        parent = self.wizard if self.wizard is not None and self.wizard.isVisible() else self
        box = QMessageBox(icon, title, "", parent=parent)
        box.setTextFormat(Qt.PlainText)
        box.setText(text)
        return box

    def show_error(self, title: str, exc: BaseException) -> None:
        self.show_message(title, error_message(exc))

    def confirm(self, text: str) -> bool:
        if not self.interactive:
            self.messages.append((tr("Onay"), text))
            return True
        box = self._box(QMessageBox.Question, APP_NAME, text)
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.exec()
        yes = box.standardButton(box.clickedButton()) == QMessageBox.Yes
        box.deleteLater()  # on-demand dialogs must not stay alive as children of the window
        return yes

    def ask(self, text: str, yes_text: str, no_text: str) -> bool:
        """A question with Turkish button texts (``yes_text`` does it, ``no_text`` is the safe
        default, also for Escape). Recorded and answered yes when not interactive, as ``confirm``."""
        if not self.interactive:
            self.messages.append((tr("Onay"), text))
            return True
        box = self._box(QMessageBox.Question, APP_NAME, text)
        yes = box.addButton(yes_text, QMessageBox.DestructiveRole)
        no = box.addButton(no_text, QMessageBox.RejectRole)
        box.setDefaultButton(no)
        box.setEscapeButton(no)
        box.exec()
        answer = box.clickedButton() is yes
        box.deleteLater()
        return answer

    def choose(self, text: str, options: list[tuple[str, str]], default: str) -> str:
        """A question with several Turkish buttons (``options``: key, button text); returns the
        key of the one clicked, ``default`` for Escape. Not interactive: recorded, and answered
        with the next of ``self.answers`` or else the first option (as ``ask`` says yes)."""
        if not self.interactive:
            self.messages.append((tr("Soru"), text))
            return self.answers.pop(0) if self.answers else options[0][0]
        box = self._box(QMessageBox.Question, APP_NAME, text)
        buttons = {box.addButton(label, QMessageBox.AcceptRole if key != default else QMessageBox.RejectRole): key
                   for key, label in options}
        escape = next(b for b, k in buttons.items() if k == default)
        box.setDefaultButton(escape)
        box.setEscapeButton(escape)
        box.exec()
        answer = buttons.get(box.clickedButton(), default)
        box.deleteLater()
        return answer

    @staticmethod
    def _stamp(path) -> tuple | None:
        try:
            st = os.stat(path)
        except OSError:
            return None
        return st.st_mtime_ns, st.st_size

    def changed_on_disk(self) -> bool:
        """True when the project's file was written by someone else (another window or
        program) since this window opened or saved it (QA4 D10). A file that is gone counts as
        unchanged: saving recreates it and overwrites nothing."""
        if self.path is None or self._disk_stamp is None:
            return False
        now = self._stamp(self.path)
        return now is not None and now != self._disk_stamp

    def maybe_save(self) -> bool:
        """True when it is fine to drop the current project."""
        if not self.dirty or not self.interactive:
            return True
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Question)
        box.setTextFormat(Qt.PlainText)
        box.setWindowTitle(APP_NAME)
        box.setText(tr("'{0}' projesinde kaydedilmemiş değişiklikler var.").format(self.project.name))
        box.setInformativeText(tr("Değişiklikleri kaydetmek istiyor musunuz?"))
        save = box.addButton(tr("Kaydet"), QMessageBox.AcceptRole)
        discard = box.addButton(tr("Kaydetme"), QMessageBox.DestructiveRole)
        box.addButton(tr("İptal"), QMessageBox.RejectRole)
        box.exec()
        clicked = box.clickedButton()
        box.deleteLater()
        if clicked is save:
            return self.save_project()
        return clicked is discard

    # --- design wizard ------------------------------------------------------------
    def new_design(self):
        """Start a new design: an empty project (after asking to save the current one, unless it
        is still empty) and the wizard on it."""
        if self._refuse_while_busy(replacing=True):
            return None
        p = self.project
        if p.factors or p.responses or p.worksheet:
            if not self.maybe_save():
                return None
            self.set_project(Project(), None)
        return self.open_wizard()

    def open_wizard(self):
        """The design wizard on a copy of the open project (pre-filled from it). Modal when
        interactive; tests and screenshots get the dialog shown non-modally and drive it."""
        if self._refuse_while_busy():
            return None
        from doe_gui.wizard import DesignWizard

        self.discard_wizard()
        self.wizard = DesignWizard(self)
        if self.interactive:
            self.wizard.exec()
            return self.wizard
        self.wizard.show()
        return self.wizard

    def discard_wizard(self) -> None:
        """Delete the previous wizard dialog now (not deleteLater: outside an event loop, e.g. in
        tests, pending deletes pile up and every theme switch re-polishes all of them). Safe:
        the wizard cannot be re-opened while one of its jobs runs (_refuse_while_busy)."""
        old, self.wizard = self.wizard, None
        if old is not None:
            if shiboken6.isValid(old):
                old.skip_confirm = True   # deleting is not the user's Kapat: no question
                old.close()
                shiboken6.delete(old)

    def apply_wizard(self, wizard_project: Project, result: dict) -> None:
        """Bitir: one undo step 'Tasarım sihirbazı' that takes the wizard's factors, responses,
        goals, constraints and design settings and the generated worksheet, then opens the worksheet."""
        from doe_gui import engine

        self.record_undo(tr("Tasarım sihirbazı"))
        p, w = self.project, Project.from_dict(wizard_project.to_dict())
        p.factors, p.responses, p.goals = w.factors, w.responses, w.goals
        p.design, p.optimizer, p.constraints = w.design, w.optimizer, w.constraints
        # per-response models follow factor/response renames made in the wizard (grids.update_models)
        p.fit["models"] = w.fit.get("models") or {}
        p.design.pop("imported", None)  # the worksheet is now a generated design, not an imported one
        model = result["request"].get("model")
        if model:
            p.fit["model"] = model  # the analysis fits the model the design was chosen for
        engine.apply_design(p, result)
        self.mark_dirty()
        self.refresh_all()
        self.go_to(WORKSHEET)
        self.status(" ".join([tr("Tasarım oluşturuldu: {0} deney. Deneyleri Çalışma Sırası'na göre yapın.").format(len(result['rows'])), *engine.design_notes(result)]))

    def add_constraint(self) -> bool:
        """Tasarım → Deney bölgesi kısıtı ekle: open the Faktörler window and add a constraint row
        there (one undo step). The constraint section is shown only while the project has one."""
        from doe_gui.project import MAX_CONSTRAINTS

        if not any(f.get("kind", "continuous") != "categorical" for f in self.project.factors):
            self.show_message(tr("Kısıt eklenemedi"), tr("Kısıt için önce en az bir nicel faktör tanımlayın."))
            return False
        if len(self.project.constraints) >= MAX_CONSTRAINTS:
            self.show_message(tr("Kısıt eklenemedi"), tr("En çok {MAX_CONSTRAINTS} kısıt girilebilir.").format(MAX_CONSTRAINTS=MAX_CONSTRAINTS))
            return False
        self.go_to(FACTORS)
        page = self.page_by_name("FactorsPage")
        page.constraints.add_constraint()
        page.refresh()
        return True

    def generate_design(self, settings: dict | None = None) -> bool:
        """Rebuild the worksheet from the current design settings (``project.design``) in the
        background, without the wizard (same path as the wizard's Bitir). Measured responses are
        replaced; the caller confirms. ``settings`` (the dashboard's design cards) are laid over the
        design settings of the snapshot only: the open project changes in ``apply_wizard``, as one
        undo step, once the job has succeeded."""
        from doe_gui import engine

        snapshot = Project.from_dict(self.project.to_dict())
        if settings:
            snapshot.design = {**snapshot.design, **settings}
        return self.run_job(tr("Tasarım oluşturuluyor..."), lambda: engine.generate_design(snapshot),
                            lambda result: self.apply_wizard(snapshot, result),
                            lambda e: self.show_error(tr("Tasarım oluşturulamadı"), e))

    # --- file operations ---------------------------------------------------
    def set_project(self, project: Project, path: Path | None) -> None:
        """Show ``project``; if any window fails to display it, the previous project is restored
        and the error re-raised (callers turn it into a Turkish message)."""
        old = (self.project, self.path, self.dirty, self.fits, self.opt_result, self.last_report, self.demo)
        self._pending_restore = None
        if self._restoring:
            self.tasks.cancel()   # the previous project's restore: silently, its result belongs to nobody now
        self.project = project
        if project.derived_formulas():   # only then: no grids/doe import for a project without formulas (start-up)
            from doe_gui.grids import seed_deleted_refs

            seed_deleted_refs(project)   # a loaded formula that names a missing item: a deleted one
        self.demo = None
        self.path = Path(path) if path else None
        self._disk_stamp = self._stamp(self.path) if self.path else None
        self.dirty = False
        self.fits = None
        self.opt_result = None
        self.last_report = None   # a report belongs to the project it was made for
        self.clear_undo()
        self._reset_baseline()
        try:
            self.refresh_all()
        except Exception:
            self.project, self.path, self.dirty, self.fits, self.opt_result, self.last_report, self.demo = old
            self._reset_baseline()
            self.refresh_all()
            raise

    def new_project(self) -> bool:
        if self._refuse_while_busy(replacing=True) or not self.maybe_save():
            return False
        self.set_project(Project(), None)
        self.go_to(START)
        self.status(tr("Yeni proje: 'Yeni tasarım (sihirbaz)' ile başlayın."))
        return True

    def open_project_dialog(self) -> None:
        if self._refuse_while_busy(replacing=True) or not self.maybe_save():
            return
        path, _ = QFileDialog.getOpenFileName(self, tr("Proje aç"), str(self.browse_dir()), FILE_FILTER)
        if path:
            self.open_project(path, ask=False)

    def open_project(self, path, ask: bool = True) -> bool:
        if self._refuse_while_busy(replacing=True) or (ask and not self.maybe_save()):
            return False
        try:
            project = Project.load(path)
            self.set_project(project, Path(path))
        except Exception as e:  # noqa: BLE001 - any failure keeps the current project
            self.show_error(tr("Proje açılamadı"), e)
            self._forget_recent(str(path))
            return False
        self._add_recent(str(Path(path).resolve()))
        self.go_to(WORKSHEET if self.project.worksheet else START)
        self.status(tr("Proje açıldı: {path}").format(path=path))
        self.restore_results()
        return True

    def restore_results(self) -> bool:
        """Recompute the model and the optimum of a just-opened project from its stored data and
        settings, as Analiz's 'Modeli uydur' and Optimizasyon's 'Optimize et' compute them, in one
        background job (no message box: a project that cannot be fitted simply opens unfitted, as
        before). The file stores inputs only (``project.py``: results never disagree with the data),
        so the same inputs give bit-identical numbers. The optimum is computed only when a goal is
        set; one that fails (e.g. an unfinished Monte Carlo setting) leaves the fit on screen. The
        checks mirror ``analysis_page.fit_reason`` / ``optimize_page.optimize_reason`` (those
        modules import matplotlib; opening a project must not). Its warnings are the ones 'Modeli uydur'
        shows: on Analiz, behind the bell and, in short, in the status line (no message box on open)."""
        if self.tasks.stopping and not self.tasks.busy:
            return self._defer_restore(self.restore_results)
        p = self.project
        names = p.response_names
        if (not p.factors or p.validate_factors() or not p.worksheet
                or not any(p.numeric_count(n) >= 2 for n in names)):
            return False
        goals = any((p.goals.get(n) or {}).get("goal", "none") != "none" for n in names)
        from doe_gui import engine

        try:
            snapshot = Project.from_dict(p.to_dict())
        except Exception:  # noqa: BLE001 - a project the checks refuse opens unfitted, as before
            return False

        def job():
            fits = engine.fit_all(snapshot)
            if not goals or not fits:
                return fits, None
            try:
                return fits, engine.run_optimization(snapshot, fits)
            except Exception:  # noqa: BLE001 - the user sees the reason on 'Optimize et'
                return fits, None

        def done(out):
            fits, res = out
            self.set_fits(fits)
            if res is not None:
                self.set_opt_result(res)
            self.status(self._restored_status(RESULTS_RESTORED if res is not None else MODEL_RESTORED))

        def failed(_exc):
            self.status(RESTORE_FAILED)

        return self._run_restore(tr("Model uyduruluyor..."), job, done, failed)

    def _restored_status(self, text: str) -> str:
        """``text`` plus what the Analiz 'Modeli uydur' path reports beside the numbers: the responses left
        out for lack of data and, when there are model warnings, where to read them."""
        skipped = [n for n in self.project.response_names if self.fits is not None and n not in self.fits]
        if skipped:
            text += tr(" (veri yok, atlandı: {0})").format(", ".join(skipped))
        if self.model_warnings():
            text += " " + RESTORE_WARNINGS
        return text

    def _run_restore(self, label: str, fn, on_done, on_error) -> bool:
        """``run_job`` for the reopen restore: marked so that opening another project cancels it."""
        self._restoring = True   # before run_job: its busy signal reads it (_busy)
        if not self.run_job(label, fn, on_done, on_error):
            self._restoring = False
            return False
        return True

    def _defer_restore(self, start) -> bool:
        """A cancelled restore's worker is still returning (``tasks.stopping``): run ``start`` once it has,
        if this project is still open. ``start`` takes its snapshot then, so edits made meanwhile count."""
        self._pending_restore = (self.project, start)
        return True

    def _run_pending_restore(self) -> None:
        pending, self._pending_restore = self._pending_restore, None
        if pending is not None and pending[0] is self.project and not self.tasks.busy:
            pending[1]()

    def save_project(self) -> bool:
        if self.path is None:
            return self.save_project_as()
        if self.changed_on_disk():
            answer = self.choose(
                tr(
                    "Proje dosyası, siz açtıktan veya son kaydettikten sonra başka bir pencere ya da program "
                    "tarafından değiştirildi:\n{0}\n\nÜzerine yazarsanız oradaki değişiklikler kaybolur. Projeyi "
                    "başka bir adla kaydedebilirsiniz.").format(self.path),
                [("overwrite", tr("Üzerine yaz")), ("save_as", tr("Farklı kaydet...")), ("cancel", tr("Vazgeç"))], "cancel")
            if answer == "cancel":
                self.status(tr("Kaydedilmedi: dosya başka bir yerde değiştirilmiş."))
                return False
            if answer == "save_as":
                return self.save_project_as()
        return self.save_to(self.path)

    def save_project_as(self) -> bool:
        start = str(self.default_save_path(self.project.name, tr("proje"), FILE_SUFFIX))
        path, _ = QFileDialog.getSaveFileName(self, tr("Projeyi kaydet"), start, FILE_FILTER)
        if not path:
            return False
        if not path.lower().endswith(FILE_SUFFIX):
            path += FILE_SUFFIX
        return self.save_to(Path(path))

    def save_to(self, path: Path) -> bool:
        try:
            self.project.save(path)
        except Exception as e:  # noqa: BLE001
            self.show_error(tr("Proje kaydedilemedi"), e)
            return False
        self.path = Path(path)
        self._disk_stamp = self._stamp(self.path)
        self.dirty = False
        self._add_recent(str(self.path.resolve()))
        # a save changes the title, the tree and the overview, not the data: no page rebuild and
        # no chart redraw (QA4 D2: 5.6 s on a 2000-row sheet)
        self._update_title()
        self._update_tree()
        self.update_next_steps()
        self._refresh_overview()
        self.status(tr("Kaydedildi: {path}").format(path=path))
        return True

    def open_example(self) -> bool:
        if self._refuse_while_busy(replacing=True) or not self.maybe_save():
            return False
        try:
            from doe_gui import engine

            project = engine.example_project()
            self.set_project(project, None)
        except Exception as e:  # noqa: BLE001
            self.show_error(tr("Örnek proje açılamadı"), e)
            return False
        self.dirty = False
        self.go_to(WORKSHEET)
        self.status(tr("Örnek proje yüklendi: tasarım ve simüle ölçümler hazır. Analiz sayfasına geçebilirsiniz."))
        return True

    def open_demo(self, key: str, lang: str | None = None) -> bool:
        """Open the bundled demo ``key`` in ``lang`` (default: the UI language, English when that language
        has no file: ``resources.demo_for_language``) as a new, unsaved project:
        no file path (Kaydet asks for one, so the bundled file is never overwritten) and no recent-list
        entry. The files hold inputs only: the fit and the optimisation then run as one background job,
        exactly as Analiz's 'Modeli uydur' and Optimizasyon's 'Optimize et' compute them."""
        if self._refuse_while_busy(replacing=True) or not self.maybe_save():
            return False
        from doe_gui.resources import demo_for_language, demo_path

        lang, path = (lang, demo_path(key, lang)) if lang else demo_for_language(key, i18n.language())
        try:
            project = Project.load(path)
            self.set_project(project, None)
        except Exception as e:  # noqa: BLE001 - any failure keeps the current project
            self.show_error(DEMO_OPEN_FAILED, e)
            return False
        self.demo = (key, lang)
        self.go_to(START)
        self.update_next_steps()   # the Pano's synthetic-data tag
        start = self.built("StartPage")
        if start is not None:
            start.scroll.verticalScrollBar().setValue(0)
        self.status(DEMO_RUNNING)
        return self._restore_demo()

    def _restore_demo(self) -> bool:
        """The demo's fit and optimisation (``open_demo``), a reopen restore like ``restore_results``."""
        if self.tasks.stopping and not self.tasks.busy:
            return self._defer_restore(self._restore_demo)
        from doe_gui import engine

        snapshot = Project.from_dict(self.project.to_dict())

        def job():
            fits = engine.fit_all(snapshot)
            return fits, engine.run_optimization(snapshot, fits)

        def done(out):
            fits, res = out
            self.set_fits(fits)
            self.set_opt_result(res)
            self.status(self._restored_status(DEMO_DONE))

        return self._run_restore(DEMO_RUNNING, job, done, lambda e: self.show_error(DEMO_CALC_FAILED, e))

    # --- recent files --------------------------------------------------------
    def recent_files(self) -> list[str]:
        v = self.settings.value("recent_files", [])
        if isinstance(v, str):
            v = [v]
        return [str(x) for x in (v or [])]

    def _store_recent(self, files: list[str]) -> None:
        self.settings.setValue("recent_files", files[:MAX_RECENT])
        self.settings.sync()
        self._rebuild_recent_menu()

    def _add_recent(self, path: str) -> None:
        files = [f for f in self.recent_files() if f != path]
        self._store_recent([path] + files)
        self.settings.setValue("last_dir", str(Path(path).parent))

    def _forget_recent(self, path: str) -> None:
        self._store_recent([f for f in self.recent_files() if f != path])

    def forget_recent(self, path: str) -> None:
        """Drop a project from the recent list (the start page's row menu); the file is untouched."""
        self._forget_recent(path)

    def default_save_path(self, name: str, fallback: str, suffix: str) -> Path:
        """Absolute default path for a save dialog (QA3 D8): the project's folder when it has
        been saved, else the Preferences default folder, else the last used folder (``_last_dir``: Documents at first); the file
        name is the project name made valid for Windows (``safe_file_name``)."""
        folder = self.path.parent if self.path is not None and self.path.parent.is_dir() else self.browse_dir()
        return folder.absolute() / (safe_file_name(name, fallback) + suffix)

    def _last_dir(self) -> Path:
        d = self.settings.value("last_dir", "")
        return Path(d) if d and Path(d).is_dir() else Path.home() / "Documents"

    # --- Düzen > Tercihler (app settings, never project data) -----------------------
    def default_dir(self) -> Path | None:
        """The default project folder chosen in Preferences, or None (unset, or the folder is gone)."""
        d = str(self.settings.value("default_dir", "") or "")
        return Path(d) if d and Path(d).is_dir() else None

    def browse_dir(self) -> Path:
        """Where an Open / Save / import dialog starts: the default project folder, else the last used one."""
        return self.default_dir() or self._last_dir()

    def set_default_dir(self, folder: str) -> None:
        self.settings.setValue("default_dir", str(folder or ""))
        self.settings.sync()

    def language_choice(self) -> str:
        """The language stored for the next start (the running one until a choice is made)."""
        return i18n.stored_language(self.settings) or i18n.language()

    def set_language_choice(self, code: str) -> bool:
        """Store the UI language. It applies on restart: True when it differs from the running one."""
        code = i18n.normalize(code) or i18n.FALLBACK
        self.settings.setValue(i18n.SETTING_KEY, code)
        self.settings.sync()
        self.restart_required = code != i18n.language()
        return self.restart_required

    def clear_recent(self) -> None:
        self._store_recent([])

    def preferences_state(self) -> dict:
        """The Preferences values as they are now (what Cancel puts back)."""
        return {"language": self.language_choice(), "language_stored": str(self.settings.value(i18n.SETTING_KEY, "") or ""),
                "theme": self.theme_choice,
                "default_dir": str(self.settings.value("default_dir", "") or ""),
                "tip_dismissed": self.start_tip_dismissed(), "recent": self.recent_files()}

    def restore_preferences(self, state: dict) -> None:
        self.set_theme_choice(state["theme"])
        self.set_default_dir(state["default_dir"])
        if state["language_stored"]:
            self.set_language_choice(state["language_stored"])
        else:                                   # never chosen: back to the OS-locale default
            self.settings.remove(i18n.SETTING_KEY)
            self.restart_required = False
        if self.start_tip_dismissed() != state["tip_dismissed"]:
            self.set_start_tip_dismissed(state["tip_dismissed"])
        if self.recent_files() != state["recent"]:
            self._store_recent(list(state["recent"]))

    def show_preferences(self):
        """Düzen > Tercihler (Ctrl+,). Returns the dialog (run modally when interactive)."""
        from doe_gui.preferences import PreferencesDialog

        dlg = PreferencesDialog(self)
        if self.interactive:
            dlg.exec()
            dlg.deleteLater()
        return dlg

    @staticmethod
    def restart_command(path=None) -> tuple[str, list[str]]:
        """(program, arguments) that start a fresh copy of the app: the frozen exe itself, else
        ``python -m doe_gui``; ``path`` (a saved project) is passed along."""
        import sys

        args = [] if getattr(sys, "frozen", False) else ["-m", "doe_gui"]
        if path:
            args.append(str(path))
        return sys.executable, args

    def restart_now(self) -> bool:
        """Relaunch the app (the language change applies on restart) after offering to save unsaved work.
        False when the user cancelled or the new process could not be started."""
        if self._refuse_while_busy() or not self.maybe_save():
            return False
        program, args = self.restart_command(self.path if self.path is not None and self.path.exists() else None)
        if not self.start_detached(program, args):
            return False
        self._restarting = True
        self.close()
        return True

    @staticmethod
    def start_detached(program: str, args: list[str]) -> bool:
        """Start a process that outlives this one (a seam for tests: they replace it)."""
        from PySide6.QtCore import QProcess

        return bool(QProcess.startDetached(program, args))

    # --- dashboard tip card (an app setting, never project data) ----------------
    def start_tip_dismissed(self) -> bool:
        # an ini file hands back the text "true"/"false", the registry a bool
        return str(self.settings.value("start_tip_dismissed", False)).lower() == "true"

    def set_start_tip_dismissed(self, dismissed: bool) -> None:
        self.settings.setValue("start_tip_dismissed", bool(dismissed))
        self.settings.sync()
        self.pages[START].refresh_tip()

    def show_start_tip(self) -> None:
        """Görünüm > Başlangıç ipucunu göster: bring the dismissed tip card back and show the start page."""
        self.set_start_tip_dismissed(False)
        self.go_to(START)

    # --- help ------------------------------------------------------------
    def show_quickstart(self) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle(tr("Hızlı başlangıç"))
        v = QVBoxLayout(dlg)
        b = QTextBrowser()
        b.setHtml(QUICKSTART_HTML)
        v.addWidget(b)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(dlg.reject)
        bb.button(QDialogButtonBox.Close).setText(tr("Kapat"))
        v.addWidget(bb)
        dlg.resize(640, 520)
        dlg.exec()
        dlg.deleteLater()

    def show_about(self):
        """Hakkında (on the menu bar, beside Yardım): the credits dialog (``doe_gui.about``); returns it (shown modally
        when interactive)."""
        from doe_gui.about import about_dialog

        dlg = about_dialog(self)
        if self.interactive:
            dlg.exec()
            dlg.deleteLater()
        return dlg

    def closeEvent(self, event) -> None:
        if self._restarting or self.maybe_save():
            self.tasks.cancel()   # a running job's result has no window left to go to
            self.discard_wizard()
            event.accept()
        else:
            event.ignore()
