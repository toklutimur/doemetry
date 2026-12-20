# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Subprocess probe for ``tests/test_gui_i18n_sweep.py``: start the main window in the language given by
``DOE_LANG``, open the cake demo of that language, analyse and optimise it, visit every page (and every
Analysis tab) and print the texts a user can see as JSON on the last line: labels, buttons, check boxes,
group titles, combo entries, placeholders, table and tree headers and cells, the status bar. Project data
(names, levels, units, notes, file paths) is listed apart so the test can leave it out."""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtCore import QSettings, Qt  # noqa: E402
from PySide6.QtWidgets import (QAbstractButton, QAbstractItemView, QApplication, QComboBox, QGroupBox,  # noqa: E402
                               QLabel, QLineEdit, QTreeWidget, QWidget)

from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import ANALYSIS, MainWindow, OPTIMIZE, PAGE_CLASSES  # noqa: E402
from doe_gui.pages.analysis_page import AnalysisPage  # noqa: E402
from doe_gui.pages.optimize_page import OptimizePage  # noqa: E402
from doe_gui.start_page import StartPage  # noqa: E402

TAG = re.compile(r"<[^>]+>")


def _plain(text: str) -> str:
    return " ".join(TAG.sub(" ", text or "").replace("&nbsp;", " ").replace("&amp;", "&").split())


def _model_texts(view: QAbstractItemView) -> list[str]:
    model = view.model()
    if model is None:
        return []
    out = []
    for o in (Qt.Horizontal, Qt.Vertical):
        n = model.columnCount() if o == Qt.Horizontal else model.rowCount()
        for j in range(min(n, 60)):
            h = model.headerData(j, o, Qt.DisplayRole)
            if h is not None:
                out.append(str(h))
    if isinstance(view, QTreeWidget):
        it = view.invisibleRootItem()
        stack = [it.child(i) for i in range(it.childCount())]
        while stack:
            node = stack.pop()
            out += [node.text(c) for c in range(view.columnCount())]
            stack += [node.child(i) for i in range(node.childCount())]
        return out
    for i in range(min(model.rowCount(), 60)):
        for j in range(min(model.columnCount(), 30)):
            d = model.data(model.index(i, j), Qt.DisplayRole)
            if d is not None:
                out.append(str(d))
    return out


def visible_texts(root: QWidget) -> list[str]:
    out = []
    for w in root.findChildren(QWidget):
        if not w.isVisible():
            continue
        if isinstance(w, QLabel):
            out.append(_plain(w.text()))
        elif isinstance(w, QAbstractButton):
            out.append(w.text())
        elif isinstance(w, QGroupBox):
            out.append(w.title())
        elif isinstance(w, QComboBox):
            out += [w.itemText(i) for i in range(w.count())]
        elif isinstance(w, QLineEdit) and not w.text():
            out.append(w.placeholderText())
        if isinstance(w, QAbstractItemView) and not isinstance(w, QComboBox):
            out += _model_texts(w)
    return [t for t in out if t and t.strip()]


def main() -> None:
    app = make_app()
    tmp = tempfile.mkdtemp()
    win = MainWindow(settings=QSettings(str(Path(tmp) / "s.ini"), QSettings.IniFormat), interactive=False)
    win.resize(1400, 900)
    win.show()
    win.page(StartPage).demo_cards["cake"].open_button.click()
    win.tasks.wait(300)
    pages: dict[str, list[str]] = {}
    for i, (_, name) in enumerate(PAGE_CLASSES):
        win.go_to(i)
        app.processEvents()
        if i == ANALYSIS:
            ap = win.page(AnalysisPage)
            ap.run_fit()
            win.tasks.wait(300)
            app.processEvents()
            texts = []
            for t in range(ap.tabs.count()):
                ap.tabs.setCurrentIndex(t)
                app.processEvents()
                texts += visible_texts(win)
            pages[name] = texts
            continue
        if i == OPTIMIZE:
            op = win.page(OptimizePage)
            op.run_optimize()
            win.tasks.wait(300)
            app.processEvents()
        pages[name] = visible_texts(win) + [win.statusBar().currentMessage()]
    p = win.project
    data = set(p.factor_names + p.response_names + [p.name, p.notes or ""])
    for d in p.factors + p.responses:
        data.update(str(x) for x in (d.get("abbr"), d.get("unit"), *d.get("levels", [])) if x)
    for row in p.worksheet:
        data.update(str(v) for v in row.values() if isinstance(v, str))
    worksheet = win.page_by_name("WorksheetPage")
    print("PROBE" + json.dumps({"pages": pages, "data": sorted(data),
                                "worksheet_info": worksheet.info.text() if hasattr(worksheet, "info") else "",
                                "messages": [list(m) for m in win.messages]}, ensure_ascii=False))
    win.dirty = False
    win.close()
    QApplication.processEvents()


if __name__ == "__main__":
    main()
