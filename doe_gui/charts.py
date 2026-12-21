# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Matplotlib charts (Qt canvas) for the analysis and optimisation pages.

Every chart draws engine output only: summary statistics, coefficients and
CIs from ``ResponseModel``, observed/predicted from ``FitResult``, the contour
grid from ``engine.contour_grid``. Fonts: DejaVu Sans (ships with
matplotlib, covers Turkish letters).

Colours follow the app theme (``theme.CHARTS``): each figure carries its theme name and
``_finish`` paints the background, axes, ticks, labels, titles and legends with it after the
chart function ran. The report always renders with the "print" style (white paper).
No global rcParams are switched per theme: the report is drawn in a worker thread while the
UI may be drawing too.
"""

from __future__ import annotations

import os
from contextlib import contextmanager

os.environ.setdefault("QT_API", "pyside6")

import matplotlib  # noqa: E402

matplotlib.use("QtAgg")
import numpy as np  # noqa: E402
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from doe.fit.validation import is_constant  # noqa: E402
from doe_gui import theme  # noqa: E402
from doe_gui.texts import (RUN_TYPES, HOVER_PREDICTION, INFEASIBLE_LABEL, PARETO_CRIT_LABEL, PARETO_MORE,  # noqa: E402
                           PARETO_BAR_TIP, PARETO_NO_CRIT, PARETO_XLABEL)
from doe_gui.engine import normal_quantiles  # noqa: E402
from doe_gui.i18n import tr

matplotlib.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold",
    "text.parse_math": False,  # names like 'a$b$' are labels, not TeX
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.linewidth": 0.6,
})


def _st(fig: Figure) -> dict:
    """Chart colours of the theme ``fig`` is drawn in. A figure on a card (``fig.doe_surface ==
    "card"``, the Analiz cards) is painted in the card colour, so the canvas does not show as a box."""
    name = getattr(fig, "doe_theme", None)
    st = theme.chart_style(name)
    if getattr(fig, "doe_surface", None) == "card" and name != "print":
        return {**st, "bg": theme.color("card", name)}
    return st


def _finish(fig: Figure) -> None:
    """Paint everything matplotlib coloured by default with the figure's theme colours."""
    st = _st(fig)
    fig.set_facecolor(st["bg"])
    for ax in fig.axes:
        ax.set_facecolor(st["bg"])
        if hasattr(ax, "zaxis"):
            _finish_3d(ax, st)
        ax.title.set_color(st["fg"])
        ax.xaxis.label.set_color(st["fg"])
        ax.yaxis.label.set_color(st["fg"])
        ax.tick_params(colors=st["axis"], labelcolor=st["fg"], which="both", grid_color=st["grid"])
        for spine in ax.spines.values():
            spine.set_color(st["axis"])
        legend = ax.get_legend()
        if legend is not None:
            _style_legend(legend, st)
    for legend in fig.legends:
        _style_legend(legend, st)


def _finish_3d(ax, st: dict) -> None:
    """Panes, grid, axis lines, ticks and labels of an ``Axes3D`` in the theme's colours."""
    ax.tick_params(axis="z", colors=st["axis"], labelcolor=st["fg"])
    ax.zaxis.label.set_color(st["fg"])
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_pane_color(to_rgba(st["bg"]))
        axis.line.set_color(st["axis"])
        info = getattr(axis, "_axinfo", None)   # matplotlib has no public setter for these two
        if info is not None:
            info["grid"]["color"] = st["grid"]
            info["axisline"]["color"] = st["axis"]


def _style_legend(legend, st: dict) -> None:
    for text in legend.get_texts():
        text.set_color(st["fg"])
    frame = legend.get_frame()
    frame.set_facecolor(st["bg"])
    frame.set_edgecolor(st["grid"])


CHART_MIN_PX = 300   # px: the smallest chart canvas; with one title line, tick labels and an axis
                     # label the axes keep about 150 px (QA3 D6: 21-95 px at 1024x700). A lower
                     # pane scrolls (every page sits in a scroll area) instead of crushing the axes.


# Canvases whose re-fit to a new width waits for the end of ``hold_refits`` (None: not holding).
_held: list | None = None


@contextmanager
def hold_refits():
    """Hold the width re-fits of every canvas for the block, then re-fit each changed one once.

    A theme switch re-polishes every widget; scroll bars and margins change size meanwhile and a
    chart crossed its width band (and was re-plotted) several times per switch, about 40 matplotlib
    re-plots of 6 charts (1.0 s of the 1.9 s ``theme.apply``). Only the final width counts."""
    global _held
    if _held is not None:   # nested: the outer block re-fits
        yield
        return
    _held = []
    try:
        yield
    finally:
        waiting, _held = _held, None
        import shiboken6

        for canvas in dict.fromkeys(waiting):
            if shiboken6.isValid(canvas) and canvas._plot_band != canvas._band():
                canvas.restyle()


class ChartCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=5.0, height=3.6, min_height: int = CHART_MIN_PX, surface: str = "page"):
        """``surface`` is what the canvas sits on: ``"page"`` (the page colour) or ``"card"`` (a
        card, ``theme`` token ``card``): the chart background follows it."""
        self.figure = Figure(figsize=(width, height), dpi=100, layout="constrained")
        self.figure.doe_surface = surface
        super().__init__(self.figure)
        self.setParent(parent)
        self.setMinimumHeight(min_height)
        self._last = None
        self._width_step = None
        self._plot_band = None   # (narrow, width step) the last chart was fitted to
        self._hover_cids: list = []
        self._view = None        # (elev, azim) of a 3D chart, kept over a re-plot
        self.placeholder(tr("Henüz veri yok"))

    def _band(self) -> tuple:
        return _narrow(self.figure), _width_step(self.figure)

    def _reset_figure(self) -> None:
        """Clear the figure for the next chart: remember a 3D view, drop the hover binding."""
        for ax in self.figure.axes:
            if hasattr(ax, "zaxis"):
                self._view = (ax.elev, ax.azim)
        self.figure.doe_view = self._view
        self.figure.doe_hover = None
        self.figure.doe_bars = None
        for cid in self._hover_cids:
            self.mpl_disconnect(cid)
        self._hover_cids = []
        self.figure.clear()

    def placeholder(self, text: str) -> None:
        self._last = ("placeholder", (text,), {})
        self.figure.doe_theme = theme.current()
        self._reset_figure()
        st = _st(self.figure)
        ax = self.figure.add_subplot(111)
        ax.axis("off")
        ax.text(0.5, 0.5, text, ha="center", va="center", color=st["muted"], fontsize=10, wrap=True)
        _finish(self.figure)
        self.draw_idle()

    def plot(self, func, *args, **kwargs) -> None:
        self._last = (func, args, kwargs)
        self.figure.doe_theme = theme.current()
        self._reset_figure()
        func(self.figure, *args, **kwargs)
        _finish(self.figure)
        self._plot_band = self._band()
        if getattr(self.figure, "doe_hover", None) or getattr(self.figure, "doe_bars", None):
            self._hover_cids = [self.mpl_connect("motion_notify_event", self._on_motion),
                                self.mpl_connect("figure_leave_event", self._on_leave)]
        self.draw_idle()

    # --- hover read-out (contour): values come from the grid the chart was drawn from ---
    def hover_at(self, x: float, y: float) -> float | None:
        """Show the read-out for the data point (``x``, ``y``) and return the predicted value there
        (None, and the read-out hidden, outside the grid). Used by the mouse handler and by tests."""
        spec = getattr(self.figure, "doe_hover", None)
        if not spec:
            return None
        value = grid_value(spec["X"], spec["Y"], spec["Z"], x, y)
        marker, note, ax = spec["marker"], spec["note"], spec["ax"]
        if value is None:
            changed = marker.get_visible() or note.get_visible()
            marker.set_visible(False)
            note.set_visible(False)
        else:
            marker.set_data([x], [y])
            marker.set_visible(True)
            lo, hi = ax.get_xlim()
            right = x > (lo + hi) / 2   # the note opens towards the middle, never off the axes
            note.xy = (x, y)
            note.set_position((-10 if right else 10, 10))
            note.set_horizontalalignment("right" if right else "left")
            note.set_text(HOVER_NOTE.format(spec["xlabel"], f"{x:.4g}", spec["ylabel"], f"{y:.4g}",
                                            HOVER_PREDICTION.format(f"{value:.4g}")))
            note.set_visible(True)
            changed = True
        if changed:
            self.draw_idle()
        return value

    def bar_tip_at(self, x: float, y: float) -> str:
        """Hover text of the bar row under the data point (``x``, ``y``) of a Pareto chart: the full term
        name, |t| and p (the tick shows a shortened name); empty outside the bars."""
        spec = getattr(self.figure, "doe_bars", None)
        if not spec or x is None or y is None or not np.isfinite(x) or not np.isfinite(y):
            return ""
        for rect, tip in zip(spec["rects"], spec["tips"]):
            if rect.get_y() <= y <= rect.get_y() + rect.get_height() and x >= 0:
                return tip
        return ""

    def _on_motion(self, event) -> None:
        bars = getattr(self.figure, "doe_bars", None)
        if bars:
            inside = event.inaxes is bars["ax"] and event.xdata is not None
            tip = self.bar_tip_at(event.xdata, event.ydata) if inside else ""
            if tip != self.toolTip():
                self.setToolTip(tip)
            if tip:
                from PySide6.QtCore import QPoint
                from PySide6.QtWidgets import QToolTip
                QToolTip.showText(self.mapToGlobal(QPoint(int(event.x), int(self.height() - event.y))), tip, self)
            else:
                from PySide6.QtWidgets import QToolTip
                QToolTip.hideText()
            return
        spec = getattr(self.figure, "doe_hover", None)
        if spec and event.inaxes is spec["ax"] and event.xdata is not None:
            self.hover_at(event.xdata, event.ydata)
        elif spec:
            self.hover_at(np.nan, np.nan)

    def _on_leave(self, event) -> None:
        if getattr(self.figure, "doe_bars", None):
            self.setToolTip("")
            return
        self.hover_at(np.nan, np.nan)

    def restyle(self, stale_only: bool = False) -> None:
        """Redraw the last chart in the current theme (after a theme switch). ``stale_only``:
        skip a chart a page already redrew in the current theme (QA4 D2: drawn twice)."""
        if self._last is None:
            return
        if stale_only and getattr(self.figure, "doe_theme", None) == theme.current():
            return
        func, args, kwargs = self._last
        if func == "placeholder":
            self.placeholder(*args)
        else:
            self.plot(func, *args, **kwargs)

    def paintEvent(self, event) -> None:
        """The Agg buffer is the figure size truncated to whole px (505.99 -> 505), so it can be a px
        narrower or lower than the widget; the canvas does not repaint its own background, so that edge
        kept the pixels of an earlier layout (a stale 1 px sliver, QA5). Paint it in the figure colour."""
        super().paintEvent(event)
        if not hasattr(self, "renderer"):
            return
        from PySide6.QtCore import QRect
        from PySide6.QtGui import QColor, QPainter

        buf = self.buffer_rgba()
        dpr = self.device_pixel_ratio
        w, h = round(buf.shape[1] / dpr), round(buf.shape[0] / dpr)
        if w >= self.width() and h >= self.height():
            return
        painter = QPainter(self)
        try:
            colour = QColor.fromRgbF(*self.figure.get_facecolor())
            painter.fillRect(QRect(w, 0, self.width() - w, self.height()), colour)
            painter.fillRect(QRect(0, h, self.width(), self.height() - h), colour)
        finally:
            painter.end()

    def resizeEvent(self, event) -> None:
        """Re-draw when the width crosses ``NARROW_PX`` (legends change their column count) or
        moves to another ``WIDTH_STEP`` band (titles and tick labels are shortened to the width)."""
        before = (_narrow(self.figure), self._width_step)
        super().resizeEvent(event)
        self._width_step = _width_step(self.figure)
        if (_narrow(self.figure), self._width_step) != before and self._last is not None                 and self._last[0] != "placeholder":
            if _held is not None:
                _held.append(self)   # re-fitted once at the end of hold_refits
            else:
                self.restyle()


