# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Record the nine tutorial scenarios of ``tutorials/README.md`` as narrated screen videos.

    python tutorials/record_footage.py --all                  # all nine, to tutorials/<nn>_<key>/footage.mp4
    python tutorials/record_footage.py --scenario 01_tablet   # one
    python tutorials/record_footage.py --all --dry-run        # drive the GUI offscreen, no ffmpeg, no TTS
    python tutorials/record_footage.py --all --lang tr        # Turkish UI + narration -> <nn>_<key>/footage_tr.mp4
    python tutorials/record_footage.py --join --lang tr       # the nine footage_tr.mp4 -> tutorials/tr_all.mp4

The voice id comes from ``--voice-id`` or the environment variable ``ELEVENLABS_VOICE_ID`` (never committed); the
default model ``eleven_v4`` runs through the text-to-dialogue API, every sentence is sped up by ``--tempo`` (1.12).

How it works
- The Doemetry window is driven in-process (Qt widgets and signals), never with OS input: the user's real mouse
  and keyboard stay free. A synthetic cursor and a click ripple are painted by a transparent overlay window.
- The steps come from one list (``build_steps``) that the dry run (``run_scenario(..., fast=True)``) and the real
  recording both execute; the dry run returns the on-screen numbers (``facts``) that the tests compare with the
  README. The data typed into the worksheet is the scenario's ``data.csv``.
- The window fills the secondary monitor (the non-primary screen; ``--screen`` overrides) and ffmpeg captures
  exactly that rectangle (gdigrab, Windows). Narration is ElevenLabs text to speech, cached per sentence in
  ``tutorials/.narration_cache/``; each sentence is mixed in at the wall-clock moment it started.
- Settings live in a temporary folder: the user's own settings and recent files are untouched.
- Outputs (``footage.mp4``, ``footage_tr.mp4``, ``en_all.mp4``, ``tr_all.mp4``, the narration cache) are git-ignored and not part of ``tests/test_tutorials.py``.
- The cake (``09_cake``, ``footage_script.EXPLAINER_KEY``) is the general-audience video: motion-graphics scenes
  (``motion_graphics.py``, narrated with the same voice), then this same app recording, then a recipe card; the
  three parts are joined with ffmpeg. Its dry run also renders the scenes (every 10th frame) offscreen.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import math
import re
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

TUT = Path(__file__).resolve().parent
ROOT = TUT.parent
sys.path.insert(0, str(ROOT))

VOICE_ENV = "ELEVENLABS_VOICE_ID"   # the voice id is never committed (public repo): --voice-id or this variable
DEFAULT_MODEL = "eleven_v4"
LEGACY_MODEL = "eleven_multilingual_v2"   # still served by the plain text-to-speech endpoint
DIALOGUE_MODELS = ("eleven_v4",)   # served through the text-to-dialogue endpoint (one input)
DEFAULT_TEMPO = 1.12   # every sentence is sped up with ffmpeg atempo after synthesis
STABILITY, SIMILARITY = 0.5, 0.75
LANGS = ("en", "tr")
LANG = "en"   # the language of this run (``set_lang``): UI, narration, output names
CACHE = TUT / ".narration_cache"
ACT_NATURAL = 2.8   # seconds one unscaled act (a few glides, ripples and typed cells) takes
GAP = 0.35            # seconds of silence between sentences
WORDS_PER_SECOND = 2.6   # estimate used by the dry run (no audio)
FPS = 30


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


script = _load("footage_script", TUT / "footage_script.py")
PHASES, NARRATION = script.PHASES, script.NARRATION
cues = _load("tutorial_cues", TUT / "cues.py")


def set_lang(lang: str) -> None:
    """Choose the language of this process (before any ``doe_gui`` import: the UI language is fixed per process)."""
    global LANG
    if lang not in LANGS:
        raise ValueError(f"unknown language {lang!r}; known: {', '.join(LANGS)}")
    LANG = lang


def narration_table(lang: str) -> dict:
    """``{key: {phase: [sentences]}}`` of ``lang``; Turkish comes from ``footage_script.NARRATION_TR`` (read defensively)."""
    return NARRATION if lang == "en" else (getattr(script, "NARRATION_TR", None) or {})


def explainer_table(lang: str) -> dict:
    """``{scene: [sentences]}`` of the explainer in ``lang`` (Turkish: ``footage_script.EXPLAINER_TR``)."""
    return script.EXPLAINER if lang == "en" else (getattr(script, "EXPLAINER_TR", None) or {})


def narration_for(key: str, lang: str | None = None) -> dict:
    lang = lang or LANG
    table = narration_table(lang)
    if key not in table:
        raise RuntimeError(f"Turkish narration missing for {key}" if lang == "tr" else f"{lang} narration missing for {key}")
    return table[key]


def check_narration(keys: list[str], lang: str) -> None:
    """Fail early and clearly when the language table lacks a scenario (or the explainer scenes of the cake)."""
    for key in keys:
        narration_for(key, lang)
        if key == script.EXPLAINER_KEY:
            missing = [k for k in script.EXPLAINER_ORDER if k != "app" and k not in explainer_table(lang)]
            if missing:
                raise RuntimeError(f"{'Turkish' if lang == 'tr' else lang} narration missing for {key} explainer scenes "
                                   f"{', '.join(missing)}")


def footage_name(lang: str | None = None) -> str:
    return "footage.mp4" if (lang or LANG) == "en" else f"footage_{lang or LANG}.mp4"


def joined_path(lang: str) -> Path:
    return TUT / f"{lang}_all.mp4"


def scenarios() -> dict[str, Path]:
    """folder name (``01_tablet``) -> folder; the key after the number indexes ``NARRATION``."""
    return {p.name: p for p in sorted(TUT.glob("[0-9][0-9]_*")) if (p / "design.json").exists()}


def key_of(folder: str) -> str:
    return folder.split("_", 1)[1]


def read_json(folder: Path, name: str) -> dict:
    return json.loads((folder / name).read_text(encoding="utf-8"))


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ----------------------------------------------------------------------------------------------- text to speech

def tts_key(text: str, voice: str, model: str, tempo: float | None = None) -> str:
    """Cache key. ``tempo`` None is the raw synthesis, a number the sped-up file; the ``v2`` prefix keeps every key
    apart from the old (voice|model|text) cache entries."""
    return hashlib.sha256(f"v2|{voice}|{model}|{tempo!r}|{text}".encode("utf-8")).hexdigest()[:32]


def tempo_command(src: Path, dst: Path, tempo: float) -> list[str]:
    return ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-af", f"atempo={tempo:g}",
            "-c:a", "libmp3lame", "-b:a", "128k", str(dst)]


def request_for(model: str, voice: str, text: str, key: str) -> urllib.request.Request:
    """The ElevenLabs request. ``eleven_v4`` goes through text-to-dialogue with one input (plain text, stability and
    similarity only: style, speaker boost and speed are not accepted there); the older models use text-to-speech."""
    headers = {"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg",
               "User-Agent": "doemetry-footage/1"}
    if model in DIALOGUE_MODELS:
        body = {"inputs": [{"text": text, "voice_id": voice}], "model_id": model,
                "settings": {"stability": STABILITY, "similarity": SIMILARITY}}
        url = "https://api.elevenlabs.io/v1/text-to-dialogue?output_format=mp3_44100_128"
    else:
        body = {"text": text, "model_id": model,
                "voice_settings": {"stability": STABILITY, "similarity_boost": SIMILARITY, "style": 0.0,
                                   "use_speaker_boost": True}}
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128"
    return urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)


@dataclass
class Voice:
    """Cached ElevenLabs text to speech, sped up by ``tempo`` (ffmpeg atempo). Every duration used for timing is
    measured on the sped-up file. ``billed`` counts the characters sent (cache hits are free); the raw synthesis is
    cached too, so changing only ``tempo`` costs no characters. The voice id is never printed or committed."""
    voice: str = ""
    model: str = DEFAULT_MODEL
    cache: Path = CACHE
    tempo: float = DEFAULT_TEMPO
    run: Callable = subprocess.run
    billed: int = 0
    calls: int = 0

    def raw_path(self, text: str) -> Path:
        return self.cache / f"{tts_key(text, self.voice, self.model)}.raw.mp3"

    def path(self, text: str) -> Path:
        """The sped-up file: what is mixed into the video and what durations are measured on."""
        return self.cache / f"{tts_key(text, self.voice, self.model, self.tempo)}.mp3"

    @staticmethod
    def _have(p: Path) -> bool:
        return p.exists() and p.stat().st_size > 0

    def _fetch(self, text: str) -> Path:
        raw = self.raw_path(text)
        if self._have(raw):
            return raw
        key = os.environ.get("ELEVENLABS_API_KEY")
        if not key:
            raise RuntimeError("ELEVENLABS_API_KEY is not set")
        if not self.voice:
            raise RuntimeError(f"no voice id: pass --voice-id or set {VOICE_ENV}")
        with urllib.request.urlopen(request_for(self.model, self.voice, text, key), timeout=120) as r:
            data = r.read()
        self.cache.mkdir(parents=True, exist_ok=True)
        raw.write_bytes(data)
        self.billed += len(text)
        self.calls += 1
        return raw

    def synth(self, text: str) -> Path:
        out = self.path(text)
        if self._have(out):
            return out
        raw = self._fetch(text)
        self.cache.mkdir(parents=True, exist_ok=True)
        part = out.with_name(out.name + ".part.mp3")
        self.run(tempo_command(raw, part, self.tempo), check=True, capture_output=True)
        part.replace(out)
        return out

    def duration(self, text: str) -> float:
        return ffprobe_duration(self.synth(text))


