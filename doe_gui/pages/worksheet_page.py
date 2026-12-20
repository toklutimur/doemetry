# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Çalışma Tablosu (worksheet): Deney No, Deney Adı, Çalışma Sırası, Dahil/Hariç, then the
factors (blue headers) and the responses (green headers). Rows marked Hariç are grey and left out
of the fit. Excel/CSV import/export and clipboard.

Derived responses (a ``formula``, project format 5) are computed columns: tinted, headed
"= <name>", read-only (typing, pasting and Delete skip them) and recomputed by
``MainWindow.mark_dirty`` in the same undo step as the input edit. A value excluded from one
response's model only (``excluded_for``) is grey and struck through in that response's column;
"Yanıttan hariç tut / dahil et" (right-click menu, Ctrl+H) toggles it for the selected response
cells.

Model/view (QA3 D7): ``WorksheetModel`` reads the project's rows on demand, so only the visible
cells cost anything; an edit changes one row and repaints its cells instead of rebuilding the
table, and Dahil/Hariç is a delegate (a combo box painted in every row, a real one only while it
is being edited) instead of one QComboBox widget per row. The old QTableWidget took 63 s to open
2000 rows x 30 responses and 11 s per edit.

Experiment Sheet (Phase 2): a summary card (chips and a labelled progress bar, from
``engine.sheet_summary``), four views of the same rows (Veri Tablosu, Isı Haritası = the same table with
a graded background, İstatistik = ``engine.worksheet_stats``, Çalışma Sırası = the same table in run
order), a search / filter / column control row, a grouped two-row header, a run-type pill in the Deney No
cell and a status dot in the Deney Adı cell (both painted by a delegate; derived at paint time, no column
and nothing stored per row), opt-in coded factor columns (``engine.coded_columns``; read-only, the
``derived`` tint) and one analysis panel (``sheet_rail``). Filtering and the view mode rebuild
``self.rows`` and the model together (no hidden rows, no proxy model), so every index the editing code
uses (``selected_cells``, ``paste``, ``copy_text``, ``toggle_excluded_for``) stays a position in
``self.rows``. View state (search, filter, mode, hidden columns, coded on) is page state: not project
data, not in the undo stack."""

from __future__ import annotations

import html
import math

from PySide6.QtCore import (QAbstractTableModel, QItemSelection, QItemSelectionModel, QModelIndex, QPointF, QRectF, QSize,
                            Qt, QTimer)
from PySide6.QtGui import QAction, QBrush, QColor, QFont, QFontMetrics, QGuiApplication, QKeySequence, QPainter, QPalette
from PySide6.QtWidgets import (QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QMenu, QProgressBar, QPushButton, QStyle, QStyledItemDelegate, QStyleOptionComboBox,
                               QStyleOptionViewItem, QTableView, QVBoxLayout, QWidget)

from doe_gui import anim, engine, tabular, texts, theme
from doe_gui.cards import MetricChip
from doe_gui.pages.base import (NAME_COL_MAX, NAME_TIP_CHARS, BasePage, ColoredHeader, FlowLayout, card_frame, fmt,
                                plain_label, plain_tip)
from doe_gui.grids import pulse_refusal
from doe_gui.pages.sheet_rail import SheetRail
from doe_gui.project import AmbiguousNumber, factor_levels, match_level, parse_number
from doe_gui.segmented import SegmentedTabs
from doe_gui.texts import WS_CARD_COUNTS, WS_CARD_TITLE, design_label, run_type_label
from doe_gui.i18n import tr

# displayed run columns (Deney No = standard order, Deney Adı, Çalışma Sırası, Dahil/Hariç)
RUN_HEADS = {"std_order": tr("Deney No"), "exp_name": tr("Deney Adı"), "run_order": tr("Çalışma Sırası"),
             "include": tr("Dahil/Hariç")}
READ_ONLY = ("std_order", "run_order")
INCLUDE = {True: tr("Dahil"), False: tr("Hariç")}
HEAD_TIPS = {
    "std_order": tr("<p><b>Deney No</b>: tasarımdaki standart sıra.</p>"),
    "exp_name": tr("<p><b>Deney Adı</b>: deneyin adı (N1, N2, ...); değiştirebilirsiniz.</p>"),
    "run_order": tr("<p><b>Çalışma Sırası</b>: deneyleri bu (rastgele) sırayla yapın.</p>"),
    "include": tr("<p><b>Dahil/Hariç</b>: <b>Hariç</b> seçilen deney gri görünür ve modele katılmaz "
               "(ör. hatalı bir ölçüm).</p>"),
}
DERIVED_PREFIX = "= "    # header of a derived (formula) response column
SIZE_ROWS = 1000      # rows sampled for the column widths (QTableWidget's resizeContentsPrecision)
MIN_COL = 90          # px of a factor or response column
CODED_PREFIX = "\x00coded:"   # a coded factor column's key = prefix + the factor's name (never a project name)
# the four views (Phase 2): the key is what ``set_view_mode`` takes
VIEW_MODES = (("table", tr("Veri Tablosu")), ("heat", tr("Isı Haritası")), ("stats", tr("İstatistik")),
              ("order", tr("Çalışma Sırası")))
VIEW_TIPS = {"table": tr("<p>Deneyleri standart sırada, düzenlenebilir tablo olarak gösterir.</p>"),
             "heat": tr("<p>Aynı tablo; yanıt hücreleri o yanıtın en düşük-en yüksek aralığında renk basamağıyla boyanır.</p>"),
             "stats": tr("<p>Her yanıt için n, eksik, ortalama, standart sapma, en küçük, ortanca ve en büyük değer.</p>"),
             "order": tr("<p>Aynı tablo; deneyler yapılacakları (Çalışma Sırası) sırayla dizilir.</p>")}
STATUS_LABELS = {"completed": tr("Tamamlandı"), "partial": tr("Eksik"), "pending": tr("Bekliyor")}
STATUS_TIPS = {"completed": tr("Tüm yanıtlar girilmiş"), "partial": tr("Bazı yanıtlar girilmemiş"),
               "pending": tr("Henüz ölçüm girilmemiş")}
STATS_HEADS = (tr("Yanıt"), tr("n"), tr("Eksik"), tr("Ortalama"), tr("Std. sapma"), tr("En küçük"), tr("Ortanca"),
               tr("En büyük"))
STATS_KEYS = ("label", "n", "missing", "mean", "std", "min", "median", "max")
STATS_NOTE = tr("İstatistikler, her yanıtın modelinde kullanılan (dahil edilen) deneylerin sayısal değerleri üzerinden "
                "hesaplanır; süzgeç ve arama burada uygulanmaz.")
PAD = 6               # px inside a cell, left and right of the pill / dot / text
RAIL_W = 340          # px of the analysis panel
TABLE_MIN_H = 260     # px: about eight rows under the two-row header
STATS_MIN_H = 130
PROGRESS_STEPS = 1000  # resolution of the progress bar
SEARCH_DELAY_MS = 200  # the search box waits this long after the last key
WS_FILTERED_COUNTS = tr("{} / {} deney · {} faktör · {} yanıt")


# Qt enum attributes cost ~4 us per lookup in PySide6 and data() runs for every painted cell and
# role: looked up once here (QA3 D7)
_DISPLAY, _EDIT, _TIP = Qt.DisplayRole, Qt.EditRole, Qt.ToolTipRole
_ALIGN_ROLE, _BG, _FG, _FONT = Qt.TextAlignmentRole, Qt.BackgroundRole, Qt.ForegroundRole, Qt.FontRole
_LEFT = int(Qt.AlignLeft | Qt.AlignVCenter)
_RIGHT = int(Qt.AlignRight | Qt.AlignVCenter)
_FLAGS_RO = Qt.ItemIsSelectable | Qt.ItemIsEnabled
_FLAGS_RW = _FLAGS_RO | Qt.ItemIsEditable
_VERTICAL = Qt.Vertical


def included(row: dict) -> bool:
    return row.get("include", True) is not False


def is_coded(col: str) -> bool:
    """A coded-value column (opt-in): its key is ``CODED_PREFIX`` + the factor's name."""
    return col.startswith(CODED_PREFIX)


def cell_text(row: dict, col: str, derived=()) -> str:
    """The text a cell shows (the one rule of the model and of the search): Dahil/Hariç as its label, a
    string as it is, a number with 10 significant digits (4 for a derived response)."""
    v = row.get(col)
    if col == "include":
        return INCLUDE[included(row)]
    if isinstance(v, str):
        return v
    return fmt(v, 4 if col in derived else 10)


def run_code(run_type: str) -> str:
    """The three letters of the run-type pill (the tooltip says the whole word)."""
    return run_type_label(str(run_type or ""))[:3]


