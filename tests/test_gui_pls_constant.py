# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""PLS on a constant response: the engine's FitError ("PLS needs a response that varies ...") reaches a
Turkish user as Turkish text through ``texts.error_message`` (the function every GUI error box calls),
with no English engine text left in it, and the real window shows exactly that text."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from doe.design import full_factorial  # noqa: E402
from doe.fit import fit_response  # noqa: E402
from doe.fit.regression import FitError  # noqa: E402
from doe.terms import expand_model  # noqa: E402
from doe_gui.i18n import de, en  # noqa: E402
from doe_gui.texts import error_message  # noqa: E402

TURKISH = ("PLS için yanıtın ölçümleri değişken olmalı: bütün değerleri aynı olan (sabit) bir yanıt PLS ile "
           "uydurulamaz. Bu yanıt için MLR seçin veya ölçümleri kontrol edin.")


def _engine_error() -> FitError:
    d = full_factorial(2, 2).add_centre_points(2).coded
    with pytest.raises(FitError) as exc:
        fit_response(d, np.full(len(d), 7.7), expand_model("linear", 2, ["A", "B"]), ["A", "B"], method="pls")
    return exc.value


def test_the_pls_constant_response_error_is_translated_in_full():
    exc = _engine_error()
    assert "needs a response that varies" in str(exc)
    text = error_message(exc)
    assert text == TURKISH                       # conftest pins DOE_LANG=tr
    assert "needs" not in text and "Ayrıntı" not in text and "cannot" not in text


def test_the_entry_has_an_english_and_a_german_translation():
    assert en.STRINGS[TURKISH].startswith("For PLS the response must vary")
    assert de.STRINGS[TURKISH].startswith("Für PLS muss die Antwort variieren")


def test_the_window_shows_the_turkish_message_when_pls_meets_a_constant_response(tmp_path):
    pytest.importorskip("PySide6")
    from PySide6.QtCore import QSettings

    from doe_gui.app import make_app
    from doe_gui.mainwindow import MainWindow
    from doe_gui.pages.analysis_page import AnalysisPage
    from gui_support import dispose

    make_app()
    win = MainWindow(settings=QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat), interactive=False)
    try:
        assert win.open_example()
        win.project.fit["method"] = "pls"
        first = win.project.responses[0]["name"]
        for r in win.project.worksheet:
            r[first] = 7.7
        win.go_to(4)
        win.page(AnalysisPage).run_fit()
        assert win.tasks.wait(120)
        title, text = win.messages[-1]
        assert title == "Model uydurulamadı" and text == TURKISH, win.messages
    finally:
        dispose(win)