def ffprobe_duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def estimate_duration(text: str) -> float:
    return max(1.0, len(text.split()) / WORDS_PER_SECOND)


# ----------------------------------------------------------------------------------------------- stage and cursor

CURSOR_POINTS = [(0, 0), (0, 21), (5.5, 16.5), (9.5, 25.5), (13.5, 23.8), (9.5, 15), (16.5, 15)]


def draw_cursor(painter, at, ripple) -> None:
    """The synthetic cursor (white arrow, dark outline) and, while ``ripple`` is 0..1, a click ripple around it."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
    painter.setRenderHint(QPainter.Antialiasing)
    if ripple is not None:
        painter.setPen(QPen(QColor(255, 196, 0, int(220 * (1 - ripple))), 4))
        painter.setBrush(Qt.NoBrush)
        r = 8 + 34 * ripple
        painter.drawEllipse(at, r, r)
    path = QPainterPath()
    x, y = at.x(), at.y()
    path.moveTo(x, y)
    for px, py in CURSOR_POINTS[1:]:
        path.lineTo(x + 1.3 * px, y + 1.3 * py)
    path.closeSubpath()
    painter.setPen(QPen(QColor(20, 20, 20), 2))
    painter.setBrush(QColor(255, 255, 255))
    painter.drawPath(path)


class Stage:
    """The driver: waits, moves the synthetic cursor, clicks and types.

    ``fast``: the dry run (nothing visible, no sleeps). ``sink``: grab mode: no screen involved; every tick the
    window (and the wizard dialog) is rendered with ``QWidget.grab`` plus the cursor and written to ``sink`` (an
    ffmpeg stdin) on a virtual clock, 30 frames per second. Otherwise a transparent overlay window paints the
    cursor on the real screen that ffmpeg records, in real time."""

    def __init__(self, app, fast: bool, geometry=None, sink=None):
        from PySide6.QtCore import QPointF
        self.app, self.fast, self.geometry, self.sink = app, fast, geometry, sink
        self.overlay = None
        self.win = None
        self.vt = 0.0          # virtual seconds (grab mode)
        self.pace = 1.0        # scales cursor glides, ripples and pauses so a busy phase fits its narration
        self.ticks = 0
        self._shot = None
        self.pos = QPointF(0, 0)
        self.ripple_t = None
        if not fast and sink is None:
            self.overlay = CursorOverlay(geometry)
        if not fast:
            self.pos = QPointF(geometry.center())
        self.facts: dict = {}
        self.callouts: list[Callout] = []   # narration callouts over the UI (grab and screen mode; ``paint_callouts``)
        if self.overlay is not None:
            self.overlay.extra = self.paint_callouts

    # time ----------------------------------------------------------------------------------------------------
    def now(self) -> float:
        return self.vt if self.sink is not None else time.time()

    def tick(self) -> None:
        """One frame of waiting."""
        self.reveal_callouts()
        self.app.processEvents()
        if self.sink is not None:
            if self.ticks % 2 == 0 or self._shot is None:   # the widgets at 15 Hz, the cursor at 30 Hz
                self._shot = self._render()
            self.sink.write(self._frame_bytes())
            self.ticks += 1
            self.vt += 1.0 / FPS
        else:
            if self.overlay is not None and self.callouts:
                self.overlay.w.update()
            time.sleep(0.008)

    def wait(self, seconds: float) -> None:
        if self.fast:
            self.app.processEvents()
            return
        end = self.now() + seconds
        while self.now() < end:
            self.tick()
        self.app.processEvents()

    DRIFT = ((70, 35), (-50, 60), (-80, -25), (40, -60))   # offsets a hovering cursor visits, in pixels

    def drift(self, seconds: float) -> None:
        """Wait ``seconds`` with the cursor gliding slowly around where it is (a presenter's hand never freezes),
        so a long sentence over a static screen still shows movement. Nothing in a dry run."""
        if self.fast:
            self.app.processEvents()
            return
        from PySide6.QtCore import QPointF
        end = self.now() + seconds
        i = 0
        while end - self.now() > 0.3:
            dx, dy = self.DRIFT[i % len(self.DRIFT)]
            g = self.geometry
            p = QPointF(min(max(self.pos.x() + dx, g.x() + 40), g.x() + g.width() - 40),
                        min(max(self.pos.y() + dy, g.y() + 40), g.y() + g.height() - 40))
            self.goto(p, min(1.4, end - self.now()))
            i += 1
        self.wait(max(0.0, end - self.now()))

    def wait_until(self, done: Callable[[], bool], timeout: float = 300.0) -> None:
        """Keep rendering frames until ``done()`` (a background job finished)."""
        end = time.monotonic() + timeout
        while not done() and time.monotonic() < end:
            if self.fast:
                self.app.processEvents()
                time.sleep(0.005)
            else:
                self.tick()
        self.app.processEvents()

    def wait_tasks(self) -> None:
        self.wait_until(lambda: not (self.win.tasks.busy or self.win.tasks.stopping))

    def settle(self, n: int = 12) -> None:
        for _ in range(n):
            self.app.processEvents()

    # grab mode -----------------------------------------------------------------------------------------------
    def _render(self):
        from PySide6.QtCore import QPoint, Qt
        from PySide6.QtGui import QColor, QImage, QPainter
        img = self.win.grab().toImage().convertToFormat(QImage.Format_RGB32)
        wiz = getattr(self.win, "wizard", None)
        if wiz is not None and wiz.isVisible():
            p = QPainter(img)
            p.fillRect(img.rect(), QColor(0, 0, 0, 90))
            shot = wiz.grab()
            p.drawPixmap(QPoint(wiz.x() - self.geometry.x(), wiz.y() - self.geometry.y()), shot)
            p.end()
        return img

    def _frame_bytes(self) -> bytes:
        from PySide6.QtGui import QPainter
        img = self._shot.copy()
        p = QPainter(img)
        self.paint_callouts(p)
        draw_cursor(p, self.pos - self.geometry.topLeft(), self.ripple_t)
        p.end()
        assert img.bytesPerLine() == 4 * img.width()
        return bytes(img.constBits())

    # cursor --------------------------------------------------------------------------------------------------
    def goto(self, target, seconds: float = 0.55) -> None:
        """Glide the synthetic cursor to ``target`` (a global QPoint/QPointF); nothing in a dry run."""
        if self.fast:
            return
        from PySide6.QtCore import QPointF
        a, b = QPointF(self.pos), QPointF(target)
        t0 = self.now()
        while True:
            f = min(1.0, (self.now() - t0) / (seconds * self.pace))
            e = f * f * (3 - 2 * f)
            self.pos = a + (b - a) * e
            if self.overlay:
                self.overlay.set_cursor(self.pos)
                self.overlay.raise_()
            self.tick()
            if f >= 1.0:
                break

    def ripple(self) -> None:
        if self.fast:
            return
        t0 = self.now()
        dur = 0.38 * self.pace
        while self.now() - t0 < dur:
            self.ripple_t = (self.now() - t0) / dur
            if self.overlay:
                self.overlay.set_ripple(self.ripple_t)
            self.tick()
        self.ripple_t = None
        if self.overlay:
            self.overlay.set_ripple(None)

    @staticmethod
    def centre(widget):
        return widget.mapToGlobal(widget.rect().center())

    @staticmethod
    def cell_point(table, row: int, col: int):
        table.scrollTo(table.model().index(row, col))
        rect = table.visualRect(table.model().index(row, col))
        return table.viewport().mapToGlobal(rect.center())

    def click(self, widget) -> None:
        """Move to a button/checkbox/tab, ripple, then trigger it."""
        self.goto(self.centre(widget))
        self.ripple()
        widget.click()
        self.settle()

    def pick(self, combo, data) -> None:
        self.goto(self.centre(combo))
        self.ripple()
        idx = combo.findData(data)
        if idx < 0:
            raise KeyError(f"no combo entry for {data!r}")
        combo.setCurrentIndex(idx)
        self.settle()

    def set_cell(self, grid_table, row: int, col: int, text: str) -> None:
        """Type ``text`` into an item cell of a QTableWidget."""
        self.goto(self.cell_point(grid_table, row, col), 0.4)
        self.ripple()
        grid_table.item(row, col).setText(text)
        self.settle()
        self.wait(0.25 * self.pace)

    def place_dialog(self, dlg) -> None:
        """Show the wizard dialog centred on the recorded screen (frameless and on top when the screen is real). The
        dry run lays it out at the origin too, so the callout targets have a geometry to be checked against."""
        if self.fast:
            dlg.setGeometry(0, 0, 1500, 900)
            dlg.show()
            self.settle()
            return
        from PySide6.QtCore import Qt
        w, h, g = 1500, 900, self.geometry
        if self.sink is None:
            dlg.setWindowFlags(dlg.windowFlags() | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
            dlg.setAttribute(Qt.WA_ShowWithoutActivating)
        dlg.setGeometry(g.x() + (g.width() - w) // 2, g.y() + (g.height() - h) // 2, w, h)
        dlg.show()
        if self.overlay:
            self.overlay.raise_()
        self.settle()

    def go_to(self, win, index) -> None:
        item = win.tree_item(index)
        if item is not None and not self.fast:
            rect = win.tree.visualItemRect(item)
            self.goto(win.tree.viewport().mapToGlobal(rect.center()))
            self.ripple()
        win.go_to(index)
        self.settle()


class CursorOverlay:
    """A transparent, click-through, always-on-top window over the whole recorded screen that paints the cursor."""

    def __init__(self, geometry):
        from PySide6.QtCore import QPointF, Qt
        from PySide6.QtGui import QPainter
        from PySide6.QtWidgets import QWidget

        outer = self

        class W(QWidget):
            def paintEvent(self, _):
                p = QPainter(self)
                if outer.extra is not None:
                    outer.extra(p)
                draw_cursor(p, outer.at, outer.ripple)
                p.end()

        self.ripple = None
        self.extra = None      # ``Stage.paint_callouts``: painted under the cursor
        self.at = QPointF(0, 0)
        self.geometry = geometry
        self.w = W(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowTransparentForInput
                   | Qt.WindowDoesNotAcceptFocus | Qt.Tool)
        self.w.setAttribute(Qt.WA_TranslucentBackground)
        self.w.setAttribute(Qt.WA_ShowWithoutActivating)
        self.w.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.w.setGeometry(geometry)
        self.w.show()

    def set_cursor(self, global_pos) -> None:
        self.at = global_pos - self.geometry.topLeft()
        self.w.update()

    def set_ripple(self, t) -> None:
        self.ripple = t
        self.w.update()

    def raise_(self) -> None:
        self.w.raise_()

    def close(self) -> None:
        self.w.close()



# ----------------------------------------------------------------------------------------------- narration callouts
# A callout is a pulsing outline (and a label chip with a pointer) over the widget the narration is naming at that
# moment. ``cues.APP_CUES`` says which word brings which callout; ``resolve_target`` finds the widget; the callout
# shows from the spoken word on (or from the moment its widget is on screen and filled, if that is later) for
# ``life`` seconds. The chip goes into free space (``place_chip``): never over the rows or headers of the table it
# points into, so it does not hide what the narration is talking about.

@dataclass
class Callout:
    id: str
    phase: str
    target: str
    label: str
    t0: float            # clock moment of the spoken word (``Stage.now``)
    life: float
    shown_at: float | None = None
    rects: list = field(default_factory=list)   # global QRects while shown


@dataclass
class Target:
    """What a callout key names now: ``rects`` (global, clipped to what is on screen; empty while it is not shown),
    ``widget`` (the widget the rects lie on) and ``view`` (the item view whose rows and headers the chip keeps clear
    of, or None)."""
    rects: list = field(default_factory=list)
    widget: object = None
    view: object = None


def _qrect_of(widget):
    from PySide6.QtCore import QPoint, QRect
    if widget is None or not widget.isVisible() or widget.width() <= 0 or widget.height() <= 0:
        return None
    return QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size())


def _cells(view, rows, cols, reveal: bool = False) -> Target:
    """One global rect per row over the columns ``cols`` of a table/tree view, clipped to what is on screen.
    ``reveal``: first scroll the view so the rows are on screen (the recording calls this when the callout is due)."""
    from PySide6.QtCore import QRect
    vp = view.viewport()
    if _qrect_of(vp) is None:
        return Target([], vp, view)
    model, rects = view.model(), []
    if reveal:
        ok = [r for r in rows if r is not None and 0 <= r < model.rowCount()]
        cs = [c for c in cols if 0 <= c < model.columnCount()]
        if ok and cs:
            view.scrollTo(model.index(max(ok), cs[0]))   # the last row, then the first: both end up in view
            view.scrollTo(model.index(min(ok), cs[0]))
    for r in rows:
        if r is None or not 0 <= r < model.rowCount():
            continue
        cs = [c for c in cols if 0 <= c < model.columnCount()]
        if not cs:
            continue
        u = QRect()
        for c in cs:
            u = u.united(view.visualRect(model.index(r, c)))
        u = u.intersected(vp.rect())
        if u.width() > 4 and u.height() > 4:
            rects.append(QRect(vp.mapToGlobal(u.topLeft()), u.size()))
    return Target(rects, vp, view)


def _whole(widget) -> Target:
    """The widget's global rect, clipped to every scroll-area viewport and the window above it."""
    from PySide6.QtWidgets import QAbstractScrollArea
    r = _qrect_of(widget)
    if r is None:
        return Target([], widget)
    p = widget.parentWidget()
    while p is not None:
        if isinstance(p, QAbstractScrollArea):
            vp = _qrect_of(p.viewport())
            r = r.intersected(vp) if vp else r
        p = p.parentWidget()
    r = r.intersected(_qrect_of(widget.window()) or r)
    return Target([r] if r.width() > 4 and r.height() > 4 else [], widget)


def _column(table, header: str) -> int:
    """Index of the column whose header reads ``header`` (-1 if there is none)."""
    for c in range(table.columnCount()):
        it = table.horizontalHeaderItem(c)
        if it is not None and it.text() == header:
            return c
    return -1


def row_of(run, rec) -> int | None:
    """Worksheet row of the data record ``rec`` (the design is matched on the factor values, as the fill step does)."""
    from doe_gui.pages.worksheet_page import WorksheetPage
    ws = run.win.page(WorksheetPage)
    names = [x["name"] for x in run.design["factors"]]
    for r, row in enumerate(ws.rows):
        if all(_same(row.get(n), rec[n]) for n in names):
            return r
    return None


def range_typed(text: str, fac: dict) -> bool:
    """Whether the factor table's settings cell ``text`` already shows the scenario's range of ``fac`` (the cell holds
    a default such as "-1 – 1" from the moment the name is typed, before the range is)."""
    if fac.get("kind") == "categorical":
        return all(str(v) in text for v in fac["levels"])
    nums = [float(n.replace(",", ".")) for n in re.findall(r"-?\d+(?:[.,]\d+)?", text)]
    return nums == [float(fac["low"]), float(fac["high"])]


def resolve_target(run, key: str, reveal: bool = False) -> Target:
    """The widget ``key`` names now (empty rects while it is not on screen, or not filled in yet). ``reveal``: scroll
    the worksheet to the rows a row callout names (they may lie below the visible part of the sheet)."""
    from doe_gui.pages.analysis_page import AnalysisPage
    from doe_gui.pages.optimize_page import OptimizePage
    from doe_gui.pages.worksheet_page import WorksheetPage
    win, wiz = run.win, run.wiz
    resp = [r for r in run.fit["responses"] if r not in run.fit.get("derived", {})]
    try:
        if key == "project_tree":
            return _whole(win.tree)
        if wiz is not None and key == "wizard":
            return _whole(wiz)
        if wiz is not None and key == "tiles":
            tiles = list(wiz.tiles.values())
            rs = [x for x in (_qrect_of(t) for t in tiles) if x]
            u = rs[0] if rs else None
            for x in rs[1:]:
                u = u.united(x)
            return Target([u] if u else [], tiles[0].parentWidget() if tiles else None)
        if wiz is not None and key == "tile_goal":
            return _whole(wiz.tiles[OBJECTIVE.get(run.key, "rsm")])
        if wiz is not None and key.startswith("resp_"):
            t = wiz.responses.table
            n = len(run.fit["responses"])
            if key == "resp_table":
                return _whole(t)
            if key == "resp_goals":
                return _cells(t, range(n), [4])
            return _cells(t, [int(key[-1])], range(0, 8))
        if wiz is not None and key.startswith("fac_range"):
            t, i = wiz.factors.table, int(key[-1])
            it = t.item(i, 4)
            if it is None or not range_typed(it.text(), run.design["factors"][i]):   # still the default or typing
                return Target([], t.viewport(), t)
            return _cells(t, [i], [4])
        if wiz is not None and key == "cand_table":
            got = _whole(wiz.table)
            got.view = wiz.table
            return got
        if wiz is not None and key == "cand_pick":
            it = wiz.table.currentItem()
            vp = wiz.table.viewport()
            if it is None or _qrect_of(vp) is None:
                return Target([], vp, wiz.table)
            from PySide6.QtCore import QRect
            u = wiz.table.visualItemRect(it).intersected(vp.rect())   # a child row: ask the view, not the index
            if u.width() <= 4 or u.height() <= 4:
                return Target([], vp, wiz.table)
            return Target([QRect(vp.mapToGlobal(u.topLeft()), u.size())], vp, wiz.table)
        if wiz is not None and key == "centre_spin":
            return _whole(wiz.center_spin)
        if wiz is not None and key == "design_summary":
            return _whole(wiz.summary)
        if key.startswith("ws_"):
            ws = win.page(WorksheetPage)
            if not ws.isVisible():
                return Target()
            t, cols = ws.table, ws.columns
            col = lambda n: cols.index(n) if n in cols else -1   # noqa: E731
            if key == "ws_table":
                got = _whole(t)
                got.view = t
                return got
            if key == "ws_responses":
                return _cells(t, range(len(ws.rows)), [col(n) for n in resp])
            if key == "ws_row":
                return _cells(t, [1], range(len(cols)), reveal)
            if key == "ws_runorder":
                return _cells(t, range(len(ws.rows)), [col("run_order")])
            if key in ("ws_flat", "ws_tall"):
                last = resp[-1]
                pick = (min if key == "ws_flat" else max)(run.data, key=lambda d: float(d[last]))
                got = _cells(t, [row_of(run, pick)], [col(last)], reveal)
                # a row scrolled out of the sheet's viewport: point at the whole column instead
                return got if got.rects else _cells(t, range(len(ws.rows)), [col(last)])
            # every centre run of the sheet: the centre records share their factor values, so matching them one by
            # one (``row_of``) would land all three on the first centre row
            centre = [r for r, row in enumerate(ws.rows) if str(row.get("run_type", "")) == "centre"]
            if key == "ws_centre_rows":
                return _cells(t, centre, [col(x["name"]) for x in run.design["factors"]], reveal)
            if key == "ws_centre_resp":
                return _cells(t, centre, [col(n) for n in resp], reveal)
            if key == "ws_some_row":
                return _cells(t, [6], range(len(cols)), reveal)
        if key in ("fit_btn", "terms_table", "r2_table"):
            page = win.page(AnalysisPage)
            if key == "fit_btn":
                return _whole(page.fit_btn)
            if key == "r2_table":
                t = page.summary_table
                c = _column(t, "R2")
                if t.rowCount() == 0 or c < 0:   # not fitted yet: nothing to point at
                    return Target()
                got = _cells(t, range(t.rowCount()), [c])
                # the summary table sits on the diagnostics tab, which the recording does not open: the status
                # bar carries R2 of the shown response, so the callout points there instead
                return got if got.rects else _whole(win.status_fit)
            if page.summary_table.rowCount() == 0:   # not fitted yet: the charts are placeholders
                return Target()
            # the terms table sits on the hidden diagnostics tab too: the Pareto chart on screen ranks the terms
            for w in (page.refine_table, page.pareto_canvas, page.tabs):
                got = _whole(w)
                if got.rects:
                    return got
            return Target()
        if key in ("opt_btn", "goal_table", "opt_charts", "best_table") or key.startswith("best_row"):
            page = win.page(OptimizePage)
            if key.startswith("best_row"):
                t = page.best_table
                return _cells(t, [int(key[-1])], range(t.columnCount()))
            if key in ("opt_charts", "best_table") and page.best_table.rowCount() == 0:   # not optimised yet
                return Target()
            got = _whole({"opt_btn": page.opt_btn, "goal_table": page.goal_table, "opt_charts": page.plot_tabs,
                          "best_table": page.best_table}[key])
            if key in ("goal_table", "best_table"):
                got.view = got.widget
            return got
    except (AttributeError, IndexError, KeyError, ValueError, RuntimeError):
        return Target()
    return Target()


def target_rects(run, key: str) -> list:
    return resolve_target(run, key).rects


def view_obstacles(view) -> tuple[list, list]:
    """(rows, headers): global rects the chip must not cover inside ``view``: one band per shown row (over every
    column, child rows of expanded tree items too) and the visible headers."""
    from PySide6.QtCore import QModelIndex, QRect
    from PySide6.QtWidgets import QTreeView
    if view is None:
        return [], []
    vp = view.viewport()
    if _qrect_of(vp) is None:
        return [], []
    model, vr, out = view.model(), vp.rect(), []

    def walk(parent, depth=0):
        for r in range(model.rowCount(parent)):
            u = QRect()
            for c in range(model.columnCount(parent)):
                u = u.united(view.visualRect(model.index(r, c, parent)))
            u = u.intersected(vr)
            if not u.isEmpty():
                out.append(QRect(vp.mapToGlobal(u.topLeft()), u.size()))
            idx = model.index(r, 0, parent)
            if isinstance(view, QTreeView) and depth < 4 and view.isExpanded(idx) and model.hasChildren(idx):
                walk(idx, depth + 1)

    walk(QModelIndex())
    heads = [view.header()] if isinstance(view, QTreeView) else [view.horizontalHeader(), view.verticalHeader()]
    return out, [r for r in (_qrect_of(h) for h in heads) if r is not None]


def _viewport_of(view):
    return _qrect_of(view.viewport()) if view is not None else None


CHIP_GAP, CHIP_H, CHIP_PAD = 18, 46, 10   # gap to the target, chip height, the pulse the outline grows by


def chip_size(font, label: str) -> tuple[float, float]:
    from PySide6.QtGui import QFontMetricsF
    return QFontMetricsF(font).horizontalAdvance(label) + 36, CHIP_H


def place_chip(rects: list, rows: list, heads: list, screen, w: float, h: float, inside=None):
    """(QRectF, how): where the label chip of ``rects`` goes, in global coordinates. The first candidate that lies on
    ``screen`` and crosses neither the (pulsing) target nor any row or header of its view wins: free space inside the
    view's viewport ``inside`` (right of the rows, below the last row) first, then next to the target, then outside
    the view. ``how == "fallback"`` means no free place was found (straight above/below the target, the old
    behaviour)."""
    from PySide6.QtCore import QRectF
    tgt = QRectF(rects[0])
    for r in rects[1:]:
        tgt = tgt.united(QRectF(r))
    rows = [QRectF(o) for o in rows]
    obs = rows + [QRectF(o) for o in heads]
    scr = QRectF(screen).adjusted(8, 8, -8, -8)
    g, cy = CHIP_GAP, tgt.center().y() - h / 2
    cands = []
    if rows:
        used = rows[0]
        for o in rows[1:]:
            used = used.united(o)
        cands += [("right_of_rows", used.right() + g, cy, True), ("below_rows", tgt.left(), used.bottom() + g, True)]
    cands += [("above", tgt.left(), tgt.top() - g - h, False), ("below", tgt.left(), tgt.bottom() + g, False),
              ("right", tgt.right() + g, cy, False), ("left", tgt.left() - g - w, cy, False)]
    if obs:
        out = obs[0]
        for o in obs[1:]:
            out = out.united(o)
        out = out.united(tgt)
        cands += [("above_view", tgt.left(), out.top() - g - h, False), ("below_view", tgt.left(), out.bottom() + g, False),
                  ("right_of_view", out.right() + g, cy, False), ("left_of_view", out.left() - g - w, cy, False)]
    keep_off = obs + [tgt.adjusted(-CHIP_PAD, -CHIP_PAD, CHIP_PAD, CHIP_PAD)]
    area = QRectF(inside).adjusted(4, 4, -4, -4) if inside is not None else None
    for how, x, y, in_view in cands:
        lim = area if (in_view and area is not None) else scr
        x = min(max(lim.left(), x), lim.right() - w)   # slide along the edge of the area, then check
        y = min(max(lim.top(), y), lim.bottom() - h)
        box = QRectF(x, y, w, h)
        if lim.contains(box) and scr.contains(box) and not any(box.intersects(o) for o in keep_off):
            return box, how
    top = tgt.top() - g - h >= scr.top()
    x = min(max(scr.left(), tgt.left()), scr.right() - w)
    y = tgt.top() - g - h if top else min(tgt.bottom() + g, scr.bottom() - h)
    return QRectF(x, y, w, h), "fallback"


def screen_rect(run):
    """The recorded area in global coordinates: the capture geometry, or (dry run) the window and the wizard."""
    st = run.st
    if st.geometry is not None:
        return st.geometry
    r = _qrect_of(run.win)
    w = _qrect_of(run.wiz) if run.wiz is not None else None
    return r.united(w) if (r is not None and w is not None) else (r or w)


def _chip_font(win):
    from PySide6.QtGui import QFont
    f = QFont(win.font())
    f.setPixelSize(26)
    f.setBold(True)
    return f


def r2_values(run) -> list[str]:
    """The R2 column of the analysis page's summary table, one value per fitted response, as the app shows them."""
    from doe_gui.pages.analysis_page import AnalysisPage
    t = run.win.page(AnalysisPage).summary_table
    c = _column(t, "R2")
    if c < 0:
        return []
    return [t.item(r, c).text() for r in range(t.rowCount()) if t.item(r, c) is not None]


def callout_label(run, key: str) -> str:
    """The label text of ``key`` (``cues.LABELS``) with the scenario's numbers filled in: ranges and runs from the
    scenario files, the optimum and R2 from what the app itself shows."""
    vals: dict = {"runs": len(run.design_csv), "centre": run.design["design"].get("center_points", 0)}
    for f in run.design["factors"]:
        vals[f"{f['name']}_low"], vals[f"{f['name']}_high"] = f["low"], f["high"]
    best = run.facts.get("best") or {}
    for f in run.design["factors"]:
        if f["name"] in best and best[f["name"]]:
            v = best[f["name"]][0]
            vals[f"best_{f['name']}"] = v if isinstance(v, str) else f"{v:g}"
    vals["r2"] = " / ".join(r2_values(run)) or "–"
    return cues.LABELS[LANG][key].format_map(_Keep(vals))


class _Keep(dict):
    def __missing__(self, k):
        return "{" + k + "}"


def schedule_callouts(run, step: "Step", phase_start: float, durs: list[float], timing: "Timing") -> list[Callout]:
    """Register the phase's callouts with their moments (the spoken word, from the real sentence durations)."""
    out = []
    if getattr(run, "key", None) != script.EXPLAINER_KEY:   # only the general-audience video carries callouts
        return out
    for c in cues.APP_CUES.get(step.phase, []):
        if c.sent >= len(step.sentences):
            continue
        starts, t = [], phase_start
        for d in durs:
            starts.append(t)
            t += d + GAP
        t0 = cues.moment(starts[c.sent], durs[c.sent], step.sentences[c.sent], c.anchor(LANG)) + c.delay
        timing.cues.append({"phase": step.phase, "id": c.id, "t0": t0, "sent": c.sent,
                            "start": starts[c.sent], "end": starts[c.sent] + durs[c.sent]})
        out.append(Callout(c.id, step.phase, c.target, c.label, t0, c.life))
    run.st.callouts.extend(out)
    return out


def _xywh(r) -> tuple:
    return (round(r.x(), 1), round(r.y(), 1), round(r.width(), 1), round(r.height(), 1))


def probe_callouts(run, pending: list[Callout], timing: "Timing", done: int = 0) -> None:
    """Dry run: resolve every callout whose widget is on screen now (before and after each act) and log where its
    outline and chip went, with what is really under the outline (an independent check of the target). ``done``
    is the number of the phase's acts that have run, logged as ``after_acts``."""
    from PySide6.QtCore import QPoint
    for co in pending:
        if co.shown_at is not None:
            continue
        tg = resolve_target(run, co.target)
        if not tg.rects:
            continue
        co.shown_at = 0.0
        label = callout_label(run, co.label)
        rows, heads = view_obstacles(tg.view)
        box, how = place_chip(tg.rects, rows, heads, screen_rect(run), *chip_size(_chip_font(run.win), label),
                              inside=_viewport_of(tg.view))
        top = tg.widget.window()
        on_target, cells = True, []
        for r in tg.rects:
            c = r.center()
            hit = top.childAt(top.mapFromGlobal(c)) or top
            on_target &= hit is tg.widget or tg.widget.isAncestorOf(hit)
            if tg.view is not None and tg.widget is tg.view.viewport():
                idx = tg.view.indexAt(tg.view.viewport().mapFromGlobal(QPoint(c)))
                cells.append([idx.row(), idx.column(), str(idx.data() or "")])
        timing.callouts.append({
            "phase": co.phase, "id": co.id, "target": co.target, "label": label, "after_acts": done,
            "rects": [_xywh(r) for r in tg.rects],
            "widget": type(tg.widget).__name__, "widget_rect": _xywh(_qrect_of(tg.widget)),
            "window": _xywh(_qrect_of(top)), "on_target": bool(on_target), "cells": cells,
            "view": type(tg.view).__name__ if tg.view is not None else None,
            "r2_col": _column(tg.view, "R2") if hasattr(tg.view, "horizontalHeaderItem") else -1,
            "rows": [_xywh(o) for o in rows], "heads": [_xywh(o) for o in heads], "screen": _xywh(screen_rect(run)),
            "chip": _xywh(box), "chip_how": how,
            "viewport": _xywh(_viewport_of(tg.view)) if _viewport_of(tg.view) is not None else None})


COLOURS = ("#e11d74", "#ff7a1a", "#7c3aed", "#0891b2")


def target_taken(callouts: list[Callout], co: Callout, now: float) -> bool:
    """True while another callout on the same target is on screen: ``co`` waits its turn instead of drawing its
    chip on top of the other one (the terms and pairs callouts both wait for the fitted Pareto, which comes after
    both words, and would otherwise appear at the same moment in the same place)."""
    return any(o is not co and o.target == co.target and o.shown_at is not None and 0 <= now - o.shown_at <= o.life
               for o in callouts)


def _paint_callouts(self, painter) -> None:
    """Pulsing outlines + labels of the callouts alive now (``Stage.paint_callouts``)."""
    from PySide6.QtCore import QPointF, QRectF, Qt
    from PySide6.QtGui import QColor, QPen
    if not self.callouts or self.fast or self.geometry is None or getattr(self, "run", None) is None:
        return
    now, origin = self.now(), QPointF(self.geometry.topLeft())
    painter.setRenderHint(painter.RenderHint.Antialiasing)
    for i, co in enumerate(self.callouts):
        if now < co.t0 or now > co.t0 + co.life + 6.0:
            continue
        if co.shown_at is None and target_taken(self.callouts, co, now):
            continue
        tg = resolve_target(self.run, co.target)
        if not tg.rects:
            continue
        if co.shown_at is None:
            co.shown_at = now
        age = now - co.shown_at
        if age > co.life:
            continue
        pop = min(1.0, age / 0.15)                 # fully opaque within 0.15 s
        fade = min(1.0, (co.life - age) / 0.35)
        a = max(0.0, min(1.0, fade)) * pop
        col = QColor(COLOURS[i % len(COLOURS)])
        pulse = 3 * math.sin(age * 9) + 6 * (1 - min(1.0, age / 0.3))
        for r in tg.rects:
            q = QRectF(r.x() - origin.x() - pulse, r.y() - origin.y() - pulse, r.width() + 2 * pulse, r.height() + 2 * pulse)
            fill = QColor(col)
            fill.setAlphaF(0.12 * a)
            painter.setBrush(fill)
            c2 = QColor(col)
            c2.setAlphaF(a)
            painter.setPen(QPen(c2, 5))
            painter.drawRoundedRect(q, 8, 8)
        label = callout_label(self.run, co.label)
        f = _chip_font(self.win)
        w, h = chip_size(f, label)
        box, _how = place_chip(tg.rects, *view_obstacles(tg.view), self.geometry, w, h, inside=_viewport_of(tg.view))
        box = box.translated(-origin)
        tgt = QRectF(tg.rects[0]).translated(-origin)
        for r in tg.rects[1:]:
            tgt = tgt.united(QRectF(r).translated(-origin))
        # pointer: from the chip's nearest edge to the target's nearest edge
        cc = box.center()
        tip = QPointF(min(max(cc.x(), tgt.left()), tgt.right()), min(max(cc.y(), tgt.top()), tgt.bottom()))
        base = QPointF(min(max(tip.x(), box.left() + 20), box.right() - 20), min(max(tip.y(), box.top()), box.bottom()))
        bg = QColor(col)
        bg.setAlphaF(0.96 * a)
        painter.setPen(QPen(bg, 4, Qt.SolidLine, Qt.RoundCap))
        painter.drawLine(base, tip)
        painter.setPen(Qt.NoPen)
        painter.setBrush(bg)
        painter.drawEllipse(tip, 6, 6)
        painter.drawRoundedRect(box, 23, 23)
        painter.setFont(f)
        t = QColor("#ffffff")
        t.setAlphaF(a)
        painter.setPen(t)
        painter.drawText(box, int(Qt.AlignCenter), label)


def _live_row_callouts(self) -> list:
    """The worksheet row callouts due now and not yet over (the ones whose rows must stay on screen)."""
    if not self.callouts or self.fast or getattr(self, "run", None) is None:
        return []
    now = self.now()
    return [co for co in self.callouts if co.target.startswith("ws_") and co.t0 <= now <= co.t0 + co.life + 6.0
            and (co.shown_at is None or now - co.shown_at <= co.life)]


def _reveal_callouts(self) -> None:
    """A due row callout may name worksheet rows scrolled out of view (the 1080p sheet shows about 16 of 27 rows):
    keep them scrolled in while the callout lives, so the outline appears and stays."""
    for co in self.live_row_callouts():
        resolve_target(self.run, co.target, reveal=True)


def _hold_for_callouts(self, table, row: int, col: int, limit: float = 4.0) -> None:
    """The fill step waits here while a live row callout keeps the sheet away from the cell it is about to type
    (typing would scroll the outlined rows out again); at most ``limit`` seconds, the fill's pacing catches up."""
    end = self.now() + limit
    while self.live_row_callouts() and self.now() < end:
        self.reveal_callouts()
        vis = table.visualRect(table.model().index(row, col))
        if table.viewport().rect().contains(vis):
            return
        self.tick()


Stage.paint_callouts = _paint_callouts
Stage.reveal_callouts = _reveal_callouts
Stage.live_row_callouts = _live_row_callouts
Stage.hold_for_callouts = _hold_for_callouts

# ----------------------------------------------------------------------------------------------- the scenario steps

@dataclass
class Step:
    phase: str
    sentences: list[str]
    acts: list[Callable] = field(default_factory=list)   # each act(budget_seconds); paced over the sentences
    at: dict[int, str] = field(default_factory=dict)      # act index -> app cue whose spoken word starts that act


# Acts that start on a spoken word instead of on their even share of the phase (only where the phase has callouts,
# i.e. the 09_cake recording): the fit and the optimisation run when the narrator says so, so the results exist
# before the sentence names them; the fill starts when the worksheet is named and gets the rest of the phase.
ACT_AT = {"data": {1: "w_sheet"}, "fit": {1: "m_fit"}, "optimum": {2: "o_ask"}}


def act_starts(step: Step, total: float, words: dict[str, float]) -> list[float]:
    """Seconds after the phase start at which each act begins. Evenly spaced (``total / len(acts)``) unless
    ``step.at`` ties an act to a cue whose word moment (``words``: cue id -> seconds into the phase) is known; an
    untied act between tied ones never starts after the next tied act. Starts never decrease."""
    n = max(1, len(step.acts))
    out = [total * i / n for i in range(len(step.acts))]
    tied = {i: words[c] for i, c in step.at.items() if c in words and 0 <= i < len(out)}
    out = [min(max(0.0, tied.get(i, s)), total) for i, s in enumerate(out)]
    for i in range(len(out) - 2, -1, -1):   # an untied act waits no longer than the next act's start
        if i not in tied:
            out[i] = min(out[i], out[i + 1])
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1])
    return out


