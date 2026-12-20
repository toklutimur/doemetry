# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Subprocess probe for ``tests/test_gui_i18n.py``: start the main window in the language given by the
environment (``DOE_LANG``) and print its menu, toolbar, start-page and About texts as JSON on the last line.
A language is fixed per process, so a second language needs a second process."""

import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QLabel, QPushButton, QToolBar  # noqa: E402

from doe_gui import about, i18n  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402
from doe_gui.texts import DASH_RECENT_TIME  # noqa: E402


def main() -> None:
    make_app()
    tmp = tempfile.mkdtemp()
    win = MainWindow(settings=QSettings(str(Path(tmp) / "s.ini"), QSettings.IniFormat), interactive=False)
    win.resize(1400, 900)
    sp = win.page(StartPage)
    menus = [a.text() for a in win.menuBar().actions()]
    edit = [a.text() for a in win.menuBar().actions()[1].menu().actions() if a.text()]
    toolbar = [a.text() or a.toolTip() for tb in win.findChildren(QToolBar) for a in tb.actions() if a.text() or a.toolTip()]
    labels = [lab.text() for lab in sp.findChildren(QLabel) if lab.text()]
    # the buttons a user can see: the page keeps hidden holders (the analysis mode bar, the next-step bar)
    buttons = [b.text() for b in sp.findChildren(QPushButton) if b.text() and b.isVisibleTo(sp)]
    out = {"language": i18n.language(), "menus": menus, "edit": edit, "toolbar": toolbar, "labels": labels,
           "buttons": buttons, "time_format": DASH_RECENT_TIME, "window_title": win.windowTitle(), "search": win.search.placeholderText(),
           "about": about.about_html(), "about_title": win.show_about().windowTitle()}
    sp.demo_cards["cake"].open_button.click()   # the card opens the file of the UI language
    win.tasks.wait(300)
    out["demo"] = list(win.demo) if win.demo else None
    out["demo_project"] = {"name": win.project.name, "factors": win.project.factor_names,
                           "responses": win.project.response_names, "messages": list(win.messages)}
    print("PROBE" + json.dumps(out, ensure_ascii=False))
    win.deleteLater()


if __name__ == "__main__":
    main()
