# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Turkish project report as HTML or PDF ("Rapor oluştur").

The report repeats what the pages show, from the same objects: project inputs,
``FitResult`` models (summary, coefficients, ANOVA), the optimiser result and
charts drawn by ``doe_gui.charts`` (PNG, embedded). Nothing is computed here
except presentation (formatting, the "iyi / zayıf" verdict against the usual
guideline values).

Security: every piece of project text (names, units, notes, levels, engine
messages) goes through ``html.escape`` before it enters the HTML; the static
markup is ours. The PDF is the same HTML laid out by ``QTextDocument`` and
printed with ``QPdfWriter`` (QtGui only: no print-support plugin, fonts are
embedded by Qt).
"""

from __future__ import annotations

import base64
import os
from datetime import datetime
from html import escape
from pathlib import Path

from doe import progress
from doe_gui import APP_NAME, __version__, theme
from doe_gui.about import ABOUT, credit_line
from doe_gui.project import ProjectError, factor_levels, term_abbreviations
from doe_gui.i18n import tr

ANOVA_ROWS = [("total_corrected", tr("Toplam (düzeltilmiş)")), ("regression", tr("Regresyon")), ("residual", tr("Artık")),
              ("lack_of_fit", tr("Uyum eksikliği")), ("pure_error", tr("Saf hata (tekrarlar)"))]
# Worksheet rows in the report (our choice, QA4 D3): QTextDocument lays out and prints a table at
# about 0.4 ms per cell, superlinear across page breaks (2000 rows x 11 columns took 17 s in the UI
# thread). The report is a summary; the full table is the project file or the Excel/CSV export.
REPORT_ROWS = 100
# usual guideline values (also in the tooltips): value >= limit is "iyi"
GUIDE = {"R2": 0.5, "Q2": 0.5, "model_validity": 0.25, "reproducibility": 0.5}

CSS = theme.report_css()   # colours: theme.REPORT (white paper, checked in tests/test_gui_theme.py)


def _fmt(v, digits: int = 4) -> str:
    from doe_gui.pages.base import fmt

    return fmt(v, digits)


def _cell(v, digits: int = 4) -> str:
    if isinstance(v, str):
        return f"<td>{escape(v)}</td>"
    # a number never wraps (QTextDocument would break it anywhere in a narrow column)
    return f'<td class="n">{escape(_fmt(v, digits))}</td>'


def _text(v, digits: int) -> str:
    return v if isinstance(v, str) else _fmt(v, digits)


# Column widths for the PDF (QA2 D9). QTextDocument gives every column the same width and breaks
# a number or a word that does not fit anywhere ('0.72901 / 8', 'Tekrarl / anabili / rlik').
# Our choice: each column gets at least its longest unbreakable token (a whole number, a word,
# at most WORD_CAP characters) and the rest of the line in proportion to its longest text (at
# most TEXT_CAP characters, so a long name wraps at word boundaries); a table too wide for the
# A4 line at 9 pt is set at 8 or 7 pt. Widths are in characters of an average-width estimate.
LINE_PT = 516.0      # A4 width minus the 14 mm margins (write_pdf), in points
CELL_PAD_PT = 12.0   # padding and borders of one cell
DENSE_PAD_PT = 5.0   # the same at 7 pt (class s7: padding 1px 2px, cellpadding 1)
CHAR_EM = 0.70       # a generous average glyph width (digits, Turkish capitals)
BOLD = 1.12          # headers are bold
SLACK = 0            # characters added to every column
WORD_CAP, TEXT_CAP = 26, 34
TABLE_SIZES = (9, 8, 7)


def _need(text: str, numeric: bool) -> int:
    """Characters a cell needs on one line: a number whole, a text its longest word (capped)."""
    if numeric:
        return len(text)
    return min(WORD_CAP, max((len(w) for w in text.split()), default=0))


def cell_pad(size: int) -> float:
    return DENSE_PAD_PT if size <= TABLE_SIZES[-1] else CELL_PAD_PT


def _line_pt(chars: list[int], size: int) -> float:
    return sum(chars) * CHAR_EM * size + len(chars) * cell_pad(size)


def column_widths(headers: list[str], rows: list[list], digits: int = 4) -> tuple[list[float], int] | None:
    """(width percentages, font size) of a table, or None for a small table (at most three
    columns that fit the line at 9 pt), which QTextDocument lays out well by itself."""
    need, natural = [], []
    for j, head in enumerate(headers):
        cells = [r[j] for r in rows if j < len(r) and r[j] is not None]
        texts = [_text(v, digits) for v in cells]
        head_need = int(_need(str(head), False) * BOLD + 0.999)
        need.append(SLACK + max([1, head_need] + [_need(t, not isinstance(v, str)) for v, t in zip(cells, texts)]))
        natural.append(max(need[-1], min(TEXT_CAP, max([len(str(head))] + [len(t) for t in texts]))))
    if len(headers) <= 3 and _line_pt(natural, TABLE_SIZES[0]) <= LINE_PT:
        return None
    size = next((sz for sz in TABLE_SIZES if _line_pt(need, sz) <= LINE_PT), TABLE_SIZES[-1])
    char = CHAR_EM * size
    room = LINE_PT - _line_pt(need, size)
    extra = [(nat - m) * char for nat, m in zip(natural, need)]
    total = sum(extra)
    widths = [m * char + cell_pad(size) + (min(e, room * e / total) if total > 0 and room > 0 else 0.0)
              for m, e in zip(need, extra)]
    return [round(100.0 * w / sum(widths), 1) for w in widths], size


def _table(headers: list[str], rows: list[list], digits: int = 4) -> str:
    layout = column_widths(headers, rows, digits)
    if layout is None:
        head = "".join(f"<th>{escape(h)}</th>" for h in headers)
        attrs = ""
    else:
        pct, size = layout
        head = "".join(f'<th width="{w}%">{escape(h)}</th>' for h, w in zip(headers, pct))
        attrs = ' width="100%"'
        if size != TABLE_SIZES[0]:
            attrs = f' width="100%" class="t s{size}"'   # QTextDocument: the size must be on the cells
    body = "".join("<tr>" + "".join(_cell(v, digits) for v in r) + "</tr>" for r in rows)
    cls = "" if 'class="' in attrs else ' class="t"'
    pad = 1 if layout is not None and layout[1] <= TABLE_SIZES[-1] else 3
    return f'<table{cls} cellspacing="0" cellpadding="{pad}"{attrs}><tr>{head}</tr>{body}</table>'


def _p(text: str, cls: str = "") -> str:
    return f'<p class="{cls}">{escape(text)}</p>' if cls else f"<p>{escape(text)}</p>"


def _field(p, fx, fy, base, n):
    """``engine.infeasible_field``, or None when the constraints are no longer valid (the
    report still renders; the Optimizasyon page names the problem)."""
    from doe_gui import engine

    try:
        return engine.infeasible_field(p, fx, fy, base, n)
    except engine.EngineInputError:
        return None


def _shade_note(V) -> str:
    """The sentence that explains a plot's constraint shading ('' when nothing is shaded)."""
    from doe_gui import texts

    if V is None or not (V > 0).any():
        return ""
    return " " + (texts.INFEASIBLE_ALL_NOTE if (V > 0).all() else texts.INFEASIBLE_NOTE)


