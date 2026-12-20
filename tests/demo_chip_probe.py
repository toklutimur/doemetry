# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Subprocess probe for ``tests/test_gui_demos.py``: measure the demo cards' meta chip in the language given
by the environment (``DOE_LANG``) at both supported window sizes and print the measurements as JSON on the last
line. A language is fixed per process (module-level texts resolve at import), so each language needs its own
process; the German texts are the longest and are the real test of the chip's width."""

import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QSettings  # noqa: E402

from doe_gui import i18n, theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import START, MainWindow  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402

SIZES = [(1400, 900), (1024, 700)]


def main() -> None:
    app = make_app()
    tmp = tempfile.mkdtemp()
    win = MainWindow(settings=QSettings(str(Path(tmp) / "s.ini"), QSettings.IniFormat), interactive=False)
    pad = theme.SURFACE["chip_pad_h"]
    out = {"language": i18n.language(), "chip_pad_h": pad, "chips": []}
    for size in SIZES:
        win.resize(*size)
        win.show()
        win.go_to(START)
        for _ in range(12):
            app.processEvents()
        sp = win.page(StartPage)
        for key, card in sp.demo_cards.items():
            lab = card.meta_label
            shown = lab.shown_text() if hasattr(lab, "shown_text") else lab.text()
            fm = lab.fontMetrics()
            out["chips"].append({"key": key, "size": list(size), "columns": sp.demo_grid.columns,
                                 "card_width": card.width(), "card_height": card.height(),
                                 "label_width": lab.width(), "label_height": lab.height(),
                                 "full": lab.text(), "shown": shown, "tooltip": lab.toolTip(),
                                 "shown_px": fm.horizontalAdvance(shown) + 2 * pad,
                                 "full_px": fm.horizontalAdvance(lab.text()) + 2 * pad})
    print("PROBE" + json.dumps(out, ensure_ascii=False))
    win.deleteLater()


if __name__ == "__main__":
    main()