LABEL_CHARS = 48   # longest name shown in a chart title or axis label (QA2 D7: 65-character names)
TICK_CHARS = 22    # longest tick label (a term or response name)
ROTATED_TICK_CHARS = 20   # longest rotated tick label (a crowded coefficient chart)
REF_TICK = " (ref)"   # tick marker of a reference-level bar (the table writes "(referans)")
NARROW_PX = 520    # a figure narrower than this puts its legend in 2 columns
WIDTH_STEP = 120   # px: titles are re-fitted when the width changes by about this much


def short(text, limit: int = LABEL_CHARS) -> str:
    """``text`` shortened in the middle ('Sıcaklık İç Ortam…ığüşöç İlı'): start and end stay, so
    two long names that share a beginning remain distinguishable. Full names are in the
    tables and tooltips around the chart."""
    text = str(text)
    if len(text) <= limit:
        return text
    head = (limit - 1) * 3 // 5
    return text[:head].rstrip() + "…" + text[len(text) - (limit - 1 - head):].lstrip()


def _narrow(fig: Figure) -> bool:
    return fig.get_figwidth() * fig.dpi < NARROW_PX


def _width_step(fig: Figure) -> int:
    return int(fig.get_figwidth() * 100 // WIDTH_STEP)


def _chars(fig: Figure, pt: float = 6.8) -> int:
    """About how many characters of a bold 10 pt title fit across the figure (in inches, so the
    same at 2x HiDPI): titles stay on one line instead of wrapping into the axes' height."""
    return max(20, int(fig.get_figwidth() * 72 / pt) - 2)


def _title(ax, fig: Figure, template: str, label: str, keep: str = "") -> None:
    """``template`` with ``{}`` replaced by ``label``, shortened (middle) so it fits one line:
    first by a character estimate, then by the measured width (a wrapped title took the axes'
    height in a low pane, QA3 D6).

    ``keep`` is a suffix that is never shortened (a statistic such as '(R2 = 0.998, N = 17)'):
    only the text before it is middle-shortened, as one string, so a narrow chart keeps the
    start of the chart name, the end of the label and the whole statistic. Before, the last
    resort elided the whole title and cut through the statistic ('R……= 0.998')."""
    if keep:
        _title_keep(ax, fig, template.format(short(label)), keep)
        return
    n = max(10, _chars(fig) - (len(template) - 2))
    ax.set_title(template.format(short(label, n)))
    try:
        renderer = fig.canvas.get_renderer()
    except AttributeError:
        return
    room = _title_room(fig)
    while n > 5 and ax.title.get_window_extent(renderer).width > room:
        n -= 3
        ax.set_title(template.format(short(label, n)))
    text = ax.get_title()
    k = len(text)
    while k > 12 and ax.title.get_window_extent(renderer).width > room:   # the fixed part is too long
        k -= 3
        ax.set_title(short(text, k))


def _title_room(fig: Figure) -> float:
    """Width a title may take: centred over the axes, which the y label shifts right."""
    return 0.8 * fig.get_figwidth() * fig.dpi


def _title_keep(ax, fig: Figure, lead: str, keep: str) -> None:
    """``lead + keep`` on one line; only ``lead`` is shortened (see ``_title``)."""
    n = max(12, _chars(fig) - len(keep))   # the character estimate, then the measured width
    ax.set_title(short(lead, n) + keep)
    try:
        renderer = fig.canvas.get_renderer()
    except AttributeError:
        return
    room = _title_room(fig)
    if ax.title.get_window_extent(renderer).width > room:
        n = min(n, len(lead))
        while n > 3 and ax.title.get_window_extent(renderer).width > room:
            n -= 1
            ax.set_title(short(lead, n) + keep)
        text = ax.get_title()
        k = len(text)
        while k > 12 and ax.title.get_window_extent(renderer).width > room:   # not even the statistic fits
            k -= 3
            ax.set_title(short(text, k))
    else:   # the estimate was too cautious: give the lead back what fits
        while n < len(lead):
            ax.set_title(short(lead, n + 1) + keep)
            if ax.title.get_window_extent(renderer).width > room:
                ax.set_title(short(lead, n) + keep)
                break
            n += 1


def _fitting_ylabel(ax, text: str) -> None:
    """A y label that breaks between words, at draw time, where it would run past the figure.

    The label is centred on the axes, not on the figure: in a low pane whose bottom goes to rotated
    tick labels the axes is about 45 px high and sits near the top, so even a short label reached
    past the figure's top edge (matplotlib 3.11 measures the same 9 pt text about 6 % longer than
    3.10, which turned a 2 px margin into a 2.5 px overflow). ``wrap=True`` lets matplotlib break it
    against the figure box in the label's own direction, measured on every draw (a pane made lower
    later is covered too), and constrained layout sees the wrapped size. A label that fits is drawn
    exactly as before. Rejected: shortening the text (it loses words) and centring it on the figure
    (it no longer lines up with the axes in a normal pane)."""
    ax.set_ylabel(text, wrap=True)


def term_tick(term: str, abbreviations: dict | None = None, limit: int = 0) -> str:
    """Tick text of a model term: factors by their unique abbreviation (as the model editor shows
    them, ``model_editor.term_abbreviations``), each factor shortened on its own when the term is
    still longer than ``limit``, so the '*' of an interaction is never cut away (QA3)."""
    abbreviations = abbreviations or {}
    parts = []
    for token in str(term).split("*"):
        base, sep, power = token.partition("^")
        base = base.strip()
        parts.append((abbreviations.get(base, base), sep + power.strip() if sep else ""))
    text = "*".join(b + p for b, p in parts)
    if limit and len(text) > limit:
        # shorten the longest factor first, so a short one ('Time') stays whole
        budget = [len(b) for b, _ in parts]
        over = len(text) - limit
        while over > 0 and max(budget) > 4:
            budget[budget.index(max(budget))] -= 1
            over -= 1
        text = "*".join(short(b, n) + p for (b, p), n in zip(parts, budget))
    return text


SOF_FLOOR, SOF_CEIL = -0.2, 1.0   # the summary-of-fit axis: a bar is clipped to it, its label never is
NO_VALUE = "–"                    # what an undefined statistic (NaN / None) reads as; it draws no bar


def _sof_bar(v) -> tuple[float | None, str]:
    """(bar height, label) of one summary-of-fit value. The label always prints the true value; a
    bar clipped to the axis gets a marker (down / up triangle) and an undefined value (None, NaN,
    inf) has no bar (height None) and reads NO_VALUE, never 0.00."""
    if v is None or not np.isfinite(v):
        return None, NO_VALUE
    v = float(v)
    mark = "▼" if v < SOF_FLOOR else "▲" if v > SOF_CEIL else ""
    return min(max(v, SOF_FLOOR), SOF_CEIL), f"{v:.2f}{mark}"


def summary_of_fit(fig: Figure, fits: dict) -> None:
    """Summary-of-fit plot, 4 bars: R2, Q2, model validity, reproducibility. A bar is clipped to
    [SOF_FLOOR, SOF_CEIL] but its label is the true value (clipped bars end in a triangle); an
    undefined value (NaN, e.g. a constant response) draws no bar and its label is NO_VALUE."""
    from matplotlib.patches import Patch

    st = _st(fig)
    ax = fig.add_subplot(111)
    names = list(fits)
    keys = [("R2", "R2", "R2"), ("Q2", "Q2", "Q2"), ("model_validity", "validity", tr("Model geçerliliği")),
            ("reproducibility", "repro", tr("Tekrarlanabilirlik"))]
    width = 0.8 / len(keys)
    x = np.arange(len(names))
    any_negative = False
    for k, (key, col, label) in enumerate(keys):
        bars = [_sof_bar(fits[n].model.summary.get(key)) for n in names]
        any_negative = any_negative or any(h is not None and h < 0 for h, _ in bars)
        xs = x + (k - 1.5) * width
        drawn = [(xv, h) for xv, (h, _) in zip(xs, bars) if h is not None]
        if drawn:
            ax.bar([d[0] for d in drawn], [d[1] for d in drawn], width * 0.92, color=st["sof"][col])
        for xv, (h, text) in zip(xs, bars):
            if h is None:   # no bar, but its slot counts for the x range so the dash stays inside the axes
                ax.update_datalim([(xv - width * 0.46, 0), (xv + width * 0.46, 0)])
            ax.text(xv, max(h or 0.0, 0) + 0.015, text, ha="center", va="bottom", fontsize=7, color=st["fg"])
    ax.autoscale_view(scaley=False)
    ax.set_xticks(x, [short(n, TICK_CHARS) for n in names])
    ax.set_ylim(SOF_FLOOR if any_negative else 0, 1.12)
    ax.axhline(0, color=st["axis"], lw=0.8)
    _title(ax, fig, "{}", tr("Uyum özeti (Summary of fit)"))
    # outside the axes, below the tick labels: constrained layout makes room, so the legend never
    # covers the response names (QA2 D6); 2 columns in a narrow pane. Patches, not the bars: a
    # series with no drawn bar (all undefined) still has its entry.
    handles = [Patch(facecolor=st["sof"][col], label=label) for _, col, label in keys]
    fig.legend(handles=handles, loc="outside lower center", ncol=2 if _narrow(fig) else 4, fontsize=8, frameon=False)


def _significant(c: dict) -> bool:
    """A coefficient is drawn significant when its 95 % CI excludes 0 (equivalent to p < 0.05) and its
    p is defined: an undefined p (a constant response) is never significant, whatever rounding
    noise does to the CI."""
    if not np.isfinite(c["ci_low"]) or np.isnan(c.get("p") if c.get("p") is not None else 0.0):
        return False
    return c["ci_low"] > 0 or c["ci_high"] < 0


def coefficient_plot(fig: Figure, fr, label: str, abbreviations: dict | None = None) -> None:
    """Scaled and centred (coded-unit) coefficients with 95 % CIs, constant left out. Terms are
    written with ``abbreviations`` (factor name -> unique abbreviation), as in the model editor.
    The reference level of a qualitative factor with k > 2 levels is a bar like the others, in the
    table's order (``engine.coefficient_entries``), its tick marked "(ref)"."""
    from doe_gui.engine import coefficient_entries

    st = _st(fig)
    ax = fig.add_subplot(111)
    rows = [c for c in coefficient_entries(fr.model) if c["term"] != "1"]
    if not rows:
        ax.axis("off")
        ax.text(0.5, 0.5, tr("Modelde yalnızca sabit terim var"), ha="center", va="center", color=st["fg"])
        return
    names = [c["term"] for c in rows]
    vals = np.array([c["coef"] for c in rows])
    err = np.array([max(c["ci_high"] - c["coef"], 0.0) if np.isfinite(c["ci_high"]) else 0.0 for c in rows])
    colors = [st["point"] if _significant(c) else st["insignificant"] for c in rows]
    x = np.arange(len(rows))
    ax.bar(x, vals, color=colors, yerr=err, capsize=3, error_kw={"elinewidth": 1, "ecolor": st["fg"]})
    ax.axhline(0, color=st["axis"], lw=0.8)
    refs = [bool(c.get("reference")) for c in rows]

    def ticks_at(limit: int) -> list[str]:
        # the marker is added after shortening, so it is never cut away
        return [term_tick(n, abbreviations, max(limit - len(REF_TICK), 4) if ref else limit) + (REF_TICK if ref else "")
                for n, ref in zip(names, refs)]

    ticks = ticks_at(TICK_CHARS)
    crowded = len(rows) > 6 or sum(len(n) for n in ticks) > 45
    if crowded:   # rotated labels take height from the axes: shorter still (QA3 D6)
        ticks = ticks_at(ROTATED_TICK_CHARS)
    names = ticks
    ax.set_xticks(x, names, rotation=40 if crowded else 0, ha="right" if crowded else "center",
                  rotation_mode="anchor")
    _fitting_ylabel(ax, tr("Ölçekli katsayı"))  # short, and wrapped where even that is too tall
    _title(ax, fig, tr("Katsayılar: {} (%95 GA)"), label)   # GA = güven aralığı, as in the report


LABEL_POINTS_MAX = 50   # points labelled with their run number; more are drawn unlabelled (QA4 D2:
                         # 2000 text labels took 5 s per chart and are unreadable anyway; our choice)


def _point_size(n: int) -> float:
    return 28 if n <= LABEL_POINTS_MAX else 10


def _label_points(ax, st: dict, runs, xs, ys) -> None:
    if len(xs) > LABEL_POINTS_MAX:
        return
    for r, xv, yv in zip(runs, xs, ys):
        ax.annotate(str(r), (xv, yv), textcoords="offset points", xytext=(4, 3), fontsize=7, color=st["muted"])


def observed_vs_predicted(fig: Figure, fr, label: str) -> None:
    st = _st(fig)
    ax = fig.add_subplot(111)
    obs, pred = np.asarray(fr.observed), np.asarray(fr.predicted)
    ax.scatter(pred, obs, color=st["point"], s=_point_size(len(obs)), zorder=3)
    _label_points(ax, st, fr.run_order, pred, obs)
    lo, hi = float(min(obs.min(), pred.min())), float(max(obs.max(), pred.max()))
    pad = 0.05 * (hi - lo or 1.0)
    ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], color=st["ref"], lw=1, label="y = x")
    ax.set_xlabel(tr("Tahmin edilen"))
    ax.set_ylabel(tr("Gözlenen"))
    s = fr.model.summary
    r2 = s["R2"]
    r2_text = f"{r2:.3f}" if r2 is not None and np.isfinite(r2) else NO_VALUE   # undefined for a constant response
    _title(ax, fig, tr("Gözlenen - tahmin: {}"), label, keep=f"  (R2 = {r2_text}, N = {s['n']})")
    ax.legend(loc="upper left", fontsize=8)


