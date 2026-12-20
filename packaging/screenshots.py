# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Render the visual-acceptance screenshots offscreen (main window 1400x900, wizard 1280x780).

Usage: python packaging/screenshots.py [out_dir] [--theme studio|dark|light|vivid] [--lang tr|en|de]
(default packaging/screenshots, all four themes, language tr: the numbered set below is Turkish; the language
is fixed per process, so ``--lang en`` / ``--lang de`` render the short set of language shots 39-41 only)

Every numbered shot exists once per theme, one folder per theme name, all with the same names: the studio
set in ``out_dir`` itself, the dark set in ``out_dir/dark``, the light set in ``out_dir/light`` and the
"Canlı" set (``vivid``, the default theme since 2.8) in ``out_dir/vivid``. The root folder is the studio
set for historical reasons and keeps that theme: moving the default theme into it would rename every file
in the set on each change of default, for no reader's benefit (``THEME_DIRS``).

Two shots do not reproduce byte-for-byte and are expected to differ on a re-render: 11 embeds the
report's wall-clock timestamp, and 25 catches the Monte-Carlo progress bar wherever the run happens to
be (a few pixels of fill). Every other file is deterministic, so a diff in any of them is a real
visual change.

1  start screen = Proje Panosu (new install: the hero banner,
   the quick-start tiles and the empty recent list)        -> 01_baslangic.png
2  design wizard, step 1 Amaç (Optimizasyon (RSM))         -> 02_sihirbaz_1_amac.png
3  design wizard, step 2 Yanıtlar                          -> 03_sihirbaz_2_yanitlar.png
4  design wizard, step 3 Faktörler                         -> 04_sihirbaz_3_faktorler.png
5  design wizard, step 4 Tasarım seç (CCF recommended)     -> 05_sihirbaz_4_tasarim_sec.png
6  design wizard, step 5 Özet                              -> 06_sihirbaz_5_ozet.png
7  worksheet after Bitir, measurements filled, two runs
   marked Hariç (grey)                                     -> 07_calisma_tablosu.png
8  Analiz window after fitting                             -> 08_analiz.png
9  Optimizasyon window after optimising                    -> 09_optimizasyon.png
10 Optimizasyon, Sweet spot tab (stricter goals), page
   scrolled down to the chart                              -> 10_sweet_spot.png
11 report PDF, first page with its header (1.6; QtPdf)    -> 11_rapor.png
15 Analiz, 'Modeli düzenle' term checklist (Yield)         -> 15_modeli_duzenle.png
17 worksheet with a derived "= name" column, one cell
   excluded for its response only (Ctrl+H, 1.6)            -> 17_turetilmis_yanit.png
18 Faktörler: a qualitative factor with 3 levels (1.5)      -> 18_nitel_faktorler.png
19 worksheet with the 3 level names                        -> 19_nitel_calisma_tablosu.png
20 Analiz, Katsayılar tab: one row per level, the
   reference row with SE/CI/p (1.6)                        -> 20_nitel_katsayilar.png
21 Faktörler: a linear constraint (1.5)                    -> 21_kisitlar.png
22 wizard step 4 with the constraint                       -> 22_kisit_tasarim_sec.png
23 Optimizasyon contour, infeasible region hatched (1.6)   -> 23_kisit_optimizasyon.png
24 report PDF, the constraints section                    -> 24_kisit_rapor.png
25 a long Monte Carlo run: progress bar and İptal (1.6)    -> 25_ilerleme_iptal.png
26 Görünüm > Tema open: Sistem / Açık / Koyu / Stüdyo /
   Canlı, the current theme checked (2.1, 2.8)             -> 26_tema_menusu.png
27 start screen at 1024x700 (the smallest supported size)  -> 27_baslangic_1024x700.png
28 Analiz after fitting at 1024x700                        -> 28_analiz_1024x700.png
29 Optimizasyon after optimising at 1024x700               -> 29_optimizasyon_1024x700.png
30 dashboard after fit, optimisation and report (all six steps done) -> 30_pano_tamamlandi.png
31 Analiz, Grafikler: 3D response surface, contour, Pareto,
   observed-predicted and the desirability gauge (2.4)      -> 31_analiz_grafikler.png
32 Analiz at 1024x700: one-column grid scrolled to the Pareto -> 32_pareto_1024x700.png
33 Optimizasyon, the results card alone (gauge, raw score, optimum,
   predicted responses; a crop of the card, not the window) (2.5) -> 33_optimizasyon_sonuc_karti.png