OBJECTIVE = {"tablet": "characterization", "helicopter_screening": "screening", "cress": "screening"}


class Run:
    """Everything a scenario run touches: the window, the stage and the scenario files."""

    def __init__(self, win, st: Stage, folder: Path):
        self.win, self.st, self.folder = win, st, folder
        self.key = key_of(folder.name)
        self.design = read_json(folder, "design.json")
        self.fit = read_json(folder, "fit.json")
        self.opt = read_json(folder, "optimize.json")
        self.data = read_csv(folder / "data.csv")
        self.design_csv = read_csv(folder / "design.csv")
        self.wiz = None
        self.facts = st.facts


def build_steps(run: Run) -> list[Step]:
    """The scenario as a list of narrated steps. One list for the dry run and for the recording."""
    from doe_gui.mainwindow import ANALYSIS, OPTIMIZE, WORKSHEET
    from doe_gui.pages.analysis_page import AnalysisPage
    from doe_gui.pages.optimize_page import OptimizePage
    from doe_gui.pages.worksheet_page import WorksheetPage

    win, st, d, f, o = run.win, run.st, run.design, run.fit, run.opt
    dd = d["design"]
    narr = narration_for(run.key)
    derived = f.get("derived", {})

    def intro_act(_b):
        action = win.toolbar_actions[0]
        w = win.toolbar.widgetForAction(action)
        if w is not None:
            st.goto(st.centre(w), 0.8)
            st.ripple()
        run.wiz = win.new_design()
        run.wiz.project.design["seed"] = dd["seed"]   # the design of design.csv, row for row
        st.place_dialog(run.wiz)
        st.wait(0.6)

    def objective_act(_b):
        wiz = run.wiz
        st.click(wiz.tiles[OBJECTIVE.get(run.key, "rsm")])
        st.click(wiz.next_btn)

    def responses_acts() -> list[Callable]:
        acts = []
        goals = o["goals"]

        def one(i, name):
            def act(_b):
                grid = run.wiz.responses
                t = grid.table
                st.set_cell(t, i, 0, name)
                g = goals.get(name)
                if name in derived:
                    st.set_cell(t, i, 8, derived[name])
                if g:
                    st.pick(t.cellWidget(i, 4), g["goal"])
                    for col, k in ((5, "low"), (6, "target"), (7, "high")):
                        if k in g:
                            st.set_cell(t, i, col, str(g[k]))
            return act

        for i, name in enumerate(f["responses"]):
            acts.append(one(i, name))
        acts.append(lambda _b: st.click(run.wiz.next_btn))
        return acts

    def factor_acts() -> list[Callable]:
        acts = []

        def one(i, fac):
            def act(_b):
                t = run.wiz.factors.table
                st.set_cell(t, i, 0, fac["name"])
                if fac.get("kind") == "categorical":
                    st.pick(t.cellWidget(i, 3), "categorical")
                    st.set_cell(t, i, 4, ", ".join(fac["levels"]))
                else:
                    st.set_cell(t, i, 4, f"{fac['low']} - {fac['high']}")
            return act

        for i, fac in enumerate(d["factors"]):
            acts.append(one(i, fac))
        if dd.get("constraints"):
            def constraint(_b):
                wiz = run.wiz
                st.click(wiz.constraint_check)
                if not wiz.project.constraints:   # ticking the box already adds the first empty row
                    st.click(wiz.constraints.add_btn)
                st.settle()
                t = wiz.constraints.table
                names = wiz.constraints.names()
                for c in dd["constraints"]:
                    for n, v in c["coefficients"].items():
                        st.set_cell(t, 0, names.index(n), str(v))
                    st.set_cell(t, 0, len(names) + 1, str(c["rhs"]))
            acts.append(constraint)
        return acts

    def wait_candidates():
        wiz = run.wiz
        st.wait_until(lambda: not wiz._recompute.isActive() and not wiz._busy)
        st.wait_tasks()
        st.settle()

    def design_acts() -> list[Callable]:
        def options(_b):
            wiz = run.wiz
            st.click(wiz.next_btn)   # factors -> design: the candidates compute while the design phase is spoken
            wait_candidates()
            if dd.get("model") and wiz.model_combo.findData(dd["model"]) >= 0:
                st.pick(wiz.model_combo, dd["model"])
            cp = dd.get("center_points", 0)
            if wiz.center_spin.value() != cp:
                st.goto(st.centre(wiz.center_spin))
                st.ripple()
                wiz.center_spin.setValue(cp)
            if dd["type"] == "d_optimal":
                st.goto(st.centre(wiz.dopt_runs))
                st.ripple()
                wiz.dopt_runs.setValue(dd["runs"])
            if dd["type"] == "plackett_burman":
                st.pick(wiz.pb_combo, dd["runs"])
            wait_candidates()

        def choose(_b):
            wiz = run.wiz
            pick = None
            for c in (wiz.candidates or {}).get("candidates", []):
                r = c["request"]
                if r["type"] == dd["type"] and (not dd.get("variant") or r.get("variant") == dd["variant"]) \
                        and (dd["type"] != "fractional_factorial" or r.get("p", dd["p"]) == dd["p"]):
                    pick = c["key"]
                    break
            if pick is None:
                raise RuntimeError(f"no candidate for {dd['type']}")
            wiz.select_candidate(pick)
            it = wiz.table.currentItem()
            if it is not None and not st.fast:
                st.goto(wiz.table.viewport().mapToGlobal(wiz.table.visualItemRect(it).center()))
                st.ripple()
            st.settle()
            st.wait(0.5)

        def go(_b):
            st.click(run.wiz.next_btn)
            st.wait(0.8)

        def finish(_b):
            wiz = run.wiz
            st.goto(st.centre(wiz.finish_btn))
            st.ripple()
            wiz.finish()
            st.wait_tasks()
            st.settle()
            st.wait(0.8)

        return [options, choose, go, finish]

    def data_acts() -> list[Callable]:
        def fill(budget):
            ws = win.page(WorksheetPage)
            st.settle()
            rows = ws.rows
            factor_names = [x["name"] for x in d["factors"]]
            resp = [r for r in f["responses"] if r not in derived]
            todo = list(run.data)
            order = []
            for r, row in enumerate(rows):
                for j, rec in enumerate(todo):
                    if all(_same(row.get(n), rec[n]) for n in factor_names):
                        order.append((r, rec))
                        todo.pop(j)
                        break
                else:
                    order.append((r, None))
            by_order = {int(dr["run_order"]): dr for dr in run.design_csv}   # the random run order of design.csv
            run.facts["same_run_order"] = len(rows) == len(run.design_csv) and all(
                int(row["run_order"]) in by_order and int(by_order[int(row["run_order"])]["std_order"]) == int(row["std_order"])
                and all(_same(row.get(n), by_order[int(row["run_order"])][n]) for n in factor_names) for row in rows)
            run.facts["unmatched_rows"] = sum(1 for _, rec in order if rec is None)
            run.facts["unmatched_data"] = len(todo)
            per = max(0.0, (budget - 1.0) / max(1, len(order)))
            start = st.now()
            for k, (r, rec) in enumerate(order):
                if rec is None:
                    continue
                for name in resp:
                    c = ws.columns.index(name)
                    st.hold_for_callouts(ws.table, r, c)
                    st.goto(st.cell_point(ws.table, r, c), min(0.3, per))
                    ws.edit_cell(r, c, rec[name])
                    st.settle(4)
                if not st.fast:   # paced against the start, so a hold for a callout is made up by the rows after it
                    st.wait(max(0.0, start + (k + 1) * per - st.now()))
            st.settle()
            run.facts["design_matches"] = run.facts["unmatched_rows"] == 0 and run.facts["unmatched_data"] == 0

        return [lambda _b: st.go_to(win, WORKSHEET), fill]

    def fit_acts() -> list[Callable]:
        def go(_b):
            st.go_to(win, ANALYSIS)

        def do_fit(_b):
            page = win.page(AnalysisPage)
            st.click(page.fit_btn)
            st.wait_tasks()
            page.wait_charts()
            st.settle()
            st.wait(1.0)
            run.facts["summary"] = _table_text(page.summary_table)
            run.facts["summary_header"] = [page.summary_table.horizontalHeaderItem(c).text()
                                           for c in range(page.summary_table.columnCount())]
            run.facts["refine"] = _table_text(page.refine_table)
            run.facts["refine_checked"] = page.refine_check.isChecked()

        return [go, do_fit]

    def optimum_acts() -> list[Callable]:
        def go(_b):
            st.go_to(win, OPTIMIZE)

        def mc(_b):
            page = win.page(OptimizePage)
            m = o.get("monte_carlo")
            if not m:
                return
            for name, dist in m["distributions"].items():
                names = [page.factor_table.item(i, 0).text() for i in range(page.factor_table.rowCount())]
                row = next(i for i, n in enumerate(names) if n.endswith(name) or n == name)
                st.pick(page.factor_table.cellWidget(row, 4), dist["type"])
                st.set_cell(page.factor_table, row, 5, str(dist["sd"]))
            if not page.mc_check.isChecked():   # a distribution on a factor may already tick it
                st.click(page.mc_check)
            page.mc_n.setValue(m["n"])
            page.mc_seed.setValue(m["seed"])
            page.noise_check.setChecked(bool(m.get("residual_noise", True)))

        def go_opt(_b):
            page = win.page(OptimizePage)
            st.click(page.opt_btn)
            st.wait_tasks()
            page.wait_charts()
            st.settle()
            st.wait(1.0)
            run.facts["best"] = _table_dict(page.best_table)
            run.facts["pred"] = _table_dict(page.pred_table)
            run.facts["desirability"] = page.desir_label.text()
            run.facts["pof"] = page.pof_label.text()
            run.facts["goals"] = _table_text(page.goal_table)

        def show(_b):
            st.wait(0.5)
            page = win.page(OptimizePage)
            page.scroll.verticalScrollBar().setValue(0)
            st.settle()

        return [go, mc, go_opt, show]

    acts = {"intro": [intro_act], "objective": [objective_act], "responses": responses_acts(),
            "factors": factor_acts(), "design": design_acts(), "data": data_acts(), "fit": fit_acts(),
            "optimum": optimum_acts(), "outro": [lambda _b: st.wait(0.5)]}
    return [Step(ph, narr[ph], acts[ph], ACT_AT.get(ph, {})) for ph in PHASES]


