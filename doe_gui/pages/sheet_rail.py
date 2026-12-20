# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Analysis panel of the Experiment Sheet (Phase 2): ONE chart canvas beside the table with a
Contour / Surface / Pareto switch.

It shows the fits the project already has (``main.fits``); it never fits by itself. Without fits it
shows what is missing and one "Modeli uydur" button that runs the same ``engine.fit_all`` job the
Analiz page runs. An edit clears the fits (``MainWindow.mark_dirty``), which returns the panel to
that empty state. Contour and surface take the first two continuous factors, the others held at the
optimum (or the centre); every number comes from the engine, nothing is computed here. The page
hides the panel below ``theme.DASH["reflow_w"]`` and when the user switches it off.
"""

from __future__ import annotations

import shiboken6
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from doe_gui import engine
from doe_gui.i18n import tr
from doe_gui.pages.base import LatestJob, card_frame, fit_name_combo, name_combo, plain_label, reason_label, set_reason
from doe_gui.project import term_abbreviations
from doe_gui.segmented import SegmentedTabs
from doe_gui.texts import NEED_TWO_FACTORS, PARETO_NO_TERMS, PARETO_OLD_MODEL

SURFACE_N = 31   # grid nodes per axis of the 3D surface (the contour uses the engine's default)
MODES = (("contour", tr("Kontur")), ("surface", tr("Yüzey")), ("pareto", tr("Pareto")))
RAIL_TITLE = tr("Model grafiği")
RAIL_EMPTY = tr("Henüz uydurulmuş bir model yok. Ölçümleri girdikten sonra modeli uydurun: kontur, yüzey ve "
                "Pareto grafiği burada görünür. Tabloyu değiştirmek modeli siler.")
RAIL_FIT = tr("Modeli uydur")
RAIL_FIT_TIP = tr("<p>Tüm yanıtlar için modeli uydurur (Analiz sayfasındaki düğmeyle aynı işlem).</p>")
RAIL_MODE_TIPS = {"contour": tr("<p>Tahmin edilen yanıtın kontur grafiği (ilk iki sürekli faktör).</p>"),
                  "surface": tr("<p>Tahmin edilen yanıt yüzeyi (ilk iki sürekli faktör).</p>"),
                  "pareto": tr("<p>Modeldeki terimlerin standartlaştırılmış etkileri.</p>")}


class SheetRail(QWidget):
    """The panel. ``card`` is the frame the page lays out; this widget is its content."""

    def __init__(self, page):
        super().__init__()
        self.page, self.main = page, page.main
        self.card, lay = card_frame("analysis")
        self.card.setObjectName("sheetRail")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.card)
        title = QLabel(RAIL_TITLE)
        title.setObjectName("cardTitle")
        lay.addWidget(title)
        # the switch: reuses the segmented buttons; its page stack is not used (one canvas serves all three)
        self.tabs = SegmentedTabs()
        for key, label in MODES:
            self.tabs.addTab(QWidget(), label, RAIL_MODE_TIPS[key])
        self.tabs.stack.setVisible(False)
        self.tabs.currentChanged.connect(lambda _=0: self.draw())
        lay.addWidget(self.tabs)
        self.resp_combo = name_combo(QComboBox(), 14)
        self.resp_combo.currentIndexChanged.connect(lambda _=0: self.draw())
        lay.addWidget(self.resp_combo)
        # empty state: what is missing and the one action
        self.empty = QWidget()
        el = QVBoxLayout(self.empty)
        el.setContentsMargins(0, 0, 0, 0)
        self.empty_text = plain_label(RAIL_EMPTY)
        self.empty_text.setWordWrap(True)
        self.empty_text.setObjectName("cardCaption")
        el.addWidget(self.empty_text)
        self.reason = reason_label()
        el.addWidget(self.reason)
        self.fit_btn = QPushButton(RAIL_FIT)
        self.fit_btn.clicked.connect(self.run_fit)
        el.addWidget(self.fit_btn, 0, Qt.AlignLeft)
        el.addStretch(1)
        lay.addWidget(self.empty, 1)
        self.canvas = None          # created on the first chart: matplotlib is imported lazily (cold start)
        self._holder = QHBoxLayout()
        self._holder.setContentsMargins(0, 0, 0, 0)
        lay.addLayout(self._holder, 1)
        self._job = LatestJob(self)
        self._drawn = None          # what the canvas shows now: (fits id, response, mode)
        self.sync()

    # --- state --------------------------------------------------------------
    @property
    def has_fits(self) -> bool:
        return bool(self.main.fits)

    def sync(self) -> None:
        """Empty state or chart, from ``main.fits`` (called on refresh, on a fit and on an edit that clears it)."""
        fits = self.main.fits
        names = list(fits) if fits else []
        current = self.resp_combo.currentData()
        if [self.resp_combo.itemData(i) for i in range(self.resp_combo.count())] != names:
            self.resp_combo.blockSignals(True)
            self.resp_combo.clear()
            for n in names:
                self.resp_combo.addItem(self.page.project.label(n), n)
            if current in names:
                self.resp_combo.setCurrentIndex(names.index(current))
            self.resp_combo.blockSignals(False)
            fit_name_combo(self.resp_combo)
        self.resp_combo.setVisible(bool(names))
        self.tabs.setVisible(bool(names))
        self.empty.setVisible(not names)
        if self.canvas is not None:
            self.canvas.setVisible(bool(names))
        if not names:
            self._job.cancel_pending()
            self._drawn = None
            from doe_gui.pages.analysis_page import fit_reason   # lazy: analysis_page imports the charts

            set_reason(self.fit_btn, self.reason, fit_reason(self.page.project), RAIL_FIT_TIP)
            if self.canvas is not None:
                self.canvas.placeholder(tr("Henüz veri yok"))
            return
        if self._key() != self._drawn:   # not on every edit-free refresh: a chart is drawn once per state
            self.draw()

    def _key(self) -> tuple:
        return (id(self.main.fits), id(self.main.opt_result), self.resp_combo.currentData(), self.mode())

    def run_fit(self) -> None:
        """The empty state's button: the Analiz page's fit job, nothing more (no auto-fitting)."""
        p = self.page.project
        try:
            snapshot = type(p).from_dict(p.to_dict())
        except Exception as e:  # noqa: BLE001 - a project the checks refuse: Turkish message
            self.main.show_error(tr("Model uydurulamadı"), e)
            return
        self.main.run_job(tr("Model uyduruluyor..."), lambda: engine.fit_all(snapshot), self._fitted,
                          lambda e: self.main.show_error(tr("Model uydurulamadı"), e))

    def _fitted(self, fits) -> None:
        if not shiboken6.isValid(self):
            return
        self.main.set_fits(fits)
        self.main.status(tr("Model uyduruldu: ") + ", ".join(fits))

    # --- chart --------------------------------------------------------------
    def mode(self) -> str:
        return MODES[self.tabs.currentIndex()][0]

    def _canvas(self):
        if self.canvas is None:
            from doe_gui.charts import ChartCanvas

            self.canvas = ChartCanvas(surface="card", min_height=220)
            self._holder.addWidget(self.canvas)
        return self.canvas

    def draw(self) -> None:
        fits, name, p = self.main.fits, self.resp_combo.currentData(), self.page.project
        if not fits or name not in fits:
            return
        from doe_gui import charts

        canvas, mode, label = self._canvas(), self.mode(), p.label(name)
        canvas.setVisible(True)
        self._drawn = self._key()
        if mode == "pareto":
            self._job.cancel_pending()
            try:
                pr = engine.pareto_rows(fits[name].model)
            except KeyError:   # a model fitted before the t values existed: say so, never crash
                canvas.placeholder(PARETO_OLD_MODEL)
                return
            if pr["rows"]:
                canvas.plot(charts.pareto, pr["rows"], pr["t_crit"], label, term_abbreviations(p))
            else:
                canvas.placeholder(PARETO_NO_TERMS)
            return
        continuous = [f["name"] for f in p.factors if f.get("kind") != "categorical"]
        if len(continuous) < 2:
            self._job.cancel_pending()
            canvas.placeholder(NEED_TWO_FACTORS)
            return
        fx, fy = continuous[:2]
        res = self.main.opt_result
        x_coded = engine.held_point(p, res)

        def work():   # worker thread: the grid and the infeasible shading, engine only
            base = {"x_coded": x_coded}
            if mode == "surface":
                return engine.contour_grid(p, fits, base, name, fx, fy, n=SURFACE_N), None
            X, Y, Z = engine.contour_grid(p, fits, base, name, fx, fy)
            try:
                V = engine.infeasible_field(p, fx, fy, x_coded, X.shape[0])
            except Exception:  # noqa: BLE001 - invalid constraints: no shading, the optimum page says why
                V = None
            return (X, Y, Z), V

        def done(result):
            if not shiboken6.isValid(self) or self.main.fits is not fits or self.main.opt_result is not res:
                return   # the project moved on while the grid was computed: the next draw replaces it
            (X, Y, Z), V = result
            if mode == "surface":
                canvas.plot(charts.surface, X, Y, Z, p.label(fx), p.label(fy), label,
                            tr("{label}: yanıt yüzeyi").format(label=label))
            else:
                opt = (res["x_natural"][fx], res["x_natural"][fy]) if res else None
                canvas.plot(charts.contour, X, Y, Z, p.label(fx), p.label(fy),
                            tr("{label}: tahmin kontur grafiği").format(label=label), opt, infeasible=V)

        self._job.submit(tr("Grafik"), work, done, lambda e: self.main.show_error(tr("Grafik çizilemedi"), e))

    def wait_charts(self, timeout_s: float = 120.0) -> bool:
        """Block until the chart grid is drawn (tests, the screenshot script)."""
        return self._job.wait(timeout_s)