34 Proje Panosu scrolled to its preview section (contour of the first
   fitted response, first worksheet rows, optimisation summary) -> 34_pano_onizleme.png
35 Proje Panosu scrolled to "Örnek projeler" (the four demo cards)  -> 35_ornek_projeler.png
36 the same at 1024x700                                       -> 36_ornek_projeler_1024x700.png
37 the cake demo (Turkish) opened from its card: Pano with the synthetic-data tag, Analiz chart grid,
   Optimizasyon -> 37_demo_kek_pano.png, 37_demo_kek_analiz.png, 37_demo_kek_optimizasyon.png
38 the coffee demo (English), the same three windows -> 38_demo_kahve_pano.png, 38_demo_kahve_analiz.png,
   38_demo_kahve_optimizasyon.png

39 Düzen > Tercihler: the Preferences dialog (tr: 39_tercihler.png; en/de: 39_tercihler_<lang>.png)
40 the start screen in English and German at 1400x900        -> 40_baslangic_en.png, 40_baslangic_de.png
41 the cake demo opened from its card in English / German, the Analiz chart grid -> 41_demo_analiz_en.png,
   41_demo_analiz_de.png
42-46 the rebuilt Experiment Sheet (example project, two runs Hariç): Isı Haritası -> 42_sheet_isi_haritasi.png,
   İstatistik -> 43_sheet_istatistik.png, Çalışma Sırası with the coded columns -> 44_sheet_calisma_sirasi.png,
   the model chart panel with a fitted model (1400x900) -> 45_sheet_grafik_paneli.png, the same table at
   1024x700 where the panel is hidden -> 46_sheet_1024x700.png
47-49 the card views (example project): Faktörler cards with the design-space panel -> 47_faktor_kartlari.png,
   Yanıtlar cards with the desirability curves -> 48_yanit_kartlari.png, the design-space panel alone ->
   49_tasarim_uzayi.png. Shots 18 and 21 switch the page to Tablo Görünümü: they type into the table.
50-51 the chrome and card close-ups (crops, not windows): the brand row, the menu row (Hakkında beside Yardım),
   the toolbar and the one page tab -> 50_baslik_seridi.png, the first factor card with its lettered icon tile and
   icon-only Çoğalt / Sil -> 51_faktor_karti.png
   (DOE_SHOTS_FULL=1 also writes the 1024x700 start/Analiz, Optimizasyon and menu shots of the language,
   for visual checks; those are not committed)

12-14 (the 1.2-1.6 theme variants, replaced by the per-theme folders) and 16 (an import summary)
are gone, the other numbers are kept.
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FACTORS = (("Temperature", "°C", "40 – 80"), ("Time", "dk", "10 – 50"), ("Catalyst", "g", "1 – 3"))
RESPONSES = (("Yield", "Verim", "%", "maximize", ("70", "90", "")), ("Impurity", "Safs", "%", "minimize",
                                                                       ("", "0,5", "2")))


STATUS_NEUTRAL = "Rapor kaydedildi."   # what the status bar says in a shot after a report export


def private_strings() -> list[str]:
    """Paths that must never be in a committed PNG: the temp directory, the home directory (it holds
    the user name) and this checkout (a report path is shown in the status bar after an export).
    The bare user name is not checked: the Hakkında dialog names the author's public handle on purpose."""
    found = [tempfile.gettempdir(), str(Path.home()), str(ROOT)]
    return [t.lower() for t in found if t]


def leaks(widget) -> list[str]:
    """Visible texts of ``widget`` (window title, every label, the status bar) that hold a private string."""
    from PySide6.QtWidgets import QLabel

    texts = [widget.windowTitle()] + [lab.text() for lab in widget.findChildren(QLabel)]
    status = getattr(widget, "status_label", None)
    if status is not None:
        texts.append(status.text())
    private = private_strings()
    return [t for t in texts if any(x in t.lower() for x in private)]


def scrub(widget) -> None:
    """Replace a status-bar text that names a local path by a neutral one, then insist nothing leaks."""
    status = getattr(widget, "status_label", None)
    if status is not None and any(x in status.text().lower() for x in private_strings()):
        widget.status(STATUS_NEUTRAL)
    bad = leaks(widget)
    assert not bad, f"screenshot would show a local path or user name: {bad}"