def sort_rows(rows: list, order: bool) -> list:
    """``rows`` in standard order (Veri Tablosu, Isı Haritası) or, with ``order``, in run order
    (Çalışma Sırası); a new list, the row dicts are the project's own."""
    if order:
        return sorted(rows, key=lambda r: (r.get("run_order", 0), r.get("std_order", 0)))
    return sorted(rows, key=lambda r: (r.get("std_order", 0), r.get("run_order", 0)))


def select_rows(rows: list, responses: list, columns=(), derived=(), search: str = "", types=(), statuses=(),
                include: bool | None = None) -> list:
    """The rows that pass the filters, in their order. Within one filter (run types, statuses) a row
    needs any of the chosen values, across filters all of them; ``include`` True / False keeps the
    Dahil / Hariç rows; ``search`` is a case-insensitive substring of any shown cell text, of the
    run-type word or of the status word. No filter at all returns the same rows."""
    needle = search.strip().casefold()
    shown = [c for c in columns if not is_coded(c)]
    out = []
    for r in rows:
        status = engine.row_status(r, responses)
        if types and str(r.get("run_type", "")) not in types:
            continue
        if statuses and status not in statuses:
            continue
        if include is not None and included(r) != include:
            continue
        if needle:
            hay = [cell_text(r, c, derived) for c in shown] + [run_type_label(str(r.get("run_type", ""))),
                                                                STATUS_LABELS[status]]
            if not any(needle in h.casefold() for h in hay):
                continue
        out.append(r)
    return out


class WorksheetModel(QAbstractTableModel):
    """The worksheet rows of ``page`` (sorted by standard order) as a table model. Every value
    is plain text (DisplayRole): names and level texts from a project or a file are never
    rendered as rich text."""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.columns: list[str] = []
        self.heads: list[str] = []
        self.head_tips: list[str] = []
        self.rows: list[dict] = []
        self.derived: set[str] = set()
        self.formulas: dict[str, str] = {}     # derived response -> formula (read-only columns)
        self.responses: frozenset = frozenset()
        self.heat_bounds: dict | None = None    # response -> (lo, hi) while the Isı Haritası is on, else None
        self.coded_cache: dict[int, dict] = {}  # id(row) -> {factor: coded value}, derived, never stored on a row
        self._brushes = (QBrush(), QBrush())
        self._derived_brushes = (QBrush(), QBrush())
        self._heat_brushes = [(QBrush(), QBrush())] * theme.HEAT_STEPS
        self.pill_colors: dict[str, QColor] = {}
        self.dot_colors: dict[str, QColor] = {}
        self.pill_text = QColor()
        self._strike = QFont()
        self._strike.setStrikeOut(True)

    def reset(self, columns, heads, head_tips, rows, derived, formulas=None, responses=()) -> None:
        self.beginResetModel()
        self.columns, self.heads, self.head_tips = columns, heads, head_tips
        self.rows, self.derived = rows, derived
        self.formulas, self.responses = dict(formulas or {}), frozenset(responses)
        t = theme.tokens()
        self._brushes = (QBrush(QColor(t["excluded"])), QBrush(QColor(t["excluded_fg"])))
        self._derived_brushes = (QBrush(QColor(t["derived"])), QBrush(QColor(t["derived_fg"])))
        self._heat_brushes = [tuple(QBrush(QColor(c)) for c in theme.heat_colors(i)) for i in range(theme.HEAT_STEPS)]
        self.pill_colors = {k: QColor(theme.run_type_color(k)) for k in theme.RUN_TYPE_ACCENT}
        self.pill_colors[""] = QColor(theme.run_type_color(""))
        self.dot_colors = {k: QColor(theme.status_color(k)) for k in theme.STATUS_TONE}
        self.pill_text = QColor(t["badge_fg"])
        self.coded_cache = {}
        self.endResetModel()

    def pill_color(self, run_type: str) -> QColor:
        return self.pill_colors.get(run_type) or self.pill_colors[""]

    def coded_value(self, row: dict, col: str):
        """Coded value of ``row``'s factor (``col`` is a coded column key), from ``engine.coded_columns`` for
        this one row, remembered until a factor cell changes; None when the cell is not a coded number."""
        entry = self.coded_cache.get(id(row))
        if entry is None:
            try:
                entry = engine.coded_columns(self.page.project, [row])[0]
            except Exception:  # noqa: BLE001 - invalid factor definitions: blank, the Faktörler page says why
                entry = {}
            self.coded_cache[id(row)] = entry
        return entry.get(col[len(CODED_PREFIX):])

    def status_of(self, r: int) -> str:
        return engine.row_status(self.rows[r], self.page.project.response_names)

    def excluded_here(self, r: int, col: str) -> bool:
        """The value of row ``r`` is excluded from ``col``'s model only (``excluded_for``)."""
        names = self.rows[r].get("excluded_for")
        return bool(names) and col in names and col in self.responses

    # --- read ---
    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.columns)

    def text(self, r: int, c: int) -> str:
        col = self.columns[c]
        if is_coded(col):
            return fmt(self.coded_value(self.rows[r], col), 4)
        return cell_text(self.rows[r], col, self.derived)

    def data(self, index, role=_DISPLAY):
        if role == _DISPLAY or role == _EDIT:
            return self.text(index.row(), index.column())
        if role == _ALIGN_ROLE:
            return _LEFT if self.columns[index.column()] in ("exp_name", "include") else _RIGHT
        if role == _BG or role == _FG:
            r, col = index.row(), self.columns[index.column()]
            if col == "include":
                return None
            k = 0 if role == _BG else 1
            if not included(self.rows[r]) or self.excluded_here(r, col):
                return self._brushes[k]
            if self.heat_bounds and col in self.heat_bounds:
                v = self.rows[r].get(col)
                if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
                    step = theme.heat_step(v, *self.heat_bounds[col])
                    if step is not None:
                        return self._heat_brushes[step][k]
            if col in self.formulas or is_coded(col):
                return self._derived_brushes[k]
            return None
        if role == _FONT:
            return self._strike if self.excluded_here(index.row(), self.columns[index.column()]) else None
        if role == _TIP:
            r, col = index.row(), self.columns[index.column()]
            if col == "std_order":
                return tr("Tür: {0}").format(run_type_label(str(self.rows[r].get('run_type', ''))))
            if col == "include":
                return HEAD_TIPS["include"]
            if col == "exp_name":
                st = self.status_of(r)
                return tr("Durum: {0}").format(STATUS_LABELS[st] + " (" + STATUS_TIPS[st] + ")")
            if is_coded(col):
                return tr("Kodlanmış değer (-1 ile +1 arası), salt okunur.")
            tip = []
            if self.excluded_here(r, col):
                tip.append(tr("Bu deney yalnızca '{col}' yanıtının modelinden hariç (diğer yanıtlar kullanır).").format(col=col))
            if col in self.formulas:
                tip.append(tr("Formülle hesaplanır, düzenlenemez: {0}").format(self.formulas[col]))
            return plain_tip(" ".join(tip)) if tip else None
        return None

    def flags(self, index):
        col = self.columns[index.column()]
        return _FLAGS_RO if col in READ_ONLY or col in self.formulas or is_coded(col) else _FLAGS_RW

    def headerData(self, section, orientation, role=_DISPLAY):
        if orientation == _VERTICAL:
            return str(section + 1) if role == _DISPLAY else None
        if not 0 <= section < len(self.heads):
            return None
        if role == _DISPLAY:
            return self.heads[section]
        if role == _TIP:
            return self.head_tips[section] or None
        return None

    # --- write ---
    def setData(self, index, value, role=_EDIT) -> bool:
        if role != _EDIT or not index.isValid():
            return False
        if self.columns[index.column()] == "include" and isinstance(value, bool):
            self.page.set_included(index.row(), value)
        else:
            self.page.edit_cell(index.row(), index.column(), "" if value is None else str(value))
        return True

    def row_changed(self, r: int) -> None:
        self.dataChanged.emit(self.index(r, 0), self.index(r, len(self.columns) - 1))

    def all_changed(self) -> None:
        if self.rows and self.columns:
            self.dataChanged.emit(self.index(0, 0), self.index(len(self.rows) - 1, len(self.columns) - 1))