def residual_normal_plot(fig: Figure, fr, label: str) -> None:
    """Standardised residuals (resid / s_res) against normal quantiles (Blom)."""
    st = _st(fig)
    ax = fig.add_subplot(111)
    if is_constant(fr.observed):
        # the residuals of a constant response are rounding noise (~1e-16): no points, a note
        ax.axis("off")
        ax.text(0.5, 0.5, tr("Yanıt sabit: artıklar yalnızca yuvarlama gürültüsü, grafik çizilmedi"),
                ha="center", va="center", color=st["fg"], wrap=True)
        _title(ax, fig, tr("Artıkların normal olasılık grafiği: {}"), label)
        return
    res = np.asarray(fr.model.residuals, dtype=float)
    s = fr.model.s_residual
    std = res / s if np.isfinite(s) and s > 0 else res
    order = np.argsort(std)
    q = normal_quantiles(len(std))
    ax.scatter(std[order], q, color=st["point"], s=_point_size(len(std)), zorder=3)
    _label_points(ax, st, np.asarray(fr.run_order)[order], std[order], q)
    lim = max(3.0, float(np.abs(std).max()) * 1.1) if len(std) else 3.0
    ax.plot([-lim, lim], [-lim, lim], color=st["ref"], lw=1)
    for v in (-4, 4):
        ax.axvline(v, color=st["muted"], lw=0.6, ls="--")
    ax.set_xlabel(tr("Standartlaştırılmış artık"))
    # short on purpose: the long 'Normal dağılım yüzdeliği (z)' was clipped in a low chart pane
    _fitting_ylabel(ax, NPP_YLABEL)
    _title(ax, fig, tr("Artıkların normal olasılık grafiği: {}"), label)


