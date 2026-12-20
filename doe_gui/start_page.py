# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Start screen = the Proje Panosu (2.9): a compact hero banner, then two rows of two panels - the
quick-start tiles beside the recent projects, the experiment templates beside the factor / response table -
then the analysis section at the page's full width (the three charts and the optimisation summary in one
row, the worksheet preview under it), the dismissible tip, the "Örnek projeler" demo cards, "Nasıl
çalışır?". The credits are in Hakkında (menu bar). An opened demo shows a synthetic-data tag above the banner. No control repeats
another one on the page (the wizard and the file dialog are the quick-start tiles only). Built at start-up:
Qt only, no engine import (the templates go through ``MainWindow.generate_design`` / ``open_wizard``, which
import it lazily; the analysis charts import ``charts`` and ``engine`` inside the function, and only once a
fit exists)."""

from __future__ import annotations

import json
from pathlib import Path

import shiboken6
from PySide6.QtCore import QDateTime, QEvent, QSize, Qt, QTimer
from PySide6.QtGui import QFont, QFontMetrics, QImageReader
from PySide6.QtWidgets import (QBoxLayout, QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel,
                               QListWidget, QListWidgetItem, QMenu, QPushButton, QSizePolicy, QTableWidget,
                               QTableWidgetItem, QToolButton, QVBoxLayout, QWidget)

from doe_gui import anim, art, i18n, icons, theme
from doe_gui.resources import demo_for_language, demo_path
from doe_gui.dashboard import CARD_SETTINGS, DesignCard, ReflowGrid, selected_design
from doe_gui.gauge import Gauge
from doe_gui.pages.base import BasePage, ChipLabel, LatestJob, fmt, plain_label
from doe_gui.project import factor_levels
from doe_gui.segmented import SegmentedTabs
from doe_gui.texts import (DASH_ANALYSIS_MODES, DASH_ANALYSIS_TITLE, DASH_CARD_TIP, DASH_DATA_CONFIRM,
                           DASH_DESIGN_CARDS, DASH_HERO_TEXT, DASH_HERO_TITLE, DASH_ITEMS_EMPTY,
                           DASH_ITEM_KINDS, DASH_ITEMS_HEADERS, DASH_ITEMS_LEVELS, DASH_ITEMS_TITLE,
                           DASH_OPT_FOUND, DASH_PREVIEW_HEAD_RUN,
                           DASH_PREVIEW_HEAD_RUN_TIP, DASH_PREVIEW_MORE, DASH_PREVIEW_OPT,
                           DASH_PREVIEW_OPT_BEST, DASH_PREVIEW_SHEET, DASH_PREVIEW_TITLE, DASH_RECENT_ACTIONS,
                           DASH_RECENT_EMPTY, DASH_RECENT_FORGET, DASH_RECENT_TIME, DASH_RECENT_TITLE,
                           DASH_TEMPLATES_TITLE, GAUGE_TITLE, NEED_TWO_FACTORS, OPT_NO_RESULT,
                           OPT_RAW_LABEL, PREVIEW_CHART_FAILED, PREVIEW_NO_FIT, DASH_TIP_DISMISS, DASH_TIP_HINT,
                           DASH_TIP_CARD_TITLE, DASH_TIP_TEXT, DASH_TIP_TITLE, DEMO_CARDS, DEMO_META, DEMO_OPEN_LABEL, DEMO_OPEN_TIP,
                           DEMO_SECTION_TEXT, DEMO_SECTION_TITLE, DEMO_TAG, START_STEPS, TIPS_START, design_label)
from doe_gui.i18n import tr

TILES = (("wizard", tr("Yeni tasarım\n(sihirbaz)"), "new_design"),
         ("open", tr("Proje aç..."), "open_project_dialog"),
         ("example", tr("Örnek proje"), "open_example"))


NO_VALUE = "\u2014"        # an em dash: a field the project does not carry
MORE_GLYPH = "\u22ef"     # the icon-only row action: a horizontal ellipsis, not a word


def _file_time(path: str) -> str:
    """The file's last-change time in the UI language's format (``DASH_RECENT_TIME``); empty when the
    file is gone (a recent entry outlives its file)."""
    try:
        stamp = Path(path).stat().st_mtime
    except OSError:
        return ""
    return QDateTime.fromSecsSinceEpoch(int(stamp)).toString(DASH_RECENT_TIME)


TILE = QSize(190, 116)   # a start tile; it shares the panel's width, down to TILE_MIN_WIDTH (QA2 D6)
TILE_MIN_WIDTH = 150
TILE_ICON = 40


class _Tile(QToolButton):
    def sizeHint(self) -> QSize:
        return QSize(TILE)

    def minimumSizeHint(self) -> QSize:
        return QSize(TILE_MIN_WIDTH, TILE.height())


def _card(stage: str | None = None) -> QFrame:
    f = QFrame()
    f.setProperty("card", "true")
    if stage:
        f.setProperty("stage", stage)
    return f


def _inner_card(stage: str | None = None) -> QFrame:
    """A card inside a raised panel: the panel's fill, a 1 px edge, the inner radius (theme.py, ``inner``)."""
    f = _card(stage)
    f.setProperty("inner", "true")
    return f


def _pill(button: QPushButton, kind: str) -> QPushButton:
    """``kind`` is ``"solid"`` (the one filled primary action of a panel) or ``"outline"`` (secondary)."""
    button.setProperty("pill", kind)
    return button


def _title(text: str, name: str = "cardTitle") -> QLabel:
    lab = QLabel(text)
    lab.setObjectName(name)
    lab.setTextFormat(Qt.PlainText)
    return lab


def demo_meta(key: str) -> str:
    """'n faktör · n deney · design' of the demo ``key``, read from its Turkish file (both languages hold
    the same numbers); empty if the file cannot be read. Plain JSON: no engine import at start-up."""
    try:
        d = json.loads(demo_path(key, "tr").read_text(encoding="utf-8"))
        return DEMO_META.format(len(d["factors"]), len(d["worksheet"]), design_label(d["design"]))
    except (OSError, ValueError, KeyError, TypeError):
        return ""


def _levels_text(item: dict, factor: bool) -> str:
    """The "Seviye / Aralık" cell: the levels of a qualitative factor, the low - high range of a
    quantitative one, and nothing for a response (its goal lives in the Yanıtlar window)."""
    if not factor:
        return NO_VALUE
    if item.get("kind") == "categorical":
        levels = [v for v in factor_levels(item) if v]
        return ", ".join(levels) if levels else DASH_ITEMS_LEVELS.format(0)
    low, high = item.get("low"), item.get("high")
    if low is None or high is None:
        return NO_VALUE
    return f"{fmt(low)} \u2013 {fmt(high)}"