def _same(a, b) -> bool:
    if isinstance(a, str) or isinstance(b, str):
        return str(a) == str(b)
    try:
        return abs(float(a) - float(b)) < 1e-9 * max(1.0, abs(float(b)))
    except (TypeError, ValueError):
        return False


def _table_text(table) -> list[list[str]]:
    rows = []
    for r in range(table.rowCount()):
        rows.append([(table.item(r, c).text() if table.item(r, c) else "") for c in range(table.columnCount())])
    return rows


def _table_dict(table) -> dict[str, list[str]]:
    return {row[0]: row[1:] for row in _table_text(table) if row}


# ----------------------------------------------------------------------------------------------- running

@dataclass
class Timing:
    """Wall-clock moment (``time.time()``) at which each sentence started, with its duration."""
    sentences: list[tuple[float, str, float]] = field(default_factory=list)
    phases: list[str] = field(default_factory=list)
    cues: list[dict] = field(default_factory=list)       # every callout cue: phase, id, moment, its sentence's window
    callouts: list[dict] = field(default_factory=list)   # dry run: the rects each callout resolved to (global)
    acts: list[dict] = field(default_factory=list)       # per phase: the planned clock moment each act starts


def run_steps(run: Run, steps: list[Step], duration_of: Callable[[str], float], timing: Timing | None = None) -> Timing:
    """Execute the steps: each sentence is "spoken" back to back while the phase's acts are paced over it."""
    timing = timing or Timing()
    st = run.st
    for step in steps:
        timing.phases.append(step.phase)
        durs = [duration_of(s) for s in step.sentences]
        total = sum(durs) + GAP * len(durs)
        phase_start = st.now()
        wall0 = phase_start
        offset = 0.0
        for s, dur in zip(step.sentences, durs):
            timing.sentences.append((wall0 + offset, s, dur))
            offset += dur + GAP
        slot = total / max(1, len(step.acts))
        st.pace = min(1.0, max(0.3, slot / ACT_NATURAL))   # a phase with many acts and little speech moves faster
        st.run = run
        pending = schedule_callouts(run, step, phase_start, durs, timing)
        delay = {c.id: c.delay for c in cues.APP_CUES.get(step.phase, [])}
        starts = act_starts(step, total, {co.id: co.t0 - delay.get(co.id, 0.0) - phase_start for co in pending})
        ends = starts[1:] + [total]
        timing.acts.append({"phase": step.phase, "starts": [phase_start + s for s in starts]})
        if st.fast:
            probe_callouts(run, pending, timing, 0)
        for i, act in enumerate(step.acts):
            act(ends[i] - starts[i])
            if st.fast:
                probe_callouts(run, pending, timing, i + 1)
            if not st.fast:
                st.drift(max(0.0, phase_start + ends[i] - st.now()))
        if not st.fast:
            st.drift(max(0.0, phase_start + total - st.now()))
    return timing