class IncludeDelegate(QStyledItemDelegate):
    """Dahil/Hariç cells: painted as a combo box in every row (as the per-row QComboBox looked),
    edited with a real QComboBox that commits on choice."""

    def __init__(self, view):
        super().__init__(view)
        self.view = view
        self.template = QComboBox(view)   # gives the stylesheet's QComboBox rules to the painting
        self.template.addItems(list(INCLUDE.values()))
        self.template.hide()

    def paint(self, painter, option, index) -> None:
        opt = QStyleOptionComboBox()
        self.template.ensurePolished()
        opt.initFrom(self.template)
        opt.rect = option.rect
        opt.currentText = index.data(Qt.DisplayRole) or ""
        opt.editable = False
        opt.frame = True
        opt.state = (opt.state | QStyle.State_Enabled) & ~QStyle.State_HasFocus & ~QStyle.State_MouseOver
        style = self.template.style()
        style.drawComplexControl(QStyle.CC_ComboBox, opt, painter, self.template)
        style.drawControl(QStyle.CE_ComboBoxLabel, opt, painter, self.template)

    def sizeHint(self, option, index):
        return self.template.sizeHint()

    def createEditor(self, parent, option, index):
        combo = QComboBox(parent)
        for key, label in INCLUDE.items():
            combo.addItem(label, key)
        combo.setToolTip(HEAD_TIPS["include"])
        combo.setProperty("loading", True)
        combo.currentIndexChanged.connect(lambda _=0, c=combo: self._chosen(c))
        return combo

    def _chosen(self, combo) -> None:
        if not combo.property("loading"):
            self.commitData.emit(combo)
            self.closeEditor.emit(combo, QStyledItemDelegate.NoHint)

    def setEditorData(self, editor, index) -> None:
        editor.setProperty("loading", True)
        editor.setCurrentIndex(max(0, editor.findData(index.data(Qt.DisplayRole) == INCLUDE[True])))
        editor.setProperty("loading", False)

    def setModelData(self, editor, model, index) -> None:
        model.setData(index, bool(editor.currentData()), Qt.EditRole)

    def updateEditorGeometry(self, editor, option, index) -> None:
        editor.setGeometry(option.rect)


class RunDelegate(QStyledItemDelegate):
    """The Deney No cell with the run-type pill (three letters on the type's accent) and the Deney Adı cell
    with the status dot, both painted here from the row (nothing stored, no widget). ``kind`` is
    ``"pill"`` or ``"dot"``. The item view draws background, selection and focus; the text is drawn
    after the mark, so a column is as wide as mark + text."""

    DOT = 8

    def __init__(self, view, kind: str):
        super().__init__(view)
        self.kind = kind
        self._metrics_key, self._metrics = None, None

    def _pill_font(self, option) -> QFont:
        f = QFont(option.font)
        f.setBold(True)
        f.setPointSizeF(max(6.0, f.pointSizeF() * 0.8))
        return f

    def _mark_width(self, option, index) -> int:
        if self.kind == "dot":
            return self.DOT + PAD
        code = run_code(index.model().rows[index.row()].get("run_type", ""))
        return self._pill_metrics(option).horizontalAdvance(code) + 10 + PAD

    def _pill_metrics(self, option) -> QFontMetrics:
        """The pill font's metrics, built once per base font (not once per painted cell)."""
        key = option.font.key()
        if self._metrics_key != key:
            self._metrics_key, self._metrics = key, QFontMetrics(self._pill_font(option))
        return self._metrics

    def sizeHint(self, option, index):
        base = super().sizeHint(option, index)
        return QSize(base.width() + self._mark_width(option, index), base.height())

    def paint(self, painter, option, index) -> None:
        model, r = index.model(), index.row()
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        text, opt.text = opt.text, ""
        widget = opt.widget
        (widget.style() if widget is not None else QApplication.style()).drawControl(
            QStyle.CE_ItemViewItem, opt, painter, widget)
        selected = bool(opt.state & QStyle.State_Selected)
        fg = opt.palette.color(QPalette.HighlightedText if selected else QPalette.Text)
        rect = QRectF(option.rect)
        mark = self._mark_width(option, index)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        if self.kind == "dot":
            d = self.DOT
            painter.setPen(Qt.NoPen)
            painter.setBrush(model.dot_colors[model.status_of(r)])
            painter.drawEllipse(QPointF(rect.left() + PAD + d / 2, rect.center().y()), d / 2, d / 2)
            text_rect = rect.adjusted(PAD + mark, 0, -PAD, 0)
            flags = int(Qt.AlignLeft | Qt.AlignVCenter | Qt.TextSingleLine)
        else:
            row = model.rows[r]
            painter.setFont(self._pill_font(option))
            w, h = mark - PAD, min(rect.height() - 6, painter.fontMetrics().height() + 2)
            pill = QRectF(rect.left() + PAD, rect.center().y() - h / 2, w, h)
            painter.setPen(Qt.NoPen)
            painter.setBrush(model.pill_color(str(row.get("run_type", ""))))
            painter.drawRoundedRect(pill, h / 2, h / 2)
            painter.setPen(model.pill_text)
            painter.drawText(pill, int(Qt.AlignCenter | Qt.TextSingleLine), run_code(row.get("run_type", "")))
            text_rect = rect.adjusted(mark + PAD, 0, -PAD, 0)
            flags = int(Qt.AlignRight | Qt.AlignVCenter | Qt.TextSingleLine)
        painter.setFont(option.font)
        painter.setPen(fg)
        painter.drawText(text_rect, flags, option.fontMetrics.elidedText(text, Qt.ElideRight, int(text_rect.width())))
        painter.restore()


class StatsModel(QAbstractTableModel):
    """İstatistik view: one row per response, read-only, from ``engine.worksheet_stats`` (nothing computed here)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.stats: list[dict] = []

    def reset(self, stats: list) -> None:
        self.beginResetModel()
        self.stats = stats
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.stats)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(STATS_KEYS)

    def text(self, r: int, c: int) -> str:
        v = self.stats[r][STATS_KEYS[c]]
        return v if isinstance(v, str) else fmt(v, 4)

    def data(self, index, role=_DISPLAY):
        if role == _DISPLAY:
            return self.text(index.row(), index.column())
        if role == _ALIGN_ROLE:
            return _LEFT if index.column() == 0 else _RIGHT
        if role == _TIP and index.column() == 0:
            return plain_tip(self.stats[index.row()]["name"])
        return None

    def flags(self, index):
        return _FLAGS_RO

    def headerData(self, section, orientation, role=_DISPLAY):
        if orientation == _VERTICAL:
            return str(section + 1) if role == _DISPLAY else None
        return STATS_HEADS[section] if role == _DISPLAY and 0 <= section < len(STATS_HEADS) else None


class _Cell:
    """QTableWidgetItem-like view of one cell (text, setText, background, flags, toolTip): the
    tests and the screenshot script address cells this way."""

    def __init__(self, model: WorksheetModel, r: int, c: int):
        self.model, self.index = model, model.index(r, c)

    def text(self) -> str:
        return self.model.data(self.index) or ""

    def setText(self, text: str) -> None:
        self.model.setData(self.index, text, Qt.EditRole)

    def background(self) -> QBrush:
        return self.model.data(self.index, Qt.BackgroundRole) or QBrush()

    def foreground(self) -> QBrush:
        return self.model.data(self.index, Qt.ForegroundRole) or QBrush()

    def flags(self):
        return self.model.flags(self.index)

    def toolTip(self) -> str:
        return self.model.data(self.index, Qt.ToolTipRole) or ""


class _Head:
    def __init__(self, model: WorksheetModel, c: int):
        self.model, self.c = model, c

    def text(self) -> str:
        return self.model.headerData(self.c, Qt.Horizontal) or ""

    def toolTip(self) -> str:
        return self.model.headerData(self.c, Qt.Horizontal, Qt.ToolTipRole) or ""


class HeatLegend(QWidget):
    """The key of the Isı Haritası, painted from the theme tokens at paint time (so a theme switch needs no
    restyling): low, the five steps (numbered, each in its own paired text colour), high."""

    SW_W, SW_H, GAP = 30, 18, 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(self.SW_H + 6)
        self.setToolTip(tr("<p>Her yanıtın hücreleri, o yanıtın en düşük ve en yüksek değeri arasında beş eşit "
                           "basamağa bölünür.</p>"))

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        fm = painter.fontMetrics()
        x, y = 0, (self.height() - self.SW_H) // 2
        painter.setPen(QColor(theme.color("muted")))
        for text in (tr("Düşük"), None, tr("Yüksek")):
            if text is None:
                for i in range(theme.HEAT_STEPS):
                    bg, fg = theme.heat_colors(i)
                    box = QRectF(x, y, self.SW_W, self.SW_H)
                    painter.setPen(Qt.NoPen)
                    painter.setBrush(QColor(bg))
                    painter.drawRoundedRect(box, 3, 3)
                    painter.setPen(QColor(fg))
                    painter.drawText(box, int(Qt.AlignCenter), str(i + 1))
                    x += self.SW_W + self.GAP
                painter.setPen(QColor(theme.color("muted")))
                continue
            w = fm.horizontalAdvance(text)
            painter.drawText(QRectF(x, 0, w, self.height()), int(Qt.AlignLeft | Qt.AlignVCenter), text)
            x += w + self.GAP * 2
        painter.drawText(QRectF(x, 0, max(0, self.width() - x), self.height()), int(Qt.AlignLeft | Qt.AlignVCenter),
                         tr("(her yanıtın kendi en düşük-en yüksek aralığı)"))
        painter.end()


class RunTypeLegend(QWidget):
    """The key of the run-type pills: one chip per type that occurs (the pill's three letters on its accent, the
    type's name and how many runs), painted from the tokens at paint time. ``set_counts`` takes ``{run_type: n}``
    in the order to show; no types, no chips."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.counts: dict[str, int] = {}
        self.setFixedHeight(theme.CARD["legend_h"])

    def set_counts(self, counts: dict) -> None:
        order = list(theme.RUN_TYPE_ACCENT)
        self.counts = {k: counts[k] for k in sorted(counts, key=lambda k: order.index(k) if k in order else len(order))}
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        small = QFont(self.font())
        small.setPointSizeF(theme.TYPE_PT["caption"])
        bold = QFont(small)
        bold.setBold(True)
        gap, h = theme.SPACE["sm"], self.height() - 6
        x, y = 0.0, 3.0
        for kind, n in self.counts.items():
            code = run_code(kind)
            p.setFont(bold)
            cw = QFontMetrics(bold).horizontalAdvance(code) + 12
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(theme.run_type_color(kind)))
            p.drawRoundedRect(QRectF(x, y, cw, h), h / 2, h / 2)
            p.setPen(QColor(theme.color("badge_fg")))
            p.drawText(QRectF(x, y, cw, h), int(Qt.AlignCenter | Qt.TextSingleLine), code)
            x += cw + gap // 2
            p.setFont(small)
            text = f"{run_type_label(kind)} ({n})"
            tw = QFontMetrics(small).horizontalAdvance(text)
            p.setPen(QColor(theme.color("muted")))
            p.drawText(QRectF(x, y, tw + 2, h), int(Qt.AlignLeft | Qt.AlignVCenter | Qt.TextSingleLine), text)
            x += tw + gap * 2