class _RowGrid(ReflowGrid):
    """The analysis row's grid. A ``ReflowGrid`` whose cells hold wrapped text is a height-for-width
    widget, and a box layout takes such a widget's *preferred* height for its minimum: in a page that is
    sized to its minimum (``PageScroll``) the row was then squeezed and the card below it pushed out of
    the panel. This grid answers with one plain minimum instead: the height its cells need at its
    current width."""

    def hasHeightForWidth(self) -> bool:
        return False

    def minimumSizeHint(self) -> QSize:
        hint = super().minimumSizeHint()
        lay = self.layout()
        if self.width() > 1 and lay.hasHeightForWidth():
            hint.setHeight(max(hint.height(), lay.minimumHeightForWidth(self.width())))
        return hint

    def sizeHint(self) -> QSize:
        return QSize(super().sizeHint().width(), self.minimumSizeHint().height())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self.updateGeometry()   # the minimum height follows the width


class HeroBanner(QFrame):
    """The banner at the top of the start page: a compact band (``DASH["hero_h"]``) with the title and one
    line of text on the left and - in a theme that has an art set - the wide decorative strip behind its
    right half (``art.ArtLabel``, scaled to the banner's height, right-aligned, hidden in a narrow window;
    the file fades to transparent on its left, so it never sits under the text). Every colour, the radius
    and the two type sizes come from ``theme.hero_qss``."""

    def __init__(self, parent=None):
        super().__init__(parent)
        sp = theme.SPACE
        self.setObjectName("heroBanner")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.setMinimumHeight(theme.DASH["hero_h"])
        # the art is a child outside the layout: it lies behind the text and follows the banner's box
        self.art = art.ArtLabel("hero", theme.CHROME["art_hero_w"])
        self.art.setParent(self)
        self._row = QHBoxLayout(self)
        self._row.setContentsMargins(sp["lg"], sp["md"], sp["lg"], sp["md"])
        self._row.setSpacing(sp["md"])
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addStretch(1)
        self.title_label = _title(DASH_HERO_TITLE, "heroTitle")
        self.title_label.setWordWrap(True)
        col.addWidget(self.title_label)
        self.text_label = plain_label(DASH_HERO_TEXT)
        self.text_label.setObjectName("heroText")
        self.text_label.setWordWrap(True)
        # room above and below the lines: descenders must not touch the label's edge rows
        self.text_label.setContentsMargins(0, sp["xs"], 0, sp["xs"])
        col.addWidget(self.text_label)
        col.addStretch(1)
        self._row.addLayout(col, 1)
        self.restyle()

    def _aspect(self) -> float:
        """Width / height of the art file (0 when it cannot be read): the strip is scaled by height."""
        size = QImageReader(str(art.path("hero"))).size()
        return size.width() / size.height() if size.isValid() and size.height() > 0 else 0.0

    def _place_art(self) -> None:
        """Right-align the art along the banner's bottom edge and keep the text clear of its drawn part.
        The strip is scaled to ``DASH["hero_h"]``, not to the banner's own height, so a banner that grows
        with wrapped text does not grow the art (and with it the room the text loses)."""
        sp = theme.SPACE
        h = min(theme.DASH["hero_h"], self.height())
        w = min(round(h * self._aspect()), theme.CHROME["art_hero_w"], self.width())
        if self.width() < theme.DASH["reflow_w"]:
            w = 0        # a narrow banner: the strip would lie under the text, so it gets no room at all
        self.art.setGeometry(self.width() - w, self.height() - h, w, h)   # ArtLabel.refresh() follows the box
        self.art.refresh()
        self.art.lower()
        shown = w > 0 and not self.art.isHidden()
        # the file is transparent over its left quarter: the text ends where the drawing begins
        reserve = max(sp["lg"], round(w * theme.DASH["hero_art_share"])) if shown else sp["lg"]
        if self._row.contentsMargins().right() != reserve:
            self._row.setContentsMargins(sp["lg"], sp["md"], reserve, sp["md"])

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._place_art()

    def restyle(self) -> None:
        self.setStyleSheet(theme.hero_qss())
        self._place_art()


class RecentRow(QFrame):
    """One recent project: a tinted glyph tile, the project's name, the file's time right-aligned and
    an icon-only menu button (open / forget). The name and the path come from the file system, so both
    are shown with ``plain_label``."""

    def __init__(self, page, path: str, parent=None):
        super().__init__(parent)
        sp = theme.SPACE
        self.path = path
        self.setObjectName("recentRow")
        self.setProperty("card", "true")
        self.setProperty("inner", "true")
        row = QHBoxLayout(self)
        row.setContentsMargins(sp["sm"], sp["xs"], sp["xs"], sp["xs"])
        row.setSpacing(sp["sm"])
        self.tile = QLabel()
        self.tile.setObjectName("iconTile")
        self.tile.setFixedSize(theme.SURFACE["tile"], theme.SURFACE["tile"])
        self.tile.setAlignment(Qt.AlignCenter)
        row.addWidget(self.tile, 0, Qt.AlignVCenter)
        self.name_label = plain_label(Path(path).stem)
        self.name_label.setObjectName("cardValue")
        row.addWidget(self.name_label, 1)
        self.time_label = plain_label(_file_time(path))
        self.time_label.setObjectName("cardCaption")
        row.addWidget(self.time_label, 0, Qt.AlignRight | Qt.AlignVCenter)
        self.menu_button = QToolButton()
        self.menu_button.setObjectName("rowAction")
        self.menu_button.setText(MORE_GLYPH)
        self.menu_button.setCursor(Qt.PointingHandCursor)
        self.menu_button.setToolTip(DASH_RECENT_ACTIONS)
        self.menu_button.setAccessibleName(DASH_RECENT_ACTIONS)
        self.menu_button.setFixedSize(theme.CARD["action"], theme.CARD["action"])
        menu = QMenu(self.menu_button)
        menu.addAction(DEMO_OPEN_LABEL, lambda: page.main.open_project(path))
        menu.addAction(DASH_RECENT_FORGET, lambda: page.forget_recent(path))
        self.menu_button.setMenu(menu)
        self.menu_button.setPopupMode(QToolButton.InstantPopup)
        row.addWidget(self.menu_button, 0, Qt.AlignVCenter)
        self.setToolTip(path)
        self.restyle()

    def restyle(self) -> None:
        self.tile.setPixmap(icons.pixmap("open", theme.icon_color("open"), theme.SURFACE["tile_icon"]))