def make_window(tmp: Path, st_factory):
    """The app window with isolated settings. Returns (app, win, settings)."""
    from PySide6.QtCore import QSettings
    os.environ["DOE_LANG"] = LANG   # the UI follows --lang; must be set before doe_gui is imported
    from doe_gui.app import make_app
    from doe_gui.mainwindow import START, MainWindow

    app = make_app()
    settings = QSettings(str(tmp / "settings.ini"), QSettings.IniFormat)
    settings.setValue("theme", "vivid")   # the app default, whatever the OS colour scheme is
    win = MainWindow(settings=settings, interactive=False)
    return app, win, START


def run_scenario(folder: Path, fast: bool, geometry=None, duration_of=None, tmp: Path | None = None,
                 on_ready: Callable | None = None, hold: float = 3.0, sink=None) -> tuple[dict, Timing]:
    """Drive one scenario; ``fast`` is the dry run. ``on_ready`` (recording) is called once the window is up and
    returns after the capture started. Returns (facts, timing)."""
    from PySide6.QtCore import Qt
    own = tmp is None
    tmp = Path(tempfile.mkdtemp(prefix="doe-footage-")) if own else tmp
    try:
        app, win, START = make_window(tmp, None)
        st = Stage(app, fast, geometry, sink)
        st.win = win
        if not fast:
            if sink is None:   # the real secondary screen: a frameless window that fills it
                win.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
                win.setAttribute(Qt.WA_ShowWithoutActivating)
            win.setGeometry(geometry)
        else:
            win.resize(1600, 900)
        win.show()
        win.go_to(START)
        st.wait(1.2)
        if on_ready:
            on_ready()
        run = Run(win, st, folder)
        steps = build_steps(run)
        timing = run_steps(run, steps, duration_of or estimate_duration)
        st.wait(hold)
        timing.end = st.now()
        facts = dict(st.facts)
        facts["messages"] = list(getattr(win, "messages", []))
        facts["project_name"] = win.project.name if hasattr(win.project, "name") else ""
        from doe_gui import i18n
        facts["ui_lang"] = i18n.language()   # the dry run proves the UI really followed --lang
        return facts, timing
    finally:
        try:
            if "st" in locals() and st.overlay:
                st.overlay.close()
            if "win" in locals():
                win.close()
        except Exception:   # noqa: BLE001 - cleanup only
            pass
        if own:
            shutil.rmtree(tmp, ignore_errors=True)