class WorksheetTable(QTableView):
    """The worksheet view with Excel-style Ctrl+C / Ctrl+V / Delete, plus a few QTableWidget-like
    accessors (``item``, ``horizontalHeaderItem``, ``rowCount``, ``setCurrentCell``)."""

    def __init__(self, page):
        super().__init__()
        self.page = page

    def keyPressEvent(self, event):
        if event.matches(QKeySequence.Paste):
            self.page.paste()
            return
        if event.matches(QKeySequence.Copy):
            self.page.copy()
            return
        if event.key() in (Qt.Key_Delete, Qt.Key_Backspace) and self.state() != QTableView.EditingState:
            self.page.clear_selected()
            return
        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        index = self.indexAt(event.position().toPoint())
        if event.button() == Qt.LeftButton and index.isValid() and self.page.is_include_column(index.column()):
            self.include_editor(index.row(), popup=True)   # one click opens the list, as the combo did

    def include_editor(self, row: int, popup: bool = False) -> QComboBox | None:
        """Open the Dahil/Hariç combo box of ``row`` (the editor the delegate creates)."""
        c = self.page.columns.index("include") if "include" in self.page.columns else -1
        if c < 0 or not 0 <= row < self.model().rowCount():
            return None
        index = self.model().index(row, c)
        self.setCurrentIndex(index)
        self.edit(index)
        editor = self.indexWidget(index) or next(
            (w for w in self.viewport().findChildren(QComboBox) if w.isVisible()), None)
        if popup and editor is not None:
            QTimer.singleShot(0, editor.showPopup)
        return editor

    # QTableWidget-like accessors
    def item(self, r: int, c: int) -> _Cell | None:
        m = self.model()
        return _Cell(m, r, c) if 0 <= r < m.rowCount() and 0 <= c < m.columnCount() else None

    def horizontalHeaderItem(self, c: int) -> _Head | None:
        return _Head(self.model(), c) if 0 <= c < self.model().columnCount() else None

    def rowCount(self) -> int:
        return self.model().rowCount()

    def columnCount(self) -> int:
        return self.model().columnCount()

    def setCurrentCell(self, r: int, c: int) -> None:
        self.setCurrentIndex(self.model().index(r, c))

    def currentRow(self) -> int:
        return self.currentIndex().row()

    def currentColumn(self) -> int:
        return self.currentIndex().column()

    def selected_cells(self) -> list[tuple[int, int]]:
        return [(i.row(), i.column()) for i in self.selectionModel().selectedIndexes()]