NPP_YLABEL = tr("Normal yüzdelik (z)")
INFEASIBLE_HATCH = "//"


def _shade_infeasible(ax, st: dict, X, Y, V):
    """Hatch the part of the plot where the constraint violation ``V`` is > 0 and draw its edge
    (the level-0 line of the continuous field, straight for a linear constraint). Returns the
    legend patch, or None when ``V`` is None or nothing is outside (the plot is unchanged)."""
    if V is None:
        return None
    V = np.asarray(V, dtype=float)
    if not np.any(V > 0):
        return None
    from matplotlib.colors import to_rgba
    from matplotlib.patches import Patch

    fill = to_rgba(st["infeasible"], st["infeasible_alpha"])
    shade = ax.contourf(X, Y, V, levels=[0.0, max(float(V.max()), 1e-12)], colors=[fill],
                        hatches=[INFEASIBLE_HATCH], zorder=2)
    shade.set_edgecolor(st["infeasible_edge"])   # the hatch takes the edge colour
    shade.set_linewidth(0.0)
    if np.any(V <= 0):
        ax.contour(X, Y, V, levels=[0.0], colors=[st["infeasible_edge"]], linewidths=1.4, zorder=3)
    return Patch(facecolor=fill, edgecolor=st["infeasible_edge"], hatch=INFEASIBLE_HATCH, label=INFEASIBLE_LABEL)