# ----------------------------------------------------------------------------------------------- capture and mux

def secondary_geometry(index: int | None = None):
    """Geometry (logical == physical on the secondary monitor at 100 % scale) of the screen to record."""
    from PySide6.QtWidgets import QApplication
    screens = QApplication.screens()
    primary = QApplication.primaryScreen()
    if index is not None:
        scr = screens[index]
    else:
        others = [s for s in screens if s != primary]
        if not others:
            raise SystemExit("only one screen found: refusing to record the primary monitor (use --screen N)")
        scr = others[0]
    if scr == primary:
        raise SystemExit("refusing to record the primary monitor")
    g = scr.geometry()
    ratio = scr.devicePixelRatio()
    if (g.width(), g.height()) != (1920, 1080) or ratio != 1.0:
        raise SystemExit(f"screen {scr.name()} is {g.width()}x{g.height()} at scale {ratio}: need 1920x1080 at 100 %")
    return g


def capture_command(geometry, out: Path) -> list[str]:
    return ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "gdigrab", "-framerate", str(FPS),
            "-use_wallclock_as_timestamps", "1", "-draw_mouse", "0", "-offset_x", str(geometry.x()),
            "-offset_y", str(geometry.y()), "-video_size", f"{geometry.width()}x{geometry.height()}",
            "-i", "desktop", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14", "-pix_fmt", "yuv420p",
            "-copyts", str(out)]