class DemoCard(QFrame):
    """A demo project (``texts.DEMO_CARDS``): the domain's icon in its accent, the title, one line on the
    factors and responses, the factor / run counts and the design, and a button that opens
    it in the UI language (``MainWindow.open_demo``). The card's top edge takes the domain's accent (``theme.DEMO_ACCENT``)."""

    def __init__(self, main, key: str, title: str, body: str, parent=None):
        super().__init__(parent)
        sp = theme.SPACE
        self.key = key
        self.setObjectName("demoCard")
        self.setProperty("card", "true")
        self.setProperty("demo", key)
        self.setMinimumWidth(theme.DASH["demo_min_w"])
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.setAccessibleName(title)
        lay = QGridLayout(self)
        lay.setHorizontalSpacing(sp["sm"])
        lay.setVerticalSpacing(sp["xs"])
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(theme.DASH["card_icon"], theme.DASH["card_icon"])
        lay.addWidget(self.icon_label, 0, 0, 2, 1, Qt.AlignTop)
        self.title_label = _title(title, "demoTitle")
        self.title_label.setWordWrap(True)
        lay.addWidget(self.title_label, 0, 1)
        self.body_label = plain_label(body)
        self.body_label.setWordWrap(True)
        lay.addWidget(self.body_label, 1, 1)
        # a tinted pill (theme.py: pill_bg / pill_fg); it elides with the full text in the tooltip, so the
        # longest design label of the longest language cannot render cut inside the card's column
        self.meta_label = ChipLabel(demo_meta(key))
        self.meta_label.setObjectName("chip")
        lay.addWidget(self.meta_label, 2, 0, 1, 2, Qt.AlignLeft)
        row = QHBoxLayout()
        row.setSpacing(sp["xs"])
        self.open_button = QPushButton(DEMO_OPEN_LABEL)
        self.open_button.setObjectName("demoOpen")
        _pill(self.open_button, "outline")
        self.open_button.setCursor(Qt.PointingHandCursor)
        self.open_button.setToolTip(DEMO_OPEN_TIP)
        self.open_button.setAccessibleName(f"{title}: {DEMO_OPEN_LABEL}")
        self.open_button.setEnabled(demo_for_language(key, i18n.language())[1].is_file())
        self.open_button.clicked.connect(lambda _=False: main.open_demo(key))
        row.addWidget(self.open_button)
        row.addStretch(1)
        lay.addLayout(row, 3, 0, 1, 2)
        lay.setColumnStretch(1, 1)
        lay.setRowStretch(4, 1)
        self.restyle()

    def restyle(self) -> None:
        name = f"demo_{self.key}"
        self.icon_label.setPixmap(icons.pixmap(name, theme.icon_color(name), theme.DASH["card_icon"]))