def render_pdf_page(pdf: Path, png: Path, width: int = 1400, height: int = 900, scale: float = 1.25,
                    find: str | None = None) -> None:
    """First page of ``pdf`` (or the page holding the text ``find``, from a little above it) at
    ``scale`` x 96 dpi, top part, centred on a grey canvas."""
    from PySide6.QtCore import QSize, Qt
    from PySide6.QtGui import QColor, QFont, QImage, QPainter
    from PySide6.QtPdf import QPdfDocument

    doc = QPdfDocument()
    doc.load(str(pdf))
    index, top = 0, 0
    if find:
        for i in range(doc.pageCount()):
            text = doc.getAllText(i).text()
            if find in text:
                sel = doc.getSelectionAtIndex(i, text.index(find), len(find))
                index, top = i, max(0, int(sel.boundingRectangle().top() / 72 * 96 * scale) - 40)
                break
        else:
            raise RuntimeError(f"{find!r} is not in {pdf}")
    pts = doc.pagePointSize(index)
    w, h = int(pts.width() / 72 * 96 * scale), int(pts.height() / 72 * 96 * scale)
    page = doc.render(index, QSize(w, h))
    top = min(top, max(0, h - (height - 20)))
    canvas = QImage(width, height, QImage.Format_RGB32)
    canvas.fill(QColor("#5f6b78"))
    p = QPainter(canvas)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    x = (width - w) // 2
    p.fillRect(x + 6, 26, w, height, QColor("#3d4650"))  # shadow
    p.fillRect(x, 20, w, height, QColor("white"))  # rendered pages are transparent
    p.drawImage(x, 20, page.copy(0, top, w, height - 20))
    p.setPen(Qt.white)
    # QPainter on a QImage does not get the widget stylesheet font: name the app's font
    font = QFont()
    font.setFamilies(["Segoe UI", "DejaVu Sans"])
    font.setPointSize(11)
    p.setFont(font)
    p.drawText(16, 40, f"Rapor (PDF), sayfa {index + 1} / {doc.pageCount()}")
    p.end()
    canvas.save(str(png))


# theme -> sub-folder of out_dir; the root is the studio set (see the module docstring), every other
# theme has a folder named after it
THEME_DIRS = {"studio": "", "dark": "dark", "light": "light", "vivid": "vivid"}


def main(argv: list[str]) -> int:
    args = list(argv)
    lang = "tr"
    if "--lang" in args:
        i = args.index("--lang")
        lang = args[i + 1]
        del args[i:i + 2]
    os.environ["DOE_LANG"] = lang   # pinned, never the OS language (the set is reproducible); read at import
    from doe_gui.app import make_app   # after DOE_LANG is set: module-level texts resolve at import

    themes = list(THEME_DIRS)
    if "--theme" in args:
        i = args.index("--theme")
        themes = [args[i + 1]]
        del args[i:i + 2]
    root = Path(args[0]) if args else ROOT / "packaging" / "screenshots"
    app = make_app()
    for name in themes:
        out = root / THEME_DIRS[name]
        out.mkdir(parents=True, exist_ok=True)
        (shoot if lang == "tr" else shoot_language)(app, out, name, *(() if lang == "tr" else (lang,)))
    return 0


