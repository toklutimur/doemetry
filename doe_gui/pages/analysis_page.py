# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Analiz: fit settings, summary of fit, coefficient / observed-predicted /
residual plots, ANOVA and coefficient tables."""

from __future__ import annotations

import shiboken6
from PySide6.QtWidgets import (QBoxLayout, QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QSpinBox,
                               QTableWidget, QVBoxLayout, QWidget)
from PySide6.QtCore import Qt

from doe_gui import charts, engine, theme
from doe_gui.dashboard import ReflowGrid
from doe_gui.gauge import Gauge
from doe_gui.segmented import SegmentedTabs
from doe_gui.pages.base import (BasePage, FlowLayout, LatestJob, card_frame, fill_table, fit_name_combo, fmt, labelled, name_combo,
                                plain_label, reason_label, set_header_tips, set_reason)
from doe_gui.project import MODELS, term_abbreviations
from doe_gui.texts import (ANALYSIS_TABS, ANALYSIS_X_LABEL, ANALYSIS_Y_LABEL, CONTOUR_HINT, CV_LABELS, GAUGE_CAPTION,
                           GAUGE_TITLE, METHOD_LABELS, MODEL_LABELS, NEED_TWO_FACTORS, OTHERS_HELD_CENTER,
                           OTHERS_HELD_OPT, PARETO_HINT, PARETO_NO_TERMS, PARETO_OLD_MODEL, SURFACE_HINT, TIPS)
from doe_gui.i18n import tr

ANOVA_ROWS = [("total_corrected", tr("Toplam (düzeltilmiş)")), ("regression", tr("Regresyon")), ("residual", tr("Artık")),
              ("lack_of_fit", tr("Uyum eksikliği")), ("pure_error", tr("Saf hata (tekrarlar)"))]


SUMMARY_TIPS = {1: TIPS["r2"], 2: TIPS["r2adj"], 3: TIPS["q2"], 4: TIPS["validity"], 5: TIPS["reproducibility"],
                7: TIPS["n_terms"], 10: TIPS["condition"], 11: TIPS["method"]}


CHART_MIN_HEIGHT = charts.CHART_MIN_PX   # px of a chart canvas: below this the charts are unreadable
TABLE_MIN = charts.CHART_MIN_PX // 2     # px: a table shows a few rows before the page scrolls
GRID_CHART_IN = charts.CHART_MIN_PX / 100   # inches at the canvas's 100 dpi: preferred height = minimum
GRID_CELL_MIN = theme.DASH["grid_cell_min"]   # px: a chart card narrower than this is not worth a column
SURFACE_N = 31           # grid nodes per axis of the 3D surface (the contour uses the engine's default)


def fit_reason(p) -> str | None:
    """Why 'Modeli uydur' cannot work yet (None: it can)."""
    if not p.factors or p.validate_factors():
        return tr("Önce Faktörler sayfasında geçerli faktörler tanımlayın.")
    if not p.worksheet:
        return tr("Çalışma tablosu boş: önce Tasarım sayfasında 'Oluştur'a basın.")
    if not any(p.numeric_count(n) >= 2 for n in p.response_names):
        return tr("Çalışma Tablosu'nda en az bir yanıta en az 2 ölçüm girin.")
    return None


def edit_reason(p) -> str | None:
    """Why 'Modeli düzenle' cannot open yet (None: it can)."""
    if not p.factors or p.validate_factors():
        return tr("Önce geçerli faktörler tanımlayın.")
    if not p.responses:
        return tr("Önce en az bir yanıt tanımlayın.")
    return None


def _table() -> QTableWidget:
    t = QTableWidget()
    t.verticalHeader().setVisible(False)
    t.setEditTriggers(QTableWidget.NoEditTriggers)
    return t


def _card(title: str, content: QWidget, note: str = "") -> QFrame:
    """A card (``card="true"``, stage analysis) around a chart and an optional caption. The chart draws its own
    title (with the response's name), so the card adds no second heading; ``title`` names it for a screen reader."""
    frame, lay = card_frame("analysis")
    frame.setAccessibleName(title)
    lay.addWidget(content, 1)
    if note:
        cap = QLabel(note)
        cap.setObjectName("cardCaption")
        cap.setTextFormat(Qt.PlainText)
        cap.setWordWrap(True)
        lay.addWidget(cap)
    return frame


class AnalysisPage(BasePage):
    title = tr("Analiz")
    hint = (tr("Her yanıt için regresyon modeli uydurulur. R2 uyumu, Q2 tahmin gücünü gösterir (ikisi de 1'e yakın "
            "ve aralarındaki fark 0,3'ten küçük olmalı). Model geçerliliği 0,25'in, tekrarlanabilirlik 0,5'in "
            "üzerinde olmalıdır."))

    def __init__(self, main):
        super().__init__(main)
        bar = FlowLayout()   # wraps at a narrow window (QA2 D6)
        self.model_combo = QComboBox()
        for m in MODELS:
            self.model_combo.addItem(MODEL_LABELS[m], m)
        self.method_combo = QComboBox()
        for k, v in METHOD_LABELS.items():
            self.method_combo.addItem(k.upper(), k)
            self.method_combo.setItemData(self.method_combo.count() - 1, v, Qt.ToolTipRole)
        self.refine_check = QCheckBox(tr("Modeli incelt"))
        self.cv_combo = QComboBox()
        for k, v in CV_LABELS.items():
            self.cv_combo.addItem(v, k)
        self.groups_spin = QSpinBox()
        self.groups_spin.setRange(2, 50)
        self.edit_btn = QPushButton(tr("Modeli düzenle..."))
        self.edit_btn.setObjectName("modelEditButton")
        self.edit_btn.clicked.connect(lambda: self.open_model_editor())
        self.model_editor = None
        self._drawn = None   # (fits, theme) the charts and tables show
        self.fit_btn = QPushButton(tr("Modeli uydur"))
        self.fit_btn.setObjectName("primary")
        self.fit_btn.clicked.connect(self.run_fit)
        for label, w, tip in ((tr("Model:"), self.model_combo, "model"), (tr("Yöntem:"), self.method_combo, "method"),
                              ("", self.refine_check, "refine"), (tr("Çapraz doğrulama:"), self.cv_combo, "cv"),
                              (tr("Grup:"), self.groups_spin, "cv_groups")):
            lab = None
            if label:
                lab = QLabel(label)
                lab.setToolTip(TIPS[tip])
            w.setToolTip(TIPS[tip])
            bar.addWidget(labelled(lab, w))
        buttons = QWidget()
        bl = QHBoxLayout(buttons)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.addWidget(self.fit_btn)
        bar.add_right(buttons)
        self.body.addLayout(bar)
        self.fit_reason = reason_label()
        self.fit_reason.setAlignment(Qt.AlignRight)
        self.body.addWidget(self.fit_reason)
        self.own_models = plain_label()  # response names are project data
        self.own_models.setObjectName("pageHint")
        self.own_models.setWordWrap(True)
        self.body.addWidget(self.own_models)
        for w in (self.model_combo, self.method_combo, self.cv_combo):
            w.currentIndexChanged.connect(self._settings_changed)
        self.refine_check.toggled.connect(self._settings_changed)
        self.groups_spin.valueChanged.connect(self._settings_changed)

        resp_bar = QHBoxLayout()
        resp_bar.addWidget(QLabel(tr("Gösterilen yanıt:")))
        self.resp_combo = name_combo(QComboBox())
        self.resp_combo.currentIndexChanged.connect(self._draw_response)
        resp_bar.addWidget(self.resp_combo)
        resp_bar.addWidget(self.edit_btn)
        self.status_label = plain_label()
        self.status_label.setWordWrap(True)
        resp_bar.addWidget(self.status_label, 1)
        self.body.addLayout(resp_bar)
        self.warn_label = plain_label()
        self.warn_label.setObjectName("errorText")
        self.warn_label.setWordWrap(True)
        self.warn_label.setVisible(False)
        self.body.addWidget(self.warn_label)

        self.tabs = SegmentedTabs()
        self.sof_canvas = charts.ChartCanvas(None, 5.5, 3.4, surface="card")
        self.sof_canvas.setToolTip(TIPS["r2"] + TIPS["q2"] + TIPS["validity"] + TIPS["reproducibility"])
        self.coef_canvas = charts.ChartCanvas(None, 6.5, 3.4, surface="card")
        self.obs_canvas = charts.ChartCanvas(None, 6, 3.4, surface="card")
        self.npp_canvas = charts.ChartCanvas(None, 6, 3.4, surface="card")
        # the Grafikler grid charts prefer the minimum chart height (GRID_CHART_IN): at 1400 x 900 the first card
        # row, captions included, then ends above the scroll fold instead of under the next-step bar
        self.surface_canvas = charts.ChartCanvas(None, 5, GRID_CHART_IN, surface="card")
        self.contour_canvas = charts.ChartCanvas(None, 5, GRID_CHART_IN, surface="card")
        self.pareto_canvas = charts.ChartCanvas(None, 5, GRID_CHART_IN, surface="card")
        self.summary_table = _table()
        self.anova_table = _table()
        self.coef_table = _table()
        self.refine_table = _table()
        for t in (self.summary_table, self.anova_table, self.coef_table, self.refine_table):
            t.setMinimumHeight(TABLE_MIN)

        # Grafikler: factor selectors + gauge strip, then the 2 x 2 card grid (1 column when narrow)
        graphs = QWidget()
        gl = QVBoxLayout(graphs)
        gl.setContentsMargins(0, 0, 0, 0)
        strip = QHBoxLayout()
        left = QVBoxLayout()
        sel = FlowLayout()
        self.x_combo, self.y_combo = (name_combo(QComboBox(), 8) for _ in range(2))
        for label, w in ((ANALYSIS_X_LABEL, self.x_combo), (ANALYSIS_Y_LABEL, self.y_combo)):
            sel.addWidget(labelled(QLabel(label), w))
            w.currentIndexChanged.connect(self._draw_graphs)
        left.addLayout(sel)
        self.graph_note = plain_label()   # factor names are project data
        self.graph_note.setObjectName("pageHint")
        self.graph_note.setWordWrap(True)
        left.addWidget(self.graph_note)
        left.addStretch(1)
        strip.addLayout(left, 1)
        self.gauge = Gauge(strip=True)   # beside the selectors, no taller than they are: a chart stays above the fold
        self.gauge_card, gcl = card_frame("analysis")   # title left of the dial: a low card, the charts stay in view
        self.gauge_card.setObjectName("gaugeCard")
        gcl.setDirection(QBoxLayout.LeftToRight)
        sp = theme.SPACE
        gcl.setContentsMargins(sp["sm"], sp["xs"] // 2, sp["sm"], sp["xs"] // 2)
        gtitle = QLabel(GAUGE_TITLE)
        gtitle.setObjectName("cardTitle")
        gtitle.setTextFormat(Qt.PlainText)
        gcl.addWidget(gtitle, 0, Qt.AlignVCenter)
        gcl.addWidget(self.gauge)
        self.gauge_card.setToolTip(GAUGE_CAPTION)
        self._grid_job = LatestJob(self)
        self.gauge_card.setVisible(False)   # only when the optimum exists
        strip.addWidget(self.gauge_card)
        gl.addLayout(strip)
        self.grid = ReflowGrid(GRID_CELL_MIN)
        for title, canvas, note in ((tr("Yanıt yüzeyi"), self.surface_canvas, SURFACE_HINT),
                                    (tr("Kontur"), self.contour_canvas, CONTOUR_HINT),
                                    (tr("Pareto"), self.pareto_canvas, PARETO_HINT),
                                    (tr("Gözlenen - tahmin"), self.obs_canvas, "")):
            self.grid.add(_card(title, canvas, note))
        gl.addWidget(self.grid)
        gl.addStretch(1)
        self.tabs.addTab(graphs, *ANALYSIS_TABS[0])
        self.tabs.addTab(self.anova_table, *ANALYSIS_TABS[1])
        coef = QWidget()
        cl = QVBoxLayout(coef)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(_card(tr("Katsayılar"), self.coef_canvas, ""))
        cl.addWidget(self.coef_table, 1)
        self.tabs.addTab(coef, *ANALYSIS_TABS[2])
        diag = QWidget()
        dl = QVBoxLayout(diag)
        dl.setContentsMargins(0, 0, 0, 0)
        diag_grid = ReflowGrid(GRID_CELL_MIN)
        diag_grid.add(_card(tr("Uyum özeti"), self.sof_canvas, ""))
        diag_grid.add(_card(tr("Artıkların normal olasılık grafiği"), self.npp_canvas, ""))
        dl.addWidget(diag_grid)
        dl.addWidget(QLabel(tr("Özet tablosu")))
        dl.addWidget(self.summary_table)
        dl.addWidget(QLabel(tr("Model inceltme")))
        dl.addWidget(self.refine_table)
        self.tabs.addTab(diag, *ANALYSIS_TABS[3])
        self.body.addWidget(self.tabs, 1)

    # --- settings -------------------------------------------------------------
    def refresh(self) -> None:
        self._loading = True
        s = self.project.fit
        self.model_combo.setCurrentIndex(max(0, self.model_combo.findData(s.get("model"))))
        self.method_combo.setCurrentIndex(max(0, self.method_combo.findData(s.get("method"))))
        self.refine_check.setChecked(bool(s.get("refine")))
        self.cv_combo.setCurrentIndex(max(0, self.cv_combo.findData(s.get("cv"))))
        self.groups_spin.setValue(int(s.get("cv_groups", 7)))
        self.groups_spin.setEnabled(s.get("cv") == "kfold")
        self._fill_factor_combos()
        self._loading = False
        self.update_state()
        drawn = self._drawn
        if (self.main.fits is None or drawn is None or drawn[0] is not self.main.fits or drawn[1] != theme.current()
                or drawn[2] is not self.main.opt_result):
            self.show_results()   # the same fits, theme and optimum are on screen already (QA4 D2)

    def _fill_factor_combos(self) -> None:
        """Continuous factors for the surface / contour axes; Y defaults to the second one."""
        names = [f["name"] for f in self.project.factors if f.get("kind") != "categorical"]
        for combo in (self.x_combo, self.y_combo):
            cur = combo.currentText()
            combo.blockSignals(True)
            combo.clear()
            combo.addItems(names)
            if cur in names:
                combo.setCurrentText(cur)
            combo.blockSignals(False)
            fit_name_combo(combo)
        if self.y_combo.count() > 1 and self.y_combo.currentIndex() == self.x_combo.currentIndex():
            self.y_combo.setCurrentIndex(1)

    def update_state(self) -> None:
        set_reason(self.fit_btn, self.fit_reason, fit_reason(self.project),
                   tr("Her yanıt için regresyon modelini uydurur."))
        set_reason(self.edit_btn, None, edit_reason(self.project),
                   tr("Her yanıt için modelde kalacak terimleri seçin (elle model inceltme)."))
        own = [n for n in self.project.response_names if (self.project.fit.get("models") or {}).get(n)]
        self.own_models.setText((tr("Kendi modeli olan yanıtlar: ") + ", ".join(own)
                                 + tr(". Diğerleri 'Model:' ayarını kullanır.")) if own else "")
        self.own_models.setVisible(bool(own))

    def open_model_editor(self, response: str | None = None):
        """'Modeli düzenle': the per-response term checklist. Modal when interactive; tests and
        screenshots get it shown non-modally and drive it."""
        from doe_gui.pages.model_editor import ModelEditor

        reason = edit_reason(self.project)
        if reason:
            self.main.show_message(tr("Modeli düzenle"), reason)
            return None
        if self.model_editor is not None and shiboken6.isValid(self.model_editor):
            self.model_editor.close()
            shiboken6.delete(self.model_editor)
        if response is None and self.resp_combo.currentText():
            response = self.resp_combo.currentText()
        self.model_editor = ModelEditor(self.main, response)
        if self.main.interactive:
            self.model_editor.exec()
        else:
            self.model_editor.show()
        return self.model_editor

    def _settings_changed(self, *_):
        if self._loading:
            return
        self.main.record_undo(tr("model ayarı"), "fit")
        self.project.fit.update(model=self.model_combo.currentData(), method=self.method_combo.currentData(),
                                refine=self.refine_check.isChecked(), cv=self.cv_combo.currentData(),
                                cv_groups=self.groups_spin.value())
        self.groups_spin.setEnabled(self.cv_combo.currentData() == "kfold")
        self.main.mark_dirty()
        self.show_results()

    # --- fit ------------------------------------------------------------------
    def run_fit(self) -> None:
        try:
            snapshot = type(self.project).from_dict(self.project.to_dict())
        except Exception as e:  # noqa: BLE001 - a project the checks refuse: Turkish message, no traceback
            self._failed(e)
            return
        self.main.run_job(tr("Model uyduruluyor..."), lambda: engine.fit_all(snapshot), self._fitted, self._failed)

    def _fitted(self, fits) -> None:
        self.main.set_fits(fits)
        skipped = [n for n in self.project.response_names if n not in fits]
        self.main.status(tr("Model uyduruldu: ") + ", ".join(fits)
                         + (tr(" (veri yok, atlandı: {0})").format(', '.join(skipped)) if skipped else ""))
        warnings = engine.model_warnings(self.project, fits)
        if warnings:
            self.main.show_message(tr("Model uyarısı"), "\n\n".join(warnings))

    def _failed(self, exc) -> None:
        self.main.show_error(tr("Model uydurulamadı"), exc)

    # --- display ------------------------------------------------------------
    def _show_warnings(self, fits) -> None:
        lines = engine.model_warnings(self.project, fits) if fits else []
        skipped = [n for n in self.project.response_names if fits and n not in fits]
        if skipped:
            lines.append(tr("Veri olmadığı için modellenmedi (en az 2 ölçüm gerekir): ") + ", ".join(skipped))
        self.warn_label.setText("\n".join("⚠ " + w for w in lines))
        self.warn_label.setVisible(bool(lines))

    def show_results(self) -> None:
        fits = self.main.fits
        self._drawn = (fits, theme.current(), self.main.opt_result)
        self._show_warnings(fits)
        current = self.resp_combo.currentText()
        self.resp_combo.blockSignals(True)
        self.resp_combo.clear()
        if fits:
            self.resp_combo.addItems(list(fits))
            if current in fits:
                self.resp_combo.setCurrentText(current)
        self.resp_combo.blockSignals(False)
        fit_name_combo(self.resp_combo)
        if not fits:
            msg = tr("Model henüz uydurulmadı: 'Modeli uydur' düğmesine basın.")
            self.status_label.setText(msg)
            for c in (self.sof_canvas, self.coef_canvas, self.obs_canvas, self.npp_canvas, self.surface_canvas,
                      self.contour_canvas, self.pareto_canvas):
                c.placeholder(msg)
            self.graph_note.setText("")
            self.gauge_card.setVisible(False)
            for t in (self.summary_table, self.anova_table, self.coef_table, self.refine_table):
                t.clear()
                t.setRowCount(0)
                t.setColumnCount(0)
            return
        self.status_label.setText("")
        self.sof_canvas.plot(charts.summary_of_fit, fits)
        rows = []
        for name, fr in fits.items():
            s = fr.model.summary
            rows.append([name, s["R2"], s["R2adj"], s["Q2"], s["model_validity"], s["reproducibility"], s["n"],
                         s["n_terms"], s["df_residual"], s["s_residual"], s["condition_number"],
                         fr.model.method.upper() + (tr(" ({0} bileşen)").format(fr.model.n_components) if fr.model.n_components else "")])
        fill_table(self.summary_table, [tr("Yanıt"), "R2", tr("R2 düz."), "Q2", tr("Model geçerliliği"), tr("Tekrarlanabilirlik"),
                                        "N", tr("Terim"), tr("Artık serb. d."), tr("Artık std. sapma"), tr("Koşul sayısı"), tr("Yöntem")], rows)
        set_header_tips(self.summary_table, SUMMARY_TIPS)
        self._draw_response()

    def _draw_response(self, *_):
        fits = self.main.fits
        name = self.resp_combo.currentText()
        if not fits or name not in fits:
            return
        fr = fits[name]
        label = self.project.label(name)
        self.coef_canvas.plot(charts.coefficient_plot, fr, label, term_abbreviations(self.project))
        self.obs_canvas.plot(charts.observed_vs_predicted, fr, label)
        self._draw_graphs()
        self.npp_canvas.plot(charts.residual_normal_plot, fr, label)
        an = fr.model.anova
        rows = []
        for key, lab in ANOVA_ROWS:
            r = an.get(key, {})
            rows.append([lab, r.get("df"), r.get("SS"), r.get("MS"), r.get("F"), r.get("p")])
        fill_table(self.anova_table, [tr("Kaynak"), tr("Serbestlik derecesi"), tr("Kareler toplamı"), tr("Kareler ortalaması"),
                                      "F", "p"], rows)
        crow = engine.coefficient_rows(fr.model)
        fill_table(self.coef_table, [tr("Terim"), tr("Katsayı"), tr("Std. hata"), tr("%95 GA alt"), tr("%95 GA üst"), "p"], crow)
        if fr.history:
            hrows = [[h["removed"] or (tr("(tam model, doymuş: inceltme yapılmadı)") if h.get("saturated")
                                       else tr("(tam model)")), h["n_terms"], h["Q2"]] for h in fr.history]
        else:
            hrows = [[tr("İnceltme kapalı"), None, None]]
        fill_table(self.refine_table, [tr("Çıkarılan terim"), tr("Kalan terim"), "Q2"], hrows)
        self.status_label.setText(f"{label}: R2 = {fmt(fr.model.summary['R2'], 4)}, "
                                  f"Q2 = {fmt(fr.model.summary['Q2'], 4)}, N = {fr.model.summary['n']}")

    def _draw_graphs(self, *_) -> None:
        """Surface, contour and Pareto of the shown response (the data come from the engine: the
        contour grid, the fit's t values; nothing is computed here), and the desirability gauge."""
        if self._loading:
            return
        fits, name, p = self.main.fits, self.resp_combo.currentText(), self.project
        res = self.main.opt_result
        self._sync_gauge()
        if not fits or name not in fits:
            return
        label = p.label(name)
        try:
            pr = engine.pareto_rows(fits[name].model)
        except KeyError:   # a model fitted before the t values existed: say so, never crash
            self.pareto_canvas.placeholder(PARETO_OLD_MODEL)
        else:
            if pr["rows"]:
                self.pareto_canvas.plot(charts.pareto, pr["rows"], pr["t_crit"], label, term_abbreviations(p))
            else:
                self.pareto_canvas.placeholder(PARETO_NO_TERMS)
        fx, fy = self.x_combo.currentText(), self.y_combo.currentText()
        if not fx or not fy or fx == fy:
            self._grid_job.cancel_pending()
            for c in (self.surface_canvas, self.contour_canvas):
                c.placeholder(NEED_TWO_FACTORS)
            self.graph_note.setText("")
            return
        x_coded = engine.held_point(p, res)

        def work():   # worker thread: the two grids (contour, surface) and the infeasible shading, engine only
            base = {"x_coded": x_coded}
            X, Y, Z = engine.contour_grid(p, fits, base, name, fx, fy)
            Xs, Ys, Zs = engine.contour_grid(p, fits, base, name, fx, fy, n=SURFACE_N)
            try:
                V = engine.infeasible_field(p, fx, fy, x_coded, X.shape[0])
            except Exception:  # noqa: BLE001 - invalid constraints: no shading, the optimum page says why
                V = None
            return X, Y, Z, Xs, Ys, Zs, V

        def done(grids):
            if self.main.fits is not fits or self.main.opt_result is not res:
                return   # the project moved on while the grids were computed: the next draw replaces them
            X, Y, Z, Xs, Ys, Zs, V = grids
            opt = (res["x_natural"][fx], res["x_natural"][fy]) if res else None
            self.surface_canvas.plot(charts.surface, Xs, Ys, Zs, p.label(fx), p.label(fy), label,
                                     tr("{label}: yanıt yüzeyi").format(label=label))
            self.contour_canvas.plot(charts.contour, X, Y, Z, p.label(fx), p.label(fy),
                                     tr("{label}: tahmin kontur grafiği").format(label=label), opt, infeasible=V)

        self._grid_job.submit(tr("Grafik"), work, done, lambda e: self.main.show_error(tr("Grafik çizilemedi"), e))
        if res:
            others = [f"{p.label(n)} = {fmt(v if isinstance(v, str) else float(v), 4)}"
                      for n, v in res["x_natural"].items() if n not in (fx, fy)]
            self.graph_note.setText(OTHERS_HELD_OPT + (", ".join(others) or "-"))
        else:
            self.graph_note.setText(OTHERS_HELD_CENTER.rstrip(": ") + ".")

    def wait_charts(self, timeout_s: float = 120.0) -> bool:
        """Block until the chart grids are drawn (tests, the screenshot script, the self-test)."""
        return self._grid_job.wait(timeout_s)

    def _sync_gauge(self) -> None:
        res = self.main.opt_result
        self.gauge_card.setVisible(bool(res))
        if res:
            self.gauge.set_value(res.get("desirability_01"))

    def show_optimum(self) -> None:
        """The optimum changed (``MainWindow.set_opt_result``): gauge and held-factor charts follow."""
        self._drawn = (self.main.fits, theme.current(), self.main.opt_result)
        self._draw_graphs()