def first_pts(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=start_time",
                          "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def mux_command(raw: Path, timing: Timing, voice: Voice, t0: float, out: Path, duration: float) -> list[str]:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw)]
    parts = []
    for i, (start, text, _dur) in enumerate(timing.sentences, 1):
        cmd += ["-i", str(voice.path(text))]
        ms = max(0, int(round((start - t0) * 1000)))
        parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={ms}:all=1[a{i}]")
    n = len(timing.sentences)
    mix = "".join(f"[a{i}]" for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0:duration=longest,apad[aout]"
    video = f"[0:v]fps={FPS},scale=1920:1080:flags=lanczos,format=yuv420p[v]"
    cmd += ["-filter_complex", ";".join([video] + parts + [mix]), "-map", "[v]", "-map", "[aout]", "-t", f"{duration:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-movflags", "+faststart", str(out)]
    return cmd


def grab_command(out: Path) -> list[str]:
    """ffmpeg reading raw frames from a pipe (the grab mode)."""
    return ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
            "-video_size", "1920x1080", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "14", "-pix_fmt", "yuv420p", str(out)]


def screen_capture_works(geometry) -> bool:
    """Probe: can ffmpeg read the screen at all (a locked or non-interactive session cannot)?"""
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "gdigrab", "-framerate", "5",
                            "-offset_x", str(geometry.x()), "-offset_y", str(geometry.y()), "-video_size",
                            f"{geometry.width()}x{geometry.height()}", "-i", "desktop", "-frames:v", "2", "-f", "null",
                            "-"], capture_output=True, text=True)
    return probe.returncode == 0


def record(folder: Path, voice: Voice, geometry, mode: str = "screen", keep: Path | None = None,
           runner: Callable = None, spawn: Callable = subprocess.Popen, mux: Callable = subprocess.run,
           out: Path | None = None, hold: float = 3.0) -> Path:
    """Record one scenario to ``<folder>/footage.mp4`` (``footage_tr.mp4`` for Turkish) or ``out``. ``mode``: "screen" (gdigrab of ``geometry`` in
    real time) or "grab" (frames rendered by Qt on a virtual clock, nothing on any monitor). ``runner``/``spawn``/
    ``mux`` are injectable so the tests can run this exact path without ffmpeg; ``hold`` is the still end."""
    runner = runner or run_scenario
    out = out or folder / footage_name()
    work = Path(tempfile.mkdtemp(prefix="doe-footage-"))
    raw = work / "raw.mkv"
    proc = None
    sink = None

    def start_capture():
        nonlocal proc
        proc = spawn(capture_command(geometry, raw), stdin=subprocess.PIPE)
        time.sleep(1.5)

    try:
        if mode == "grab":
            proc = spawn(grab_command(raw), stdin=subprocess.PIPE)
            sink = proc.stdin
        facts, timing = runner(folder, False, geometry, duration_of=voice.duration, tmp=work,
                               on_ready=start_capture if mode == "screen" else None, sink=sink, hold=hold)
    finally:
        if proc is not None:
            try:
                if mode == "grab":
                    proc.stdin.close()
                else:
                    proc.stdin.write(b"q")
                    proc.stdin.flush()
            except OSError:
                pass
            proc.wait(timeout=600)
    if mode == "grab":
        t0 = 0.0
    else:
        t0 = first_pts(raw)
        if t0 < 1e8:    # relative timestamps: the capture does not carry the wall clock; cannot align the narration
            raise RuntimeError("capture timestamps are not wall-clock; cannot align the narration")
    duration = max(timing.end - t0, 1.0)
    mux(mux_command(raw, timing, voice, t0, out, duration), check=True)
    if keep:
        shutil.copy(raw, keep / f"{folder.name}.raw.mkv")
    shutil.rmtree(work, ignore_errors=True)
    return out


# ----------------------------------------------------------------------------------------------- explainer video

APP_HOLD = 1.5   # the app part of an explained video ends shorter: the recipe card follows, not the end