class WorksheetPage(BasePage):
    title = tr("Çalışma Tablosu")
    hint = (tr("Deneyleri Çalışma Sırası'na göre yapın ve ölçtüğünüz değerleri yeşil başlıklı yanıt sütunlarına "
            "girin. Excel'den hücre kopyalayıp Ctrl+V ile yapıştırabilirsiniz."))

    def __init__(self, main):
        super().__init__(main)
        bar = FlowLayout(spacing=theme.SPACE["sm"])   # wraps on a narrow page: no horizontal page scroll
        for text, slot in ((tr("İçe aktar (Excel/CSV)..."), self.import_dialog),
                           (tr("Dışa aktar (Excel/CSV)..."), self.export_dialog),
                           (tr("Kopyala"), self.copy), (tr("Yapıştır"), self.paste)):
            b = QPushButton(text)
            b.clicked.connect(slot)
            bar.addWidget(b)
        self.simulate_btn = QPushButton(tr("Örnek ölçümleri simüle et"))
        self.simulate_btn.setToolTip(tr("Yalnızca örnek projede: examples/make_responses.py ile yanıtları doldurur."))
        self.simulate_btn.clicked.connect(self.simulate)
        bar.addWidget(self.simulate_btn)
        self.body.addLayout(bar)
        self.design_warning = plain_label()
        self.design_warning.setObjectName("errorText")
        self.design_warning.setWordWrap(True)
        self.design_warning.setVisible(False)
        self.body.addWidget(self.design_warning)
        # view state: page attributes only (never project data, never in the undo stack)
        self.mode = "table"
        self.search = ""
        self.types: set[str] = set()
        self.statuses: set[str] = set()
        self.include_filter: bool | None = None
        self.hidden: set[str] = set()
        self.coded_on = False
        self.panel_on = False   # data entry first: the panel is opt-in (it takes 340 px from the response columns)
        self.body.addWidget(self._build_summary())
        self.body.addWidget(self._build_controls())
        self.table = WorksheetTable(self)
        self.table.setObjectName("sheetTable")
        self.model = WorksheetModel(self)
        self.table.setModel(self.model)
        self.header = ColoredHeader(self.table)
        self.table.setHorizontalHeader(self.header)
        self.header.setSectionResizeMode(QHeaderView.Interactive)
        self.header.setResizeContentsPrecision(SIZE_ROWS)
        self.table.verticalHeader().setDefaultSectionSize(24)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)   # no per-row size hints
        self.table.setAlternatingRowColors(True)   # banded rows: a plain cell takes ``alt_row`` on every other row
        self.table.setMinimumHeight(TABLE_MIN_H)   # a low window scrolls the page instead of squeezing the table
        self.include_delegate = IncludeDelegate(self.table)
        self.pill_delegate = RunDelegate(self.table, "pill")
        self.dot_delegate = RunDelegate(self.table, "dot")
        self.table.setItemDelegateForColumn(0, self.pill_delegate)   # Deney No: the run-type pill
        self.table.setItemDelegateForColumn(1, self.dot_delegate)    # Deney Adı: the status dot
        # right-click menu and Ctrl+H, not a toolbar button: the button row of a project without
        # per-response exclusions keeps its look (a sixth button wrapped it at 1024 px)
        self.exclude_action = QAction(tr("Yanıttan hariç tut / dahil et"), self.table)
        self.exclude_action.setShortcut(QKeySequence("Ctrl+H"))
        self.exclude_action.setShortcutContext(Qt.WidgetWithChildrenShortcut)
        self.exclude_action.setToolTip(texts.TIPS["exclude_for"])
        self.exclude_action.triggered.connect(self.toggle_excluded_for)
        self.table.addAction(self.exclude_action)
        self.table.setContextMenuPolicy(Qt.ActionsContextMenu)
        self.stats_table = QTableView()
        self.stats_model = StatsModel(self)
        self.stats_table.setModel(self.stats_model)
        self.stats_table.setAlternatingRowColors(True)
        self.stats_table.setMinimumHeight(STATS_MIN_H)
        self.stats_table.verticalHeader().setDefaultSectionSize(24)
        self.stats_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.stats_table.setSelectionBehavior(QTableView.SelectRows)
        self.stats_table.setEditTriggers(QTableView.NoEditTriggers)
        self.stats_table.setVisible(False)
        # the table sits in a card with a header row (2.5); the table, model and delegate are unchanged
        self.table_card, cl = card_frame("runs")
        self.table_card.setObjectName("tableCard")
        head = QHBoxLayout()
        title = QLabel(WS_CARD_TITLE)
        title.setObjectName("cardTitle")
        head.addWidget(title)
        head.addStretch(1)
        self.counts_label = QLabel()
        self.counts_label.setObjectName("cardCaption")
        head.addWidget(self.counts_label)
        cl.addLayout(head)
        cl.addWidget(self.table, 1)
        cl.addWidget(self.stats_table, 1)
        self.stats_note = plain_label(STATS_NOTE)
        self.stats_note.setObjectName("cardCaption")
        self.stats_note.setWordWrap(True)
        self.stats_note.setVisible(False)
        cl.addWidget(self.stats_note)
        self.legend = HeatLegend()
        self.legend.setVisible(False)
        cl.addWidget(self.legend)
        self.run_legend = RunTypeLegend()   # the run-type pills' key
        cl.addWidget(self.run_legend)
        center = QHBoxLayout()
        center.setSpacing(10)
        center.addWidget(self.table_card, 1)
        self.rail = SheetRail(self)
        self.rail.setFixedWidth(RAIL_W)
        self.rail.setVisible(False)
        center.addWidget(self.rail)
        self.body.addLayout(center, 1)
        self.info = plain_label()
        self.info.setWordWrap(True)
        self.body.addWidget(self.info)
        self.columns: list[str] = []
        self.rows: list[dict] = []
        self._layout_key = None
        self._groups = None

    # --- summary card, controls --------------------------------------------------------------
    def _chip(self, key: str, caption: str, icon: str, accent: str | None = None) -> QFrame:
        """A KPI chip: the icon tile (a status chip's glyph carries the colour of the table's status dot, so it
        doubles as that dot's legend), the count over its caption."""
        frame = MetricChip(caption, "", icon=icon, accent=accent)
        value = frame.value_label
        self.chip_values[key] = value
        self.chips[key] = frame
        return frame

    def _build_summary(self) -> QFrame:
        """Chips (counts from ``engine.sheet_summary``; the three status chips carry the colour of the
        table's status dot, so they are its legend) and the labelled progress bar."""
        card, lay = card_frame()
        card.setObjectName("sheetSummary")
        self.chip_values: dict[str, QLabel] = {}
        self.count_anims: dict = {}   # running chip / progress counts by key (empty with animations off)
        self.mode_fade = None
        self.chips: dict[str, QFrame] = {}
        flow = FlowLayout(spacing=theme.SPACE["sm"])
        for key, caption, icon, accent in (("total", tr("Toplam deney"), "worksheet", None),
                                           ("completed", tr("Tamamlanan"), "check", theme.STATUS_TONE["completed"]),
                                           ("partial", tr("Eksik"), "warning", theme.STATUS_TONE["partial"]),
                                           ("pending", tr("Bekleyen"), "clock", theme.STATUS_TONE["pending"]),
                                           ("factors", tr("Faktör"), "factors", None),
                                           ("responses", tr("Yanıt"), "responses", None),
                                           ("design", tr("Tasarım"), "wizard", None)):
            flow.addWidget(self._chip(key, caption, icon, accent))
        lay.addLayout(flow)
        row = QHBoxLayout()
        row.setSpacing(10)
        self.progress_caption = QLabel(tr("Deney İlerlemesi"))
        self.progress_caption.setObjectName("cardCaption")
        row.addWidget(self.progress_caption)
        self.progress = QProgressBar()
        self.progress.setObjectName("sheetProgress")
        self.progress.setRange(0, PROGRESS_STEPS)
        self.progress.setTextVisible(False)   # a label beside the bar: text over the gradient could not keep its contrast
        row.addWidget(self.progress, 1)
        self.progress_label = plain_label()
        self.progress_label.setObjectName("chipValue")
        row.addWidget(self.progress_label)
        lay.addLayout(row)
        self.progress.setToolTip(tr("<p>Tüm yanıtları girilmiş deneylerin toplam deneye oranı.</p>"))
        return card

    def _build_controls(self) -> QWidget:
        box = QWidget()
        flow = FlowLayout(box, spacing=8)
        self.view_tabs = SegmentedTabs()
        for key, label in VIEW_MODES:
            self.view_tabs.addTab(QWidget(), label, VIEW_TIPS[key])
        self.view_tabs.stack.setVisible(False)   # the four views share one table; the buttons are the switch
        self.view_tabs.currentChanged.connect(self._mode_changed)
        flow.addWidget(self.view_tabs)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText(tr("Ara: deney, faktör, değer..."))
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setMinimumWidth(150)
        self.search_edit.setToolTip(tr("<p>Görünen hücrelerde, deney türünde ve durumda arar (büyük/küçük harf fark etmez).</p>"))
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(SEARCH_DELAY_MS)
        self.search_timer.timeout.connect(self._search_changed)
        self.search_edit.textChanged.connect(lambda _=None: self.search_timer.start())
        flow.addWidget(self.search_edit)
        self.filter_btn = QPushButton(tr("Filtre"))
        self.filter_btn.setToolTip(tr("<p>Deneyleri türüne, durumuna ve Dahil/Hariç değerine göre süzer.</p>"))
        self.filter_menu = QMenu(self.filter_btn)
        self.filter_menu.aboutToShow.connect(self._fill_filter_menu)
        self.filter_btn.setMenu(self.filter_menu)
        flow.addWidget(self.filter_btn)
        self.columns_btn = QPushButton(tr("Sütunlar"))
        self.columns_btn.setToolTip(tr("<p>Sütunları gösterir veya gizler; kodlanmış faktör değerlerini ekler.</p>"))
        self.columns_menu = QMenu(self.columns_btn)
        self.columns_menu.aboutToShow.connect(self._fill_columns_menu)
        self.columns_btn.setMenu(self.columns_menu)
        flow.addWidget(self.columns_btn)
        self.panel_btn = QPushButton(tr("Grafik paneli"))
        self.panel_btn.setCheckable(True)
        self.panel_btn.setChecked(False)
        self.panel_btn.setToolTip(tr("<p>Tablonun yanındaki model grafiği panelini açar veya kapatır. Dar pencerelerde "
                                     "panel kendiliğinden gizlenir.</p>"))
        self.panel_btn.toggled.connect(self.set_panel)
        flow.add_right(self.panel_btn)
        return box

    def on_show(self) -> None:
        # keyboard focus in the table, where the per-row combo boxes used to take it (not on a
        # toolbar button of the page)
        focus = QApplication.focusWidget()
        if focus is None or not self.isAncestorOf(focus):
            self.table.setFocus(Qt.OtherFocusReason)

    def is_include_column(self, c: int) -> bool:
        return 0 <= c < len(self.columns) and self.columns[c] == "include"

    # --- view state (page attributes; a change rebuilds the rows and the model together) ---
    @property
    def heat_on(self) -> bool:
        return self.mode == "heat"

    def set_view_mode(self, key: str) -> None:
        self.view_tabs.setCurrentIndex([k for k, _ in VIEW_MODES].index(key))

    def _mode_changed(self, i: int) -> None:
        self.mode = VIEW_MODES[i][0]
        self.refresh()
        # the table fades in on a mode switch (``None``: animations off, the final state is the same)
        self.mode_fade = anim.fade_in(self.table, duration_ms=theme.MOTION["normal_ms"])

    def set_search(self, text: str) -> None:
        """Search now (the box itself waits ``SEARCH_DELAY_MS`` after the last key)."""
        self.search_edit.blockSignals(True)
        self.search_edit.setText(text)
        self.search_edit.blockSignals(False)
        self.search_timer.stop()
        self._search_changed()

    def _search_changed(self) -> None:
        self.search = self.search_edit.text()
        self.refresh()

    def set_filter(self, types=None, statuses=None, include="keep") -> None:
        """Set the run-type, status and Dahil/Hariç filters (None keeps one as it is; ``include`` True, False
        or None for all)."""
        if types is not None:
            self.types = set(types)
        if statuses is not None:
            self.statuses = set(statuses)
        if include != "keep":
            self.include_filter = include
        self.refresh()

    def clear_filters(self) -> None:
        self.search_timer.stop()
        self.search_edit.blockSignals(True)
        self.search_edit.clear()
        self.search_edit.blockSignals(False)
        self.search, self.types, self.statuses, self.include_filter = "", set(), set(), None
        self.refresh()

    @property
    def filtered(self) -> bool:
        return bool(self.search.strip() or self.types or self.statuses or self.include_filter is not None)

    def set_coded(self, on: bool) -> None:
        self.coded_on = bool(on)
        self.refresh()

    def set_column_hidden(self, key: str, hidden: bool) -> None:
        (self.hidden.add if hidden else self.hidden.discard)(key)
        self.refresh()

    def set_panel(self, on: bool) -> None:
        self.panel_on = bool(on)
        if self.panel_btn.isChecked() != self.panel_on:
            self.panel_btn.setChecked(self.panel_on)
        self._layout_rail()

    def _fill_filter_menu(self) -> None:
        m = self.filter_menu
        m.clear()
        present = sorted({str(r.get("run_type", "")) for r in self.project.worksheet})
        for kind in present:
            a = m.addAction(tr("Tür: {0}").format(run_type_label(kind)))
            a.setCheckable(True)
            a.setChecked(kind in self.types)
            a.toggled.connect(lambda on, k=kind: self.set_filter(types=self.types | {k} if on else self.types - {k}))
        m.addSeparator()
        for st, label in STATUS_LABELS.items():
            a = m.addAction(tr("Durum: {0}").format(label))
            a.setCheckable(True)
            a.setChecked(st in self.statuses)
            a.toggled.connect(lambda on, k=st: self.set_filter(statuses=self.statuses | {k} if on else self.statuses - {k}))
        m.addSeparator()
        for value, label in ((True, INCLUDE[True]), (False, INCLUDE[False])):
            a = m.addAction(tr("Yalnızca {0}").format(label))
            a.setCheckable(True)
            a.setChecked(self.include_filter is value)
            a.toggled.connect(lambda on, v=value: self.set_filter(include=v if on else None))
        m.addSeparator()
        m.addAction(tr("Süzgeçleri temizle")).triggered.connect(self.clear_filters)

    def _fill_columns_menu(self) -> None:
        m = self.columns_menu
        m.clear()
        for key, head in zip(self.columns, self.model.heads):
            if is_coded(key):
                continue
            a = m.addAction(head)
            a.setCheckable(True)
            a.setChecked(key not in self.hidden)
            a.toggled.connect(lambda on, k=key: self.set_column_hidden(k, not on))
        m.addSeparator()
        a = m.addAction(tr("Kodlanmış değerler"))
        a.setCheckable(True)
        a.setChecked(self.coded_on)
        a.setToolTip(tr("Her faktörün yanına -1...+1 kodlu değerini salt okunur sütun olarak ekler."))
        a.toggled.connect(self.set_coded)

    def _layout_rail(self) -> None:
        """The analysis panel shows when it is on and the page is wide enough (``DASH["reflow_w"]``)."""
        show = self.panel_on and self.width() >= theme.DASH["reflow_w"]
        wide = self.width() >= theme.DASH["reflow_w"]
        self.panel_btn.setVisible(wide)   # nothing to switch while the panel is hidden for lack of room
        if show != self.rail.isVisibleTo(self):
            self.rail.setVisible(show)
        if show:
            self.rail.sync()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "rail"):
            self._layout_rail()

    def update_next_step(self) -> None:
        super().update_next_step()
        if self.rail.isVisibleTo(self):   # a fit or an edit that clears the fits: the panel follows
            self.rail.sync()

    def _heat_bounds(self) -> dict | None:
        """Per response (lo, hi) of the values its fit uses: ``engine.worksheet_stats`` min / max; None when the heatmap is off."""
        if not self.heat_on:
            return None
        return {st["name"]: (st["min"], st["max"]) for st in engine.worksheet_stats(self.project) if st["min"] is not None}

    def refresh(self) -> None:
        self._loading = True
        p = self.project
        self.simulate_btn.setVisible(p.example)
        factors, responses = p.factor_names, p.response_names
        formulas = p.derived_formulas()
        fcols = [c for n in factors for c in ((n, CODED_PREFIX + n) if self.coded_on else (n,))]
        columns = list(RUN_HEADS) + fcols + responses
        derived = {x["name"] for x in p.responses if x.get("derived")}
        all_rows = sort_rows(p.worksheet, self.mode == "order")
        self.rows = select_rows(all_rows, responses, columns, derived, self.search, self.types, self.statuses,
                                self.include_filter)
        shown = WS_CARD_COUNTS if len(self.rows) == len(all_rows) else WS_FILTERED_COUNTS
        self.counts_label.setText(shown.format(len(self.rows), len(factors), len(responses)) if shown is WS_CARD_COUNTS
                                  else shown.format(len(self.rows), len(all_rows), len(factors), len(responses)))
        heads, tips = [], []
        by_name = {f["name"]: f for f in p.factors}
        for c in columns:
            if c in RUN_HEADS:
                heads.append(RUN_HEADS[c])
                tips.append(HEAD_TIPS[c])
            elif is_coded(c):
                label = p.label(c[len(CODED_PREFIX):])
                heads.append(tr("{0} (kod)").format(label))
                tips.append(plain_tip(tr("{0}: kodlanmış değer (-1 ile +1 arası), salt okunur.").format(label)))
            else:
                head = (DERIVED_PREFIX if c in formulas else "") + p.label(c)
                tip = ""
                f = by_name.get(c)
                if f is not None and f.get("kind") == "categorical":
                    # deliberate rich text: level names come from the user or a file, escaped
                    tip = tr("<p>Nitel faktör. Seviyeler: ") + html.escape(", ".join(factor_levels(f))) + "</p>"
                elif c in formulas and c in responses:
                    tip = plain_tip(tr("{0}: türetilmiş yanıt, formülle hesaplanır (salt okunur): {1}").format(head, formulas[c]))
                if not tip and len(head) > NAME_TIP_CHARS:
                    tip = plain_tip(head)   # a long name is elided in the header (QA2 D7)
                heads.append(head)
                tips.append(tip)
        # derived responses hold full-precision quotients: shown with 4
        # significant digits, stored unchanged (the cell text is only display)
        old_include = self.columns.index("include") if "include" in self.columns else None
        kept = self._selection_state()
        self.columns = columns
        self.model.heat_bounds = self._heat_bounds()
        self.model.reset(columns, heads, tips, self.rows, derived, formulas, responses)
        self._restore_selection(kept)
        n_run = len(RUN_HEADS)
        self.header.set_roles({**{n_run + j: "factor_head" for j in range(len(fcols))},
                               **{n_run + len(fcols) + j: "response_head" for j in range(len(responses))}})
        groups = [(tr("Deney"), 0, n_run - 1, None)]
        if fcols:
            groups.append((tr("Faktörler"), n_run, n_run + len(fcols) - 1, "factor_head"))
        if responses:
            groups.append((tr("Yanıtlar"), n_run + len(fcols), len(columns) - 1, "response_head"))
        if groups != self._groups:
            self._groups = groups
            self.header.set_groups(groups)
        if old_include is not None:
            self.table.setItemDelegateForColumn(old_include, None)
        self.table.setItemDelegateForColumn(columns.index("include"), self.include_delegate)
        self.table.setItemDelegateForColumn(0, self.pill_delegate)
        self.table.setItemDelegateForColumn(1, self.dot_delegate)
        for j, c in enumerate(columns):
            self.table.setColumnHidden(j, c in self.hidden)
        key = (tuple(heads), len(self.rows) > 0, self.coded_on, tuple(sorted(self.hidden)))
        if key != self._layout_key:   # widths only when the columns change: an undo stays fast
            self._layout_key = key
            self._fit_columns()
        stats = self.mode == "stats"
        self.table.setVisible(not stats)
        self.stats_table.setVisible(stats)
        self.stats_note.setVisible(stats)
        self.legend.setVisible(self.heat_on)
        counts: dict[str, int] = {}
        for r in all_rows:
            kind = str(r.get("run_type", ""))
            counts[kind] = counts.get(kind, 0) + 1
        self.run_legend.set_counts(counts)
        self.run_legend.setVisible(not stats and bool(counts))
        if stats:
            self.stats_model.reset(engine.worksheet_stats(p))
            self.stats_table.resizeColumnsToContents()
        self._loading = False
        self._update_warning()
        self._update_info()
        self._layout_rail()

    def _selection_state(self) -> tuple:
        """(current row, column, selected ranges) before a model reset."""
        sm = self.table.selectionModel()
        cur = self.table.currentIndex()
        ranges = [(s.top(), s.left(), s.bottom(), s.right()) for s in sm.selection()] if sm is not None else []
        return (cur.row(), cur.column(), ranges) if cur.isValid() else (-1, -1, ranges)

    def _restore_selection(self, state: tuple) -> None:
        """Put the current cell and the selection back after a reset (an undo/redo, a refresh),
        clamped to the new table: the next typed value or Ctrl+V lands where the user was
        (QA4 D5: after Ctrl+Z there was no current cell and Ctrl+V went to row 1, Deney No)."""
        row, col, ranges = state
        n, m = self.model.rowCount(), self.model.columnCount()
        if not n or not m or row < 0:
            return
        sm = self.table.selectionModel()
        sm.setCurrentIndex(self.model.index(min(row, n - 1), min(col, m - 1)), QItemSelectionModel.NoUpdate)
        sel = QItemSelection()
        for top, left, bottom, right in ranges:
            if top < n and left < m:
                sel.select(self.model.index(top, left), self.model.index(min(bottom, n - 1), min(right, m - 1)))
        if sel.isEmpty():
            sel.select(sm.currentIndex(), sm.currentIndex())
        sm.select(sel, QItemSelectionModel.Select)

    def _fit_columns(self) -> None:
        self.table.resizeColumnsToContents()
        for j in range(len(RUN_HEADS), len(self.columns)):
            self.table.setColumnWidth(j, min(max(self.table.columnWidth(j), MIN_COL), NAME_COL_MAX))

    def _widen(self, c: int, text: str) -> None:
        """A typed value longer than its column widens it (up to the cap), as a rebuild did."""
        want = self.table.fontMetrics().horizontalAdvance(text) + 12
        if want > self.table.columnWidth(c):
            self.table.setColumnWidth(c, min(want, NAME_COL_MAX))

    def _update_warning(self) -> None:
        warning = engine.design_warning(self.project)
        self.design_warning.setText("⚠ " + warning if warning else "")
        self.design_warning.setVisible(bool(warning))

    def _update_info(self, extra: str = "") -> None:
        p = self.project
        sm = engine.sheet_summary(p.worksheet, p.response_names)
        self._update_summary(sm)
        if not p.worksheet:
            self.info.setText(tr("Tablo boş: Yeni tasarım sihirbazıyla bir tasarım oluşturun veya bir Excel/CSV dosyası "
                              "içe aktarın."))
            return
        filled = ", ".join(f"{p.label(n)}: {sm['filled'][n]}/{sm['total']}" for n in p.response_names)
        text = tr("{n} deney").format(n=sm['total']) + (tr(" ({excluded} hariç)").format(excluded=sm['excluded']) if sm['excluded'] else "") + "."
        per_response = sm["excluded_for"]
        if per_response:
            text += tr(" Yalnızca bir yanıttan hariç değer: {per_response}.").format(per_response=per_response)
        self.info.setText((extra + "  " if extra else "") + tr("{text} Girilen ölçümler: {filled}").format(text=text, filled=filled))

    def _count_to(self, key: str, setter, end: int, shown: str) -> None:
        """Count a chip or the progress bar from what it shows now to ``end`` (``anim.animate_value``,
        ``MOTION["normal_ms"]``). ``animate_value`` returns ``None`` with animations off after one
        ``setter(end)``; an unchanged value or an unreadable ``shown`` sets ``end`` at once. The final
        state is ``end`` on every path; a newer call replaces a running count. ``count_anims`` holds the last animation per key (a
        finished one stays until the next call for that key pops it); with animations off nothing new
        is added, but an entry from an earlier animated update survives until that next call."""
        running = self.count_anims.pop(key, None)
        if running is not None:
            running.stop()
            running.deleteLater()
        start = int(shown) if shown.lstrip("-").isdigit() else end
        if start == end:
            setter(str(end) if key != "progress" else end)
            return
        owner = self.progress if key == "progress" else self.chip_values[key]
        fn = (lambda v: setter(round(v))) if key == "progress" else (lambda v: setter(str(round(v))))
        running = anim.animate_value(owner, fn, end, duration_ms=theme.MOTION["normal_ms"], start=start)
        if running is not None:
            self.count_anims[key] = running

    def _update_summary(self, sm: dict) -> None:
        """The chips and the progress bar, from ``engine.sheet_summary`` (``sm``) and the project."""
        p = self.project
        for key in ("total", "completed", "partial", "pending"):
            self._count_to(key, self.chip_values[key].setText, int(sm[key]), self.chip_values[key].text())
        self.chip_values["factors"].setText(str(len(p.factors)))
        self.chip_values["responses"].setText(str(len(p.responses)))
        self.chip_values["design"].setText(design_label(p.design) if p.worksheet else "-")
        self._count_to("progress", lambda v: self.progress.setValue(round(v)), round(sm["progress"] * PROGRESS_STEPS),
                       str(self.progress.value()))
        self.progress_label.setText(tr("{done} / {total} (%{pct})").format(
            done=sm["completed"], total=sm["total"], pct=fmt(round(100 * sm["progress"], 1), 4) or "0"))

    def _changed(self, rows=None, factor_touched: bool = False) -> None:
        """After an edit of the shown rows: repaint them (all when ``rows`` is None), update the
        counts and, when a factor column changed, the design warning. No rebuild."""
        if factor_touched:
            self.model.coded_cache.clear()   # coded values are derived from the factor cells: recomputed on paint
        if self.heat_on:   # an edit moves the bounds: every graded cell may change step (still a dataChanged)
            self.model.heat_bounds = self._heat_bounds()
            self.model.all_changed()
        elif rows is None:
            self.model.all_changed()
        else:
            for r in rows:
                self.model.row_changed(r)
        if factor_touched:
            self._update_warning()
        self._update_info()

    def set_included(self, i: int, included_: bool) -> None:
        """Mark the displayed row ``i`` Dahil (True) or Hariç (False): one undo step."""
        if included(self.rows[i]) == included_:
            return
        self.main.record_undo(tr("Dahil/Hariç"))
        self.rows[i]["include"] = included_
        self.main.mark_dirty()
        self._changed([i])

    def _set_value(self, row: dict, col: str, text: str) -> str | None:
        """Store a typed value; returns a Turkish error text or None."""
        if col == "exp_name":
            row[col] = text.strip()
            return None
        if col == "include":
            from doe.cli import CLIError, include_flag

            try:
                row[col] = include_flag(text)
            except CLIError:
                return (tr("Dahil/Hariç değeri anlaşılamadı ('{0}'); Dahil/Hariç, evet/hayır, yes/no veya 1/0 yazın.").format(text.strip()[:60]))
            return None
        f = next((f for f in self.project.factors if f["name"] == col), None)
        if f is not None and f.get("kind") == "categorical":
            # the same level rule as import and the kind switch ('1,5' and '2.50' name '2.5')
            levels = [v.strip() for v in factor_levels(f)]
            level = match_level(levels, text)
            if text.strip() and level is None:
                return tr("'{col}' için seviye şunlardan biri olmalı: {0}.").format(', '.join(levels), col=col)
            row[col] = level
            return None
        try:
            row[col] = parse_number(text)
        except AmbiguousNumber as e:
            return f"{e} ({col})"
        except ValueError:
            return tr("'{text}' bir sayı değil ({col}).").format(text=text, col=col)
        return None

    def edit_cell(self, r: int, c: int, text: str) -> None:
        """A typed cell (the model's setData): one undo step, the row repainted, no rebuild."""
        if (self._loading or r >= len(self.rows) or c >= len(self.columns) or self.columns[c] in READ_ONLY
                or is_coded(self.columns[c])):
            return
        if self.columns[c] in self.model.formulas:
            self.main.show_message(tr("Formülle hesaplanan sütun"), tr(
                                                                      "'{0}' türetilmiş bir yanıt: değerleri formülden hesaplanır ve elle girilemez. Formülü "
                                                                      "Yanıtlar sayfasında değiştirin.").format(self.columns[c]))
            pulse_refusal(self.table)
            return
        if text == self.model.text(r, c):
            # an editor committed without a change (Enter, click away): the shown text may be
            # rounded (4 significant digits for a derived response, 10 otherwise), so writing it
            # back would lose precision, clear the fits and add an undo step. QTableWidget skipped
            # unchanged text the same way (QA3 review C1). Our choice: the editor starts from the
            # shown text, as before; a real edit replaces the value.
            return
        col = self.columns[c]
        self.main.record_undo(tr("hücre düzenleme"))
        err = self._set_value(self.rows[r], col, text)
        self.main.mark_dirty()
        self._changed([r], factor_touched=col in self.project.factor_names)
        if not err:
            self._widen(c, self.model.text(r, c))
        else:
            self.main.show_message(tr("Geçersiz değer"), err)
            pulse_refusal(self.table)   # the table's border, not a cell widget: the model is untouched

    def paste(self) -> None:
        """Paste a tab-separated block with its top-left cell at the current cell: into the
        column the user selected (Deney Adı takes text, Dahil/Hariç takes Dahil/Hariç, yes/no,
        1/0). Deney No and Çalışma Sırası come from the design and are never overwritten: a paste
        that starts there is refused with the reason, cells of a wider block that land there are
        skipped and counted."""
        text = QGuiApplication.clipboard().text()
        if not text or not self.rows:
            return
        block = tabular.parse_clipboard(text)
        r0 = max(self.table.currentRow(), 0)
        c0 = max(self.table.currentColumn(), 0)
        if c0 < len(self.columns) and self.columns[c0] in READ_ONLY:
            self.main.show_message(tr("Yapıştırma"), tr(
                                                        "'{0}' sütunu tasarımdan gelir ve değiştirilemez. Yapıştırmak için Deney Adı, Dahil/Hariç, "
                                                        "bir faktör veya bir yanıt sütununda bir hücre seçin.").format(RUN_HEADS[self.columns[c0]]))
            return
        if c0 < len(self.columns) and is_coded(self.columns[c0]):
            self.main.show_message(tr("Yapıştırma"), tr(
                "Kodlanmış değer sütunları salt okunurdur. Yapıştırmak için Deney Adı, Dahil/Hariç, bir faktör "
                "veya bir yanıt sütununda bir hücre seçin."))
            return
        self.main.record_undo(tr("yapıştırma"))
        errors, outside, locked, computed = [], 0, 0, 0
        factors = set(self.project.factor_names)
        touched = False
        for i, line in enumerate(block):
            for j, val in enumerate(line):
                r, c = r0 + i, c0 + j
                if r >= len(self.rows) or c >= len(self.columns):
                    outside += 1
                    continue
                if self.columns[c] in READ_ONLY or is_coded(self.columns[c]):
                    locked += 1
                    continue
                if self.columns[c] in self.model.formulas:
                    computed += 1
                    continue
                touched = touched or self.columns[c] in factors
                err = self._set_value(self.rows[r], self.columns[c], val)
                if err:
                    errors.append(tr("Satır {0}: {err}").format(r + 1, err=err))
        self.main.mark_dirty()
        self._changed(range(r0, min(r0 + len(block), len(self.rows))), factor_touched=touched)
        notes = []
        if outside:
            notes.append(tr("{outside} hücre tablonun dışında kaldığı için alınmadı.").format(outside=outside))
        if locked:
            notes.append(tr(
                             "{locked} hücre Deney No / Çalışma Sırası sütununa denk geldiği için alınmadı (bu sütunlar "
                             "değiştirilemez).").format(locked=locked))
        if computed:
            notes.append(tr(
                             "{computed} hücre formülle hesaplanan (türetilmiş) bir yanıt sütununa denk geldiği için "
                             "alınmadı.").format(computed=computed))
        if errors:
            self.main.show_message(tr("Yapıştırma"), tr("Bazı hücreler alınamadı:\n") + "\n".join(errors[:15] + notes))
        elif notes:
            self._update_info(" ".join(notes))

    def copy_text(self, r: int, c: int) -> str:
        """A cell as Ctrl+C copies it: numbers in full precision (the shortest text that reads
        back as the same float), not the rounded display text (QA4 D4: 4 significant digits
        of a derived response changed the values when pasted back). '.' is the decimal mark,
        as ``parse_number`` and Excel's clipboard import read it."""
        col = self.columns[c]
        v = self.model.coded_value(self.rows[r], col) if is_coded(col) else self.rows[r].get(col)
        if isinstance(v, float) and math.isfinite(v):
            return str(int(v)) if v.is_integer() and abs(v) < 1e15 else repr(v)
        return self.model.text(r, c)

    def copy(self) -> None:
        cells = self.table.selected_cells()
        if not cells:
            return
        top, bottom = min(r for r, _ in cells), max(r for r, _ in cells)
        left, right = min(c for _, c in cells), max(c for _, c in cells)
        lines = ["\t".join(self.copy_text(r, c) for c in range(left, right + 1)) for r in range(top, bottom + 1)]
        QGuiApplication.clipboard().setText("\n".join(lines))

    def clear_selected(self) -> None:
        """Delete/Backspace: empty the selected factor, response and Deney Adı cells (one undo
        step; QA4 D12: Deney Adı was skipped silently). Cells that are empty already change
        nothing, so the fits, the saved state and the undo stack stay as they are (QA4 D11)."""
        cells = []
        for r, c in self.table.selected_cells():
            col = self.columns[c] if c < len(self.columns) else None
            if (col is None or col in READ_ONLY + ("include",) or col in self.model.formulas or is_coded(col)
                    or r >= len(self.rows)):
                continue
            empty = "" if col == "exp_name" else None
            if self.rows[r].get(col) not in (None, ""):
                cells.append((r, col, empty))
        if not cells:
            return
        self.main.record_undo(tr("hücreleri temizleme"))
        touched = False
        for r, col, empty in cells:
            self.rows[r][col] = empty
            touched = touched or col in self.project.factor_names
        self.main.mark_dirty()
        self._changed(sorted({r for r, _, _ in cells}), factor_touched=touched)

    def selected_response_cells(self) -> list[tuple[int, str]]:
        """(displayed row, response) of every selected cell in a measured or derived response
        column."""
        out = []
        responses = set(self.project.response_names)
        for r, c in self.table.selected_cells():
            if r < len(self.rows) and c < len(self.columns) and self.columns[c] in responses:
                out.append((r, self.columns[c]))
        return sorted(set(out))

    def toggle_excluded_for(self) -> bool:
        """Exclude the selected response cells from their response's model only (the run stays in
        the other models), or include them again when every one of them is excluded already. One
        undo step; the rows are repainted, nothing is rebuilt."""
        cells = self.selected_response_cells()
        if not cells:
            self.main.show_message(tr("Yanıttan hariç tut"), tr("Önce bir yanıt sütununda (yeşil başlık) bir veya daha "
                                   "fazla hücre seçin. Deneyi tüm yanıtlardan çıkarmak için Dahil/Hariç sütununu "
                                   "kullanın."))
            return False
        exclude = not all(self.project.excluded_for(self.rows[r], name) for r, name in cells)
        self.main.record_undo(tr("yanıttan hariç tutma") if exclude else tr("yanıta yeniden dahil etme"))
        for r, name in cells:
            row = self.rows[r]
            names = [n for n in (row.get("excluded_for") or []) if n != name] + ([name] if exclude else [])
            if names:
                row["excluded_for"] = names   # a new list: undo snapshots never share it
            else:
                row.pop("excluded_for", None)
        self.main.mark_dirty()
        self._changed(sorted({r for r, _ in cells}))
        return True

    def import_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("Tablo içe aktar"), str(self.main.browse_dir()), tr("Excel veya CSV (*.xlsx *.csv);;Tüm dosyalar (*)"))
        if path:
            self.import_file(path)

    def import_file(self, path: str) -> None:
        p = self.project
        try:
            errs = p.validate_factors() + p.validate_responses()
            if errs:
                raise engine.EngineInputError(tr("Önce faktör ve yanıt tanımlarını düzeltin:\n") + "\n".join(errs))
            if p.worksheet and not self.main.confirm(tr("İçe aktarılan tablo mevcut çalışma tablosunun yerini alacak. "
                                                     "Devam edilsin mi?")):
                return
            table = tabular.read_table(path)
            self.main.record_undo(tr("içe aktarma"))
            notes: list[str] = []
            n = tabular.import_table(p, table, notes)
        except Exception as e:  # noqa: BLE001 - shown as a Turkish message
            self.main.show_error(tr("İçe aktarma başarısız"), e)
            return
        self.main.mark_dirty()
        self.main.refresh_all()
        self.main.status(tr("{n} satır içe aktarıldı.").format(n=n))
        if notes:   # a column left out is said, never silent (QA4 D7)
            self.main.show_message(tr("İçe aktarma notu"), "\n".join(notes))

    def export_dialog(self) -> None:
        start = str(self.main.default_save_path(self.project.name, tr("tablo"), ".xlsx"))
        path, flt = QFileDialog.getSaveFileName(self, tr("Tablo dışa aktar"), start,
                                                tr("Excel (*.xlsx);;CSV (*.csv)"))
        if path:
            self.export_file(path)

    def export_file(self, path: str) -> None:
        try:
            if path.lower().endswith(".csv"):
                tabular.export_csv(self.project, path)
            else:
                if not path.lower().endswith(".xlsx"):
                    path += ".xlsx"
                tabular.export_xlsx(self.project, path)
        except Exception as e:  # noqa: BLE001
            self.main.show_error(tr("Dışa aktarma başarısız"), e)
            return
        self.main.status(tr("Tablo kaydedildi: {path}").format(path=path))

    def simulate(self) -> None:
        self.main.record_undo(tr("örnek ölçüm simülasyonu"))
        try:
            engine.simulate_example_responses(self.project)
        except Exception as e:  # noqa: BLE001
            self.main.show_error(tr("Simülasyon başarısız"), e)
            return
        self.main.mark_dirty()
        self.main.refresh_all()