SWEET_COLORS = theme.CHARTS["print"]["sweet"]  # none / some / all goals met (report colours)


def sweet_spot(fig: Figure, X, Y, classes, n_goals: int, xlabel: str, ylabel: str, title: str,
               point=None, infeasible=None) -> None:
    """Sweet-spot map: regions coloured by how many response goals are met;
    ``infeasible`` (``engine.infeasible_field``) hatches the part outside the constraints."""
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch

    st = _st(fig)
    colors = st["sweet"]
    ax = fig.add_subplot(111)
    ax.pcolormesh(X, Y, classes, cmap=ListedColormap(colors), vmin=-0.5, vmax=2.5, shading="auto")
    labels = [tr("Hiçbir hedef karşılanmıyor"),
              (tr("Bazı hedefler karşılanıyor ({0} / {n_goals})").format('1' if n_goals == 2 else f'1-{n_goals - 1}', n_goals=n_goals)
               if n_goals > 1 else None),
              tr("Tüm hedefler karşılanıyor ({n_goals} / {n_goals}): sweet spot").format(n_goals=n_goals)]
    handles = [Patch(facecolor=c, edgecolor=st["edge"], label=lab) for c, lab in zip(colors, labels) if lab]
    shade = _shade_infeasible(ax, st, X, Y, infeasible)
    if shade is not None:
        handles.append(shade)
    if point is not None:
        (h,) = ax.plot([point[0]], [point[1]], marker="*", color=st["star"], markersize=14, linestyle="none",
                       markeredgecolor=st["marker_edge"], label=tr("Optimum"))
        handles.append(h)
    # outside the axes, below: constrained layout makes room for it (no overlap with the x label)
    legend = fig.legend(handles=handles, loc="outside lower center", ncol=2, fontsize=8, frameon=False)
    try:   # two columns wider than the figure: one column, so no entry is cut at the edge (QA3 N1)
        too_wide = legend.get_window_extent(fig.canvas.get_renderer()).width > fig.get_figwidth() * fig.dpi - 4
    except AttributeError:
        too_wide = False
    if too_wide:
        legend.remove()
        fig.legend(handles=handles, loc="outside lower center", ncol=1, fontsize=8, frameon=False)
    ax.grid(False)
    ax.set_xlabel(short(xlabel))
    ax.set_ylabel(short(ylabel))
    _title(ax, fig, "{}", title)


def figure_png(func, *args, width: float = 6.4, height: float = 4.0, dpi: int = 110, **kwargs) -> bytes:
    """Render one of the chart functions above to PNG bytes (report). Agg canvas, no Qt."""
    import io

    from matplotlib.backends.backend_agg import FigureCanvasAgg

    fig = Figure(figsize=(width, height), dpi=dpi, layout="constrained")
    fig.doe_theme = "print"  # the report is a printed document: white paper (theme.CHARTS["print"])
    FigureCanvasAgg(fig)
    func(fig, *args, **kwargs)
    _finish(fig)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor=theme.CHARTS["print"]["bg"])
    return buf.getvalue()


def contour(fig: Figure, X, Y, Z, xlabel: str, ylabel: str, title: str, optimum=None,
            infeasible=None) -> None:
    """Predicted-response contours; ``infeasible`` (``engine.infeasible_field``) hatches the
    part outside the constraints (None: drawn exactly as without constraints)."""
    st = _st(fig)
    ax = fig.add_subplot(111)
    cs = ax.contourf(X, Y, Z, levels=14, cmap=st["cmap"])
    lines = ax.contour(X, Y, Z, levels=7, colors=st["contour_line"], linewidths=0.6)
    ax.clabel(lines, inline=True, fontsize=7, fmt="%.3g")
    fig.colorbar(cs, ax=ax, shrink=0.9)
    shade = _shade_infeasible(ax, st, X, Y, infeasible)
    if optimum is not None:
        ax.plot([optimum[0]], [optimum[1]], marker="*", color=st["star"], markersize=14,
                markeredgecolor=st["marker_edge"], label=tr("Optimum"))
    if shade is not None:
        # below the axes (like the sweet-spot legend): inside, it would cover the region it explains
        handles = ax.get_legend_handles_labels()[0] + [shade]
        fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), fontsize=8, frameon=False)
    elif optimum is not None:
        # below the axes too: inside, the legend box can sit on the optimum star it explains
        fig.legend(handles=ax.get_legend_handles_labels()[0], loc="outside lower center", ncol=1, fontsize=8,
                   frameon=False)
    ax.grid(False)
    ax.set_xlabel(short(xlabel))
    ax.set_ylabel(short(ylabel))
    _title(ax, fig, "{}", title)
    _add_hover(fig, ax, st, X, Y, Z, xlabel, ylabel)


HOVER_NOTE = "{} = {}\n{} = {}\n{}"
HOVER_LABEL_CHARS = 14   # factor names in the hover note are cut to this