def _verdict(key: str, v) -> str:
    if v is None or not isinstance(v, (int, float)) or v != v:
        return "-"
    return '<span class="good">iyi</span>' if v >= GUIDE[key] else tr('<span class="bad">zayıf</span>')


class _Images:
    def __init__(self) -> None:
        self.items: dict[str, bytes] = {}

    def add(self, png: bytes, width: int = 620) -> str:
        name = f"chart{len(self.items) + 1}.png"
        self.items[name] = png
        return f'<p><img src="{name}" width="{width}"></p>'


def _axes(project, view: dict) -> tuple[str | None, str | None]:
    cont = [f["name"] for f in project.factors if f.get("kind") != "categorical"]
    fx, fy = view.get("fx"), view.get("fy")
    if fx not in cont or fy not in cont or fx == fy:
        fx, fy = (cont[0], cont[1]) if len(cont) >= 2 else (None, None)
    return fx, fy


def build_report(project, fits, opt, view: dict | None = None) -> tuple[str, dict[str, bytes]]:
    """(HTML with ``src="chartN.png"`` references, {name: PNG bytes})."""
    from doe_gui import charts, engine
    from doe_gui.texts import (CCD_VARIANTS, CV_LABELS, DESIGN_LABELS, DIST_LABELS, GOAL_LABELS,
                               METHOD_LABELS, MODEL_LABELS, OBJECTIVE_LABELS, design_label, kind_label,
                               run_type_label)

    view = view or {}
    p = project
    img = _Images()
    out = [f"<h1>{escape(APP_NAME)} raporu: {escape(p.name or tr('Adsız proje'))}</h1>",
           _p(tr("Oluşturulma: {0:%d.%m.%Y %H:%M}   ·   {APP_NAME} {__version__}").format(datetime.now(), APP_NAME=APP_NAME, __version__=__version__), "note")]
    if p.notes:
        out.append(_p(p.notes))

    # --- summary first: what a reader needs on page 1 --------------------------------
    out.append(tr("<h2>Özet</h2>"))
    summary = [[tr("Faktörler"), ", ".join(p.label(n) for n in p.factor_names) or "-"],
               [tr("Yanıtlar"), ", ".join(p.label(n) for n in p.response_names) or "-"],
               [tr("Tasarım"), (tr("{0}, {1} deney").format(DESIGN_LABELS.get(p.design.get('type'), str(p.design.get('type'))), len(p.worksheet))) if p.design_result else
                (tr("{0}, {1} deney (içe aktarılmış tablo)").format(design_label(p.design), len(p.worksheet)) if p.worksheet
                 else tr("henüz oluşturulmadı"))]]
    if opt:
        summary.append([tr("Toplam istenebilirlik"), f"{opt['desirability']:.2f}"])
        mc = opt.get("monte_carlo")
        if mc:
            summary.append([tr("Hata olasılığı"), tr("%{n:.2f}").format(n=100 * mc['probability_of_failure'])])
    out.append(_table([tr("Konu"), tr("Değer")], summary))
    if fits:
        rows = []
        for name, fr in fits.items():
            s = fr.model.summary
            rows.append([p.label(name), s["R2"], s["Q2"], s["model_validity"], s["reproducibility"], s["n"]])
        out.append(tr("<h3>Model kalitesi</h3>"))
        out.append(_table([tr("Yanıt"), "R2", "Q2", tr("Model geçerliliği"), tr("Tekrarlanabilirlik"), "N"], rows))
        out.append(img.add(charts.figure_png(charts.summary_of_fit, fits, width=6.4, height=3.3)))
    else:
        out.append(_p(tr("Model henüz uydurulmadı."), "note"))

    # --- inputs ---------------------------------------------------------------------
    out.append(tr("<h2>Faktörler ve yanıtlar</h2>"))
    out.append(_table([tr("Faktör"), tr("Birim"), tr("Tür"), tr("Alt değer / Seviyeler"), tr("Üst değer")],
                      [[f["name"], f.get("unit", "") or "", kind_label("categorical", len(factor_levels(f))),
                        ", ".join(factor_levels(f)), ""] if f.get("kind") == "categorical" else
                       [f["name"], f.get("unit", "") or "", kind_label(f.get("kind", "continuous")),
                        str(f.get("low", "")), str(f.get("high", ""))] for f in p.factors]))
    out.append(_table([tr("Yanıt"), tr("Birim"), tr("Ölçüm sayısı")],
                      [[r["name"], r.get("unit", "") or "", f"{p.numeric_count(r['name'])} / {len(p.worksheet)}"]
                       for r in p.responses]))
    if p.constraints:
        out.append(tr("<h3>Kısıtlar (deney bölgesi)</h3>"))
        out.append(_table([tr("No"), tr("Kısıt"), tr("Optimumdaki değer"), tr("Durum")], engine.constraint_rows(p, opt)))
        out.append(_p(tr("Kısıtlar gerçek birimlerle yazılır; tasarım ve optimum bu bölgenin içinde kalır."), "note"))

    out.append(tr("<h2>Tasarım</h2>"))
    if p.design_result:
        req = p.design_result.get("request") or {}
        rows = [[tr("Amaç"), OBJECTIVE_LABELS.get(p.design.get("objective"), "-")],
                [tr("Tür"), DESIGN_LABELS.get(req.get("type"), str(req.get("type")))],
                [tr("Model"), MODEL_LABELS.get(req.get("model"), str(req.get("model")))],
                [tr("Merkez noktası"), req.get("center_points")], [tr("Tekrar sayısı"), req.get("replicates")],
                [tr("Rastgele sıra"), tr("Evet") if req.get("randomize") else tr("Hayır")]]
        if req.get("type") == "ccd":
            rows.insert(2, [tr("CCD türü"), CCD_VARIANTS.get(req.get("variant"), str(req.get("variant")))])
        out.append(_table([tr("Ayar"), tr("Değer")], rows))
        diag = p.design_result.get("diagnostics") or {}
        info = p.design_result.get("info") or {}
        out.append(tr("<h3>Tasarım değerlendirmesi</h3>"))
        out.append(_table([tr("Ölçüt"), tr("Değer")],
                          [[tr("Deney sayısı"), diag.get("n_runs")], [tr("Model terimi sayısı"), diag.get("n_terms")],
                           [tr("D-verimlilik (%)"), diag.get("d_efficiency")],
                           [tr("G-verimlilik (%)"), diag.get("g_efficiency")],
                           [tr("Koşul sayısı"), diag.get("condition_number")],
                           [tr("Ort. tahmin varyansı"), diag.get("avg_pred_variance")],
                           [tr("Çözünürlük"), info.get("resolution")]]))
        warning = engine.design_warning(p)
        if warning:
            out.append(_p("⚠ " + warning, "warn"))
    else:
        out.append(_p(tr("Tasarım henüz oluşturulmadı."), "note"))

    if p.worksheet:
        out.append(tr("<h2>Çalışma tablosu</h2>"))
        cols = p.factor_names + p.response_names
        heads = [tr("Deney No"), tr("Deney Adı"), tr("Çalışma Sırası"), tr("Tür"), tr("Dahil/Hariç")] + [p.label(c) for c in cols]
        rows = [[r.get("std_order"), r.get("exp_name") or "", r.get("run_order"),
                 run_type_label(str(r.get("run_type", ""))), tr("Hariç") if r.get("include") is False else tr("Dahil")]
                + [r.get(c) for c in cols] for r in sorted(p.worksheet, key=lambda r: r.get("std_order", 0))]
        out.append(_table(heads, rows[:REPORT_ROWS], digits=6))
        if len(rows) > REPORT_ROWS:
            out.append(_p(tr(
                              "Çalışma tablosunun ilk {REPORT_ROWS} deneyi gösterildi (toplam {0}). Tablonun tamamı için "
                              "Çalışma Tablosu sayfasında 'Dışa aktar (Excel/CSV)' kullanın.").format(len(rows), REPORT_ROWS=REPORT_ROWS), "note"))
        excluded = len(p.worksheet) - len(p.included_rows())
        if excluded:
            out.append(_p(tr("{excluded} deney 'Hariç' işaretli: modele katılmadı.").format(excluded=excluded), "note"))

    # --- analysis ----------------------------------------------------------------
    out.append(tr("<h2>Analiz</h2>"))
    if fits:
        s = p.fit
        out.append(_p(tr("Model: {0}; yöntem: {1}; çapraz doğrulama: {2}; inceltme: {3}.").format(MODEL_LABELS.get(s.get('model'), ''), METHOD_LABELS.get(s.get('method'), ''), CV_LABELS.get(s.get('cv'), ''), tr('açık') if s.get('refine') else tr('kapalı')), "note"))
        rows = []
        for name, fr in fits.items():
            sm = fr.model.summary
            rows.append([p.label(name), sm["R2"], sm["R2adj"], sm["Q2"], sm["model_validity"], sm["reproducibility"],
                         sm["n"], sm["n_terms"], sm["df_residual"], sm["s_residual"], sm["condition_number"]])
        out.append(_table([tr("Yanıt"), "R2", tr("R2 düz."), "Q2", tr("Model geçerliliği"), tr("Tekrarlanabilirlik"), "N", tr("Terim"),
                           tr("Artık serb. d."), tr("Artık std. sapma"), tr("Koşul sayısı")], rows))
        verdicts = "".join(f"<tr><td>{escape(p.label(n))}</td>"
                           + "".join(f"<td>{_verdict(k, fr.model.summary.get(k))}</td>" for k in GUIDE) + "</tr>"
                           for n, fr in fits.items())
        out.append(tr('<table class="t" cellspacing="0" cellpadding="3"><tr><th>Değerlendirme</th><th>R2 ≥ 0,5</th>'
                   "<th>Q2 ≥ 0,5</th><th>Geçerlilik ≥ 0,25</th><th>Tekrarlanabilirlik ≥ 0,5</th></tr>")
                   + verdicts + "</table>")
        for w in engine.model_warnings(p, fits):
            out.append(_p("⚠ " + w, "warn"))
        skipped = [n for n in p.response_names if n not in fits]
        if skipped:
            out.append(_p(tr("Veri olmadığı için modellenmedi: ") + ", ".join(skipped), "warn"))
        for n_done, (name, fr) in enumerate(fits.items()):
            progress.step(n_done, len(fits))   # the charts are most of the build
            label = p.label(name)
            out.append(f"<h3>{escape(label)}</h3>")
            out.append(_table([tr("Terim"), tr("Katsayı"), tr("Std. hata"), tr("%95 GA alt"), tr("%95 GA üst"), "p"],
                              engine.coefficient_rows(fr.model)))
            out.append(img.add(charts.figure_png(charts.coefficient_plot, fr, label, term_abbreviations(p),
                                                 width=6.4, height=3.2)))
            out.append(img.add(charts.figure_png(charts.observed_vs_predicted, fr, label, width=5.4, height=3.4), 540))
            an = fr.model.anova
            out.append("<p><b>ANOVA</b></p>")
            out.append(_table([tr("Kaynak"), tr("Serbestlik derecesi"), tr("Kareler toplamı"), tr("Kareler ortalaması"), "F", "p"],
                              [[lab, an.get(k, {}).get("df"), an.get(k, {}).get("SS"), an.get(k, {}).get("MS"),
                                an.get(k, {}).get("F"), an.get(k, {}).get("p")] for k, lab in ANOVA_ROWS]))
    else:
        out.append(_p(tr("Model henüz uydurulmadı: Analiz sayfasında 'Modeli uydur' düğmesine basın."), "note"))

    # --- optimisation ---------------------------------------------------------------
    out.append(tr("<h2>Optimizasyon</h2>"))
    goal_rows = []
    for name in p.response_names:
        g = p.goals.get(name) or {}
        if g.get("goal", "none") == "none":
            continue
        goal_rows.append([p.label(name), GOAL_LABELS.get(g.get("goal"), ""), g.get("low"), g.get("target"),
                          g.get("high"), g.get("weight", 1), tr("Evet") if g.get("critical") else tr("Hayır")])
    if goal_rows:
        out.append(_table([tr("Yanıt"), tr("Amaç"), tr("Alt sınır"), tr("Hedef"), tr("Üst sınır"), tr("Ağırlık"), tr("Kritik")], goal_rows))
    else:
        out.append(_p(tr("Hiçbir yanıt için amaç seçilmedi."), "note"))
    if opt and fits:
        out.append(tr("<h3>En iyi ayarlar</h3>"))
        out.append(_table([tr("Faktör"), tr("En iyi ayar")],
                          [[p.label(n), v if isinstance(v, str) else float(v)] for n, v in opt["x_natural"].items()]))
        out.append(_table([tr("Yanıt"), tr("Tahmin"), tr("Amaç"), tr("Puan")],
                          [[tr("{name} (formülden)").format(name=p.label(n)) if n in opt.get("evaluated_from_formula", ()) else p.label(n),
                            float(v), GOAL_LABELS.get((p.goals.get(n) or {}).get("goal", "none"), ""),
                            opt["per_response"].get(n)] for n, v in opt["predicted"].items()]))
        out.append(_p(tr(
                          "Toplam istenebilirlik: {0:.2f} (0 = tüm hedefler karşılandı, -100 = sınırda, daha düşük = "
                          "sınır dışında).").format(opt['desirability'])))
        mc = opt.get("monte_carlo")
        if mc:
            out.append(tr("<h3>Hata olasılığı (Monte Carlo)</h3>"))
            dists = (p.optimizer.get("monte_carlo") or {}).get("distributions") or {}
            out.append(_p(tr("Toplam: %{0:.2f} (± %{1:.2f}), {2} simülasyon. Faktör sapmaları: ").format(100 * mc['probability_of_failure'], 100 * mc['standard_error'], mc['n'])
                          + (", ".join(f"{n}: {DIST_LABELS.get(d.get('type'), '')} "
                                       f"{_fmt(d.get('sd', d.get('half_width')))}" for n, d in dists.items())
                             or tr("yok (yalnızca artık gürültüsü)")) + "."))
            out.append(_table([tr("Yanıt"), tr("Sınır dışına çıkma olasılığı (%)")],
                              [[p.label(n), 100 * v] for n, v in mc["per_response"].items()]))
            if "outside_constraints" in mc:
                out.append(_p(tr("Kısıt dışına düşen simülasyonların oranı: %{0:.2f} (bu simülasyonlar hata sayıldı).").format(100 * mc['outside_constraints']), "note"))
        else:
            out.append(_p(tr("Hata olasılığı hesaplanmadı (Monte Carlo kapalı)."), "note"))
        fx, fy = _axes(p, view)
        if fx and fy:
            others = ", ".join(f"{p.label(n)} = {_fmt(v if isinstance(v, str) else float(v))}"
                               for n, v in opt["x_natural"].items() if n not in (fx, fy))
            V_opt = None
            for name in [n for n in p.response_names if n in fits and (p.goals.get(n) or {}).get("goal", "none") != "none"]:
                X, Y, Z = engine.contour_grid(p, fits, opt, name, fx, fy)
                if V_opt is None:
                    V_opt = _field(p, fx, fy, opt["x_coded"], X.shape[0])
                out.append(tr("<h3>Kontur grafiği: {0}</h3>").format(escape(p.label(name))))
                out.append(img.add(charts.figure_png(charts.contour, X, Y, Z, p.label(fx), p.label(fy),
                                                     tr("{0}: tahmin kontur grafiği").format(p.label(name)),
                                                     (opt["x_natural"][fx], opt["x_natural"][fy]),
                                                     infeasible=V_opt, width=5.6, height=4.2), 520))
            out.append(_p(tr("Diğer faktörler optimumda sabit: ") + (others or "-") + _shade_note(V_opt), "note"))
            base = engine.held_point(p, opt, view.get("held"))
            X, Y, _met, classes, n_goals = engine.sweet_spot_grid(p, fits, fx, fy, base)
            V = _field(p, fx, fy, base, X.shape[0])
            out.append(tr("<h3>Sweet spot</h3>"))
            out.append(img.add(charts.figure_png(charts.sweet_spot, X, Y, classes, n_goals, p.label(fx), p.label(fy),
                                                 tr("Sweet spot: karşılanan hedef sayısı"),
                                                 (opt["x_natural"][fx], opt["x_natural"][fy]),
                                                 infeasible=V, width=5.6, height=4.6), 520))
            share = 100.0 * float((classes == engine.SWEET_ALL).mean())
            out.append(_p(tr("Tüm hedeflerin karşılandığı bölge, çizilen alanın %{share:.1f}'i.").format(share=share) + _shade_note(V),
                          "note"))
        else:
            out.append(_p(tr("Kontur ve sweet spot grafikleri için en az iki sürekli faktör gerekir."), "note"))
    elif goal_rows:
        out.append(_p(tr("Optimizasyon henüz çalıştırılmadı: Optimizasyon sayfasında 'Optimize et' düğmesine basın."),
                      "note"))
    out.append(_p(f"{credit_line()} · {ABOUT['repo']}", "note"))   # static credits, escaped like the rest
    html = ('<html><head><meta charset="utf-8"><title>' + escape(f"{APP_NAME} raporu: {p.name}")
            + f"</title><style>{CSS}</style></head><body>" + "\n".join(out) + "</body></html>")
    return html, img.items


