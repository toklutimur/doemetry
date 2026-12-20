# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The Optimizasyon results card at 1400x900 (tutorials 08 and 06, every theme): both result tables show
every row and column with no scroll bar and no elided text, and the '(formülden)' marker of a response
computed from its formula is on screen."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from gui_support import dispose  # noqa: E402
from tutorial_support import fit_and_optimize, tutorial_project, window  # noqa: E402
from doe_gui import theme  # noqa: E402
from doe_gui.app import make_app  # noqa: E402


@pytest.fixture(scope="module")
def app():
    a = make_app()
    yield a
    theme.apply(a, theme.DEFAULT)


# --- 2. the results card at 1400x900 ---------------------------------------------------------------
def _fully_shown(t) -> None:
    h, v = t.horizontalHeader(), t.verticalHeader()
    assert t.rowCount() and t.columnCount()
    assert not t.horizontalScrollBar().isVisible() and not t.verticalScrollBar().isVisible()
    assert h.length() <= t.viewport().width() and v.length() <= t.viewport().height(), (h.length(), v.length())
    for j in range(t.columnCount()):
        # a column narrower than its content's size hint elides that content
        need = max(t.sizeHintForColumn(j), h.sectionSizeHint(j))
        assert t.columnWidth(j) >= need, (t.horizontalHeaderItem(j).text(), t.columnWidth(j), need)
    assert t.isVisible() and t.visibleRegion().boundingRect().size() == t.rect().size()


@pytest.mark.parametrize("theme_name", ["vivid", "dark", "light", "studio"])
@pytest.mark.parametrize("key", ["08_turning", "06_cookies"])
def test_result_tables_show_every_row_and_column_at_1400x900(app, tmp_path, key, theme_name):
    w = window(tmp_path, key + theme_name, theme_name)
    try:
        w.set_project(tutorial_project(key), None)
        _, op = fit_and_optimize(w, app)
        assert op.width() >= 1024 and w.size().width() == 1400
        for t in (op.best_table, op.pred_table):
            _fully_shown(t)
        assert op.best_table.rowCount() == len(w.project.factors)
        if key == "08_turning":
            names = [op.pred_table.item(i, 0).text() for i in range(op.pred_table.rowCount())]
            assert "RemovalRate (cm3/dk) (formülden)" in names   # the whole label, marker included, in view
    finally:
        dispose(w)
