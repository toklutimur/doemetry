# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The Proje Panosu's "Örnek projeler" section: the four demo projects (demos/<key>_<tr|en>.doeproj) open in
one click as a new, unsaved project, the fit and the optimum are computed at once (equal to the engine's own
numbers from the file), the Pano shows the synthetic-data tag, and the section fits at 1024x700."""

import json
import os
import subprocess

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

from PySide6.QtCore import QPoint, QRect, QSettings  # noqa: E402
from PySide6.QtWidgets import QFileDialog  # noqa: E402

from doe_gui import engine, resources, theme  # noqa: E402
from doe_gui import i18n  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import ANALYSIS, OPTIMIZE, START, MainWindow  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402
from doe_gui.project import Project  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402
from doe_gui.texts import DEMO_CARDS, DEMO_SECTION_TITLE, DEMO_TAG  # noqa: E402
from gui_support import dispose  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
KEYS = [key for key, _, _ in DEMO_CARDS]
LANGS = ["tr", "en", "de"]   # the demo files (the UI opens the one of its language, else en)


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "settings.ini"), QSettings.IniFormat), interactive=False)
    w.resize(1400, 900)
    w.show()
    yield w
    dispose(w)


def _settle(app, n: int = 12) -> None:
    for _ in range(n):
        app.processEvents()


# --- data files and the resource helper --------------------------------------------------------
def test_the_cards_are_the_four_generated_demos_in_all_three_languages():
    assert KEYS == ["cake", "synthesis", "printing", "coffee"] and LANGS == ["tr", "en", "de"]
    assert resources.demos_dir() == ROOT / "demos"
    for key in KEYS:
        for lang in LANGS:
            assert resources.demo_path(key, lang) == ROOT / "demos" / f"{key}_{lang}.doeproj"
            assert resources.demo_path(key, lang).is_file()


def test_the_demos_dir_is_under_meipass_in_the_frozen_build(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert resources.demos_dir() == tmp_path / "demos"
    assert resources.demo_path("coffee", "en") == tmp_path / "demos" / "coffee_en.doeproj"


def test_each_card_shows_the_demos_factor_and_run_counts_and_design(win):
    sp = win.page(StartPage)
    # known values: demos/generate.py's DEMOS spec (3/4 factors; CCD rotatable 2^3+6+3, BBD 4 factors 24+3,
    # 2^3 + 4 centre points, face-centred CCD 2^4+8+3)
    assert {k: c.meta_label.text() for k, c in sp.demo_cards.items()} == {
        "cake": "3 faktör · 17 deney · CCC", "synthesis": "4 faktör · 27 deney · BBD",
        "printing": "3 faktör · 12 deney · Full Fac (2 seviye)", "coffee": "4 faktör · 27 deney · CCF"}
    for key, c in sp.demo_cards.items():
        p = Project.load(resources.demo_path(key, "tr"))
        assert c.meta_label.text().startswith(f"{len(p.factors)} faktör · {len(p.worksheet)} deney")
        assert c.open_button.isEnabled()


# --- one click opens the demo, computed ---------------------------------------------------------
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("key", KEYS)
def test_a_card_button_opens_that_demo_unsaved_and_computes_the_engines_fit_and_optimum(win, app, key, lang):
    sp = win.page(StartPage)
    assert not sp.demo_tag.isVisibleTo(win)
    path = resources.demo_path(key, lang)
    ref = Project.load(path)
    if lang == i18n.language():
        sp.demo_cards[key].open_button.click()    # the card's one button: the UI language's file
    else:
        assert win.open_demo(key, lang)
    assert win.tasks.wait(120), "demo job timed out"
    _settle(app)
    assert win.messages == []
    # the right file, as a new project: no path, not dirty, no recent entry, the demo's name in the title
    assert win.project.to_dict() == ref.to_dict()
    assert win.path is None and not win.dirty and win.demo == (key, lang)
    assert win.windowTitle().startswith(ref.name + " — ") and win.recent_files() == []
    # known results: the engine's own fit and optimum from the file
    fits = engine.fit_all(ref)
    res = engine.run_optimization(ref, fits)
    assert list(win.fits) == list(fits) == ref.response_names
    for name, fr in fits.items():
        assert win.fits[name].model.summary["R2"] == fr.model.summary["R2"]
        assert win.fits[name].model.summary["Q2"] == fr.model.summary["Q2"]
    assert win.opt_result["desirability_01"] == res["desirability_01"]
    assert win.opt_result["desirability"] == res["desirability"]
    assert win.opt_result["x_natural"] == res["x_natural"]
    # the Pano: synthetic-data tag in the demo's language, the three charts and the optimum on screen at once
    assert sp.demo_tag.isVisibleTo(win) and sp.demo_tag_label.text() == DEMO_TAG
    assert sp.wait_preview(120)
    assert set(sp.chart_canvases) == {"contour", "surface", "pareto"}
    for mode, canvas in sp.chart_canvases.items():
        assert canvas is not None and canvas.isVisibleTo(win), mode
    # no click and no mode switch: the optimisation summary is the fourth card of the same row
    assert sp.preview_gauge.isVisibleTo(win) and sp.preview_01.text() == f"{res['desirability_01']:.2f}"
    assert sp.preview_gauge.value() == res["desirability_01"] and sp.preview_raw.text() == f"{res['desirability']:.2f}"


def test_the_demo_shows_on_analiz_and_optimizasyon_without_another_click(win, app):
    win.open_demo("coffee", "en")
    assert win.tasks.wait(120)
    win.go_to(ANALYSIS)
    ap = win.page(AnalysisPage)
    ap.wait_charts()
    _settle(app)
    assert ap.gauge.isVisibleTo(win)
    assert ap.gauge.value() == pytest.approx(win.opt_result["desirability_01"])
    win.go_to(OPTIMIZE)
    op = win.page(OptimizePage)
    op.wait_charts()
    assert op.gauge.value() == pytest.approx(win.opt_result["desirability_01"])


def test_save_asks_for_a_path_and_never_writes_the_bundled_file(win, app, tmp_path, monkeypatch):
    path = resources.demo_path("cake", "tr")
    before = path.read_bytes()
    assert win.open_demo("cake", "tr") and win.tasks.wait(120)
    asked = []
    target = tmp_path / "kek"

    def fake_save(*args, **kwargs):
        asked.append(args)
        return str(target), ""

    monkeypatch.setattr(QFileDialog, "getSaveFileName", fake_save)
    assert win.save_project()
    assert len(asked) == 1 and win.path == tmp_path / "kek.doeproj" and win.path.is_file()
    assert path.read_bytes() == before
    assert Project.load(win.path).to_dict() == Project.load(path).to_dict()


def test_another_project_ends_the_demo_tag(win, app):
    sp = win.page(StartPage)
    assert win.open_demo("printing", "tr") and win.tasks.wait(120)
    assert sp.demo_tag.isVisibleTo(win)
    assert win.new_project()
    _settle(app)
    assert win.demo is None and not sp.demo_tag.isVisibleTo(win)
    assert win.open_example()
    assert win.demo is None and not sp.demo_tag.isVisibleTo(win)


def test_a_missing_demo_file_is_a_turkish_message_and_keeps_the_project(win, monkeypatch, tmp_path):
    monkeypatch.setattr(resources, "demos_dir", lambda: tmp_path)
    before = win.project
    assert not win.open_demo("cake", "tr")
    assert win.project is before and win.demo is None
    assert win.messages and "Örnek proje açılamadı" in win.messages[-1][0] + win.messages[-1][1]


# --- layout -------------------------------------------------------------------------------------
def _box(w, view) -> QRect:
    return QRect(w.mapTo(view, QPoint(0, 0)), w.size())


@pytest.mark.parametrize("name", theme.NAMES)
@pytest.mark.parametrize("size", [(1400, 900), (1024, 700)])
def test_the_demo_section_fits_without_overlap_or_clipped_text(app, tmp_path, name, size):
    st = QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat)
    st.setValue("theme", name)
    w = MainWindow(settings=st, interactive=False)
    try:
        w.resize(*size)
        w.show()
        w.go_to(START)
        _settle(app)
        sp = w.page(StartPage)
        view = sp.scroll.viewport()
        assert not sp.scroll.horizontalScrollBar().isVisible()
        cards = list(sp.demo_cards.values())
        others = [*sp.design_cards.values(), sp.welcome]
        for c in cards:
            box = _box(c, view)
            assert box.left() >= 0 and box.right() < view.width(), c.key
            assert c.width() >= theme.DASH["demo_min_w"] - 1
            assert not any(box.intersects(_box(o, view)) for o in others + [d for d in cards if d is not c])
            for lab in (c.title_label, c.body_label, c.meta_label):   # wrapped text gets its full height
                assert lab.height() >= lab.heightForWidth(lab.width()), (c.key, lab.text())
            b = c.open_button
            assert b.width() >= b.sizeHint().width() and b.isVisibleTo(w)
        assert DEMO_SECTION_TITLE in [lab.text() for lab in sp.findChildren(type(c.title_label))]
    finally:
        dispose(w)


def test_a_language_without_demo_files_falls_back_to_english():
    assert resources.demo_for_language("cake", "tr") == ("tr", resources.demo_path("cake", "tr"))
    assert resources.demo_for_language("cake", "en") == ("en", resources.demo_path("cake", "en"))
    assert resources.demo_for_language("cake", "de") == ("de", resources.demo_path("cake", "de"))
    assert resources.demo_for_language("cake", "xx") == ("en", resources.demo_path("cake", "en"))


# --- the meta chip fits its card in every language (one process per language: the language is fixed) ----
_PROBES: dict[str, dict] = {}   # one subprocess per language, shared by the tests below


def _chip_probe(lang: str) -> dict:
    if lang in _PROBES:
        return _PROBES[lang]
    env = {**os.environ, "DOE_LANG": lang, "QT_QPA_PLATFORM": "offscreen", "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, str(ROOT / "tests" / "demo_chip_probe.py")], env=env,
                         capture_output=True, text=True, encoding="utf-8", timeout=300)
    assert out.returncode == 0, out.stderr[-2000:]
    line = [ln for ln in out.stdout.splitlines() if ln.startswith("PROBE")][-1]
    _PROBES[lang] = json.loads(line[len("PROBE"):])
    return _PROBES[lang]


@pytest.mark.parametrize("lang", LANGS)
def test_the_meta_chip_never_renders_cut_in_any_language_or_window_size(lang):
    """The chip's painted text must fit the width the card gives it (the rendered advance plus the style
    sheet's padding, measured in the probe), and a shortened chip must end in an ellipsis and keep its full
    text in the tooltip. Before the fix the chip was a plain label: the Turkish 'Full Fac (2 seviye)' needed
    247 px in a 208 px chip and the longest German line 284 px in 174 px, so the text rendered cut."""
    data = _chip_probe(lang)
    assert data["language"] == lang
    chips = data["chips"]
    assert len(chips) == len(KEYS) * 2 and {c["key"] for c in chips} == set(KEYS)
    bad: list[str] = []
    for c in chips:
        where = f'{lang} {c["key"]} {tuple(c["size"])} {c["shown"]!r}'
        if not c["full"] or " · " not in c["full"]:               # 'n factors · n runs · design'
            bad.append(f'{where}: not a meta line ({c["full"]!r})')
        if c["label_width"] <= 0 or c["shown_px"] > c["label_width"]:
            bad.append(f'{where}: rendered {c["shown_px"]} px in a {c["label_width"]} px chip (cut)')
        if c["tooltip"] != c["full"]:                                  # nothing is lost: the tooltip has it all
            bad.append(f'{where}: tooltip {c["tooltip"]!r} is not the full text {c["full"]!r}')
        if c["shown"] != c["full"]:
            if not c["shown"].endswith("…") or not c["full"].startswith(c["shown"][:-1]):
                bad.append(f"{where}: shortened without a proper ellipsis")
            if len(c["shown"]) < 8:                                    # ChipLabel.MIN_CHARS
                bad.append(f"{where}: shortened below the floor of 8 characters")
    assert not bad, "\n".join(bad)
    # the case the fix is about is still exercised: at least one chip is too narrow for its full text
    assert any(c["full_px"] > c["label_width"] for c in chips), [(c["key"], c["full_px"], c["label_width"])
                                                                for c in chips]


def test_the_demo_cards_stay_a_uniform_grid_with_equal_heights_per_row():
    """A chip that elides keeps its one line, so the cards of a grid row stay equally tall and equally wide
    (a wrapped chip would push one card's Open button below its neighbours')."""
    for lang in LANGS:
        chips = _chip_probe(lang)["chips"]
        for size in [(1400, 900), (1024, 700)]:
            row = [c for c in chips if tuple(c["size"]) == size]
            cols = row[0]["columns"]
            for start in range(0, len(row), cols):
                line = row[start:start + cols]
                assert len({c["card_height"] for c in line}) == 1, (lang, size, line)
                assert max(c["card_width"] for c in line) - min(c["card_width"] for c in line) <= 1, (lang, size)
                assert len({c["label_height"] for c in line}) == 1, (lang, size, line)