def html_with_embedded_images(html: str, images: dict[str, bytes]) -> str:
    for name, png in images.items():
        html = html.replace(f'src="{name}"', 'src="data:image/png;base64,' + base64.b64encode(png).decode() + '"')
    return html


# Images decoded per step of ``pdf_steps`` and characters laid out per step: each step stays well
# under 0.1 s of UI-thread time for a 30-response report (measured: about 0.003 s per chart image,
# 0.06 s per 2000 characters at most; QTextDocument.print_ in one piece blocked 1.8 s CPU).
PDF_IMAGES_PER_STEP = 8
PDF_LAYOUT_CHARS = 2000


def _qround(v: float) -> int:
    """Qt's qRound (half away from zero); Python's round() rounds half to even."""
    return int(v + 0.5) if v >= 0 else -int(-v + 0.5)


def page_header(title: str, when: datetime | None = None) -> tuple[str, str]:
    """(left, right) texts of the PDF page header: the report title ('Doemetry raporu: <project
    name>', the document title, so plain text, never markup) and the date of writing."""
    return title, f"{(when or datetime.now()):%d.%m.%Y}"


def page_footer(index: int, pages: int) -> str:
    return tr("Sayfa {index} / {pages}").format(index=index, pages=pages)


def page_credit() -> str:
    """Bottom-left text of every PDF page: 'Doemetry <major.minor> — Fırat Tekmanlı'
    (``about.credit_line()``; the version comes from ``doe_gui.__version__``)."""
    return credit_line()