def grid_value(X, Y, Z, x: float, y: float) -> float | None:
    """The grid's value at the data point (``x``, ``y``): bilinear between the four grid nodes
    around it, so at a node it is exactly that node's ``Z`` (None outside the grid or for NaN).
    ``X``/``Y`` are the meshgrid arrays ``engine.contour_grid`` returns (X varies along the
    columns, Y along the rows); nothing is evaluated - it reads the data the chart was drawn from."""
    if x is None or y is None or not (np.isfinite(x) and np.isfinite(y)):
        return None
    xs, ys = np.asarray(X, dtype=float)[0], np.asarray(Y, dtype=float)[:, 0]
    Z = np.asarray(Z, dtype=float)
    if xs[0] > xs[-1]:
        xs, Z = xs[::-1], Z[:, ::-1]
    if ys[0] > ys[-1]:
        ys, Z = ys[::-1], Z[::-1, :]
    if not (xs[0] <= x <= xs[-1] and ys[0] <= y <= ys[-1]):
        return None
    j = int(min(max(np.searchsorted(xs, x, side="right") - 1, 0), len(xs) - 2))
    i = int(min(max(np.searchsorted(ys, y, side="right") - 1, 0), len(ys) - 2))
    tx = (x - xs[j]) / (xs[j + 1] - xs[j])
    ty = (y - ys[i]) / (ys[i + 1] - ys[i])
    top = Z[i, j] * (1 - tx) + Z[i, j + 1] * tx
    bottom = Z[i + 1, j] * (1 - tx) + Z[i + 1, j + 1] * tx
    value = float(top * (1 - ty) + bottom * ty)
    return value if np.isfinite(value) else None


def _add_hover(fig: Figure, ax, st: dict, X, Y, Z, xlabel: str, ylabel: str) -> None:
    """Hidden marker and note of the contour's hover read-out; ``ChartCanvas`` moves them with the
    mouse (``hover_at``). Nothing is drawn until the cursor is over the plot."""
    (marker,) = ax.plot([], [], "o", ms=7, mfc=st["marker_edge"], mec=st["hover_edge"], mew=1.5, zorder=6,
                        visible=False, label="_hover")
    note = ax.annotate("", xy=(0, 0), xytext=(10, 10), textcoords="offset points", fontsize=8, color=st["fg"],
                       zorder=7, visible=False, bbox={"boxstyle": "round,pad=0.35", "fc": st["bg"], "ec": st["axis"]},
                       annotation_clip=False)
    fig.doe_hover = {"ax": ax, "X": X, "Y": Y, "Z": Z, "marker": marker, "note": note,
                     "xlabel": short(xlabel, HOVER_LABEL_CHARS), "ylabel": short(ylabel, HOVER_LABEL_CHARS)}


DESIRABILITY_YLABEL = tr("Arzu edilirlik (d)")
SURFACE_VIEW = (26, -128)   # elevation and azimuth of a new 3D chart (degrees)
SURFACE_LEVELS = 8          # iso-lines projected on the floor of the 3D chart


def surface(fig: Figure, X, Y, Z, xlabel: str, ylabel: str, zlabel: str, title: str) -> None:
    """Response surface in 3D (``engine.contour_grid`` data, rotatable with the mouse): the
    surface in the theme's colour map, its iso-lines projected on the floor. A re-plot keeps the
    view the user turned it to (``ChartCanvas`` passes it as ``fig.doe_view``)."""
    st = _st(fig)
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(X, Y, Z, cmap=st["cmap"], rstride=1, cstride=1, linewidth=0.2, antialiased=False,
                    edgecolor=to_rgba(st["surface_edge"], st["surface_edge_alpha"]))
    zmin, zmax = float(np.nanmin(Z)), float(np.nanmax(Z))
    if zmax > zmin:
        ax.contour(X, Y, Z, zdir="z", offset=zmin, cmap=st["cmap"], levels=SURFACE_LEVELS, linewidths=0.8)
    ax.set_xlabel(short(xlabel, TICK_CHARS), fontsize=8, labelpad=-2)
    ax.set_ylabel(short(ylabel, TICK_CHARS), fontsize=8, labelpad=-2)
    ax.set_zlabel(short(zlabel, TICK_CHARS), fontsize=8, labelpad=-2)
    ax.tick_params(labelsize=7, pad=-2)
    ax.grid(True)
    elev, azim = getattr(fig, "doe_view", None) or SURFACE_VIEW
    ax.view_init(elev=elev, azim=azim)
    ax.set_box_aspect((1, 1, 0.75), zoom=0.95)
    _title(ax, fig, "{}", title)


PARETO_TICK_CHARS = 16   # term names on the horizontal bars (they have the room a rotated tick lacks)
PARETO_LABEL_W = 0.11   # width of a value label as a share of the axis range (our estimate, for the critical-line check)
PARETO_MAX = 15   # bars drawn; the smaller effects are summarised in one line (our choice)


