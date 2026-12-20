# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Optimizasyon: goals, factor limits, Monte Carlo settings, best settings,
probability of failure, a contour plot at the optimum and a sweet-spot map."""

from __future__ import annotations

import html

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (QBoxLayout, QCheckBox, QComboBox, QGroupBox, QHBoxLayout, QHeaderView,
                               QLabel, QPushButton, QScrollArea, QSizePolicy, QSpinBox, QSplitter, QTableWidget, QTabWidget,
                               QVBoxLayout, QWidget)

from doe import progress
from doe.limits import MAX_MC_N
from doe_gui import charts, engine, theme
from doe_gui.pages.analysis_page import fit_reason
from doe_gui.gauge import Gauge
from doe_gui.pages.base import (BasePage, FlowLayout, LatestJob, cap_columns, card_frame, cell_combo, fill_table, fit_name_combo, fmt, item,
                                name_combo, name_item, keep_wrapped_height, plain_label, reason_label,
                                set_header_tips, set_reason)
from doe_gui.project import DISTRIBUTIONS, GOALS, factor_levels, parse_number
from doe_gui.texts import (DIST_LABELS, GOAL_LABELS, OPT_BEST_TITLE, OPT_GAUGE_LABEL, OPT_GAUGE_SCALE, OPT_NO_RESULT,
                           OPT_POF_LABEL, OPT_PREDICTED_TITLE, OPT_RAW_LABEL, OPT_RAW_SCALE, OPT_RESULT_CAPTION,
                           OPT_RESULT_TITLE, OPT_STATUS_DONE, TIPS)
from doe_gui.i18n import tr

GOAL_COLS = [tr("Yanıt"), tr("Amaç"), tr("Alt sınır"), tr("Hedef"), tr("Üst sınır"), tr("Ağırlık"), tr("Kritik")]
# "Alt" / "Üst": the group title already says these are the factor limits, and the short headers let
# the name column keep its width beside the wide distribution chooser
FACTOR_COLS = [tr("Faktör"), tr("Alt"), tr("Üst"), tr("Sabit"), tr("MC dağılımı"), tr("Parametre")]
GOAL_TIPS = {1: TIPS["goal"], 2: TIPS["low"], 3: TIPS["target"], 4: TIPS["high"], 5: TIPS["weight"],
             6: TIPS["critical"]}
FACTOR_TIPS = {1: TIPS["limit_low"], 2: TIPS["limit_high"], 3: TIPS["fixed"], 4: TIPS["mc_dist"],
               5: TIPS["mc_param"]}
HELD_COLS = [tr("Sabit tutulan faktör"), tr("Değer (boş = optimum)")]
QUAL_DIST_REASON = (tr("Nitel bir faktörün Monte Carlo dağılımı her zaman 'Sabit': seviyeler arasında sapma "
                    "tanımlı değildir. Sapmayı nicel faktörlere girin."))


def _compact(t: QTableWidget) -> QTableWidget:
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
    t.horizontalHeader().setStretchLastSection(True)
    return t


def _name_first(t: QTableWidget) -> QTableWidget:
    """An input table whose name column takes the width the value columns leave: every value column
    stays in view without a horizontal scroll bar (the name elides, its tooltip has the full text)."""
    t.verticalHeader().setVisible(False)
    h = t.horizontalHeader()
    h.setStretchLastSection(False)
    h.setSectionResizeMode(QHeaderView.ResizeToContents)
    h.setSectionResizeMode(0, QHeaderView.Stretch)
    h.setMinimumSectionSize(NAME_COL_MIN)
    return t


def _result_table() -> QTableWidget:
    """A result table of the Sonuç card: read-only, the name column takes the width the value columns
    leave (a name elides in the middle only when even that is too narrow, so a marker at its end such as
    '(formülden)' stays in view; the tooltip has it in full)."""
    t = QTableWidget()
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QTableWidget.NoEditTriggers)
    t.setTextElideMode(Qt.ElideMiddle)
    t.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
    return t


def _result_columns(t: QTableWidget) -> int:
    """Name column stretches, value columns as wide as their content; returns the width the table
    needs to show every column without eliding or a scroll bar (px)."""
    h = t.horizontalHeader()
    t.__dict__.pop("_capped_modes", None)   # fill_table's cap: these tables are never capped
    h.setStretchLastSection(False)
    need = 2 * t.frameWidth()
    for j in range(t.columnCount()):
        h.setSectionResizeMode(j, QHeaderView.Stretch if j == 0 else QHeaderView.ResizeToContents)
        need += max(t.sizeHintForColumn(j), h.sectionSizeHint(j))
    return need


def _result_height(t: QTableWidget, empty_rows: int = 2) -> None:
    """As tall as the header and every row: the card grows instead of the table scrolling."""
    rows = t.rowCount() or empty_rows
    row_h = t.rowHeight(0) if t.rowCount() else t.verticalHeader().defaultSectionSize()
    t.setFixedHeight(t.horizontalHeader().sizeHint().height() + rows * row_h + 2 * t.frameWidth())


def _fit_rows(t: QTableWidget) -> None:
    """Make an input table as tall as its header and rows, at most ``INPUT_ROWS_MAX`` rows (more
    scroll inside the table): no empty table body between the two groups."""
    rows = min(max(t.rowCount(), 1), INPUT_ROWS_MAX)
    row_h = t.rowHeight(0) if t.rowCount() else t.verticalHeader().defaultSectionSize()
    t.setFixedHeight(t.horizontalHeader().sizeHint().height() + rows * row_h + 2 * t.frameWidth() + 2)


LEFT_MIN, RIGHT_MIN = 330, 380   # px of the two panes: neither is squeezed to a strip (QA2 D7)
INPUT_ROWS_MAX = 8               # rows an input table shows before it scrolls
NAME_COL_MIN = 48                # px a column of an input table keeps at least
PLOT_CANVAS_MIN = 400            # px of the contour / sweet-spot canvas: the axes keep >= 250 px under
                                 # the title and the legend below (QA3 D6: 73 px at 1400x900)
HELD_MAX = 96                    # px of the held-factor table under the sweet spot
PLOT_MIN_HEIGHT = PLOT_CANVAS_MIN + HELD_MAX + 70   # px of the plot tabs (tab bar, table, note): a lower
                                 # window scrolls the page instead of laying the table over the chart
PANES_STACK_BELOW = 980          # px of the page below which the inputs sit above the results (the
                                 # two panes side by side left neither table its columns at 1024x700)
STACK_SLACK = 30                 # px more than the two result tables need before they go back side by side


class _FixedTabs(QTabWidget):
    """The plot tabs take the height left over, at least ``PLOT_MIN_HEIGHT``. Without this the
    wrapped note under the chart made the tab widget height-for-width, the right pane asked for
    its preferred ~940 px and squeezed the Sonuç box under the axis choosers."""

    def hasHeightForWidth(self) -> bool:
        return False


def _round(v: float) -> float:
    return float(f"{v:.4g}")


def default_limits(values: list[float], goal: str) -> dict:
    """Suggested limits for a newly chosen goal, from the measured values (a novice does not
    know what 'low' and 'target' should be): maximize -> low = smallest, target = largest
    measurement; minimize -> target = smallest, high = largest; target -> low/high = range,
    target = middle. Empty when there are fewer than two distinct values."""
    if len(values) < 2 or goal not in ("maximize", "minimize", "target"):
        return {}
    lo, hi = min(values), max(values)
    if not hi > lo:
        return {}
    r_lo, r_hi = _round(lo), _round(hi)
    if not r_hi > r_lo:
        r_lo, r_hi = lo, hi
    if goal == "maximize":
        return {"low": r_lo, "target": r_hi}
    if goal == "minimize":
        return {"target": r_lo, "high": r_hi}
    mid = _round((lo + hi) / 2)
    if not r_lo < mid < r_hi:
        mid = (r_lo + r_hi) / 2
    return {"low": r_lo, "target": mid, "high": r_hi}


def optimize_reason(p) -> str | None:
    reason = fit_reason(p)
    if reason:
        return reason
    if not any((p.goals.get(n) or {}).get("goal", "none") != "none" for n in p.response_names):
        return tr("Hedefler tablosunun 'Amaç' sütununda en az bir yanıt için Maksimize, Minimize veya Hedef seçin.")
    return None


def goal_limit_problems(p) -> list[str]:
    """One localised line per chosen goal whose limits the optimiser would refuse (the rules of
    ``doe.optimize.desirability.Goal``: maximize low < target, minimize target < high, target low <
    target < high with the target optional), so 'Optimize et' explains in the UI language where to
    enter them instead of failing with the engine's English text (regression QA, tutorial 07). A
    cell that is not a number is left to the engine, which reports it (our choice: no second
    parser of malformed files here)."""
    out = []
    for name in p.response_names:
        g = p.goals.get(name) or {}
        goal = g.get("goal", "none")
        try:
            low, target, high = (parse_number(g.get(k)) for k in ("low", "target", "high"))
        except ValueError:
            continue
        if goal == "maximize" and (low is None or target is None or not low < target):
            out.append(tr("{name} (Maksimize): 'Alt sınır' ve 'Hedef' girin; alt sınır hedeften küçük olmalı.").format(name=name))
        elif goal == "minimize" and (target is None or high is None or not target < high):
            out.append(tr("{name} (Minimize): 'Hedef' ve 'Üst sınır' girin; hedef üst sınırdan küçük olmalı.").format(name=name))
        elif goal == "target" and (low is None or high is None or not low < high
                                   or (target is not None and not low < target < high)):
            out.append(tr("{name} (Hedef): 'Alt sınır' ve 'Üst sınır' girin; alt sınır < hedef < üst sınır olmalı.").format(name=name))
    if out:
        out.append(tr("Sınırları bu sayfadaki 'Yanıt hedefleri' tablosuna veya Yanıtlar sayfasına girin."))
    return out


class OptimizePage(BasePage):
    title = tr("Optimizasyon")
    hint = (tr("Her yanıt için hedefi ve kabul sınırlarını girin. Maksimize: alt sınır < hedef; minimize: hedef < üst "
            "sınır; hedef: alt < hedef < üst. Hata olasılığı, faktörlerdeki sapmalarla (Monte Carlo) bir yanıtın "
            "sınırların dışına çıkma olasılığıdır."))

    def __init__(self, main):
        super().__init__(main)
        self.bad_cells: dict[int, set] = {}
        self._contour_job = LatestJob(self)
        # the actions sit in the title row: in view at any window size, also when a low window
        # scrolls the page, and the panes keep their height (QA2 D6)
        actions = self.title_actions
        split = QSplitter(Qt.Horizontal)
        split.setChildrenCollapsible(False)
        self.split = split
        self.body.addWidget(split, 1)
        scroll = QScrollArea()
        scroll.setMinimumWidth(LEFT_MIN)
        scroll.setWidgetResizable(True)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 6, 0)
        scroll.setWidget(left)
        split.addWidget(scroll)

        g = QGroupBox(tr("Yanıt hedefleri"))
        gl = QVBoxLayout(g)
        self.goal_table = _name_first(QTableWidget(0, len(GOAL_COLS)))
        self.goal_table.setHorizontalHeaderLabels(GOAL_COLS)
        set_header_tips(self.goal_table, GOAL_TIPS)
        self.goal_table.itemChanged.connect(self._goals_edited)
        gl.addWidget(self.goal_table)
        lv.addWidget(g)

        f = QGroupBox(tr("Faktör sınırları ve Monte Carlo dağılımları (boş sınır = tasarım aralığı)"))
        fl = QVBoxLayout(f)
        self.factor_table = _name_first(QTableWidget(0, len(FACTOR_COLS)))
        self.factor_table.setHorizontalHeaderLabels(FACTOR_COLS)
        set_header_tips(self.factor_table, FACTOR_TIPS)
        self.factor_table.itemChanged.connect(self._factors_edited)
        fl.addWidget(self.factor_table)
        mc = FlowLayout()
        self.mc_check = QCheckBox(tr("Hata olasılığını hesapla (Monte Carlo)"))
        self.mc_n = QSpinBox()
        self.mc_n.setRange(100, MAX_MC_N)
        self.mc_n.setSingleStep(1000)
        self.mc_seed = QSpinBox()
        self.mc_seed.setRange(0, 2_000_000_000)
        self.noise_check = QCheckBox(tr("Artık gürültüsünü ekle"))
        fl.addWidget(self.mc_check)
        for label, w, tip in ((tr("Simülasyon sayısı:"), self.mc_n, "mc_n"), (tr("Tohum:"), self.mc_seed, "mc_seed")):
            lab = QLabel(label)
            lab.setToolTip(TIPS[tip])
            w.setToolTip(TIPS[tip])
            mc.addWidget(lab)
            mc.addWidget(w)
        mc.addWidget(self.noise_check)
        fl.addLayout(mc)
        self.mc_check.setToolTip(TIPS["mc_enabled"])
        self.noise_check.setToolTip(TIPS["mc_noise"])
        for w in (self.mc_check, self.noise_check):
            w.toggled.connect(self._mc_edited)
        for w in (self.mc_n, self.mc_seed):
            w.valueChanged.connect(self._mc_edited)
        lv.addWidget(f)

        self.opt_btn = QPushButton(tr("Optimize et"))
        self.opt_btn.setObjectName("primary")
        self.opt_btn.setMinimumWidth(150)
        self.opt_btn.clicked.connect(self.run_optimize)
        actions.addWidget(self.opt_btn)
        self.opt_reason = reason_label()
        self.opt_reason.setAlignment(Qt.AlignRight)
        self.body.insertWidget(0, self.opt_reason)

        # the results card (2.5): the gauge (0 - 1) beside the raw distance score, both labelled, then the
        # optimum factor settings and the predicted responses
        r, rl = card_frame("optimize", OPT_RESULT_TITLE, OPT_RESULT_CAPTION)
        keep_wrapped_height(r)
        top = QHBoxLayout()
        gcol = QVBoxLayout()
        self.gauge = Gauge(compact=True)
        gcol.addWidget(self._caption(OPT_GAUGE_LABEL, OPT_GAUGE_SCALE))
        gcol.addWidget(self.gauge)
        gcol.addStretch(1)
        top.addLayout(gcol)
        vcol = QVBoxLayout()
        self.desir_label = plain_label("-")
        self.pof_label = plain_label("-")
        self.desir_label.setObjectName("bigValue")
        self.pof_label.setObjectName("bigValue")
        # the headline is the probability alone; its error, run count and per-response shares are a
        # quiet line under it (a whole sentence in the big type pushed the tables out of view)
        self.pof_detail = plain_label()
        self.pof_detail.setWordWrap(True)
        self.pof_detail.setObjectName("pageHint")
        self.desir_label.setToolTip(TIPS["desirability"])
        self.pof_label.setToolTip(TIPS["pof"])
        vcol.addWidget(self._caption(OPT_RAW_LABEL, TIPS["desirability"]))
        vcol.addWidget(self.desir_label)
        scale = QLabel(OPT_RAW_SCALE + " " + OPT_GAUGE_SCALE)
        scale.setWordWrap(True)
        scale.setObjectName("pageHint")
        vcol.addWidget(scale)
        vcol.addStretch(1)
        top.addLayout(vcol, 1)
        rl.addLayout(top)
        rl.addWidget(self._caption(OPT_POF_LABEL, TIPS["pof"]))
        rl.addWidget(self.pof_label)
        rl.addWidget(self.pof_detail)
        # the constraints at the optimum (plain text: factor names); hidden without constraints
        self.constraint_label = plain_label()
        self.constraint_label.setWordWrap(True)
        self.constraint_label.setVisible(False)
        rl.addWidget(self.constraint_label)
        tables = QHBoxLayout()
        self.best_table = _result_table()
        self.pred_table = _result_table()
        self._result_need = (0, 0)   # px each result table needs (_result_columns)
        for t in (self.best_table, self.pred_table):
            _result_height(t)
        best_col, pred_col = QVBoxLayout(), QVBoxLayout()
        best_col.addWidget(self._caption(OPT_BEST_TITLE))
        best_col.addWidget(self.best_table)
        best_col.addStretch(1)
        pred_col.addWidget(self._caption(OPT_PREDICTED_TITLE))
        pred_col.addWidget(self.pred_table)
        pred_col.addStretch(1)
        tables.addLayout(best_col, 1)
        tables.addLayout(pred_col, 1)
        rl.addLayout(tables)
        self.result_tables = tables
        self.result_box = r
        r.installEventFilter(self)
        lv.addStretch(1)

        right = QWidget()
        rv = QVBoxLayout(right)
        rv.setContentsMargins(6, 0, 0, 0)
        rv.addWidget(r)
        cbar = QHBoxLayout()
        self.c_resp, self.c_x, self.c_y = (name_combo(QComboBox(), 8) for _ in range(3))
        for label, w in ((tr("Yanıt:"), self.c_resp), (tr("X ekseni:"), self.c_x), (tr("Y ekseni:"), self.c_y)):
            cbar.addWidget(QLabel(label))
            cbar.addWidget(w, 1)
            w.currentIndexChanged.connect(self.draw_contour)
        rv.addLayout(cbar)
        self.plot_tabs = _FixedTabs()
        self.plot_tabs.setMinimumHeight(PLOT_MIN_HEIGHT)   # a low window scrolls the page instead
        contour_tab = QWidget()
        ct = QVBoxLayout(contour_tab)
        ct.setContentsMargins(0, 0, 0, 0)
        self.contour_canvas = charts.ChartCanvas(contour_tab, 6, 5, PLOT_CANVAS_MIN)
        ct.addWidget(self.contour_canvas, 1)
        self.contour_note = plain_label()
        self.contour_note.setWordWrap(True)
        ct.addWidget(self.contour_note)
        sweet_tab = QWidget()
        st = QVBoxLayout(sweet_tab)
        st.setContentsMargins(0, 0, 0, 0)
        self.sweet_canvas = charts.ChartCanvas(sweet_tab, 6, 4.4, PLOT_CANVAS_MIN)
        self.sweet_canvas.setToolTip(TIPS["sweet_spot"])
        st.addWidget(self.sweet_canvas, 1)
        self.held_table = _compact(QTableWidget(0, 2))
        self.held_table.setHorizontalHeaderLabels(HELD_COLS)
        self.held_table.setMaximumHeight(HELD_MAX)
        self.held_table.setToolTip(tr("<p>Grafikte görünmeyen faktörlerin değeri. Boş bırakılırsa optimum (henüz "
                                   "optimizasyon yoksa tasarımın merkezi) kullanılır.</p>"))
        self.held_table.itemChanged.connect(self._held_edited)
        st.addWidget(self.held_table)
        self.sweet_note = plain_label()
        self.sweet_note.setWordWrap(True)
        st.addWidget(self.sweet_note)
        self.plot_tabs.addTab(contour_tab, tr("Kontur grafiği"))
        self.plot_tabs.addTab(sweet_tab, tr("Sweet spot"))
        self.plot_tabs.setTabToolTip(1, TIPS["sweet_spot"])
        rv.addWidget(self.plot_tabs, 1)
        right.setMinimumWidth(RIGHT_MIN)
        split.addWidget(right)
        split.setStretchFactor(0, 6)
        split.setStretchFactor(1, 5)
        split.setSizes([660, 540])
        self.inputs_scroll, self.inputs = scroll, left

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._orient()

    def _orient(self) -> None:
        """Side by side on a wide page, the inputs above the results on a narrow one (the page scrolls).
        Two thresholds, so a scroll bar that comes and goes cannot flip the layout back and forth."""
        stacked = self.split.orientation() == Qt.Vertical
        if not stacked and self.width() < PANES_STACK_BELOW:
            self.split.setOrientation(Qt.Vertical)
        elif stacked and self.width() > PANES_STACK_BELOW + 40:
            self.split.setOrientation(Qt.Horizontal)
        else:
            return
        self._fit_inputs()

    def _fit_inputs(self) -> None:
        # stacked: the inputs pane is as tall as its content, so it never scrolls inside the page scroll
        stacked = self.split.orientation() == Qt.Vertical
        self.inputs_scroll.setMinimumHeight(self.inputs.sizeHint().height() + 4 if stacked else 0)
        self.inputs_scroll.setMaximumHeight(self.inputs.sizeHint().height() + 4 if stacked else 16777215)

    @staticmethod
    def _caption(text: str, tip: str = "") -> QLabel:
        lab = QLabel(text)
        lab.setObjectName("cardCaption")
        lab.setTextFormat(Qt.PlainText)
        if tip:
            lab.setToolTip(tip)
        return lab

    def eventFilter(self, obj, event) -> bool:
        if obj is self.result_box and event.type() == QEvent.Resize:
            self._arrange_results(event.size().width())
        return super().eventFilter(obj, event)

    def _arrange_results(self, box_width: int | None = None) -> None:
        """The two result tables side by side when the Sonuç box has room for every column of both,
        else stacked (each then gets the box's full width): no column is cut and no name loses its
        end. Each side gets the share of the width its table needs. Two thresholds, so the scroll bar
        that a taller (stacked) box may bring cannot make the layout flip back and forth."""
        box = self.result_box
        m = box.layout().contentsMargins()
        room = (box.width() if box_width is None else box_width) - m.left() - m.right()
        nb, np_ = self._result_need
        need = nb + np_ + self.result_tables.spacing()
        stacked = self.result_tables.direction() == QBoxLayout.TopToBottom
        if not stacked and need > room:
            self.result_tables.setDirection(QBoxLayout.TopToBottom)
        elif stacked and need + STACK_SLACK <= room:
            self.result_tables.setDirection(QBoxLayout.LeftToRight)
        self.result_tables.setStretch(0, max(nb, 1))
        self.result_tables.setStretch(1, max(np_, 1))

    # --- project -> widgets -------------------------------------------------------
    def refresh(self) -> None:
        self._loading = True
        self.bad_cells = {}
        p = self.project
        self.goal_table.setRowCount(len(p.responses))
        for i, name in enumerate(p.response_names):
            g = p.goals.get(name, {})
            self.goal_table.setItem(i, 0, name_item(p.label(name)))
            cell_combo(self.goal_table, i, 1, {k: GOAL_LABELS[k] for k in GOALS}, g.get("goal", "none"),
                       self._goals_edited)
            for j, key in ((2, "low"), (3, "target"), (4, "high"), (5, "weight")):
                default = 1 if key == "weight" else None
                self.goal_table.setItem(i, j, item(fmt(g.get(key, default)), editable=True, align_right=True))
            crit = item("", editable=False)
            crit.setFlags(crit.flags() | Qt.ItemIsUserCheckable)
            crit.setCheckState(Qt.Checked if g.get("critical") else Qt.Unchecked)
            self.goal_table.setItem(i, 6, crit)
        self.goal_table.setTextElideMode(Qt.ElideMiddle)   # long names elided, tooltip in full (QA2 D7)
        limits = p.optimizer.get("limits", {})
        dists = p.optimizer["monte_carlo"].get("distributions", {})
        self.factor_table.setRowCount(len(p.factors))
        for i, fac in enumerate(p.factors):
            name = fac["name"]
            lim = limits.get(name, {})
            d = dists.get(name, {"type": "fixed"})
            self.factor_table.setItem(i, 0, name_item(p.label(name)))
            qual = fac.get("kind") == "categorical"
            for j, key in ((1, "lower"), (2, "upper"), (3, "fixed")):
                v = lim.get(key)
                if qual and key != "fixed":
                    # a qualitative factor has no range: the optimiser tries every level
                    self.factor_table.setItem(i, j, item("", editable=False))
                    continue
                self.factor_table.setItem(i, j, item(v if isinstance(v, str) else fmt(v), editable=True,
                                                     align_right=True))
            if qual:
                # deliberate rich text with the project's level names escaped
                tip = (tr("<p>Nitel faktör. Seviyeler: ") + html.escape(", ".join(factor_levels(fac)))
                       + tr(". Sabit sütunu boşsa optimizasyon her seviyeyi dener; bir seviye yazarak sabitleyin.</p>"))
                for j in range(4):
                    self.factor_table.item(i, j).setToolTip(tip)
            if qual:
                # a level has no spread: only 'Sabit', shown disabled with the reason (QA4 D9; the
                # engine refuses any other distribution for a qualitative factor)
                combo = cell_combo(self.factor_table, i, 4, {"fixed": DIST_LABELS["fixed"]}, "fixed",
                                   self._factors_edited)
                set_reason(combo, None, QUAL_DIST_REASON)
                self.factor_table.setItem(i, 5, item("", editable=False))
                continue
            combo = cell_combo(self.factor_table, i, 4, {k: DIST_LABELS[k] for k in DISTRIBUTIONS},
                               d.get("type", "fixed"), self._factors_edited)
            set_reason(combo, None, None)
            param = d.get("sd") if d.get("type") == "normal" else d.get("half_width")
            self.factor_table.setItem(i, 5, item(fmt(param), editable=True, align_right=True))
        mc = p.optimizer["monte_carlo"]
        self.mc_check.setChecked(bool(mc.get("enabled")))
        self.mc_n.setValue(int(mc.get("n", 10000)))
        self.mc_seed.setValue(int(mc.get("seed") or 0))
        self.noise_check.setChecked(bool(mc.get("residual_noise", True)))
        for combo, names in ((self.c_resp, p.response_names),
                             (self.c_x, [f["name"] for f in p.factors if f.get("kind") != "categorical"]),
                             (self.c_y, [f["name"] for f in p.factors if f.get("kind") != "categorical"])):
            cur = combo.currentText()
            combo.blockSignals(True)
            combo.clear()
            combo.addItems(names)
            if cur in names:
                combo.setCurrentText(cur)
            combo.blockSignals(False)
            fit_name_combo(combo, grow=False)
        if self.c_y.count() > 1 and self.c_y.currentIndex() == self.c_x.currentIndex():
            self.c_y.setCurrentIndex(1)
        self.factor_table.setTextElideMode(Qt.ElideMiddle)
        for t in (self.goal_table, self.factor_table):
            _fit_rows(t)
        self._fit_inputs()
        self._loading = False
        self.update_state()
        self.show_result()

    @property
    def held(self) -> dict[str, str]:
        """The sweet spot's held values (factor name -> text as typed), stored in the project
        (``optimizer["held"]``, saved since 1.6): renames, level renames, a removed factor and
        undo reach them through the project (``grids.apply_factor_items``)."""
        return self.project.optimizer.setdefault("held", {})

    def update_state(self) -> None:
        set_reason(self.opt_btn, self.opt_reason, optimize_reason(self.project),
                   tr("En iyi faktör ayarlarını arar (çok başlangıçlı) ve hata olasılığını hesaplar."))

    # --- widgets -> project -----------------------------------------------------
    def _cell(self, table, i, j):
        it = table.item(i, j)
        return it.text().strip() if it else ""

    def _mark_bad(self, table: QTableWidget, cells: set, messages: list[str], title: str) -> None:
        """Highlight cells whose text is not a number (red), clear the others, and tell the
        user once per edit. Bad cells block 'Optimize et' until fixed."""
        self._loading = True
        for i in range(table.rowCount()):
            for j in range(table.columnCount()):
                it = table.item(i, j)
                if it is not None and it.flags() & Qt.ItemIsEditable:
                    it.setBackground(QBrush(QColor(theme.color("bad_bg"))) if (i, j) in cells else QBrush())
        self._loading = False
        self.bad_cells[id(table)] = cells
        if messages:
            self.main.show_message(title, tr("Şu hücreler sayı olmalı (kırmızı işaretlendi):\n") + "\n".join(messages))

    def _prefill(self, i: int, name: str, goal: str) -> None:
        """A goal just chosen with empty limit cells gets limits suggested from the data."""
        if goal == (self.project.goals.get(name) or {}).get("goal", "none"):
            return
        if any(self._cell(self.goal_table, i, j) for j in (2, 3, 4)):
            return
        limits = default_limits(self.project.numeric_values(name), goal)
        self._loading = True
        for j, key in ((2, "low"), (3, "target"), (4, "high")):
            if key in limits:
                self.goal_table.item(i, j).setText(fmt(limits[key]))
        self._loading = False

    def _goals_edited(self, *_):
        if self._loading:
            return
        self.main.record_undo(tr("yanıt hedefi"))
        p = self.project
        bad, cells = [], set()
        for i, name in enumerate(p.response_names):
            combo = self.goal_table.cellWidget(i, 1)
            g = {"goal": combo.currentData() if combo else "none"}
            self._prefill(i, name, g["goal"])
            for j, key in ((2, "low"), (3, "target"), (4, "high"), (5, "weight")):
                try:
                    g[key] = parse_number(self._cell(self.goal_table, i, j))
                except ValueError:
                    g[key] = None
                    cells.add((i, j))
                    bad.append(f"{name} / {GOAL_COLS[j]}: '{self._cell(self.goal_table, i, j)}'")
            if g["weight"] is None:
                g["weight"] = 1.0
            crit = self.goal_table.item(i, 6)
            g["critical"] = bool(crit and crit.checkState() == Qt.Checked)
            p.goals[name] = g
        self.main.mark_dirty(invalidate=False)
        self.main.opt_result = None
        self._mark_bad(self.goal_table, cells, bad, tr("Geçersiz hedef değeri"))
        self.update_state()
        self.main.update_next_steps()
        if not cells:
            self.draw_sweet_spot()

    def _factors_edited(self, *_):
        if self._loading:
            return
        self.main.record_undo(tr("faktör sınırı / dağılımı"))
        p = self.project
        limits, dists = {}, {}
        bad, cells = [], set()
        for i, fac in enumerate(p.factors):
            name = fac["name"]
            lim = {}
            for j, key in ((1, "lower"), (2, "upper"), (3, "fixed")):
                text = self._cell(self.factor_table, i, j)
                if text:
                    if fac.get("kind") == "categorical":
                        lim[key] = text
                    else:
                        try:
                            lim[key] = parse_number(text)
                        except ValueError:
                            cells.add((i, j))
                            bad.append(f"{name} / {FACTOR_COLS[j]}: '{text}'")
            if lim:
                limits[name] = lim
            combo = self.factor_table.cellWidget(i, 4)
            kind = (combo.currentData() if combo else None) or "fixed"   # no choice: fixed
            if fac.get("kind") == "categorical":
                kind = "fixed"   # a level has no spread (QA4 D9)
            if kind != "fixed":
                try:
                    v = parse_number(self._cell(self.factor_table, i, 5))
                except ValueError:
                    v = None
                    cells.add((i, 5))
                    bad.append(f"{name} / {FACTOR_COLS[5]}: '{self._cell(self.factor_table, i, 5)}'")
                d = {"type": kind}
                if v is not None:
                    d["sd" if kind == "normal" else "half_width"] = v
                dists[name] = d
        p.optimizer["limits"] = limits
        p.optimizer["monte_carlo"]["distributions"] = dists
        self.main.mark_dirty(invalidate=False)
        self.main.opt_result = None
        self._mark_bad(self.factor_table, cells, bad, tr("Geçersiz faktör değeri"))

    def _mc_edited(self, *_):
        if self._loading:
            return
        self.main.record_undo(tr("Monte Carlo ayarı"), "mc")
        self.project.optimizer["monte_carlo"].update(enabled=self.mc_check.isChecked(), n=self.mc_n.value(),
                                                     seed=self.mc_seed.value(),
                                                     residual_noise=self.noise_check.isChecked())
        self.main.mark_dirty(invalidate=False)

    def _held_edited(self, it) -> None:
        if self._loading or it.column() != 1:
            return
        name = self.held_table.item(it.row(), 0).data(Qt.UserRole)
        text = it.text().strip()
        if text == self.held.get(name, ""):
            return
        self.main.record_undo(tr("sabit tutulan değer"))
        if text:
            self.held[name] = text
        else:
            self.held.pop(name, None)
        self.main.mark_dirty(invalidate=False)
        self.draw_sweet_spot()

    # --- run ----------------------------------------------------------------
    def _validate_mc(self) -> list[str]:
        errs = []
        for name, d in self.project.optimizer["monte_carlo"].get("distributions", {}).items():
            key = "sd" if d["type"] == "normal" else "half_width"
            if d.get(key) is None or d[key] < 0:
                errs.append(tr("{name}: {0} dağılımı için parametreye pozitif bir değer girin.").format(DIST_LABELS[d['type']], name=name))
        return errs

    def run_optimize(self) -> None:
        errs = self._validate_mc()
        if any(self.bad_cells.values()):
            errs.insert(0, tr("Kırmızı işaretli hücrelere sayı girin; bu değerlerle optimizasyon yapılamaz."))
        else:
            errs = goal_limit_problems(self.project) + errs
        if errs:
            self.main.show_message(tr("Optimizasyon"), "\n".join(errs))
            return
        try:
            snapshot = type(self.project).from_dict(self.project.to_dict())
        except Exception as e:  # noqa: BLE001 - a project the checks refuse: Turkish message, no traceback
            self._failed(e)
            return
        fits = self.main.fits

        def job():
            if fits is not None:
                return fits, engine.run_optimization(snapshot, fits)
            with progress.part(0, 2):   # fit first (half of the progress bar), then optimise
                f = engine.fit_all(snapshot)
            with progress.part(1, 2):
                return f, engine.run_optimization(snapshot, f)

        self.main.run_job(tr("Optimizasyon çalışıyor..."), job, self._done, self._failed)

    def _done(self, out) -> None:
        fits, res = out
        if self.main.fits is not fits:
            self.main.set_fits(fits)
        self.main.set_opt_result(res)
        self.main.status(OPT_STATUS_DONE.format(f"{res['desirability']:.2f}", f"{res['desirability_01']:.2f}"))

    def _failed(self, exc) -> None:
        self.main.show_error(tr("Optimizasyon başarısız"), exc)

    # --- display --------------------------------------------------------------
    def show_result(self) -> None:
        res = self.main.opt_result
        p = self.project
        if not res:
            self.desir_label.setText("-")
            self.pof_label.setText("-")
            self.pof_detail.setVisible(False)
            self.gauge.set_value(None)
            for t in (self.best_table, self.pred_table):
                t.clear()
                t.setRowCount(0)
                t.setColumnCount(0)
            self.contour_canvas.placeholder(OPT_NO_RESULT)
            self.contour_note.setText("")
            self.constraint_label.setVisible(False)
            for t in (self.best_table, self.pred_table):
                _result_height(t)
            self._result_need = (0, 0)
            self._arrange_results()
            self.draw_sweet_spot()
            return
        self.desir_label.setText(f"{res['desirability']:.2f}")
        self.gauge.set_value(res.get("desirability_01"))
        mc = res.get("monte_carlo")
        if mc:
            per = ", ".join(f"{k}: " + tr("%{n:.2f}").format(n=100 * v) for k, v in mc["per_response"].items())
            if "outside_constraints" in mc:
                per += tr("; kısıt dışı: %{0:.2f}").format(100 * mc['outside_constraints'])
            self.pof_label.setText(tr("%{n:.2f}").format(n=100 * mc['probability_of_failure']))
            self.pof_detail.setText(tr("± %{0:.2f}; {1} simülasyon; {per}").format(
                100 * mc['standard_error'], mc['n'], per=per))
        else:
            self.pof_label.setText("-")
            self.pof_detail.setText(tr("Hesaplanmadı (Monte Carlo kapalı)."))
        self.pof_detail.setVisible(True)
        fill_table(self.best_table, [tr("Faktör"), tr("Ayar")],
                   [[p.label(n), v if isinstance(v, str) else round(float(v), 4)]
                    for n, v in res["x_natural"].items()])
        rows = []
        for n, v in res["predicted"].items():
            score = res["per_response"].get(n)
            label = p.label(n)
            if n in res.get("evaluated_from_formula", ()):   # exact, not predicted (derived from factors only)
                label = tr("{name} (formülden)").format(name=label)
            rows.append([label, round(v, 4), None if score is None else round(score, 2)])
        # no goal column: the goal is set, and shown, in the Yanıt hedefleri table beside this card
        fill_table(self.pred_table, [tr("Yanıt"), tr("Tahmin"), tr("Puan")], rows)
        self._result_need = tuple(_result_columns(t) for t in (self.best_table, self.pred_table))
        for t in (self.best_table, self.pred_table):
            _result_height(t)
        self._arrange_results()
        cons = engine.constraint_rows(p, res) if res.get("constraints") and p.constraints else []
        self.constraint_label.setText(tr("Kısıtlar optimumda: ") + "; ".join(
            f"{text} → {fmt(v, 6)} ({state})" for _, text, v, state in cons))
        self.constraint_label.setVisible(bool(cons))
        self.draw_contour()

    def draw_contour(self, *_):
        if self._loading:
            return
        self.draw_sweet_spot()
        res, fits = self.main.opt_result, self.main.fits
        if not res or not fits:
            return
        resp, fx, fy = self.c_resp.currentText(), self.c_x.currentText(), self.c_y.currentText()
        if resp not in fits:
            self.contour_canvas.placeholder(tr("'{resp}' için model yok.").format(resp=resp))
            return
        if not fx or not fy or fx == fy:
            self.contour_canvas.placeholder(tr("Kontur grafiği için iki farklı sürekli faktör seçin."))
            return
        p = self.project

        def work():   # worker thread: the engine's grid only
            return engine.contour_grid(p, fits, res, resp, fx, fy)

        def done(grid):
            if self.main.opt_result is not res or self.main.fits is not fits:
                return   # the project moved on meanwhile
            X, Y, Z = grid
            V, shade_note = self._infeasible(fx, fy, res["x_coded"], X.shape[0])
            opt = (res["x_natural"][fx], res["x_natural"][fy])
            self.contour_canvas.plot(charts.contour, X, Y, Z, p.label(fx), p.label(fy),
                                     tr("{0}: tahmin kontur grafiği").format(p.label(resp)), opt, infeasible=V)
            others = [f"{p.label(n)} = {fmt(v if isinstance(v, str) else float(v), 4)}"
                      for n, v in res["x_natural"].items() if n not in (fx, fy)]
            self.contour_note.setText(tr("Diğer faktörler optimumda sabit: ") + (", ".join(others) or "-") + shade_note)

        self._contour_job.submit(tr("Kontur"), work, done, lambda e: self.main.show_error(tr("Kontur grafiği çizilemedi"), e))

    def wait_charts(self, timeout_s: float = 120.0) -> bool:
        """Block until the contour grid is drawn (tests, the screenshot script, the self-test)."""
        return self._contour_job.wait(timeout_s)

    def _infeasible(self, fx: str, fy: str, base, n: int) -> tuple:
        """Constraint-violation field for a plot and the Turkish sentence that explains its
        shading ('' when nothing is shaded); invalid constraints draw no shading and say why."""
        from doe_gui import texts

        try:
            V = engine.infeasible_field(self.project, fx, fy, base, n)
        except Exception as e:  # noqa: BLE001 - shown in the note, the plot itself still draws
            return None, " " + texts.INFEASIBLE_ERROR_NOTE + texts.error_message(e).split("\n")[0]
        if V is None or not (V > 0).any():
            return V, ""
        return V, " " + (texts.INFEASIBLE_ALL_NOTE if (V > 0).all() else texts.INFEASIBLE_NOTE)

    # --- sweet spot -----------------------------------------------------------
    def _fill_held(self, fx: str, fy: str) -> None:
        p = self.project
        names = [n for n in p.factor_names if n not in (fx, fy)]
        self._loading = True
        self.held_table.setRowCount(len(names))
        for i, n in enumerate(names):
            label = name_item(p.label(n))
            label.setData(Qt.UserRole, n)
            self.held_table.setItem(i, 0, label)
            self.held_table.setItem(i, 1, item(self.held.get(n, ""), editable=True, align_right=True))
        cap_columns(self.held_table, cols=[0])
        self._loading = False
        self.held_table.setVisible(bool(names))

    def draw_sweet_spot(self) -> None:
        fits, res, p = self.main.fits, self.main.opt_result, self.project
        fx, fy = self.c_x.currentText(), self.c_y.currentText()
        self._fill_held(fx, fy)
        self.sweet_note.setText("")
        if not fits:
            self.sweet_canvas.placeholder(tr("Sweet spot için önce Analiz sayfasında modeli uydurun."))
            return
        if optimize_reason(p):
            self.sweet_canvas.placeholder(tr("Sweet spot için hedefler tablosunda en az bir amaç seçin."))
            return
        if not fx or not fy or fx == fy:
            self.sweet_canvas.placeholder(tr("Sweet spot için iki farklı sürekli faktör seçin."))
            return
        try:
            base = engine.held_point(p, res, self.held)
            X, Y, _met, classes, n_goals = engine.sweet_spot_grid(p, fits, fx, fy, base)
        except Exception as e:  # noqa: BLE001 - goal or held-value problem: shown in place
            from doe_gui.texts import error_message

            self.sweet_canvas.placeholder(tr("Sweet spot çizilemedi:\n") + error_message(e).split("\n")[0])
            return
        V, shade_note = self._infeasible(fx, fy, base, X.shape[0])
        point = (res["x_natural"][fx], res["x_natural"][fy]) if res else None
        self.sweet_canvas.plot(charts.sweet_spot, X, Y, classes, n_goals, p.label(fx), p.label(fy),
                               tr("Sweet spot: karşılanan hedef sayısı"), point, infeasible=V)
        fs = engine.factor_set(p)
        nat = fs.to_natural(base.reshape(1, -1))[0]
        others = [f"{p.label(n)} = {fmt(v if isinstance(v, str) else float(v), 4)}"
                  for n, v in zip(fs.names, nat) if n not in (fx, fy)]
        where = tr("optimumda") if res else tr("tasarım merkezinde")
        self.sweet_note.setText(tr("Diğer faktörler (boş olanlar {where}): ").format(where=where) + (", ".join(others) or "-")
                                + shade_note)

    def report_view(self) -> dict:
        """The plot choices the report should repeat (axes, contour response, held values)."""
        return {"response": self.c_resp.currentText(), "fx": self.c_x.currentText(),
                "fy": self.c_y.currentText(), "held": dict(self.held)}