class StartPage(BasePage):
    title = tr("Başlangıç")
    hint = ""
    guided = False   # no "Sonraki adım" bar: on this page it would only repeat the quick-start tiles

    def __init__(self, main):
        super().__init__(main)
        sp = theme.SPACE
        self.panels: list[QFrame] = []              # raised panels: each carries the theme's shadow
        self._icon_tiles: list[tuple[QLabel, str]] = []   # (header tile, icon name): re-drawn by restyle()
        self.recent_rows: list[RecentRow] = []            # the rows of the recent list, rebuilt by refresh()
        self._item_pills: list[QLabel] = []               # the tinted kind pills of the items table

        # 0 - an opened demo: the synthetic-data tag in the demo's language (hidden otherwise)
        self.demo_tag = QFrame()
        self.demo_tag.setObjectName("demoTag")
        dv = QHBoxLayout(self.demo_tag)
        dv.setContentsMargins(sp["md"], sp["sm"], sp["md"], sp["sm"])
        self.demo_tag_label = plain_label()
        self.demo_tag_label.setWordWrap(True)
        dv.addWidget(self.demo_tag_label, 1)
        self.demo_tag.setVisible(False)
        self.body.addWidget(self.demo_tag)

        # 1 - the hero banner (its own pale band in "Canlı" via theme.hero_qss, the title, one line, the theme's art)
        self.welcome = HeroBanner()
        self.body.addWidget(self.welcome)

        # 2 - row A: quick start | recent projects; row B: templates | factors and responses. Each row is
        # side by side (equal heights) in a wide window and stacked below DASH["reflow_w"]
        self.top_row = QBoxLayout(QBoxLayout.LeftToRight)
        self.row_b = QBoxLayout(QBoxLayout.LeftToRight)
        for row in (self.top_row, self.row_b):
            row.setSpacing(sp["md"])
            self.body.addLayout(row)

        # 2a - quick start: the three tiles, sharing the panel's width
        quick, qv = self._panel("start", DASH_TIP_TITLE)
        self.tile_grid = ReflowGrid(TILE_MIN_WIDTH)
        self.tile_grid.setObjectName("cardPart")   # transparent: the panel shows through
        self.tiles: dict[str, QToolButton] = {}
        for key, text, slot in TILES:
            b = _Tile()
            b.setObjectName("startTile")
            b.setText(text)
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setFixedHeight(TILE.height())
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)   # may shrink to TILE_MIN_WIDTH
            b.setIconSize(QSize(TILE_ICON, TILE_ICON))
            if key == "wizard":
                b.setProperty("primary", "true")   # the one filled action of the panel
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(TIPS_START[key])
            b.setAccessibleName(text.replace("\n", " "))
            b.clicked.connect(lambda _=False, s=slot: getattr(self.main, s)())
            self.tiles[key] = b
            self.tile_grid.add(b)
        qv.addWidget(self.tile_grid)
        qv.addStretch(1)
        self.top_row.addWidget(quick, 3)

        # 2b - recent projects, as rows (glyph, name, time, actions)
        # no header link: "Proje aç..." beside it already opens the file dialog (one control per action)
        recent, rv = self._panel("open", DASH_RECENT_TITLE)
        self.recent = QListWidget()
        self.recent.setObjectName("recentList")
        self.recent.setFrameShape(QFrame.NoFrame)
        self.recent.setSelectionMode(QListWidget.NoSelection)
        self.recent.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.recent.itemActivated.connect(lambda it: self.main.open_project(it.data(Qt.UserRole)))
        rv.addWidget(self.recent)
        self.recent_empty = plain_label(DASH_RECENT_EMPTY)
        self.recent_empty.setObjectName("pageHint")
        self.recent_empty.setWordWrap(True)
        rv.addWidget(self.recent_empty)
        rv.addStretch(1)
        self.top_row.addWidget(recent, 2)

        # 2c - the experiment templates: a compact gallery, one tile per design
        # the real designs only: the wizard is the "Yeni tasarım" tile above, so it gets no second card and
        # the panel no header link
        designs, dv = self._panel("rsm", DASH_TEMPLATES_TITLE)
        self.templates_panel = designs
        self.design_grid = ReflowGrid(theme.DASH["template_min_w"])
        self.design_grid.setObjectName("cardPart")   # transparent: the panel shows through
        self.design_cards: dict[str, DesignCard] = {}
        for key, name, text in DASH_DESIGN_CARDS:
            if key not in CARD_SETTINGS:
                continue
            c = DesignCard(key, name, text, DASH_CARD_TIP, compact=True)
            c.chosen.connect(self.choose_design)
            self.design_cards[key] = c
            self.design_grid.add(c)
        dv.addWidget(self.design_grid)
        dv.addStretch(1)
        self.row_b.addWidget(designs, 3)

        # 2d - the factors and responses of the open project, read only
        items, iv = self._panel("factors", DASH_ITEMS_TITLE)
        self.items_table = QTableWidget()
        self.items_table.setObjectName("previewTable")
        self.items_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.items_table.setSelectionMode(QTableWidget.NoSelection)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.setColumnCount(len(DASH_ITEMS_HEADERS))
        self.items_table.setHorizontalHeaderLabels(list(DASH_ITEMS_HEADERS))
        ih = self.items_table.horizontalHeader()
        ih.setSectionResizeMode(QHeaderView.ResizeToContents)     # kind, symbol and unit are short
        for col in (1, len(DASH_ITEMS_HEADERS) - 1):               # the name and the levels share the rest
            ih.setSectionResizeMode(col, QHeaderView.Stretch)
        self.items_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.items_table.setTextElideMode(Qt.ElideRight)
        iv.addWidget(self.items_table)
        self.items_empty = plain_label(DASH_ITEMS_EMPTY)
        self.items_empty.setObjectName("pageHint")
        self.items_empty.setWordWrap(True)
        iv.addWidget(self.items_empty)
        iv.addStretch(1)
        self.row_b.addWidget(items, 2)

        # 2e - analysis and results, the page's full width: the three charts and the optimum in one row
        self._build_preview()

        # 2f - the dismissible tip
        self.tip = QFrame()
        self.tip.setObjectName("tipCard")
        tv = QVBoxLayout(self.tip)
        tv.setContentsMargins(sp["md"], sp["md"], sp["md"], sp["md"])
        tv.setSpacing(sp["sm"])
        tv.addWidget(_title(DASH_TIP_CARD_TITLE, "tipTitle"))
        body = plain_label(DASH_TIP_TEXT)
        body.setWordWrap(True)
        tv.addWidget(body)
        hint = plain_label(DASH_TIP_HINT)
        hint.setObjectName("tipHint")
        hint.setWordWrap(True)
        tv.addWidget(hint)
        self.tip_dismiss = QPushButton(DASH_TIP_DISMISS)
        _pill(self.tip_dismiss, "outline")
        self.tip_dismiss.setCursor(Qt.PointingHandCursor)
        self.tip_dismiss.clicked.connect(lambda: self.main.set_start_tip_dismissed(True))
        tv.addWidget(self.tip_dismiss, 0, Qt.AlignLeft)
        self.panels.append(self.tip)
        self.body.addWidget(self.tip)

        # 3 - the demo projects (synthetic data): one card per domain
        demos, mv = self._panel("example", DEMO_SECTION_TITLE, helper=DEMO_SECTION_TEXT)
        self.body.addWidget(demos)
        self.demo_grid = ReflowGrid(theme.DASH["demo_min_w"])
        self.demo_grid.setObjectName("cardPart")
        self.demo_cards: dict[str, DemoCard] = {}
        for key, name, text in DEMO_CARDS:
            c = DemoCard(main, key, name, text)
            self.demo_cards[key] = c
            self.demo_grid.add(c)
        mv.addWidget(self.demo_grid)

        # 4 - how it works (the credits live in Hakkında, beside Yardım on the menu bar)
        how, hv = self._panel("notes", tr("Nasıl çalışır?"))
        steps = QLabel(START_STEPS)  # static rich text, no project data
        steps.setTextFormat(Qt.RichText)
        steps.setWordWrap(True)
        steps.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        # the block is as tall as its wrapped text, never stretched: the page is a column of panels now,
        # so a stretching panel would hide the lines below it (the scroll range follows the size hints)
        steps.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.howto_steps = steps
        hv.addWidget(steps)
        self.body.addWidget(how)
        self.restyle()

    # --- navigation ---------------------------------------------------------------
    def choose_design(self, key: str) -> None:
        """A design card click. A project without valid factors and responses opens the
        wizard (to define them); otherwise the same path as the wizard's Bitir runs (``MainWindow.generate_design``:
        a background job, one undo step, the worksheet opens), after the data-loss question."""
        m, p = self.main, self.main.project
        if (key not in CARD_SETTINGS or not p.factors or not p.responses or p.validate_factors()
                or p.validate_responses()):
            m.open_wizard()
            return
        if any(r.get(n) is not None for r in p.worksheet for n in p.response_names) and not m.confirm(
                DASH_DATA_CONFIRM):
            return
        m.generate_design(CARD_SETTINGS[key])

    # --- surfaces ---------------------------------------------------------------------
    def _panel(self, icon: str, title: str, stage: str | None = None, helper: str = "",
               title_name: str = "panelTitle", action: QWidget | None = None) -> tuple[QFrame, QVBoxLayout]:
        """A raised panel (``panel="true"``: radius, 1 px edge, shadow from ``theme``) with its header: an icon tile
        in the icon's accent, the title and an optional muted helper line. Returns the panel and its (vertical)
        layout, the header already in it."""
        sp = theme.SPACE
        panel = _card(stage)
        panel.setProperty("panel", "true")
        v = QVBoxLayout(panel)
        v.setSpacing(sp["sm"])
        row = QHBoxLayout()
        row.setSpacing(sp["sm"])
        tile = QLabel()
        tile.setObjectName("iconTile")
        tile.setFixedSize(theme.SURFACE["tile"], theme.SURFACE["tile"])
        tile.setAlignment(Qt.AlignCenter)
        col = QVBoxLayout()
        col.setSpacing(0)
        head = _title(title, title_name)
        head.setWordWrap(True)
        col.addWidget(head)
        if helper:
            hint = plain_label(helper)
            hint.setObjectName("pageHint")
            hint.setWordWrap(True)
            col.addWidget(hint)
        row.addWidget(tile, 0, Qt.AlignTop if helper else Qt.AlignVCenter)
        row.addLayout(col, 1)
        if action is not None:   # an optional control at the right end of the header
            row.addWidget(action, 0, Qt.AlignVCenter)
        v.addLayout(row)
        self._icon_tiles.append((tile, icon))
        self.panels.append(panel)
        return panel, v

    # --- look and state -------------------------------------------------------------
    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        wide = self.width() >= theme.DASH["reflow_w"]
        for row in (self.top_row, self.row_b):
            row.setDirection(QBoxLayout.LeftToRight if wide else QBoxLayout.TopToBottom)

    def restyle(self) -> None:
        # a graded theme (its band runs from chrome to chrome_end) gives the one primary tile the
        # "Canli" gradient; a flat theme keeps the filled tile it had (theme.py owns both looks)
        t = theme.tokens()
        canli = t["chrome"] != t["chrome_end"]
        for key, b in self.tiles.items():
            primary = b.property("primary") == "true"
            if primary:
                b.setProperty("canli", "true" if canli else None)
                b.style().unpolish(b)
                b.style().polish(b)
            # the primary tile is filled: its glyph takes the on-fill ink, not an accent (3:1 on the fill)
            ink = theme.color("tile_sel_fg" if canli else "solid_fg") if primary else theme.icon_color(key)
            b.setIcon(icons.icon(key, ink, size=TILE_ICON))
        for tile, name in self._icon_tiles:
            tile.setPixmap(icons.pixmap(name, theme.icon_color(name), theme.SURFACE["tile_icon"]))
        for panel in self.panels:
            theme.elevate(panel)
        for c in self.design_cards.values():
            c.restyle()
        for c in self.demo_cards.values():
            c.restyle()
        self.welcome.restyle()
        for row in self.recent_rows:
            row.restyle()
        self.preview_found.setStyleSheet(theme.chip_qss("success"))
        self.preview_01.setStyleSheet(theme.chip_qss("success"))
        for w in self._item_pills:
            w.setStyleSheet(theme.chip_qss(w.property("tone")))

    def refresh_tip(self) -> None:
        self.tip.setVisible(not self.main.start_tip_dismissed())

    def update_dashboard(self) -> None:
        """The selected template, the factor / response table and the previews, from the project's
        state."""
        m = self.main
        chosen = selected_design(m.project)
        for key, c in self.design_cards.items():
            c.set_selected(key == chosen)
        self._fill_items(m.project)
        self.update_demo_tag()
        self.update_preview()

    def update_demo_tag(self) -> None:
        """The synthetic-data tag: shown while an opened demo is the project (``MainWindow.demo``)."""
        demo = getattr(self.main, "demo", None)
        if demo:
            self.demo_tag_label.setText(DEMO_TAG)
        self.demo_tag.setVisible(bool(demo))

    # --- "Analiz ve Sonuçlar" (the preview section) ---------------------------------
    def _build_preview(self) -> None:
        """The analysis section: one row of four cards of the open project - the contour, the surface and
        the Pareto chart of the first fitted response, and the optimisation summary - all drawn at once
        (the row is a grid that wraps to 2 x 2 or one column in a narrower window), then the worksheet
        preview. Each card has one title, its header. ``show_mode`` / ``mode`` name the active card (the
        one the ``preview_*`` shortcuts read) and bring it into view; nothing is hidden."""
        sp = theme.SPACE
        # the section's own widget carries the fade-in (anim.fade_in sets a graphics effect, which would replace
        # the panel's shadow), so the raised panel sits inside it
        self.preview_section = QWidget()
        self.preview_section.setObjectName("cardPart")
        outer = QVBoxLayout(self.preview_section)
        outer.setContentsMargins(0, 0, 0, 0)
        panel, pv = self._panel("analysis", DASH_ANALYSIS_TITLE)
        outer.addWidget(panel)
        # every card is on screen at once and carries its own title, so the pill bar would only repeat them:
        # it stays as the (hidden) holder of the active mode, which show_mode() / mode() read and set
        self.analysis_tabs = SegmentedTabs()
        self.analysis_tabs.setVisible(False)
        self.preview_grid = _RowGrid(theme.DASH["analysis_min_w"])
        self.preview_grid.setObjectName("cardPart")
        self.chart_cards: dict[str, QFrame] = {}
        self.mode_cards: dict[str, QFrame] = {}      # every mode's card, the optimum's included
        self._mode_labels: dict[str, str] = {}
        self._chart_layouts: dict[str, QVBoxLayout] = {}
        self.chart_heads: dict[str, QLabel] = {}
        self.chart_notes: dict[str, QLabel] = {}
        self.chart_canvases: dict[str, object] = {}
        self._modes = [m for m, _, _ in DASH_ANALYSIS_MODES]
        for mode, label, tip in DASH_ANALYSIS_MODES:
            self._mode_labels[mode] = label
            holder = QWidget()                       # the stack's page: the bar needs one per mode
            self.analysis_tabs.addTab(holder, label, tip)
            if mode == "optimum":
                card = self._optimum_card()
            else:
                card = _inner_card("analysis")
                lay = QVBoxLayout(card)
                lay.setSpacing(sp["xs"])
                head = _title(label)
                lay.addWidget(head)
                note = plain_label(PREVIEW_NO_FIT)
                note.setObjectName("cardCaption")
                note.setWordWrap(True)
                lay.addWidget(note)
                lay.addStretch(1)
                self.chart_cards[mode] = card
                self._chart_layouts[mode] = lay
                self.chart_heads[mode] = head
                self.chart_notes[mode] = note
                self.chart_canvases[mode] = None
            self.mode_cards[mode] = card
            self.preview_grid.add(card)
        self.analysis_tabs.currentChanged.connect(self._mode_changed)
        pv.addWidget(self.analysis_tabs)
        pv.addWidget(self.preview_grid)
        pv.addWidget(self._sheet_card())
        self.preview_section.setVisible(False)
        self.body.addWidget(self.preview_section)
        self._chart_job = None
        self._chart_key = None
        self._preview_rows: list[dict] = []

    def _sheet_card(self) -> QFrame:
        """The worksheet preview under the row: a small read-only table of items (no cell widgets)."""
        sp = theme.SPACE
        self.preview_sheet_card = _inner_card("runs")
        sv = QVBoxLayout(self.preview_sheet_card)
        sv.setSpacing(sp["xs"])
        self.preview_sheet_head = _title("")
        sv.addWidget(self.preview_sheet_head)
        self.preview_table = QTableWidget()
        self.preview_table.setObjectName("previewTable")
        self.preview_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.preview_table.setSelectionMode(QTableWidget.NoSelection)
        self.preview_table.verticalHeader().setVisible(False)
        self.preview_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)   # fits the card, no scroll bars
        self.preview_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.preview_table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.preview_table.setTextElideMode(Qt.ElideRight)
        self.preview_table.horizontalHeader().sectionResized.connect(self._elide_preview_headers)
        # a stretch layout pass does not always emit sectionResized: also follow the header's own resizes
        self.preview_table.horizontalHeader().installEventFilter(self)
        self.preview_table.installEventFilter(self)
        sv.addWidget(self.preview_table)
        self.preview_more = plain_label()
        self.preview_more.setObjectName("cardCaption")
        sv.addWidget(self.preview_more)
        return self.preview_sheet_card

    def _optimum_card(self) -> QFrame:
        """The last card of the row: the optimisation summary (the found setting, the gauge, both scores)."""
        sp = theme.SPACE
        self.preview_opt_card = _inner_card("optimize")
        ov = QVBoxLayout(self.preview_opt_card)
        ov.setSpacing(sp["xs"])
        ov.addWidget(_title(DASH_PREVIEW_OPT))
        self.preview_found = plain_label(DASH_OPT_FOUND)   # the green banner over the found optimum
        self.preview_found.setObjectName("chip")
        ov.addWidget(self.preview_found, 0, Qt.AlignLeft)
        self.preview_opt_note = plain_label(OPT_NO_RESULT)
        self.preview_opt_note.setObjectName("cardCaption")
        self.preview_opt_note.setWordWrap(True)
        ov.addWidget(self.preview_opt_note)
        self.preview_best_caption = plain_label(DASH_PREVIEW_OPT_BEST)
        self.preview_best_caption.setObjectName("cardCaption")
        ov.addWidget(self.preview_best_caption)
        self.preview_best = plain_label()
        self.preview_best.setWordWrap(True)
        ov.addWidget(self.preview_best)
        self.preview_gauge = Gauge(compact=True)
        ov.addWidget(self.preview_gauge, 0, Qt.AlignHCenter)
        # the two scores as label / value rows
        rows = QGridLayout()
        rows.setHorizontalSpacing(sp["sm"])
        rows.setVerticalSpacing(sp["xs"])
        self.preview_01_caption = plain_label(GAUGE_TITLE)
        self.preview_01_caption.setObjectName("cardCaption")
        self.preview_01_caption.setWordWrap(True)
        self.preview_01 = plain_label()
        self.preview_01.setObjectName("chip")
        self.preview_raw_caption = plain_label(OPT_RAW_LABEL)
        self.preview_raw_caption.setObjectName("cardCaption")
        self.preview_raw_caption.setWordWrap(True)
        self.preview_raw = plain_label()
        self.preview_raw.setObjectName("cardValue")
        for r, (caption, value) in enumerate(((self.preview_01_caption, self.preview_01),
                                              (self.preview_raw_caption, self.preview_raw))):
            rows.addWidget(caption, r, 0)
            rows.addWidget(value, r, 1, Qt.AlignRight | Qt.AlignVCenter)
        rows.setColumnStretch(0, 1)
        ov.addLayout(rows)
        ov.addStretch(1)
        self.preview_opt_card.installEventFilter(self)   # its minimum height follows its width (_pin_opt_card)
        return self.preview_opt_card

    def _pin_opt_card(self) -> None:
        """The summary's wrapped lines need more height in a narrow card than the card's width-free minimum
        says, and the page is sized to its minimum (``PageScroll``): pin the height the card needs at its
        current width, or the worksheet card below the row is pushed out of the panel."""
        card = self.preview_opt_card
        if shiboken6.isValid(card) and card.width() > 1:
            need = card.heightForWidth(card.width())
            if need > 0 and card.minimumHeight() != need:
                card.setMinimumHeight(need)

    # --- the active mode ----------------------------------------------------------------
    def mode(self) -> str:
        return self._modes[self.analysis_tabs.currentIndex()]

    def show_mode(self, mode: str) -> None:
        """Make one card of the analysis row the active one (the tests and the screenshots ask for a mode)."""
        self.analysis_tabs.setCurrentIndex(self._modes.index(mode))

    def _mode_changed(self, _index: int = 0) -> None:
        """Bring the card of the new mode into view (every card stays drawn)."""
        card = self.mode_cards[self.mode()]
        if card.isVisibleTo(self):
            self.scroll.ensureWidgetVisible(card, 0, theme.SPACE["md"])

    @property
    def preview_chart_card(self) -> QFrame:
        return self.chart_cards[self._chart_mode()]

    @property
    def preview_chart_head(self) -> QLabel:
        return self.chart_heads[self._chart_mode()]

    @property
    def preview_chart_note(self) -> QLabel:
        return self.chart_notes[self._chart_mode()]

    @property
    def preview_canvas(self):
        return self.chart_canvases[self._chart_mode()]

    def _chart_mode(self) -> str:
        """The chart the active mode names; in the optimum mode, the first (contour) chart."""
        m = self.mode()
        return m if m in self.chart_cards else self._modes[0]

    def update_preview(self) -> None:
        """Show or hide the section and fill it from the project: the worksheet rows, the fits and the
        optimum as the engine produced them; the one engine call (the contour grid) runs in the background."""
        m, p = self.main, self.main.project
        has_data = bool(p.worksheet)
        was_visible = self.preview_section.isVisibleTo(self)
        self.preview_section.setVisible(has_data)
        if not has_data:
            self._chart_key = None
            if self._chart_job is not None:
                self._chart_job.cancel_pending()
            self._preview_rows = []
            return
        if not was_visible:
            anim.fade_in(self.preview_section)
        self._fill_preview_sheet(p)
        self._fill_preview_opt(p, m.opt_result)
        self._update_preview_chart(p)

    def _fill_preview_sheet(self, p) -> None:
        n = theme.DASH["preview_rows"]
        shown = p.worksheet[:n]   # stored order, which is the order the worksheet window shows (our choice)
        self._preview_rows = shown
        cols = p.factor_names + p.response_names
        t = self.preview_table
        t.clear()
        t.setColumnCount(len(cols) + 1)
        t.setRowCount(len(shown))
        self._header_names = [DASH_PREVIEW_HEAD_RUN] + cols
        t.setHorizontalHeaderLabels(self._header_names)
        for j, c in enumerate([DASH_PREVIEW_HEAD_RUN_TIP] +[p.label(c) for c in cols]):
            t.horizontalHeaderItem(j).setToolTip(c)   # the header shows the plain name, the tip the unit too
        self._elide_preview_headers()
        for i, r in enumerate(shown):
            for j, v in enumerate([r.get("exp_name", "")] + [r.get(c) for c in cols]):
                text = v if isinstance(v, str) else ("" if v is None else fmt(v))
                it = QTableWidgetItem(text)
                if j:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                t.setItem(i, j, it)
        t.setFixedHeight(t.horizontalHeader().sizeHint().height() + n * t.verticalHeader().defaultSectionSize()
                         + 2 * t.frameWidth() + 2)
        self.preview_sheet_head.setText(DASH_PREVIEW_SHEET.format(len(shown)))
        left = len(p.worksheet) - len(shown)
        self.preview_more.setText(DASH_PREVIEW_MORE.format(left) if left > 0 else "")
        self.preview_more.setVisible(left > 0)
        # the card's style-sheet padding is not in its layout's height-for-width answer: pin the height the
        # table and the "more rows" line need, or the line is laid over the last row
        self.preview_sheet_card.setMinimumHeight(self.preview_sheet_card.minimumSizeHint().height())

    def eventFilter(self, obj, event) -> bool:
        if obj is self.preview_opt_card and event.type() == QEvent.Resize:
            if event.size().width() != event.oldSize().width():
                self._pin_opt_card()
            return super().eventFilter(obj, event)
        if event.type() in (QEvent.Resize, QEvent.LayoutRequest, QEvent.Show) and obj in (
                self.preview_table, self.preview_table.horizontalHeader()):
            self._elide_preview_headers()
            QTimer.singleShot(0, self._elide_preview_headers)   # once the stretch pass has settled
        return super().eventFilter(obj, event)

    def _elide_preview_headers(self, *_args) -> None:
        """Header texts that do not fit their (stretched) section end with an ellipsis; the tooltip keeps the
        full name. (The header would otherwise clip a centred text on both sides.)"""
        t = self.preview_table
        if not shiboken6.isValid(t):   # a deferred call (singleShot) outlived the closed window
            return
        names = getattr(self, "_header_names", [])
        font = QFont(t.horizontalHeader().font())
        font.setWeight(QFont.DemiBold)   # the style sheet's header weight (600): wider than the plain font
        fm = QFontMetrics(font)
        for j, name in enumerate(names):
            it = t.horizontalHeaderItem(j)
            if it is None:
                continue
            # the section's room minus the style sheet's 6 px side padding and the 1 px border
            room = max(8, t.horizontalHeader().sectionSize(j) - theme.header_inset())
            text = fm.elidedText(name, Qt.ElideRight, room)
            if it.text() != text:
                it.setText(text)

    def _fill_preview_opt(self, p, res) -> None:
        has = bool(res)
        self.preview_opt_note.setVisible(not has)
        self.preview_found.setVisible(has)
        for w in (self.preview_gauge, self.preview_raw_caption, self.preview_raw, self.preview_01_caption,
                  self.preview_01, self.preview_best_caption, self.preview_best):
            w.setVisible(has)
        if not has:
            self._pin_opt_card()
            return
        self.preview_gauge.set_value(res.get("desirability_01"))
        self.preview_raw.setText(f"{res['desirability']:.2f}")
        self.preview_01.setText(f"{res['desirability_01']:.2f}")
        self.preview_best.setText("\n".join(
            f"{p.label(n)}: {v if isinstance(v, str) else fmt(round(float(v), 4))}"
            for n, v in res["x_natural"].items()))
        self._pin_opt_card()

    def _update_preview_chart(self, p) -> None:
        """Draw every chart card (contour, surface, Pareto) for the first fitted response. The one engine
        call that costs time - the contour grid, shared by the contour and the surface - runs in the
        background; the Pareto chart reads the t values the fitted model already carries."""
        m = self.main
        fits, res = m.fits, m.opt_result
        modes = list(self.chart_cards)
        if not fits:
            self._stop_chart()
            for mode in modes:
                self.chart_heads[mode].setText(self._mode_labels[mode])
                self._chart_message(mode, PREVIEW_NO_FIT)
            return
        name = next(iter(fits))
        label = p.label(name)
        axes = [f["name"] for f in p.factors if f.get("kind") != "categorical"][:2]
        for mode in modes:
            self.chart_heads[mode].setText(f"{self._mode_labels[mode]} \u2013 {label}")
        grid_modes = [mode for mode in modes if mode != "pareto"]
        if len(axes) < 2:
            for mode in grid_modes:
                self._chart_message(mode, NEED_TWO_FACTORS)   # a chart of an earlier project must not stay
        # the key holds the fits / optimum objects themselves (not id(), which can be reused after a free)
        key = (fits, res, name, tuple(axes), theme.current())
        old = self._chart_key
        if old is not None and old[0] is fits and old[1] is res and old[2:] == key[2:]:
            return
        self._chart_key = key
        from doe_gui import charts, engine   # lazy: no numpy / matplotlib before a fit exists
        def canvas_of(mode):
            canvas = self.chart_canvases[mode]
            if canvas is None:
                canvas = charts.ChartCanvas(surface="card")
                canvas.setMinimumHeight(theme.DASH["preview_chart_h"])
                lay = self._chart_layouts[mode]
                lay.insertWidget(1, canvas, 1)
                lay.setStretch(lay.count() - 1, 0)   # the chart, not the spacer, takes the card's height
                self.chart_canvases[mode] = canvas
            return canvas

        def untitled_pareto(fig, *args):
            charts.pareto(fig, *args)
            for ax in fig.axes:
                ax.set_title("")     # the card's header is the title: one title per card

        def shown(mode):
            self.chart_canvases[mode].setVisible(True)
            self.chart_notes[mode].setVisible(False)

        if self._chart_job is None:
            self._chart_job = LatestJob(self)
        self._chart_job.cancel_pending()

        if "pareto" in modes:
            rows = engine.pareto_rows(fits[name].model)      # no grid: the fitted model carries the t values
            if rows["rows"]:
                canvas_of("pareto").plot(untitled_pareto, rows["rows"], rows["t_crit"], label, self._term_symbols(p))
                shown("pareto")
            else:
                self._chart_message("pareto", PREVIEW_NO_FIT)
        if len(axes) < 2:
            return
        fx, fy = axes
        canvases = {mode: canvas_of(mode) for mode in grid_modes}

        def work():
            return engine.contour_grid(p, fits, {"x_coded": engine.held_point(p, res)}, name, fx, fy)

        def done(grid):
            if m.fits is not fits or m.opt_result is not res or self._chart_key is not key:
                return                  # a newer state took over while the grid was computed
            X, Y, Z = grid
            for mode, canvas in canvases.items():
                if mode == "surface":
                    canvas.plot(charts.surface, X, Y, Z, p.label(fx), p.label(fy), label, "")
                else:
                    opt = (res["x_natural"][fx], res["x_natural"][fy]) if res else None
                    canvas.plot(charts.contour, X, Y, Z, p.label(fx), p.label(fy), "", opt)   # the card header is the title
                shown(mode)

        def failed(exc):
            self._chart_key = None
            for mode in canvases:
                self._chart_message(mode, PREVIEW_CHART_FAILED)

        self._chart_job.submit(DASH_PREVIEW_TITLE, work, done, failed)

    @staticmethod
    def _term_symbols(p) -> dict[str, str]:
        """Factor name -> the symbol the "Faktörler ve Yanıtlar" table beside the chart shows (the factor's
        own abbreviation, else its code letter), for the Pareto chart's term labels: a narrow card has no
        room for full names (the bar's tooltip keeps them). A code letter that is a factor's name or
        another factor's abbreviation is not used; that factor keeps its name."""
        from doe_gui.cards import code_letter
        from doe_gui.project import term_abbreviations

        symbols = term_abbreviations(p)
        names = {f["name"] for f in p.factors}
        for i, f in enumerate(p.factors):
            code = code_letter(i)
            if f["name"] not in symbols and code not in names and code not in symbols.values():
                symbols[f["name"]] = code
        return symbols

    def _stop_chart(self) -> None:
        self._chart_key = None
        if self._chart_job is not None:
            self._chart_job.cancel_pending()

    def _chart_message(self, mode: str, text: str) -> None:
        """Say why there is no chart, and hide a chart drawn for an earlier state."""
        self.chart_notes[mode].setText(text)
        self.chart_notes[mode].setVisible(True)
        canvas = self.chart_canvases[mode]
        if canvas is not None:
            canvas.setVisible(False)

    def wait_preview(self, timeout_s: float = 120.0) -> bool:
        """Block until the preview chart is drawn (tests, the screenshot script)."""
        return True if self._chart_job is None else self._chart_job.wait(timeout_s)

    def preview_rows(self) -> list[dict]:
        return list(self._preview_rows)

    def preview_opt_text(self) -> str:
        return " ".join(w.text() for w in (self.preview_raw, self.preview_01, self.preview_best)
                        if not w.isHidden())

    def preview_chart_title(self) -> str:
        return self.preview_chart_head.text()

    # --- the project's factors and responses ----------------------------------------
    def _fill_items(self, p) -> None:
        """The read-only Faktörler ve Yanıtlar table: the kind as a tinted pill (factors) or a green one
        (responses), then the name, the symbol, the unit and the levels or the range. Every value comes
        from the project, so every cell is plain text and the pills are plain labels."""
        from doe_gui.cards import code_letter   # here, not at import time: cards pulls in grids.py

        t = self.items_table
        rows = [("factor", i, f) for i, f in enumerate(p.factors)] + [("response", i, r) for i, r in enumerate(p.responses)]
        t.clearContents()
        self._item_pills = []
        t.setRowCount(len(rows))
        for row, (kind, i, item) in enumerate(rows):
            factor = kind == "factor"
            pill = plain_label(DASH_ITEM_KINDS["factors"] if factor else DASH_ITEM_KINDS["responses"])
            pill.setProperty("tone", "info" if factor else "success")
            pill.setStyleSheet(theme.chip_qss(pill.property("tone")))
            pill.setAlignment(Qt.AlignCenter)
            t.setCellWidget(row, 0, pill)
            self._item_pills.append(pill)
            code = code_letter(i) if factor else f"Y{i + 1}"
            for col, text in enumerate((item.get("name", ""), item.get("abbr", "") or code,
                                        item.get("unit", "") or NO_VALUE, _levels_text(item, factor)), start=1):
                t.setItem(row, col, QTableWidgetItem(str(text)))
        t.resizeRowsToContents()
        head = t.horizontalHeader().sizeHint().height()
        shown = min(max(len(rows), 1), theme.DASH["items_rows"])
        t.setFixedHeight(head + shown * t.verticalHeader().defaultSectionSize() + 2 * t.frameWidth() + 2)
        t.setVisible(bool(rows))
        self.items_empty.setVisible(not rows)

    # --- recent projects --------------------------------------------------------------
    def forget_recent(self, path: str) -> None:
        """The row menu's "Listeden kaldır": drop the project from the recent list and redraw it."""
        self.main.forget_recent(path)
        self.refresh()

    def update_next_step(self) -> None:
        super().update_next_step()
        self.update_dashboard()

    def refresh(self) -> None:
        self.recent.clear()
        self.recent_rows = []
        files = self.main.recent_files()
        for path in files:
            it = QListWidgetItem(f"{Path(path).stem}    —    {path}")  # item text is never rich text
            it.setData(Qt.UserRole, path)
            it.setToolTip(path)
            self.recent.addItem(it)
            row = RecentRow(self, path)
            it.setSizeHint(row.sizeHint())
            self.recent.setItemWidget(it, row)      # the row covers the item; its text stays the path
            self.recent_rows.append(row)
        rows = min(max(len(files), 1), theme.DASH["recent_rows"])
        self.recent.setFixedHeight(rows * (self.recent.sizeHintForRow(0) if files else theme.CARD["action"])
                                   + 2 * self.recent.frameWidth() + theme.SPACE["xs"])
        self.recent.setVisible(bool(files))
        self.recent_empty.setVisible(not files)
        self.refresh_tip()
        self.update_dashboard()