def pdf_steps(html: str, images: dict[str, bytes], path: Path, page_marks: bool = True):
    """Write the PDF in small steps (a generator; UI thread). Between two ``next`` calls the GUI
    runs its event loop, so no single step blocks the window for long (QA4: a 30-response report
    blocked it for about 3 s inside ``QTextDocument.print_``). Yields the completed fraction.

    The output is the same as ``doc.print_(writer)`` (``tests/test_gui_long_jobs.py`` compares the
    PDFs byte for byte, creation time and document id aside): this is the path Qt's ``print_``
    takes for a document without a page size (a 2 cm frame margin, the page size of the device,
    the page number at the bottom right), done page by page, with the layout advanced in pieces
    before the first page. Our document is our own, so it is laid out directly instead of through
    a clone (the clone alone cost 0.3 s).

    ``page_marks`` (default): every page also gets a header in the top frame margin (the
    document title with the project name, elided to fit, and the date; ``page_header``) and the
    bottom-right number reads 'Sayfa n / N' (``page_footer``), with the credit line at the bottom
    left (``page_credit``). All are drawn with
    ``drawText``, which takes plain text, so a project name is never read as markup. The body
    is drawn exactly as without them (False: Qt's ``print_`` output, tested byte for byte)."""
    from PySide6.QtCore import QMarginsF, QPointF, QRectF, Qt, QUrl
    from PySide6.QtGui import (QAbstractTextDocumentLayout, QColor, QFont, QFontMetrics, QGuiApplication, QImage,
                               QPageLayout, QPageSize, QPainter, QPalette, QPdfWriter, QTextDocument)

    doc = QTextDocument()
    doc.setDefaultFont(QFont("Segoe UI", 9))
    names = list(images)
    for i in range(0, len(names), PDF_IMAGES_PER_STEP):
        for name in names[i:i + PDF_IMAGES_PER_STEP]:
            doc.addResource(QTextDocument.ImageResource, QUrl(name), QImage.fromData(images[name], "PNG"))
        yield 0.1 * (i + PDF_IMAGES_PER_STEP) / max(len(names), 1)
    doc.setHtml(html)
    yield 0.15
    writer = QPdfWriter(str(path))
    painter = None
    try:
        writer.setPageSize(QPageSize(QPageSize.A4))
        writer.setPageMargins(QMarginsF(14, 14, 14, 14), QPageLayout.Millimeter)
        writer.setTitle(doc.metaInformation(QTextDocument.DocumentTitle))
        writer.setCreator(f"{APP_NAME} {__version__}")
        painter = QPainter(writer)
        if not painter.isActive():
            raise OSError("pdf painter")
        layout = doc.documentLayout()
        layout.setPaintDevice(painter.device())
        # qt_defaultDpi: the screen's logical dpi (offscreen and a 100 % Windows screen: 96)
        screen = QGuiApplication.primaryScreen()
        dpi_x = round(screen.logicalDotsPerInchX()) if screen is not None else 100
        dpi_y = round(screen.logicalDotsPerInchY()) if screen is not None else 100
        margin_x, margin_y = int((2 / 2.54) * dpi_x), int((2 / 2.54) * dpi_y)
        fmt = doc.rootFrame().frameFormat()
        fmt.setLeftMargin(margin_x)
        fmt.setRightMargin(margin_x)
        fmt.setTopMargin(margin_y)
        fmt.setBottomMargin(margin_y)
        doc.rootFrame().setFrameFormat(fmt)
        body = QRectF(0, 0, writer.width(), writer.height())
        number_pos = QPointF(body.width() - margin_x * writer.logicalDpiX() / dpi_x,
                             body.height() - margin_y * writer.logicalDpiY() / dpi_y
                             + QFontMetrics(doc.defaultFont(), painter.device()).ascent()
                             + 5 * painter.device().logicalDpiY() / 72.0)
        header_y = (margin_y * writer.logicalDpiY() / dpi_y
                    - QFontMetrics(doc.defaultFont(), painter.device()).descent()
                    - 10 * painter.device().logicalDpiY() / 72.0)   # 10 pt above the body
        header_left, header_right = page_header(doc.metaInformation(QTextDocument.DocumentTitle))
        doc.setPageSize(body.size())
        yield 0.2
        total = doc.characterCount()
        pos = 0
        while pos < total - 1:   # lay out in pieces (pageCount would do it all in one call)
            pos = min(total - 1, pos + PDF_LAYOUT_CHARS)
            layout.blockBoundingRect(doc.findBlock(pos))
            yield 0.2 + 0.3 * pos / total
        pages = doc.pageCount()
        for index in range(1, pages + 1):
            if index > 1:
                writer.newPage()
            painter.save()
            painter.translate(body.left(), body.top() - (index - 1) * body.height())
            view = QRectF(0, (index - 1) * body.height(), body.width(), body.height())
            ctx = QAbstractTextDocumentLayout.PaintContext()
            painter.setClipRect(view)
            ctx.clip = view
            palette = ctx.palette
            palette.setColor(QPalette.Text, QColor(theme.REPORT["mark"]))
            ctx.palette = palette
            layout.draw(painter, ctx)
            painter.setClipping(False)
            painter.setFont(QFont(doc.defaultFont()))
            fm = painter.fontMetrics()
            number = page_footer(index, pages) if page_marks else str(index)
            painter.drawText(_qround(number_pos.x() - fm.horizontalAdvance(number)),
                             _qround(number_pos.y() + view.top()), number)
            if page_marks:
                left_x = margin_x * writer.logicalDpiX() / dpi_x
                right_w = fm.horizontalAdvance(header_right)
                room = int(number_pos.x() - left_x - right_w - fm.horizontalAdvance("    "))
                painter.drawText(_qround(left_x), _qround(header_y + view.top()),
                                 fm.elidedText(header_left, Qt.ElideRight, max(room, 0)))
                painter.drawText(_qround(number_pos.x() - right_w), _qround(header_y + view.top()), header_right)
                painter.drawText(_qround(left_x), _qround(number_pos.y() + view.top()), page_credit())
            painter.restore()
            yield 0.5 + 0.5 * index / pages
    finally:
        if painter is not None:
            painter.end()
        del writer  # flush and close the file