def motion():
    mg = _load("motion_graphics", TUT / "motion_graphics.py")
    mg.set_lang(LANG)   # drawn texts and scene sentences follow --lang
    return mg


def explainer_parts(duration_of: Callable[[str], float]):
    """The motion-graphics scenes before and after the app part (``EXPLAINER_ORDER`` around "app")."""
    mg = motion()
    order = list(script.EXPLAINER_ORDER)
    i = order.index("app")
    return mg.timeline(order[:i], duration_of), mg.timeline(order[i + 1:], duration_of, last_hold=mg.END_HOLD)


def concat_command(parts: list[Path], out: Path) -> list[str]:
    """Join the narrated parts (each H.264 + mono AAC) into the final video, re-encoded once."""
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for part in parts:
        cmd += ["-i", str(part)]
    pre = [f"[{i}:v]fps={FPS},scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p[v{i}];"
           f"[{i}:a]aresample=48000,aformat=channel_layouts=mono[a{i}]" for i in range(len(parts))]
    joined = "".join(f"[v{i}][a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[v][a]"
    cmd += ["-filter_complex", ";".join(pre + [joined]), "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
            "-preset", "medium", "-crf", "20", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", str(out)]
    return cmd


def record_explained(folder: Path, voice: Voice, geometry, mode: str = "screen", runner: Callable = None,
                     spawn: Callable = subprocess.Popen, mux: Callable = subprocess.run, render: Callable = None) -> Path:
    """The general-audience video: narrated motion graphics, the app recording (``record``, unchanged), the recipe
    card; joined into ``<folder>/footage.mp4``."""
    mg = motion()
    work = Path(tempfile.mkdtemp(prefix="doe-explainer-"))
    if render is None:
        renderer = mg.Renderer(mg.load_facts(folder))
        render = lambda scenes, path: mg.render_video(renderer, scenes, path, spawn=spawn)   # noqa: E731
    before, after = explainer_parts(voice.duration)
    parts = []
    for name, scenes in (("explainer", before), ("card", after)):
        silent, voiced = work / f"{name}.mkv", work / f"{name}.mp4"
        render(scenes, silent)
        end = scenes[-1].offset + scenes[-1].frames / FPS
        mux(mux_command(silent, Timing(sentences=mg.sentence_times(scenes)), voice, 0.0, voiced, end), check=True)
        parts.append(voiced)
    app = record(folder, voice, geometry, mode, runner=runner, spawn=spawn, mux=mux, out=work / "app.mp4",
                 hold=APP_HOLD)
    out = folder / footage_name()
    mux(concat_command([parts[0], app, parts[1]], out), check=True)
    shutil.rmtree(work, ignore_errors=True)
    return out


def explainer_dry_run(folder: Path, stride: int = 10) -> dict:
    """Render the explainer scenes offscreen (every ``stride``-th frame) with estimated voice durations; returns
    the scene list and what the recipe card shows."""
    mg = motion()
    renderer = mg.Renderer(mg.load_facts(folder))
    before, after = explainer_parts(estimate_duration)
    sizes = []
    n = mg.render_segment(renderer, before + after, lambda b: sizes.append(len(b)), stride=stride)
    log = []
    card = after[-1]
    renderer.frame(card, card.duration - 1 / FPS, log)
    return {"scenes": [[s.key, s.frames] for s in before + after], "rendered": n, "frame_bytes": sorted(set(sizes)),
            "sentences": [s for sc in before + after for s in sc.sentences],
            "card": [e["text"] for e in log if "text" in e]}


# ----------------------------------------------------------------------------------------------- join

def segments(lang: str) -> list[Path]:
    """The nine per-scenario videos of ``lang`` in folder-number order; a missing one is an error."""
    folders = scenarios()
    paths = [folder / footage_name(lang) for folder in folders.values()]
    missing = [str(p.relative_to(TUT)) if p.is_relative_to(TUT) else str(p) for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError(f"cannot join: missing {len(missing)} segment(s): {', '.join(missing)}")
    return paths


def join_command(parts: list[Path], out: Path) -> list[str]:
    """One video from all segments: same re-encoding concat as the explained video, audio stays in sync."""
    return concat_command(parts, out)


def join(lang: str, run: Callable = subprocess.run) -> Path:
    parts = segments(lang)
    out = joined_path(lang)
    run(join_command(parts, out), check=True)
    return out


# ----------------------------------------------------------------------------------------------- command line

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--all", action="store_true", help="every scenario")
    ap.add_argument("--scenario", action="append", default=[], metavar="NN_KEY", help="e.g. 01_tablet (repeatable)")
    ap.add_argument("--dry-run", action="store_true", help="drive the GUI offscreen: no ffmpeg, no text to speech")
    ap.add_argument("--voice-id", default=None, help=f"ElevenLabs voice id (default: env {VOICE_ENV}; never committed)")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help=f"{DEFAULT_MODEL} (text-to-dialogue) or {LEGACY_MODEL} (text-to-speech)")
    ap.add_argument("--tempo", type=float, default=DEFAULT_TEMPO,
                    help="ffmpeg atempo factor applied to every sentence after synthesis (default %(default)s)")
    ap.add_argument("--lang", choices=LANGS, default="en",
                    help="UI and narration language; tr writes footage_tr.mp4 (default en)")
    ap.add_argument("--join", action="store_true",
                    help="join the nine footage[_tr].mp4 of --lang into tutorials/<lang>_all.mp4 and exit")
    ap.add_argument("--capture", choices=("auto", "screen", "grab"), default="auto",
                    help="screen: ffmpeg gdigrab of the secondary monitor; grab: Qt renders the frames offscreen "
                         "(no monitor needed); auto: screen when ffmpeg can read it, else grab")
    ap.add_argument("--screen", type=int, default=None, help="index of the screen to record (default: the non-primary one)")
    ap.add_argument("--list", action="store_true", help="list the scenarios and exit")
    ap.add_argument("--facts-json", type=Path, default=None, metavar="FILE",
                    help="dry run: also write the on-screen numbers and the spoken sentences of every scenario here")
    a = ap.parse_args(argv)
    set_lang(a.lang)
    found = scenarios()
    if a.list:
        print("\n".join(found))
        return 0
    if a.join:
        if shutil.which("ffmpeg") is None:
            ap.error("ffmpeg not found")
        try:
            out = join(a.lang)
        except FileNotFoundError as e:
            ap.error(str(e))
        print(f"{out} ({ffprobe_duration(out):.1f} s)")
        return 0
    if a.tempo <= 0.5 or a.tempo > 2.0:
        ap.error("--tempo must be in (0.5, 2.0]")
    chosen = list(found) if a.all else a.scenario
    if not chosen:
        ap.error("give --all or --scenario NN_KEY")
    for name in chosen:
        if name not in found:
            ap.error(f"unknown scenario {name!r}; known: {', '.join(found)}")
    try:
        check_narration([key_of(n) for n in chosen], a.lang)
    except RuntimeError as e:
        ap.error(str(e))
    voice_id = a.voice_id or os.environ.get(VOICE_ENV, "")
    if not a.dry_run and not voice_id:
        ap.error(f"no voice id: pass --voice-id or set {VOICE_ENV} (the id is not stored in the repo)")
    voice = Voice(voice_id, a.model, tempo=a.tempo)
    mode, geometry = "grab", None
    if a.dry_run or a.capture == "grab":
        os.environ["QT_QPA_PLATFORM"] = "offscreen"   # before any QApplication exists: nothing reaches a monitor
    if not a.dry_run:
        if shutil.which("ffmpeg") is None:
            ap.error("ffmpeg not found")
        if a.capture == "grab":
            from PySide6.QtCore import QRect
            geometry = QRect(0, 0, 1920, 1080)
        else:
            os.environ["DOE_LANG"] = LANG
            from doe_gui.app import make_app
            make_app()
            geometry = secondary_geometry(a.screen)
            if screen_capture_works(geometry):
                mode = "screen"
            elif a.capture == "screen":
                ap.error("ffmpeg cannot read the screen in this session (locked or non-interactive); use --capture grab")
            else:
                print("note: ffmpeg cannot read the screen in this session; rendering the frames offscreen instead")
                rest = list(argv if argv is not None else sys.argv[1:])
                cmd = [sys.executable, str(Path(__file__).resolve()), *rest, "--capture", "grab"]
                return subprocess.run(cmd, check=False).returncode   # a fresh process: the offscreen platform
    dumped = {}
    for name in chosen:
        if a.dry_run:
            facts, timing = run_scenario(found[name], True)
            dumped[name] = {"facts": facts, "phases": timing.phases, "sentences": [t for _, t, _ in timing.sentences],
                            "cues": timing.cues, "callouts": timing.callouts, "acts": timing.acts}
            if key_of(name) == script.EXPLAINER_KEY:
                dumped[name]["explainer"] = ex = explainer_dry_run(found[name])
                print(f"{name}: explainer dry run ok, {len(ex['scenes'])} scenes, {ex['rendered']} frames rendered")
            print(f"{name}: dry run ok, {len(timing.sentences)} sentences, optimum {facts.get('best')}")
        elif key_of(name) == script.EXPLAINER_KEY:
            out = record_explained(found[name], voice, geometry, mode)
            print(f"{name}: {out} ({ffprobe_duration(out):.1f} s, {mode}, with the explainer)")
        else:
            out = record(found[name], voice, geometry, mode)
            print(f"{name}: {out} ({ffprobe_duration(out):.1f} s, {mode})")
    if a.facts_json:
        a.facts_json.write_text(json.dumps(dumped, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    if not a.dry_run:
        print(f"ElevenLabs characters billed this run: {voice.billed} ({voice.calls} requests)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