def shoot(app, out: Path, theme_name: str) -> None:
    """Every numbered screenshot in theme ``theme_name`` into ``out``."""
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QPainter, QResizeEvent

    from doe_gui import engine
    from doe_gui.mainwindow import ANALYSIS, FACTORS as FACTORS_PAGE, OPTIMIZE, START, WORKSHEET, MainWindow
    from doe_gui.pages.analysis_page import AnalysisPage
    from doe_gui.pages.factors_page import FactorsPage
    from doe_gui.pages.optimize_page import OptimizePage
    from doe_gui.pages.worksheet_page import WorksheetPage
    from doe_gui.start_page import StartPage

    def settle() -> None:
        for _ in range(12):  # layouts with wrapped text settle over several passes
            app.processEvents()

    def save(widget, name: str) -> None:
        settle()
        scrub(widget)
        settle()
        img = widget.grab()
        img.save(str(out / name))
        print(f"{out / name}  {img.width()}x{img.height()}")

    def type_in(grid, row: int, col: int, text: str) -> None:
        grid.table.item(row, col).setText(text)
        settle()

    def save_menus(win, name: str) -> None:
        """The window with Görünüm > Tema open: menus are their own top-level windows, so the
        window, the Görünüm menu and the Tema submenu are grabbed and drawn on one image."""
        bar = win.menuBar()
        view, sub = win.view_menu, win.theme_menu
        view.popup(bar.mapToGlobal(bar.actionGeometry(view.menuAction()).bottomLeft()))
        settle()
        view.setActiveAction(sub.menuAction())
        sub.popup(view.mapToGlobal(view.actionGeometry(sub.menuAction()).topRight()))
        settle()
        img = win.grab()
        p = QPainter(img)
        for menu in (view, sub):
            p.drawPixmap(win.mapFromGlobal(menu.mapToGlobal(menu.rect().topLeft())), menu.grab())
        p.end()
        sub.hide()
        view.hide()
        settle()
        img.save(str(out / name))
        print(f"{out / name}  {img.width()}x{img.height()}")

    with tempfile.TemporaryDirectory() as tmp:
        settings = QSettings(str(Path(tmp) / "s.ini"), QSettings.IniFormat)
        settings.setValue("theme", theme_name)
        win = MainWindow(settings=settings, interactive=False)
        assert win.theme_name == theme_name, win.theme_name
        win.resize(1400, 900)
        win.show()
        win.go_to(START)
        save(win, "01_baslangic.png")
        save_menus(win, "26_tema_menusu.png")
        win.resize(1024, 700)
        save(win, "27_baslangic_1024x700.png")
        win.resize(1400, 900)

        # the wizard, as a user fills it in: the example's chemistry
        wiz = win.new_design()
        wiz.resize(1280, 780)
        wiz.tiles["rsm"].click()
        save(wiz, "02_sihirbaz_1_amac.png")
        wiz.next()
        for name, abbr, unit, goal, bounds in RESPONSES:
            n = wiz.responses.table.rowCount() - 1
            type_in(wiz.responses, n, 0, name)
            type_in(wiz.responses, n, 1, abbr)
            type_in(wiz.responses, n, 2, unit)
            combo = wiz.responses.table.cellWidget(n, 4)
            combo.setCurrentIndex(combo.findData(goal))
            settle()
            for j, text in enumerate(bounds, 5):
                if text:
                    type_in(wiz.responses, n, j, text)
        save(wiz, "03_sihirbaz_2_yanitlar.png")
        wiz.next()
        for name, unit, settings in FACTORS:
            n = wiz.factors.table.rowCount() - 1
            type_in(wiz.factors, n, 0, name)
            type_in(wiz.factors, n, 2, unit)
            type_in(wiz.factors, n, 4, settings)
        save(wiz, "04_sihirbaz_3_faktorler.png")
        wiz.next()
        assert win.tasks.wait(120), "candidates timed out"
        save(wiz, "05_sihirbaz_4_tasarim_sec.png")
        wiz.next()
        save(wiz, "06_sihirbaz_5_ozet.png")
        assert wiz.finish() and win.tasks.wait(120), win.messages

        # measurements: the example's simulated laboratory; two runs marked Hariç
        win.project.example = True
        engine.simulate_example_responses(win.project)
        win.project.example = False
        ws = win.page(WorksheetPage)
        win.refresh_all()
        ws.set_included(4, False)
        ws.set_included(11, False)
        win.go_to(WORKSHEET)
        save(win, "07_calisma_tablosu.png")
        ws.set_view_mode("heat")
        save(win, "42_sheet_isi_haritasi.png")
        ws.set_view_mode("stats")
        save(win, "43_sheet_istatistik.png")
        ws.set_coded(True)
        ws.set_view_mode("order")
        save(win, "44_sheet_calisma_sirasi.png")
        ws.set_coded(False)
        ws.set_view_mode("table")

        win.go_to(ANALYSIS)
        win.page(AnalysisPage).run_fit()
        assert win.tasks.wait(300), "fit timed out"
        win.page(AnalysisPage).wait_charts()
        save(win, "08_analiz.png")
        win.go_to(OPTIMIZE)
        page = win.page(OptimizePage)
        page.run_optimize()
        assert win.tasks.wait(300), "optimisation timed out"
        page.wait_charts()   # the contour grids are computed off the UI thread (2.5)
        win.page(AnalysisPage).wait_charts()
        save(win, "09_optimizasyon.png")
        # 2.5: the restyled Optimizasyon page (results card + gauge, then the plots) and the Proje Panosu
        # with its preview section
        page.scroll.verticalScrollBar().setValue(0)
        settle()
        # shot 33 is the results card alone (gauge, raw score, optimum), not the window; grabbed from the page
        # body with a margin so the whole card, its rounded corners and bottom edge, is inside the image
        from PySide6.QtCore import QRect
        body = page.scroll.widget()
        box = page.result_box
        margin = 10
        r = QRect(box.mapTo(body, box.rect().topLeft()), box.size()).adjusted(-margin, -margin, margin, margin)
        img = body.grab(r.intersected(body.rect()))
        img.save(str(out / "33_optimizasyon_sonuc_karti.png"))
        print(f"{out / '33_optimizasyon_sonuc_karti.png'}  {img.width()}x{img.height()}")
        win.go_to(START)
        sp = win.page(StartPage)
        assert sp.wait_preview(120), "preview chart timed out"
        settle()
        sp.scroll.ensureWidgetVisible(sp.preview_section)
        sp.scroll.verticalScrollBar().setValue(sp.scroll.verticalScrollBar().value() + 400)
        save(win, "34_pano_onizleme.png")
        win.go_to(OPTIMIZE)
        win.resize(1024, 700)
        win.go_to(ANALYSIS)
        save(win, "28_analiz_1024x700.png")
        win.go_to(OPTIMIZE)
        save(win, "29_optimizasyon_1024x700.png")
        # 2.4: the one-column chart grid scrolled to the Pareto card, then the two-column grid
        win.go_to(ANALYSIS)
        ap = win.page(AnalysisPage)
        settle()
        ap.scroll.ensureWidgetVisible(ap.pareto_canvas.parentWidget())
        save(win, "32_pareto_1024x700.png")
        win.resize(1400, 900)
        ap.wait_charts()
        for _ in range(3):   # settle, then redraw every canvas: no stale 1 px sliver from the resize (QA5)
            settle()
        ap.scroll.verticalScrollBar().setValue(ap.grid.mapTo(ap.scroll.widget(), ap.grid.rect().topLeft()).y()
                                               - 8)   # the 2 x 2 grid fills the shot, gauge and tabs above it
        for _ in range(3):
            settle()
        for c in (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas, ap.obs_canvas):
            c.resizeEvent(QResizeEvent(c.size(), c.size()))   # the Agg buffer follows the final widget size ...
            c.draw()                                           # ... and is redrawn at it
        save(win, "31_analiz_grafikler.png")
        # stricter acceptance limits (Yield >= 78 %, Impurity <= 1 %) so the map shows all three regions
        page.goal_table.item(0, 2).setText("78")
        page.goal_table.item(1, 4).setText("1")
        page.run_optimize()
        assert win.tasks.wait(300), "optimisation timed out"
        page.c_x.setCurrentText("Time")
        page.c_y.setCurrentText("Catalyst")
        page.wait_charts()
        page.plot_tabs.setCurrentIndex(1)
        # the chart keeps a 380 px canvas (QA3 D6); at 1400x900 the page scrolls down to it
        settle()
        bar = page.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())
        save(win, "10_sweet_spot.png")
        bar.setValue(0)

        pdf = Path(tmp) / "rapor.pdf"
        assert win.export_report(pdf) and win.tasks.wait(300) and win.last_report == pdf, win.messages
        render_pdf_page(pdf, out / "11_rapor.png")
        print(out / "11_rapor.png")

        # the per-response model editor: Yield reduced by hand (shown, not applied)
        win.go_to(ANALYSIS)
        ed = win.page(AnalysisPage).open_model_editor("Yield")
        for term in ("Time*Catalyst", "Catalyst^2"):
            ed.set_term(term, False)
        save(ed, "15_modeli_duzenle.png")
        ed.reject()

        # 1.6: a derived response is a live "= name" column; one measured cell is excluded for its
        # response only (Ctrl+H)
        win.dirty = False
        p = engine.example_project()
        p.responses.append({"name": "Oran", "abbr": "Or", "unit": "", "formula": "[Yield] / [Impurity]",
                            "derived": True})
        p.recompute_derived()
        win.set_project(p, None)
        win.go_to(WORKSHEET)
        ws = win.page(WorksheetPage)
        ws.table.setCurrentCell(2, ws.columns.index("Yield"))
        assert ws.toggle_excluded_for(), win.messages
        save(win, "17_turetilmis_yanit.png")
        win.dirty = False

        # 1.5: a qualitative factor with three levels, entered as text in the Faktörler grid
        win.dirty = False
        win.new_project()
        win.project.name = "Çözücü taraması"
        win.go_to(FACTORS_PAGE)
        win.page(FactorsPage).switcher.show_mode("table")   # shots 18 and 21 type into the table
        grid = win.page(FactorsPage).grid
        for name, unit, kind, settings in (("Çözücü", "", "categorical", "Su, Etanol, Aseton"),
                                           ("Sıcaklık", "°C", "continuous", "20 – 60")):
            n = grid.table.rowCount() - 1
            type_in(grid, n, 0, name)
            type_in(grid, n, 2, unit)
            if kind == "categorical":
                combo = grid.table.cellWidget(n, 3)
                combo.setCurrentIndex(combo.findData(kind))
                settle()
            type_in(grid, n, 4, settings)
        save(win, "18_nitel_faktorler.png")
        p = win.project
        p.responses = [{"name": "Verim", "abbr": "Verim", "unit": "%"}]
        p.design.update({"type": "full_factorial", "model": "interaction", "center_points": 3, "seed": 1})
        engine.apply_design(p, engine.generate_design(p))
        effect = {"Su": 62.0, "Etanol": 78.0, "Aseton": 70.0}
        for i, row in enumerate(p.worksheet):
            t = (float(row["Sıcaklık"]) - 40) / 20
            row["Verim"] = round(effect[row["Çözücü"]] + 3.0 * t + 0.4 * ((i * 7) % 5 - 2), 1)
        p.fit["model"] = "interaction"
        win.refresh_all()
        win.go_to(WORKSHEET)
        save(win, "19_nitel_calisma_tablosu.png")
        win.go_to(ANALYSIS)
        ap = win.page(AnalysisPage)
        ap.run_fit()
        assert win.tasks.wait(300), "fit timed out"
        ap.tabs.setCurrentIndex(2)  # Katsayılar: grafik ve tablo
        save(win, "20_nitel_katsayilar.png")

        # 1.5: a linear constraint on the experimental region, Temperature + Time <= 100, typed into
        # the Faktörler window (Tasarım → Deney bölgesi kısıtı ekle shows the table)
        win.dirty = False
        win.new_project()
        win.project.name = "Kısıtlı bölge"
        win.go_to(FACTORS_PAGE)
        win.page(FactorsPage).switcher.show_mode("table")
        grid = win.page(FactorsPage).grid
        for name, unit, settings in FACTORS:
            n = grid.table.rowCount() - 1
            type_in(grid, n, 0, name)
            type_in(grid, n, 2, unit)
            type_in(grid, n, 4, settings)
        assert win.add_constraint(), win.messages
        cg = win.page(FactorsPage).constraints
        type_in(cg, 0, 0, "1")
        type_in(cg, 0, 1, "1")
        type_in(cg, 0, 4, "100")
        save(win, "21_kisitlar.png")
        p = win.project
        p.responses = [{"name": name, "abbr": abbr, "unit": unit} for name, abbr, unit, _, _ in RESPONSES]
        p.goals = {"Yield": {"goal": "maximize", "low": 70, "target": 90, "high": None, "weight": 1,
                             "critical": False},
                   "Impurity": {"goal": "minimize", "low": None, "target": 0.5, "high": 2, "weight": 1,
                                "critical": False}}
        p.design["objective"] = "rsm"
        wiz = win.open_wizard()
        wiz.resize(1280, 780)
        wiz.go_step(3)
        assert win.tasks.wait(120), "candidates timed out"
        save(wiz, "22_kisit_tasarim_sec.png")
        assert wiz.finish() and win.tasks.wait(120), win.messages
        win.project.example = True
        engine.simulate_example_responses(win.project)
        win.project.example = False
        win.refresh_all()
        win.go_to(ANALYSIS)
        win.page(AnalysisPage).run_fit()
        assert win.tasks.wait(300), "fit timed out"
        win.go_to(OPTIMIZE)
        page = win.page(OptimizePage)
        page.run_optimize()
        assert win.tasks.wait(300), "optimisation timed out"
        page.c_x.setCurrentText("Temperature")
        page.c_y.setCurrentText("Time")
        page.wait_charts()
        page.plot_tabs.setCurrentIndex(0)
        save(win, "23_kisit_optimizasyon.png")
        pdf = Path(tmp) / "kisit_rapor.pdf"
        assert win.export_report(pdf) and win.tasks.wait(300) and win.last_report == pdf, win.messages
        render_pdf_page(pdf, out / "24_kisit_rapor.png", find="Kısıtlar (deney bölgesi)")
        print(out / "24_kisit_rapor.png")
        win.go_to(START)
        win.resize(1400, 900)
        win.page(StartPage).wait_preview(120)
        save(win, "30_pano_tamamlandi.png")

        # 1.6: a long run shows its progress and İptal (Esc) in the status bar; cancelling leaves
        # the project as it was
        mc = win.project.optimizer["monte_carlo"]
        mc["n"] = 1_000_000
        page.run_optimize()
        deadline = time.monotonic() + 120
        while not (win.progress.maximum() > 0 and win.progress.value() >= 450) and time.monotonic() < deadline:
            app.processEvents()
            time.sleep(0.01)
        assert win.tasks.busy, "the Monte Carlo run ended before the screenshot"
        save(win, "25_ilerleme_iptal.png")
        win.cancel_job()
        deadline = time.monotonic() + 300
        while (win.tasks.busy or win.tasks.stopping) and time.monotonic() < deadline:
            app.processEvents()
            time.sleep(0.02)
        mc["n"] = 10000
        win.dirty = False

        # the "Örnek projeler" section and two demos opened from it (the fit and the optimum are computed
        # on open): the cake demo in Turkish, the coffee demo in English
        win.new_project()
        win.go_to(START)
        sp = win.page(StartPage)
        for size, shot in (((1400, 900), "35_ornek_projeler.png"), ((1024, 700), "36_ornek_projeler_1024x700.png")):
            win.resize(*size)
            settle()
            bar = sp.scroll.verticalScrollBar()
            bar.setValue(sp.demo_grid.mapTo(sp.scroll.widget(), sp.demo_grid.rect().topLeft()).y() - 120)
            save(win, shot)
        win.resize(1400, 900)
        for key, lang, stem in (("cake", "tr", "37_demo_kek"), ("coffee", "en", "38_demo_kahve")):
            win.dirty = False
            assert win.open_demo(key, lang) and win.tasks.wait(300), win.messages
            assert sp.wait_preview(120), "preview chart timed out"
            sp.scroll.verticalScrollBar().setValue(0)
            save(win, f"{stem}_pano.png")
            win.go_to(ANALYSIS)
            ap = win.page(AnalysisPage)
            ap.tabs.setCurrentIndex(0)  # Grafikler: shot 20 leaves Katsayılar selected
            ap.wait_charts()
            for _ in range(3):
                settle()
            ap.scroll.verticalScrollBar().setValue(ap.grid.mapTo(ap.scroll.widget(), ap.grid.rect().topLeft()).y()
                                                   - 8)
            for _ in range(3):
                settle()
            for c in (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas, ap.obs_canvas):
                c.resizeEvent(QResizeEvent(c.size(), c.size()))
                c.draw()
            save(win, f"{stem}_analiz.png")
            win.go_to(OPTIMIZE)
            op = win.page(OptimizePage)
            op.wait_charts()
            op.scroll.verticalScrollBar().setValue(0)
            save(win, f"{stem}_optimizasyon.png")
            win.go_to(START)
        # Düzen > Tercihler
        dlg = win.show_preferences()
        dlg.show()
        save(dlg, "39_tercihler.png")
        dlg.reject()
        # the Experiment Sheet with the model chart panel: the example, fitted by the panel's own button
        win.dirty = False
        win.demo = None
        win.fits, win.opt_result = {}, None   # the demo's results belong to another project
        win.project = engine.example_project()
        engine.simulate_example_responses(win.project)
        win.refresh_all()
        win.go_to(WORKSHEET)
        ws.set_panel(True)
        ws.rail.fit_btn.click()
        assert win.tasks.wait(120), "fit timed out"
        ws.rail.wait_charts()
        save(win, "45_sheet_grafik_paneli.png")
        win.resize(1024, 700)
        save(win, "46_sheet_1024x700.png")
        win.resize(1400, 900)
        ws.set_panel(False)

        # Phase 3: Faktörler / Yanıtlar as cards (the default view) and the design-space panel beside them
        from doe_gui.mainwindow import RESPONSES as RESPONSES_PAGE
        from doe_gui.pages.factors_page import ResponsesPage
        win.resize(1400, 1450)   # tall enough for every card (the Phase 5 cards are taller), so none is cut by the banner
        win.go_to(FACTORS_PAGE)
        fp = win.page(FactorsPage)
        fp.switcher.show_mode("cards")
        fp.refresh()
        assert fp.wait_charts(120), "design space timed out"
        save(win, "47_faktor_kartlari.png")
        save(fp.side, "49_tasarim_uzayi.png")
        win.go_to(RESPONSES_PAGE)
        rp = win.page(ResponsesPage)
        rp.switcher.show_mode("cards")
        rp.refresh()
        assert rp.wait_charts(120)
        save(win, "48_yanit_kartlari.png")
        win.resize(1400, 900)
        win.go_to(FACTORS_PAGE)
        # close-ups: the header (brand row, menu row, toolbar, the page tab) and one factor card, cropped from the window
        win.resize(1400, 1450)
        fp.refresh()
        settle()
        scrub(win)
        tab = win.page_tab
        bottom = tab.mapTo(win, tab.rect().bottomLeft()).y() + 1
        img = win.grab(QRect(0, 0, win.width(), bottom))
        img.save(str(out / "50_baslik_seridi.png"))
        print(f"{out / '50_baslik_seridi.png'}  {img.width()}x{img.height()}")
        card = fp.cards.cards[0]
        host = fp.cards
        r = QRect(card.mapTo(host, card.rect().topLeft()), card.size()).adjusted(-10, 0, 10, 10)
        img = host.grab(r.intersected(host.rect()))
        img.save(str(out / "51_faktor_karti.png"))
        print(f"{out / '51_faktor_karti.png'}  {img.width()}x{img.height()}")
        win.resize(1400, 900)
        if win.messages:
            print("messages:", win.messages)
        win.dirty = False
        win.close()