def write_pdf(html: str, images: dict[str, bytes], path: Path, page_marks: bool = True) -> None:
    """Write the PDF in one go (the CLI-free paths: self-test, ``write_report``)."""
    for _ in pdf_steps(html, images, path, page_marks):
        pass


def write_report(project, fits, opt, path, view: dict | None = None) -> Path:
    """Build the report and write it (synchronous; the GUI builds in a worker thread and
    calls ``save_report`` in the UI thread)."""
    html, images = build_report(project, fits, opt, view)
    return save_report(html, images, path)


def save_report_steps(html: str, images: dict[str, bytes], path, page_marks: bool = True):
    """Write a built report as PDF (``.pdf``) or HTML (anything else), as a generator of steps
    (see ``pdf_steps``); the written path is the generator's return value. Written to a
    temporary file first, so a failed or cancelled export never leaves half a report behind.
    UI thread (Qt text layout for the PDF)."""
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    done = False
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() == ".pdf":
            yield from pdf_steps(html, images, tmp, page_marks)
            if not tmp.is_file() or tmp.stat().st_size == 0:
                raise OSError("empty pdf")
        else:
            tmp.write_text(html_with_embedded_images(html, images), encoding="utf-8")
        os.replace(tmp, path)
        done = True
    except OSError:
        raise ProjectError(tr(
                               "Rapor dosyası yazılamadı: {path}\nDosya başka bir programda açık olabilir veya klasöre yazma "
                               "izniniz yok.").format(path=path)) from None
    finally:
        if not done:
            tmp.unlink(missing_ok=True)
    return path


def save_report(html: str, images: dict[str, bytes], path, page_marks: bool = True) -> Path:
    """``save_report_steps`` in one go."""
    steps = save_report_steps(html, images, path, page_marks)
    while True:
        try:
            next(steps)
        except StopIteration as stop:
            return stop.value
