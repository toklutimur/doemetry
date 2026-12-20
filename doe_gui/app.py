# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Entry point: ``python -m doe_gui [project.doeproj]`` / ``Doemetry.exe``.

Hidden flag ``--selftest OUT.json`` runs the example workflow (see
``doe_gui.selftest``) without showing a window and writes the results; the
installer acceptance test uses it to prove the frozen build works.
"""

from __future__ import annotations

import os
import sys
import traceback
from datetime import datetime
from doe_gui.i18n import tr


def _log_path():
    from doe_gui.resources import user_data_dir

    return user_data_dir() / "doemetry.log"


def _excepthook(exc_type, exc, tb):
    """Last line of defence: log the traceback, show a Turkish message, keep running."""
    text = "".join(traceback.format_exception(exc_type, exc, tb))
    try:
        with open(_log_path(), "a", encoding="utf-8") as fh:
            fh.write(f"\n--- {datetime.now().isoformat(timespec='seconds')}\n{text}")
    except OSError:
        pass
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication, QMessageBox

        from doe_gui import APP_NAME
        from doe_gui.texts import error_message

        if QApplication.instance() is not None:
            box = QMessageBox(QMessageBox.Critical, tr("{APP_NAME} - beklenmeyen hata").format(APP_NAME=APP_NAME), "")
            box.setTextFormat(Qt.PlainText)
            box.setText(error_message(exc) + tr("\n\nAyrıntılar günlük dosyasına yazıldı:\n{0}").format(_log_path()))
            box.exec()
    except Exception:  # noqa: BLE001
        pass


def make_app(argv=None):
    os.environ.setdefault("QT_API", "pyside6")
    if os.environ.get("QT_QPA_PLATFORM") == "offscreen" and sys.platform == "win32":
        # the offscreen platform has no font database of its own on Windows: without this every
        # glyph renders as a box in screenshots and in the headless self-test
        os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"))
    from PySide6.QtWidgets import QApplication

    from doe_gui import APP_ID, APP_NAME

    app = QApplication.instance() or QApplication(list(argv or sys.argv[:1]))
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ID)
    # Fusion + our own palette + a complete stylesheet: nothing may come from the OS palette
    # (under Windows dark mode it made 1.1's button labels white on white)
    from doe_gui import theme

    theme.apply(app, theme.DEFAULT)
    theme.follow_os_changes(app)
    return app


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        i = argv.index("--selftest")
        out = argv[i + 1] if i + 1 < len(argv) else "doemetry_selftest.json"
        from doe_gui import i18n
        from doe_gui.selftest import run_selftest

        i18n.set_language(i18n.SOURCE)   # the self-test reads Turkish texts whatever the user's language

        return run_selftest(out)
    sys.excepthook = _excepthook
    app = make_app()
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Doemetry.App.2")
        except (AttributeError, OSError):
            pass
    from doe_gui import theme

    # the saved theme (Görünüm > Tema) before the splash, so the splash and the window share it
    theme.ensure(app, saved_theme_choice())
    splash = _splash()
    # heavy imports (scipy, matplotlib) happen here: several seconds on a cold start
    from doe_gui.mainwindow import MainWindow

    win = MainWindow()
    files = [a for a in argv if not a.startswith("-")]
    win.show()
    if splash is not None:
        splash.finish(win)
    open_startup_file(win, files)
    return app.exec()


def saved_theme_choice(settings=None) -> str:
    """The theme choice stored in the app settings (``system``, ``light`` or ``dark``; older or
    unknown values through ``theme.normalize_choice``). ``settings``: a QSettings, default the
    app's own (the same file ``MainWindow`` uses)."""
    from doe_gui import resources, theme

    if settings is None:
        settings = resources.app_settings()
    return theme.normalize_choice(settings.value("theme", theme.DEFAULT_CHOICE))


def open_startup_file(win, files: list[str]) -> bool:
    """Open a double-clicked .doeproj. Never raises: a broken file shows a Turkish message and
    the app continues with an empty project."""
    if not files:
        return False
    try:
        return win.open_project(files[0], ask=False)
    except Exception as e:  # noqa: BLE001 - last resort; open_project already reports errors
        from doe_gui.texts import error_message

        win.show_message(tr("Proje açılamadı"), error_message(e))
        return False


def _splash():
    """Show the icon and a Turkish 'loading' line while the main window is imported."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColor, QPainter, QPixmap
    from PySide6.QtWidgets import QApplication, QSplashScreen

    from doe_gui import APP_NAME, __version__
    from doe_gui.resources import asset

    from doe_gui import theme

    t = theme.tokens()
    pm = QPixmap(420, 240)
    pm.fill(QColor(t["sidebar"]))
    icon = QPixmap(str(asset("doemetry.png")))
    painter = QPainter(pm)
    if not icon.isNull():
        painter.drawPixmap(24, 56, icon.scaled(128, 128, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    painter.setPen(QColor(t["fg_strong"]))
    font = painter.font()
    font.setPointSize(20)
    font.setBold(True)
    painter.setFont(font)
    painter.drawText(170, 110, APP_NAME)
    font.setPointSize(10)
    font.setBold(False)
    painter.setFont(font)
    painter.drawText(172, 138, tr("Sürüm {__version__}").format(__version__=__version__))
    painter.drawText(172, 170, tr("Yükleniyor..."))
    painter.end()
    splash = QSplashScreen(pm)
    splash.show()
    QApplication.processEvents()
    return splash