def shoot_language(app, out: Path, theme_name: str, lang: str) -> None:
    """The language shots 39-41 of ``lang`` (en or de) in theme ``theme_name`` into ``out``; with
    ``DOE_SHOTS_FULL=1`` also the 1024x700 shots and the Optimizasyon window for the visual checks."""
    from PySide6.QtCore import QSettings
    from PySide6.QtGui import QResizeEvent

    from doe_gui.mainwindow import ANALYSIS, OPTIMIZE, START, MainWindow
    from doe_gui.pages.analysis_page import AnalysisPage
    from doe_gui.pages.optimize_page import OptimizePage
    from doe_gui.start_page import StartPage

    full = os.environ.get("DOE_SHOTS_FULL") == "1"

    def settle() -> None:
        for _ in range(12):
            app.processEvents()

    def save(widget, name: str) -> None:
        settle()
        scrub(widget)
        settle()
        img = widget.grab()
        img.save(str(out / name))
        print(f"{out / name}  {img.width()}x{img.height()}")

    with tempfile.TemporaryDirectory() as tmp:
        settings = QSettings(str(Path(tmp) / "s.ini"), QSettings.IniFormat)
        settings.setValue("theme", theme_name)
        win = MainWindow(settings=settings, interactive=False)
        assert win.theme_name == theme_name, win.theme_name
        win.resize(1400, 900)
        win.show()
        win.go_to(START)
        save(win, f"40_baslangic_{lang}.png")
        dlg = win.show_preferences()
        dlg.show()
        save(dlg, f"39_tercihler_{lang}.png")
        dlg.reject()
        if full:
            win.resize(1024, 700)
            save(win, f"40_baslangic_{lang}_1024x700.png")
            win.resize(1400, 900)
        win.dirty = False
        assert win.open_demo("cake", lang) and win.tasks.wait(300), win.messages
        sp = win.page(StartPage)
        assert sp.wait_preview(120), "preview chart timed out"
        for size in ((1400, 900),) + (((1024, 700),) if full else ()):
            win.resize(*size)
            win.go_to(ANALYSIS)
            ap = win.page(AnalysisPage)
            ap.tabs.setCurrentIndex(0)
            ap.wait_charts()
            for _ in range(3):
                settle()
            ap.scroll.verticalScrollBar().setValue(0 if size[0] < 1400 else
                                                   ap.grid.mapTo(ap.scroll.widget(), ap.grid.rect().topLeft()).y() - 8)
            for _ in range(3):
                settle()
            for c in (ap.surface_canvas, ap.contour_canvas, ap.pareto_canvas, ap.obs_canvas):
                c.resizeEvent(QResizeEvent(c.size(), c.size()))
                c.draw()
            save(win, f"41_demo_analiz_{lang}.png" if size[0] == 1400 else f"41_demo_analiz_{lang}_1024x700.png")
            if full:
                win.go_to(OPTIMIZE)
                op = win.page(OptimizePage)
                op.wait_charts()
                op.scroll.verticalScrollBar().setValue(0)
                save(win, f"42_optimizasyon_{lang}_{size[0]}.png")
        if full:
            win.resize(1400, 900)
            view = win.menuBar().actions()[1].menu()   # a long menu: the Düzen menu in this language
            bar = win.menuBar()
            view.popup(bar.mapToGlobal(bar.actionGeometry(view.menuAction()).bottomLeft()))
            settle()
            img = win.grab()
            from PySide6.QtGui import QPainter
            p = QPainter(img)
            p.drawPixmap(win.mapFromGlobal(view.mapToGlobal(view.rect().topLeft())), view.grab())
            p.end()
            view.hide()
            img.save(str(out / f"43_menu_{lang}.png"))
        win.dirty = False
        win.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
