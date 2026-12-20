# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Design wizard (in Turkish): Amaç -> Yanıtlar -> Faktörler -> Tasarım seç
-> Özet, with a chevron step bar and Geri / İleri / Bitir / Kapat / Yardım.

The wizard edits a COPY of the open project; nothing changes until Bitir. Bitir generates the
chosen design in the background (``engine.generate_design``, the same path as the CLI's
``design``) and hands it to ``MainWindow.apply_wizard``, which records one undo step
"Tasarım sihirbazı" and opens the worksheet. The candidate comparison of step 4 comes from
``engine.candidate_designs`` (CLI ``designs``), computed in a worker thread with a busy
indicator; the wizard computes nothing itself.
"""

from __future__ import annotations

import json

import shiboken6
from PySide6.QtCore import QPointF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPolygonF
from PySide6.QtWidgets import (QBoxLayout, QButtonGroup, QCheckBox, QComboBox, QDialog, QFormLayout, QFrame, QHBoxLayout,
                               QHeaderView, QLabel, QProgressBar, QPushButton, QSpinBox, QStackedWidget,
                               QTableWidget, QTextBrowser, QToolButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout,
                               QWidget)

from doe.design.screening import PB_SIZES
from doe.limits import MAX_CENTER_POINTS, MAX_REPLICATES, MAX_RUNS
from doe_gui import engine, icons, theme
from doe_gui.grids import ConstraintGrid, FactorGrid, ResponseGrid, seed_deleted_refs
from doe_gui.pages.base import card_frame, fmt, item, plain_label
from doe_gui.project import Project
from doe_gui.texts import (CANDIDATE_HELP, CANDIDATES_CANCELLED, CANDIDATES_WAITING, DEFAULT_OBJECTIVE_MODEL,
                           GENERATE_CANCELLED, GROUP_LABELS, MODEL_LABELS, OBJECTIVE_HELP, STATUS_STOPPING,
                           OBJECTIVE_LABELS, OBJECTIVE_TILES, OBJECTIVES, TIPS, WIZARD_CAPTIONS, WIZARD_HELP,
                           WIZARD_STEP_COUNTER, WIZARD_STEPS, WIZARD_TITLES,
                           candidate_label, candidate_reason)
from doe_gui.i18n import tr

OBJECTIVE, RESPONSES, FACTORS, SELECT, SUMMARY = range(5)
COLUMNS = [tr("Tasarım"), tr("Model"), tr("Toplam deney"), tr("Tasarım deneyi"), "SD", tr("Güç (%)"), "I-optimallik", tr("Koşul sayısı")]
SKIP_ROLE = Qt.UserRole + 1   # the key of a design that cannot be built (its row in 'Kriter karşılanmadı')
POWER_TIP = TIPS["power"]  # static rich text (texts.TIPS)
COLUMN_TIPS = [tr("Tasarım türü (teknik kısaltma)."), tr("Tasarımın tahmin edeceği model."),
               tr("Merkez noktaları ve tekrarlar dahil deney sayısı."), tr("Merkez noktaları hariç deney sayısı."),
               tr("Artık serbestlik derecesi (deney sayısı - model terimi sayısı): en az 1, tercihen 5 veya fazlası."),
               POWER_TIP,
               tr("Ortalama tahmin varyansı (I-kriteri): küçük olması iyi."),
               tr("Tasarım matrisinin koşul sayısı: 1'e yakın en iyisi, 10'un altı iyi.")]


class StepBar(QWidget):
    """Chevron step bar: green = current step, dark grey = done or reachable, light grey = not yet.
    A reachable step can be clicked. Colours are theme tokens listed in ``contrast_pairs``."""

    step_clicked = Signal(int)

    def __init__(self, labels: list[str], parent=None):
        super().__init__(parent)
        self.labels = labels
        self.current = 0
        self.reachable = 0
        self.setMinimumHeight(30)
        self.setMaximumHeight(30)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(tr("Adımlar: tamamlanan adımlara tıklayarak geri dönebilirsiniz."))

    def set_state(self, current: int, reachable: int) -> None:
        self.current, self.reachable = current, reachable
        self.update()

    def state_of(self, i: int) -> str:
        return "current" if i == self.current else "done" if i <= self.reachable else "todo"

    def paintEvent(self, _event) -> None:
        t = theme.tokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        n, w, h = len(self.labels), self.width(), self.height()
        seg, tip, gap = w / n, h / 2.4, 3.0
        font = QFont(self.font())
        for i, label in enumerate(self.labels):
            left, right = i * seg, (i + 1) * seg - gap
            pts = [QPointF(left, 0), QPointF(right - tip, 0), QPointF(right, h / 2), QPointF(right - tip, h),
                   QPointF(left, h)]
            if i:
                pts.append(QPointF(left + tip, h / 2))
            state = self.state_of(i)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t[f"step_{state}"]))
            p.drawPolygon(QPolygonF(pts))
            font.setBold(state == "current")
            p.setFont(font)
            p.setPen(QColor(t[f"step_{state}_fg"]))
            p.drawText(int(left + (tip if i else 0)), 0, int(seg - tip - gap), h, int(Qt.AlignCenter), label)
        p.end()

    def mousePressEvent(self, event) -> None:
        i = int(event.position().x() // (self.width() / len(self.labels)))
        if 0 <= i <= self.reachable and i != self.current:
            self.step_clicked.emit(i)


STEP_ICONS = ("wizard", "responses", "factors", "rsm", "report")   # the stage header's icon per step


def power_text(power) -> str:
    """'87' for a power of 87.2 %; '-' when there is none (no residual DF)."""
    return "-" if power is None else f"{power:.0f}"


def _spin(lo: int, hi: int, value: int, special: str | None = None) -> QSpinBox:
    s = QSpinBox()
    s.setRange(lo, hi)
    s.setValue(value)
    if special:
        s.setSpecialValueText(special)
    return s


class DesignWizard(QDialog):
    def __init__(self, main):
        super().__init__(main)
        self.main = main
        self.setWindowTitle(tr("Tasarım sihirbazı"))
        self.setObjectName("designWizard")
        self.project = Project.from_dict(main.project.to_dict())
        seed_deleted_refs(self.project)   # the copy's formulas may still name a deleted item
        mp = main.project
        self.had_data = any(r.get(n) is not None for r in mp.worksheet for n in mp.response_names)
        self.had_design = bool(mp.worksheet)
        d = self.project.design
        if not d.get("objective"):
            # a 1.2 project with a design: the objective its model implies (our choice); else screening
            d["objective"] = ({"quadratic": "rsm", "interaction": "characterization", "linear": "screening"}
                              .get(d.get("model"), "screening") if self.had_design else "screening")
        self.step = OBJECTIVE
        self.reachable = SUMMARY if self.had_design and not self.project.validate_factors() else OBJECTIVE
        self.candidates: dict | None = None
        self.selected_key: str | None = None
        self._cand_key: str | None = None
        self._job = 0
        self._busy = False
        self._recompute = QTimer(self)
        self._recompute.setSingleShot(True)
        self._recompute.setInterval(300)
        self._recompute.timeout.connect(self._recompute_due)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 10, 12, 10)
        top = QHBoxLayout()
        self.bar = StepBar(WIZARD_STEPS)
        self.bar.step_clicked.connect(self.go_step)
        top.addWidget(self.bar, 1)
        outer.addLayout(top)
        # the stage header card (2.5): icon, the step's title and caption, "Adım n / 5"
        self.stage_header, hl = card_frame("plan")
        self.stage_header.setObjectName("wizardHeader")
        hl.setDirection(QBoxLayout.LeftToRight)
        self.stage_icon = QLabel()
        hl.addWidget(self.stage_icon)
        htext = QVBoxLayout()
        htext.setSpacing(0)
        self.stage_title = QLabel()
        self.stage_title.setObjectName("cardTitle")
        self.stage_caption = QLabel()
        self.stage_caption.setObjectName("cardCaption")
        self.stage_caption.setWordWrap(True)
        htext.addWidget(self.stage_title)
        htext.addWidget(self.stage_caption)
        hl.addLayout(htext, 1)
        self.stage_counter = QLabel()
        self.stage_counter.setObjectName("cardCaption")
        hl.addWidget(self.stage_counter, 0, Qt.AlignTop)
        outer.addWidget(self.stage_header)
        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)
        self.help_panel = QFrame()
        self.help_panel.setObjectName("helpPanel")
        hp = QHBoxLayout(self.help_panel)
        hp.setContentsMargins(10, 6, 6, 6)
        self.help_text = QTextBrowser()
        self.help_text.setObjectName("helpBrowser")
        self.help_text.setMaximumHeight(110)
        hp.addWidget(self.help_text, 1)
        self.help_panel.setVisible(False)
        outer.addWidget(self.help_panel)
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        outer.addWidget(line)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.back_btn = QPushButton(tr("< Geri"))
        self.next_btn = QPushButton(tr("İleri >"))
        self.next_btn.setObjectName("primary")
        self.finish_btn = QPushButton(tr("Bitir"))
        self.close_btn = QPushButton(tr("Kapat"))
        self.help_btn = QPushButton(tr("Yardım"))
        self.help_btn.setCheckable(True)
        for b in (self.back_btn, self.next_btn, self.finish_btn):
            b.setMinimumWidth(90)
            buttons.addWidget(b)
        buttons.addSpacing(24)
        for b in (self.close_btn, self.help_btn):
            b.setMinimumWidth(90)
            buttons.addWidget(b)
        outer.addLayout(buttons)
        self.back_btn.clicked.connect(self.back)
        self.next_btn.clicked.connect(self.next)
        self.finish_btn.clicked.connect(self.finish)
        self.close_btn.clicked.connect(self.reject)
        self.help_btn.toggled.connect(self.show_help)
        self.next_btn.setDefault(True)

        self.stack.addWidget(self._objective_step())
        self.stack.addWidget(self._responses_step())
        self.stack.addWidget(self._factors_step())
        self.stack.addWidget(self._select_step())
        self.stack.addWidget(self._summary_step())
        self.resize(1280, 780)
        self._show_step(OBJECTIVE)
        self.skip_confirm = False
        self._initial = self._state()

    # --- closing without Bitir ---------------------------------------------------------
    def _state(self) -> str:
        """Everything the user can change in the wizard (the project copy and the step 4
        settings and choice), to tell whether Kapat would throw input away."""
        try:
            options = self.options()
        except Exception:  # noqa: BLE001 - a half-built dialog: compare the project only
            options = None
        # the recommended design is picked automatically when the list is computed: only a
        # different pick is the user's choice
        recommended = (self.candidates or {}).get("recommended")
        picked = self.selected_key if self.selected_key not in (None, recommended) else None
        return json.dumps([self.project.to_dict(), options, picked], sort_keys=True, default=str)

    def changed(self) -> bool:
        return self._state() != self._initial

    def reject(self) -> None:
        """Kapat, Escape and the window's X: when anything was changed, ask first (Vazgeç keeps
        the wizard open, Kapat discards the input); with nothing changed, close at once (QA2 D11)."""
        if not self.skip_confirm and self.isVisible() and self.changed():
            if not self.main.ask(tr("Sihirbazda yaptığınız değişiklikler kaydedilmeden kapatılacak. Sihirbaz kapatılsın mı?"),
                                 tr("Kapat"), tr("Vazgeç")):
                return
        super().reject()

    # --- steps -----------------------------------------------------------------
    def _objective_step(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 6, 0, 0)
        v.addWidget(plain_label(tr("Ne tür bir tasarım yapmak istiyorsunuz?")))
        panel = QFrame()
        panel.setObjectName("wizardPanel")
        panel.setProperty("card", "true")
        panel.setProperty("stage", "plan")
        pv = QVBoxLayout(panel)
        row = QHBoxLayout()
        row.setSpacing(8)
        self.tile_group = QButtonGroup(self)
        self.tile_group.setExclusive(True)
        self.tiles: dict[str, QToolButton] = {}
        t = theme.tokens()
        for key in OBJECTIVES:
            b = QToolButton()
            b.setObjectName("tile")
            b.setCheckable(True)
            b.setText(OBJECTIVE_TILES[key])
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setIcon(icons.icon(key, theme.icon_color(key), t["tile_sel_fg"], 40))
            b.setIconSize(QSize(40, 40))
            b.setFixedSize(QSize(150, 112))
            b.setToolTip(OBJECTIVE_LABELS[key])
            b.setAccessibleName(OBJECTIVE_LABELS[key])
            b.setCursor(Qt.PointingHandCursor)
            b.setChecked(key == self.project.design.get("objective"))
            b.toggled.connect(lambda on, k=key: on and self._objective_changed(k))
            b.toggled.connect(lambda *_: self._style_tiles())
            self.tile_group.addButton(b)
            self.tiles[key] = b
            row.addWidget(b)
        row.addStretch(1)
        self._style_tiles()
        pv.addLayout(row)
        pv.addStretch(1)
        info = QFrame()
        info.setObjectName("wizardInfo")
        iv = QVBoxLayout(info)
        self.objective_info = plain_label()  # static Turkish text
        self.objective_info.setWordWrap(True)
        iv.addWidget(self.objective_info)
        pv.addWidget(info)
        v.addWidget(panel, 1)
        self._objective_changed(self.project.design.get("objective"), init=True)
        return w

    def _style_tiles(self) -> None:
        """The selected tile is styled by a property selector (not ':checked'), so the stylesheet
        also sets its palette: the text colour Qt reports is the one drawn."""
        for b in self.tiles.values():
            if b.property("selected") != b.isChecked():
                b.setProperty("selected", b.isChecked())
                b.style().unpolish(b)
                b.style().polish(b)

    def _responses_step(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 6, 0, 0)
        self.responses = ResponseGrid(lambda: self.project, after=self._items_changed, message=self.main.show_message)
        # the factors come in the next step: a formula may name them before they exist; the
        # names are checked when the Faktörler step is left (and at Bitir)
        self.responses.defer_unknown = True
        v.addWidget(self.responses, 1)
        return w

    def _factors_step(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 6, 0, 0)
        self.data_warning = plain_label(
            tr("Bu projede ölçülmüş yanıtlar var: Bitir'e bastığınızda yeni tasarım çalışma tablosunun yerini alır ve "
            "ölçümler silinir (Düzen → Geri al ile geri alınabilir)."))
        self.data_warning.setObjectName("reasonText")
        self.data_warning.setWordWrap(True)
        self.data_warning.setVisible(self.had_data)
        v.addWidget(self.data_warning)
        self.factors = FactorGrid(lambda: self.project, after=self._factors_changed, message=self.main.show_message)
        v.addWidget(self.factors, 1)
        self.constraint_check = QCheckBox(tr("Deney bölgesine kısıt koy"))
        self.constraint_check.setToolTip(tr("<p>Faktör kombinasyonlarına doğrusal kısıt koyar (ör. Sıcaklık + Süre ≤ 100). "
                                         "D-Optimal tasarım yalnızca kısıtlara uyan noktaları seçer; deneylerinden "
                                         "biri kısıt dışında kalan klasik tasarımlar kullanılamaz.</p>"))
        self.constraint_check.setChecked(bool(self.project.constraints))
        self.constraint_check.toggled.connect(self._constraints_toggled)
        v.addWidget(self.constraint_check)
        # the wizard edits its own copy of the project: no undo step per edit (Bitir is one)
        self.constraints = ConstraintGrid(lambda: self.project, after=self._items_changed,
                                          message=self.main.show_message)
        self.constraints.setMaximumHeight(210)
        self.constraint_box = self.constraints
        self.constraint_table = self.constraints.table
        self.constraint_box.setVisible(self.constraint_check.isChecked())
        v.addWidget(self.constraint_box)
        return w

    def _select_step(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 6, 0, 0)
        row = QHBoxLayout()
        left = QFrame()
        left.setObjectName("wizardPanel")
        left.setProperty("card", "true")
        left.setProperty("stage", "plan")
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        self.table = QTreeWidget()
        self.table.setColumnCount(len(COLUMNS))
        self.table.setHeaderLabels(COLUMNS)
        for j, tip in enumerate(COLUMN_TIPS):
            self.table.headerItem().setToolTip(j, tip)
        for j in range(2, len(COLUMNS)):   # numbers: the headers sit over the right-aligned cells
            self.table.headerItem().setTextAlignment(j, Qt.AlignRight | Qt.AlignVCenter)
        self.table.setRootIsDecorated(True)
        self.table.setUniformRowHeights(True)
        self.table.header().setSectionResizeMode(QHeaderView.Interactive)
        self.table.header().setStretchLastSection(True)
        for j, width in enumerate((200, 110, 100, 110, 50, 75, 100)):
            self.table.setColumnWidth(j, width)
        self.table.currentItemChanged.connect(self._candidate_changed)
        lv.addWidget(self.table, 1)
        info = QFrame()
        info.setObjectName("wizardInfo")
        iv = QVBoxLayout(info)
        self.design_info = plain_label()
        self.design_info.setWordWrap(True)
        iv.addWidget(self.design_info)
        # runs <= model terms: said on screen next to the choice, not only as "SD 0" in the table
        self.saturated_note = plain_label()
        self.saturated_note.setObjectName("reasonText")
        self.saturated_note.setWordWrap(True)
        self.saturated_note.setVisible(False)
        iv.addWidget(self.saturated_note)
        lv.addWidget(info)
        row.addWidget(left, 1)

        right = QFrame()
        right.setObjectName("wizardPanel")
        right.setProperty("card", "true")
        right.setProperty("stage", "plan")
        right.setFixedWidth(310)
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.addWidget(self._section(tr("Filtre")))
        f1 = QFormLayout()
        self.max_runs = _spin(0, MAX_RUNS, 0, tr("Sınırsız"))
        self.max_runs.setToolTip(tr("Bu sayıdan fazla deney gerektiren tasarımlar 'Kriter karşılanmadı' grubuna gider."))
        self.min_df = _spin(0, 50, 1)
        self.min_df.setToolTip(tr("Artık serbestlik derecesi bundan küçük olan tasarımlar 'Kriter karşılanmadı' grubuna "
                               "gider."))
        self.min_power = _spin(0, 99, 0, tr("Yok"))
        self.min_power.setSuffix(" %")
        self.min_power.setToolTip(tr("<p>Gücü (en küçük terim gücü) bu yüzdeden düşük olan tasarımlar 'Kriter "
                                  "karşılanmadı' grubuna gider.</p>") + POWER_TIP)
        f1.addRow(tr("Maks. deney:"), self.max_runs)
        f1.addRow(tr("Min. SD:"), self.min_df)
        f1.addRow(tr("Min. güç:"), self.min_power)
        rv.addLayout(f1)
        rv.addWidget(self._section(tr("Tasarım seçenekleri")))
        f2 = QFormLayout()
        d = self.project.design
        self.center_spin = _spin(0, MAX_CENTER_POINTS, int(d.get("center_points", 3)) if self.had_design else 3)
        self.center_spin.setToolTip(tr("Tüm faktörlerin orta değerinde tekrarlanan deneyler; tekrarlanabilirliği ve "
                                    "eğriliği ölçer (en az 3 önerilir)."))
        self.rep_spin = _spin(1, MAX_REPLICATES, int(d.get("replicates", 1)))
        self.rep_spin.setToolTip(tr("Tüm tasarımın kaç kez tekrarlanacağı (1 = tekrar yok)."))
        self.model_combo = QComboBox()
        self.model_combo.addItem(tr("Amaca göre"), "")
        for key, label in MODEL_LABELS.items():
            self.model_combo.addItem(label, key)
        self.model_combo.setToolTip(tr("Tasarımların hangi model için karşılaştırılacağı. Varsayılan: tarama ve "
                                    "sağlamlıkta doğrusal, karakterizasyonda etkileşimli, optimizasyonda kuadratik."))
        model = d.get("model")
        if self.had_design and model and model != DEFAULT_OBJECTIVE_MODEL.get(d.get("objective")):
            self.model_combo.setCurrentIndex(max(0, self.model_combo.findData(model)))
        # run counts of the two designs whose size is a choice (CLI designs options optimal_runs
        # and pb_runs); a re-opened project starts from the size it was built with
        kind = d.get("type") if self.had_design else None
        self.dopt_runs = _spin(0, MAX_RUNS, int(d.get("runs") or 0) if kind in ("d_optimal", "i_optimal") else 0,
                               tr("Otomatik"))
        self.dopt_runs.setToolTip(tr("D-Optimal tasarımın deney sayısı (merkez noktaları hariç). Otomatik: model "
                                     "terimi sayısı + 3. Model terimi sayısından az olamaz; eşitse tasarım doymuştur."))
        self.pb_combo = QComboBox()
        self.pb_combo.setToolTip(tr("Plackett-Burman tasarımının deney sayısı (4'ün katı). En küçük: faktör "
                                    "sayısından fazla deneyi olan en küçük boyut; büyük boyut artık serbestlik "
                                    "derecesi bırakır."))
        self._pb_value = int(d.get("pb_runs") or 0) if kind == "plackett_burman" else 0
        self._fill_pb_sizes()
        f2.addRow(tr("Merkez noktası:"), self.center_spin)
        f2.addRow(tr("Tasarım tekrarı:"), self.rep_spin)
        f2.addRow(tr("Modeli düzenle:"), self.model_combo)
        f2.addRow(tr("D-Optimal deney:"), self.dopt_runs)
        f2.addRow(tr("Plackett-Burman deney:"), self.pb_combo)
        self.options_form = f2
        rv.addLayout(f2)
        for wdg in (self.max_runs, self.min_df, self.min_power, self.center_spin, self.rep_spin, self.dopt_runs):
            wdg.valueChanged.connect(lambda *_: self._options_changed())
        self.model_combo.currentIndexChanged.connect(lambda *_: self._options_changed())
        self.pb_combo.currentIndexChanged.connect(lambda *_: self._pb_changed())
        rv.addWidget(self._section(tr("Özet")))
        f3 = QFormLayout()
        self.summary_labels = {}
        for key, label in (("total", tr("Toplam deney:")), ("model", tr("Model SD:")), ("residual", tr("Artık SD:")),
                           ("lack_of_fit", tr("Uyum eksikliği SD:")), ("pure_error", tr("Saf hata SD:"))):
            lab = plain_label("-")
            bold = QFont(lab.font())
            bold.setBold(True)
            lab.setFont(bold)
            f3.addRow(label, lab)
            self.summary_labels[key] = lab
        rv.addLayout(f3)
        self.busy_label = plain_label(tr("Tasarımlar hesaplanıyor..."))
        self.busy_bar = QProgressBar()
        self.busy_bar.setRange(0, 0)
        self.busy_bar.setTextVisible(False)
        self.busy_bar.setMaximumHeight(10)
        rv.addWidget(self.busy_label)
        rv.addWidget(self.busy_bar)
        # İptal stops the comparison or the generation (main.cancel_job); afterwards a note says so
        # and Yeniden hesapla starts the comparison again
        jobs = QHBoxLayout()
        self.cancel_btn = QPushButton(tr("İptal"))
        self.cancel_btn.setToolTip(TIPS["cancel_job"])
        self.cancel_btn.clicked.connect(self.main.cancel_job)
        self.retry_btn = QPushButton(tr("Yeniden hesapla"))
        self.retry_btn.clicked.connect(self.compute_candidates)
        jobs.addWidget(self.cancel_btn)
        jobs.addWidget(self.retry_btn)
        jobs.addStretch(1)
        rv.addLayout(jobs)
        self.cancel_note = plain_label("")
        self.cancel_note.setObjectName("cancelNote")
        self.cancel_note.setWordWrap(True)
        rv.addWidget(self.cancel_note)
        for hidden in (self.busy_label, self.busy_bar, self.cancel_btn, self.retry_btn, self.cancel_note):
            hidden.setVisible(False)
        self.main.tasks.progress_changed.connect(self._job_progress)
        rv.addStretch(1)
        row.addWidget(right)
        v.addLayout(row, 1)
        return w

    def _section(self, text: str) -> QLabel:
        lab = QLabel(text)
        lab.setObjectName("stepTitle")
        f = QFont(lab.font())
        f.setPointSizeF(10.5)
        lab.setFont(f)
        return lab

    def _summary_step(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 6, 0, 0)
        self.summary = QTableWidget(0, 2)
        self.summary.setHorizontalHeaderLabels(["", ""])
        self.summary.horizontalHeader().setVisible(False)
        self.summary.setEditTriggers(QTableWidget.NoEditTriggers)
        v.addWidget(self.summary, 1)
        return w

    # --- navigation -------------------------------------------------------------
    def _show_step(self, step: int) -> None:
        self.step = step
        self.reachable = max(self.reachable, step)
        self.stack.setCurrentIndex(step)
        if step == RESPONSES:
            self.responses.refresh()
        elif step == FACTORS:
            self.factors.refresh()
            self._fill_constraints()
        elif step == SELECT:
            self._refresh_run_controls()
            if self._key() != self._cand_key:
                self.compute_candidates()
        elif step == SUMMARY:
            self._fill_summary()
        self.help_text.setHtml(WIZARD_HELP[step])  # static text, no project data
        self.stage_icon.setPixmap(icons.pixmap(STEP_ICONS[step], theme.icon_color(STEP_ICONS[step]),
                                                 theme.DASH["stage_icon"]))
        self.stage_title.setText(WIZARD_TITLES[step])
        self.stage_caption.setText(WIZARD_CAPTIONS[step])
        self.stage_counter.setText(WIZARD_STEP_COUNTER.format(step + 1, len(WIZARD_STEPS)))
        self._update_buttons()

    def _update_buttons(self) -> None:
        self.bar.set_state(self.step, self.reachable)
        self.back_btn.setEnabled(self.step > OBJECTIVE and not self._busy)
        self.next_btn.setEnabled(self.step < SUMMARY and not self._busy)
        self.finish_btn.setEnabled(self.step >= SELECT and self.selected_key is not None and not self._busy
                                   and self._key() == self._cand_key)
        # the button that moves on is the green one: İleri, and Bitir on the last step
        for b, primary in ((self.next_btn, self.step < SUMMARY), (self.finish_btn, self.step == SUMMARY)):
            name = "primary" if primary else ""
            if b.objectName() != name:
                b.setObjectName(name)
                b.style().unpolish(b)
                b.style().polish(b)
            b.setDefault(primary)

    def back(self) -> None:
        if self.step > OBJECTIVE:
            self._show_step(self.step - 1)

    def next(self) -> bool:
        if self.step < SUMMARY and self.check(self.step):
            self._show_step(self.step + 1)
            return True
        return False

    def go_step(self, target: int) -> None:
        for s in range(self.step, target):
            if not self.check(s):
                return
        if target == SUMMARY and self.selected_key is None:
            target = SELECT
        self._show_step(target)

    def check(self, step: int) -> bool:
        """Can the wizard leave ``step`` forwards? Shows the reason (Turkish) when not."""
        p = self.project
        problem = None
        if step == OBJECTIVE and not p.design.get("objective"):
            problem = tr("Bir amaç seçin.")
        elif step == RESPONSES:
            if not p.responses:
                problem = tr("En az bir yanıt tanımlayın ('Ekle...' satırına adını yazın veya Yeni...).")
            elif p.validate_responses():
                problem = "\n".join(p.validate_responses())
        elif step == FACTORS:
            errs = p.validate_factors() + self._constraint_errors()
            if not errs and p.formula_errors():
                # the Yanıtlar step took formulas naming factors not defined then: now they must exist
                errs = [tr("Yanıt formüllerini düzeltin (Yanıtlar adımı):")] + p.formula_errors()
            if errs:
                problem = "\n".join(errs)
        elif step == SELECT and (self.selected_key is None or self._busy):
            problem = tr("Listeden bir tasarım seçin.") if not self._busy else tr("Tasarımlar hâlâ hesaplanıyor.")
        if problem:
            self.main.show_message(tr("Tasarım sihirbazı"), problem)
            return False
        return True

    def show_help(self, on: bool) -> None:
        self.help_panel.setVisible(on)

    # --- objective / items ------------------------------------------------------
    def _objective_changed(self, key, init: bool = False) -> None:
        if key not in OBJECTIVES:
            self.objective_info.setText(tr("Bir amaç seçin: seçiminiz önerilen model ve tasarımları belirler."))
            return
        self.project.design["objective"] = key
        self.objective_info.setText(OBJECTIVE_HELP[key])
        if not init:
            self._invalidate()

    def _items_changed(self) -> None:
        self._invalidate()
        self._update_buttons()

    def _invalidate(self) -> None:
        """Factors, responses or the objective changed: the candidate list must be recomputed."""
        if self._key() != self._cand_key:
            self.reachable = min(self.reachable, max(self.step, SELECT))
        if hasattr(self, "finish_btn"):
            self._update_buttons()

    # --- constraints --------------------------------------------------------------
    def _factors_changed(self) -> None:
        self._items_changed()
        if hasattr(self, "constraints"):
            self.constraints.refresh()  # a new, renamed or removed factor changes the columns

    def _constraints_toggled(self, on: bool) -> None:
        self.constraint_box.setVisible(on)
        if not on:
            self.project.constraints = []
        elif not self.project.constraints:
            self.add_constraint()
        self.constraints.refresh()
        self._invalidate()

    def add_constraint(self) -> None:
        self.constraints.add_constraint()

    def remove_constraint(self) -> None:
        self.constraints.remove_selected()

    def _fill_constraints(self) -> None:
        self.constraints.refresh()

    def _constraint_errors(self) -> list[str]:
        if not self.constraint_check.isChecked():
            return []
        return self.project.validate_constraints()

    # --- candidates ---------------------------------------------------------------
    def options(self) -> dict:
        d = self.project.design
        return {"center_points": self.center_spin.value(), "replicates": self.rep_spin.value(),
                "model": self.model_combo.currentData() or None, "max_runs": self.max_runs.value() or None,
                "min_df": self.min_df.value(), "min_power": self.min_power.value(),
                "seed": int(d.get("seed") or 1),
                "optimal_runs": self.dopt_runs.value(), "pb_runs": int(self.pb_combo.currentData() or 0),
                "randomize": bool(d.get("randomize", True)),
                "constraints": self.project.engine_constraints() if self.constraint_check.isChecked() else []}

    def _key(self) -> str:
        p = self.project
        try:
            factors = p.engine_factors()
        except Exception:  # noqa: BLE001 - invalid factors: no candidate list can match
            factors = None
        return json.dumps([p.design.get("objective"), factors, self.options()], sort_keys=True, default=str)

    def _options_changed(self) -> None:
        self._invalidate()
        self._update_buttons()
        if self.step == SELECT:
            self._recompute.start()

    def _fill_pb_sizes(self) -> None:
        """Plackett-Burman sizes that hold the current factors (N - 1 >= k), 'En küçük' first;
        the chosen size stays when it still fits, else the smallest is used."""
        k = len(self.project.factors)
        sizes = [n for n in PB_SIZES if n - 1 >= k]
        self.pb_combo.blockSignals(True)
        self.pb_combo.clear()
        self.pb_combo.addItem(tr("En küçük"), 0)
        for n in sizes:
            self.pb_combo.addItem(tr("{n} deney").format(n=n), n)
        self.pb_combo.setCurrentIndex(max(0, self.pb_combo.findData(self._pb_value)) if self._pb_value in sizes else 0)
        self.pb_combo.blockSignals(False)

    def _pb_changed(self) -> None:
        self._pb_value = int(self.pb_combo.currentData() or 0)
        self._options_changed()

    def _refresh_run_controls(self) -> None:
        """Entering 'Tasarım seç': the PB sizes follow the factor count, and each run-count row is
        shown only when the objective offers that design (``doe.design.select``: D-Optimal for
        all but robustness, Plackett-Burman for screening and robustness)."""
        self._fill_pb_sizes()
        objective = self.project.design.get("objective")
        self.options_form.setRowVisible(self.dopt_runs, objective != "robustness")
        self.options_form.setRowVisible(self.pb_combo, objective in ("screening", "robustness"))

    def _recompute_due(self) -> None:
        """The delayed comparison (options changed, or waiting for a cancelled run): only while the
        user is still on the 'Tasarım seç' step; entering it again starts the comparison anyway."""
        if self.step == SELECT:
            self.compute_candidates()

    def compute_candidates(self) -> None:
        """Start the comparison in the worker thread; a newer request makes older results stale."""
        self._recompute.stop()   # this request supersedes a pending delayed one (else it reruns later)
        if self.main.tasks.stopping:   # a cancelled run is still stopping: try again shortly
            self._show_cancelled(CANDIDATES_WAITING, False)
            self._recompute.start()
            return
        self._job += 1
        job, key = self._job, self._key()
        snapshot = Project.from_dict(self.project.to_dict())
        objective, options = self.project.design["objective"], self.options()
        self._set_busy(True)
        self.main.tasks.run(tr("Tasarımlar karşılaştırılıyor..."),
                            lambda: engine.candidate_designs(snapshot, objective, options),
                            lambda res: self._candidates_done(job, key, res),
                            lambda e: self._candidates_failed(job, e),
                            lambda: self._candidates_cancelled(job))

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        if busy:
            self.busy_bar.setRange(0, 0)   # indeterminate until the job reports progress
            self.cancel_note.setVisible(False)
            self.retry_btn.setVisible(False)
        self.busy_label.setVisible(busy)
        self.busy_bar.setVisible(busy)
        self.cancel_btn.setVisible(busy)
        self.table.setEnabled(not busy)
        self._update_buttons()

    def _job_progress(self, fraction: float) -> None:
        if self._alive() and self._busy:
            self.busy_bar.setRange(0, 1000)
            self.busy_bar.setValue(int(round(1000 * min(max(fraction, 0.0), 1.0))))

    def _show_cancelled(self, text: str, retry: bool) -> None:
        self.cancel_note.setText(text)
        self.cancel_note.setVisible(True)
        self.retry_btn.setVisible(retry)

    def _candidates_cancelled(self, job: int) -> None:
        if not self._alive() or job != self._job:
            return
        self._set_busy(False)
        self.candidates, self._cand_key = None, None
        self._fill_candidates()
        self._show_cancelled(CANDIDATES_CANCELLED, True)

    def _alive(self) -> bool:
        """False once the dialog was deleted (closing the main window discards the wizard while
        one of its jobs may still run): late results are then ignored, never a traceback."""
        return shiboken6.isValid(self)

    def _candidates_done(self, job: int, key: str, res: dict) -> None:
        if not self._alive():
            return
        if job != self._job:
            return  # an older request: a newer one is running
        self.candidates, self._cand_key = res, key
        self._set_busy(False)
        self._fill_candidates()

    def _candidates_failed(self, job: int, exc) -> None:
        if not self._alive():
            return
        if job != self._job:
            return
        self._set_busy(False)
        self.candidates, self._cand_key = None, None
        self.table.clear()
        self.main.show_error(tr("Tasarımlar karşılaştırılamadı"), exc)

    def _fill_candidates(self) -> None:
        res = self.candidates or {"candidates": [], "skipped": []}
        keep = self.selected_key
        self.table.blockSignals(True)
        self.table.clear()
        bold = QFont(self.table.font())
        bold.setBold(True)
        groups = {}
        for g in ("recommended", "alternative", "not_met"):
            top = QTreeWidgetItem([GROUP_LABELS[g]])
            top.setFont(0, bold)
            top.setFlags(Qt.ItemIsEnabled)
            self.table.addTopLevelItem(top)
            top.setFirstColumnSpanned(True)
            groups[g] = top
        items = {}
        for c in res["candidates"]:
            df = c["df"]
            cells = [candidate_label(c), MODEL_LABELS.get(c["model"], c["model"]), str(c["total_runs"]),
                     str(c["design_runs"]), str(df["residual"]), power_text(c.get("power")),
                     fmt(c["i_optimality"], 4),
                     fmt(c["condition_number"], 3)]
            it = QTreeWidgetItem(cells)
            it.setData(0, Qt.UserRole, c["key"])
            for j in range(2, len(COLUMNS)):
                it.setTextAlignment(j, Qt.AlignRight | Qt.AlignVCenter)
            groups[c["group"]].addChild(it)
            items[c["key"]] = it
            if c["group"] == "not_met":
                # the reason on screen, under the row (QA PR 3: it was only a tooltip)
                self._reason_row(it, tr("Kriter karşılanmadı: ") + ", ".join(candidate_reason(x) for x in c["not_met"]))
        for s in res["skipped"]:
            # a design that cannot be built: no numbers, one row with its name and why (it was a row
            # of dashes with the reason in a tooltip)
            prefix = tr("Kısıt nedeniyle uygulanamaz: ") if "outside the constraints" in s["reason"] else tr("Uygulanamaz: ")
            it = QTreeWidgetItem([f"{candidate_label(s)}  –  {prefix}{candidate_reason(s['reason'])}."])
            it.setFlags(Qt.ItemIsEnabled)
            it.setToolTip(0, it.text(0))
            it.setForeground(0, QBrush(QColor(theme.color("muted"))))
            it.setData(0, SKIP_ROLE, s.get("key"))
            groups["not_met"].addChild(it)
            it.setFirstColumnSpanned(True)
        self.table.expandAll()
        self.table.blockSignals(False)
        choice = keep if keep in items else self._matching_existing(items) or res.get("recommended")
        if choice in items:
            self.table.setCurrentItem(items[choice])
        else:
            self.selected_key = None
            self._candidate_changed(None)
        self._update_buttons()

    @staticmethod
    def _reason_row(parent: QTreeWidgetItem, text: str) -> QTreeWidgetItem:
        """A muted, not selectable row under ``parent`` that spans the table and says ``text``."""
        why = QTreeWidgetItem([text + "."])
        why.setFlags(Qt.ItemIsEnabled)
        why.setToolTip(0, text + ".")
        why.setForeground(0, QBrush(QColor(theme.color("muted"))))
        parent.addChild(why)
        why.setFirstColumnSpanned(True)
        return why

    def _matching_existing(self, items: dict) -> str | None:
        """On re-opening: the candidate the project's current design was built from."""
        if not self.had_design or self.candidates is None:
            return None
        d = self.main.project.design
        for c in self.candidates["candidates"]:
            r = c["request"]
            if r["type"] == d.get("type") and r.get("variant", d.get("variant")) == d.get("variant") \
                    and r["model"] == d.get("model"):
                return c["key"]
        return None

    def candidate(self, key: str | None = None) -> dict | None:
        key = key or self.selected_key
        for c in (self.candidates or {}).get("candidates", []):
            if c["key"] == key:
                return c
        return None

    def select_candidate(self, key: str) -> None:
        for i in range(self.table.topLevelItemCount()):
            top = self.table.topLevelItem(i)
            for k in range(top.childCount()):
                if top.child(k).data(0, Qt.UserRole) == key:
                    self.table.setCurrentItem(top.child(k))
                    return
        raise KeyError(key)

    def _candidate_changed(self, it, _prev=None) -> None:
        key = it.data(0, Qt.UserRole) if it is not None else None
        c = self.candidate(key) if key else None
        if c is None:
            self.selected_key = None if it is None or key is None else self.selected_key
            self.design_info.setText(tr("Bir tasarım seçin.") if self.candidates else "")
            self._show_saturated(None)
            for lab in self.summary_labels.values():
                lab.setText("-")
            self._update_buttons()
            return
        self.selected_key = key
        self.project.design.update(engine.settings_from_request(c["request"]))
        text = CANDIDATE_HELP.get(c["key"], "")
        if c["group"] == "not_met":
            text += tr("  Kriter karşılanmadı: ") + ", ".join(candidate_reason(x) for x in c["not_met"]) + "."
        self.design_info.setText(text)
        self._show_saturated(c)
        df = c["df"]
        self.summary_labels["total"].setText(str(c["total_runs"]))
        for k in ("model", "residual", "lack_of_fit", "pure_error"):
            self.summary_labels[k].setText(str(df[k]))
        self.reachable = max(self.reachable, SUMMARY) if self.step >= SELECT else self.reachable
        self._update_buttons()

    def saturated_warning(self, c: dict | None = None) -> str | None:
        """The Turkish saturated-design warning for candidate ``c`` (default: the selected one),
        or None when it leaves residual degrees of freedom."""
        c = c if c is not None else self.candidate()
        if not c or not c.get("saturated"):
            return None
        return tr("Doymuş tasarım: ") + engine.saturated_text(c["total_runs"], c["n_terms"])

    def _show_saturated(self, c: dict | None) -> None:
        text = self.saturated_warning(c) if c is not None else None
        self.saturated_note.setText(text or "")
        self.saturated_note.setVisible(bool(text))

    # --- summary and finish --------------------------------------------------------------
    def summary_rows(self) -> list[tuple[str, str, bool]]:
        p, c = self.project, self.candidate()
        objective = p.design.get("objective")
        rows = [(tr("Amaç"), OBJECTIVE_LABELS.get(objective, objective), True)]
        if c is None:
            return rows
        df = c["df"]
        rows += [(tr("Model"), MODEL_LABELS.get(c["model"], c["model"]), False), ("", "", False),
                 (tr("Tasarım"), candidate_label(c), True),
                 (tr("Tasarımdaki deney"), str(c["design_runs"]), False),
                 (tr("Merkez noktası"), str(c["request"].get("center_points", 0)), False),
                 (tr("Tasarım tekrarı"), str(c["request"].get("replicates", 1)), False),
                 (tr("N = toplam deney"), str(c["total_runs"]), False),
                 (tr("Faktör sayısı"), str(len(p.factors)), False), (tr("Yanıt sayısı"), str(len(p.responses)), False),
                 (tr("Kısıt"), tr("Evet") if c["request"].get("constraints") else tr("Hayır"), False),
                 ("", "", False),
                 (tr("Serbestlik dereceleri"), "", True), (tr("Model"), str(df["model"]), False),
                 (tr("Artık"), str(df["residual"]), False), (tr("Uyum eksikliği"), str(df["lack_of_fit"]), False),
                 (tr("Saf hata"), str(df["pure_error"]), False),
                 ("I-optimallik", fmt(c["i_optimality"], 4), False),
                 (tr("Koşul sayısı"), fmt(c["condition_number"], 3), False)]
        return rows

    def _fill_summary(self) -> None:
        rows = self.summary_rows()
        self.summary.setRowCount(len(rows))
        bold = QFont(self.summary.font())
        bold.setBold(True)
        for i, (k, v, strong) in enumerate(rows):
            a, b = item(k), item(v, align_right=False)
            if strong:
                a.setFont(bold)
                b.setFont(bold)
            self.summary.setItem(i, 0, a)
            self.summary.setItem(i, 1, b)
        self.summary.resizeColumnsToContents()
        self.summary.setColumnWidth(0, max(self.summary.columnWidth(0), 170))
        self.summary.setColumnWidth(1, max(self.summary.columnWidth(1), 170))

    def finish(self) -> bool:
        """Bitir: generate the chosen design in the background; the main window applies it (one
        undo step) and opens the worksheet. Returns True when the job started."""
        if self._busy or self.candidate() is None or self._key() != self._cand_key:
            return False
        for s in (OBJECTIVE, RESPONSES, FACTORS):
            if not self.check(s):
                self._show_step(s)
                return False
        saturated = self.saturated_warning()
        if saturated and not self.main.confirm(saturated + "\n\n" + tr("Bu tasarım yine de oluşturulsun mu?")):
            return False
        if self.had_data and not self.main.confirm(
                tr("Çalışma tablosunda girilmiş ölçümler var. Yeni tasarım tablonun yerini alacak ve ölçümler "
                "silinecek (Düzen → Geri al ile geri alınabilir). Devam edilsin mi?")):
            return False
        snapshot = Project.from_dict(self.project.to_dict())
        self._set_busy(True)
        self.busy_label.setText(tr("Tasarım oluşturuluyor..."))
        started = self.main.run_job(tr("Tasarım oluşturuluyor..."), lambda: engine.generate_design(snapshot),
                                    lambda result: self._generated(snapshot, result), self._failed,
                                    self._generate_cancelled)
        if not started:
            self._set_busy(False)
            if self.main.tasks.stopping:
                self._show_cancelled(STATUS_STOPPING, False)
        return started

    def _generate_cancelled(self) -> None:
        if not self._alive():
            return
        self._set_busy(False)
        self.busy_label.setText(tr("Tasarımlar hesaplanıyor..."))
        self._show_cancelled(GENERATE_CANCELLED, False)

    def _generated(self, snapshot: Project, result: dict) -> None:
        if not self._alive():
            return
        self._set_busy(False)
        self.main.apply_wizard(snapshot, result)
        self.accept()

    def _failed(self, exc) -> None:
        if not self._alive():
            return
        self._set_busy(False)
        self.main.show_error(tr("Tasarım oluşturulamadı"), exc)