def pareto(fig: Figure, rows, t_crit: float, label: str, abbreviations: dict | None = None) -> None:
    """Pareto chart of the standardised effects: horizontal bars of |t| (``engine.pareto_rows``
    rows ``[term, |t|, p]``, largest first) and the critical t as a dashed line. Bars that reach
    the line are in the accent colour. A term whose |t| is undefined (NaN) gets no bar."""
    st = _st(fig)
    ax = fig.add_subplot(111)
    shown = list(rows)[:PARETO_MAX]
    vals = np.array([r[1] if np.isfinite(r[1]) else 0.0 for r in shown], dtype=float)
    crit = float(t_crit) if t_crit is not None and np.isfinite(t_crit) else None
    colors = [st["point"] if crit is not None and v >= crit else st["insignificant"] for v in vals]
    pos = np.arange(len(shown))
    bars = ax.barh(pos, vals, color=colors, height=0.62, zorder=3)
    top = max(float(vals.max()) if len(vals) else 0.0, crit or 0.0, 1e-9)
    gap, label_w = top * 0.015, top * PARETO_LABEL_W
    for y, r, v in zip(pos, shown, vals):
        x = v + gap
        if crit is not None and x < crit < x + label_w:
            x = crit + gap   # a value label never sits on the critical line: it moves just right of it
        ax.text(x, y, f"{v:.2f}" if np.isfinite(r[1]) else "-", va="center", fontsize=7, color=st["fg"], zorder=5)
    fig.doe_bars = {"ax": ax, "rects": list(bars.patches),
                    "tips": [PARETO_BAR_TIP.format(r[0], f"{r[1]:.2f}" if np.isfinite(r[1]) else "-",
                                                   f"{r[2]:.4f}" if r[2] is not None and np.isfinite(r[2]) else "-")
                             for r in shown]}
    ax.set_yticks(pos, [term_tick(r[0], abbreviations, PARETO_TICK_CHARS) for r in shown], fontsize=7.5)
    ax.invert_yaxis()   # the largest effect on top
    ax.set_xlim(0, top * 1.18)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    if crit is not None:
        line = ax.axvline(crit, color=st["ref"], ls="--", lw=1.4, zorder=4, label=PARETO_CRIT_LABEL.format(f"{crit:.2f}"))
        ax.legend(handles=[line], loc="lower right", fontsize=8)
    else:
        ax.text(0.98, 0.04, PARETO_NO_CRIT, transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=st["muted"])
    more = f"  ({PARETO_MORE.format(len(rows) - PARETO_MAX)})" if len(rows) > PARETO_MAX else ""
    ax.set_xlabel(PARETO_XLABEL + more)
    _title(ax, fig, tr("Pareto: {}"), label)


def desirability(fig: Figure, y, d, label: str, goal: str) -> None:
    """One response's desirability curve (``engine.desirability_curve``: the optimizer's own
    per-response value, 1 = fully satisfied, 0 at a limit, negative in the linear tail beyond it).
    ``goal`` is ``maximize`` / ``minimize`` / ``target``. d = 0 (a limit) and d = 1 are horizontal
    reference lines for every goal; a ``target`` goal also marks the target itself (where d peaks)
    with a vertical dotted line."""
    st = _st(fig)
    ax = fig.add_subplot(111)
    y, d = np.asarray(y, dtype=float), np.asarray(d, dtype=float)
    ax.plot(y, d, color=st["point"], lw=2.0, zorder=3)
    ax.axhline(0.0, color=st["ref"], ls="--", lw=1.0, zorder=2)
    ax.axhline(1.0, color=st["muted"], ls=":", lw=1.0, zorder=2)
    if goal == "target" and y.size:
        ax.axvline(float(y[int(np.argmax(d))]), color=st["muted"], ls=":", lw=1.0, zorder=2)
    ax.set_xlabel(short(label))
    ax.set_ylabel(DESIRABILITY_YLABEL)
    ax.set_ylim(min(-0.25, float(d.min()) - 0.05), 1.1)
    _title(ax, fig, tr("Arzu edilirlik: {}"), label)


DESIGN_AXES = {"xy": (0, 1), "xz": (0, 2), "yz": (1, 2)}
DESIGN_LIMIT = 1.25   # coded axis half-range when every point lies inside the cube (alpha above it widens it)


def design_space(fig: Figure, pts, kinds, labels, view: str = "3d") -> None:
    """The design's coded points coloured by run type (``kinds``: one key of ``texts.RUN_TYPES`` per
    row). ``view`` is ``"3d"`` (rotatable, the first three factors) or a plane ``"xy"`` / ``"xz"`` /
    ``"yz"`` of the first three factors; fewer than 3 factors always draw the x-y plane."""
    st = _st(fig)
    pts = np.asarray(pts, dtype=float).reshape(len(pts), -1)
    k = pts.shape[1]
    if k < 3 or view not in ("3d", *DESIGN_AXES):
        view = "xy"
    labels = list(labels) + [""] * (3 - len(labels))
    lim = max(DESIGN_LIMIT, float(np.nanmax(np.abs(pts))) * 1.05 if pts.size else 0.0)
    order = list(dict.fromkeys(kinds))
    ax = fig.add_subplot(111, projection="3d" if view == "3d" else None)
    cols = (0, 1, 2) if view == "3d" else DESIGN_AXES[view]
    for i, kind in enumerate(order):
        sel = np.array([x == kind for x in kinds])
        colour = st["series"][i % len(st["series"])]
        data = [pts[sel, c] if c < k else np.zeros(int(sel.sum())) for c in cols]
        extra = {"depthshade": False} if view == "3d" else {}
        ax.scatter(*data, s=34, color=colour, edgecolor=st["marker_edge"], linewidths=0.6,
                   label=RUN_TYPES.get(kind, str(kind)), **extra)
    setters = ("set_xlabel", "set_ylabel", "set_zlabel")
    for j, c in enumerate(cols):
        getattr(ax, setters[j])(short(labels[c], TICK_CHARS), **({"fontsize": 8, "labelpad": -2} if view == "3d" else {}))
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    if view == "3d":
        ax.set_zlim(-lim, lim)
        ax.tick_params(labelsize=7, pad=-2)
        elev, azim = getattr(fig, "doe_view", None) or SURFACE_VIEW
        ax.view_init(elev=elev, azim=azim)
        ax.set_box_aspect((1, 1, 1), zoom=0.85)
    ax.grid(True)
    ax.legend(loc="upper right", fontsize=7.5, ncols=1 if _narrow(fig) else 2)
    _title(ax, fig, "{}", tr("Tasarım uzayı (kodlanmış)"))
