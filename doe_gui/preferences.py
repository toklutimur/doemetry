# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Düzen > Tercihler (Preferences): the app settings a user may want to change.

Language (applies on restart), theme (live), the default project folder (the start of the Open and Save
dialogs), the start tip and the recent-projects list. These are app settings (QSettings through
``MainWindow``), never project data. OK / Apply store them, Cancel puts back what the dialog found
(also after an Apply). Qt only: no numpy, no engine.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QVBoxLayout)

from doe_gui import i18n, theme
from doe_gui.i18n import tr
from doe_gui.texts import THEME_CHOICE_LABELS

PREF_TITLE = tr("Tercihler")
PREF_MENU = tr("&Tercihler...")
PREF_LANGUAGE = tr("Dil")
PREF_THEME = tr("Tema")
PREF_FOLDER = tr("Varsayılan proje klasörü")
PREF_TIP = tr("Başlangıç ipucunu göster")
PREF_RECENT = tr("Son kullanılanlar")
PREF_CLEAR_RECENT = tr("Listeyi temizle")
PREF_BROWSE = tr("Gözat...")
PREF_FOLDER_AUTO = tr("Son kullanılan klasör")
PREF_FOLDER_TIP = tr("Aç ve Kaydet pencereleri bu klasörde başlar. Boşsa son kullanılan klasör kullanılır.")
PREF_LANGUAGE_TIP = tr("Arayüz dili. Değişiklik uygulamanın yeniden başlatılmasıyla geçerli olur.")
PREF_RESTART_NOTE = tr("Dil değişikliği uygulamanın yeniden başlatılmasıyla geçerli olur.")
PREF_RESTART_NOW = tr("Şimdi yeniden başlat")
PREF_FOLDER_MISSING = tr("Bu klasör yok: {path}")
PREF_FOLDER_DIALOG = tr("Varsayılan proje klasörü")
PREF_RECENT_COUNT = tr("{n} kayıt")


class PreferencesDialog(QDialog):
    """The Preferences window. ``main`` is the ``MainWindow`` whose settings it edits."""

    def __init__(self, main):
        super().__init__(main)
        self.main = main
        self.setObjectName("preferencesDialog")
        self.setWindowTitle(PREF_TITLE)
        self._snapshot = main.preferences_state()   # what Cancel puts back
        self._clear_recent = False

        self.language = QComboBox()
        self.language.setObjectName("prefLanguage")
        for code in i18n.available():
            self.language.addItem(i18n.LANG_NAMES[code], code)
        self.language.setToolTip(PREF_LANGUAGE_TIP)

        self.theme = QComboBox()
        self.theme.setObjectName("prefTheme")
        for choice in theme.CHOICES:
            self.theme.addItem(THEME_CHOICE_LABELS[choice], choice)

        self.folder = QLineEdit()
        self.folder.setObjectName("prefFolder")
        self.folder.setPlaceholderText(PREF_FOLDER_AUTO)
        self.folder.setToolTip(PREF_FOLDER_TIP)
        self.browse = QPushButton(PREF_BROWSE)
        self.browse.setObjectName("prefBrowse")
        self.browse.clicked.connect(self._browse)
        folder_row = QHBoxLayout()
        folder_row.setSpacing(theme.SPACE["sm"])
        folder_row.addWidget(self.folder, 1)
        folder_row.addWidget(self.browse)

        self.show_tip = QCheckBox(PREF_TIP)
        self.show_tip.setObjectName("prefTip")

        self.recent_count = QLabel()
        self.recent_count.setObjectName("prefRecentCount")
        self.clear_recent = QPushButton(PREF_CLEAR_RECENT)
        self.clear_recent.setObjectName("prefClearRecent")
        self.clear_recent.clicked.connect(self._mark_clear_recent)
        recent_row = QHBoxLayout()
        recent_row.setSpacing(theme.SPACE["sm"])
        recent_row.addWidget(self.recent_count, 1)
        recent_row.addWidget(self.clear_recent)

        form = QFormLayout()
        form.setHorizontalSpacing(theme.SPACE["md"])
        form.setVerticalSpacing(theme.SPACE["sm"])
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.addRow(PREF_LANGUAGE, self.language)
        form.addRow(PREF_THEME, self.theme)
        form.addRow(PREF_FOLDER, folder_row)
        form.addRow("", self.show_tip)
        form.addRow(PREF_RECENT, recent_row)

        self.note = QLabel(PREF_RESTART_NOTE)
        self.note.setObjectName("prefRestartNote")
        self.note.setWordWrap(True)
        self.restart_btn = QPushButton(PREF_RESTART_NOW)
        self.restart_btn.setObjectName("prefRestart")
        self.restart_btn.clicked.connect(self._restart)
        note_row = QHBoxLayout()
        note_row.setSpacing(theme.SPACE["sm"])
        note_row.addWidget(self.note, 1)
        note_row.addWidget(self.restart_btn, 0, Qt.AlignTop)

        self.error = QLabel()
        self.error.setObjectName("errorText")
        self.error.setWordWrap(True)
        self.error.setTextFormat(Qt.PlainText)
        self.error.hide()

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Apply)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.buttons.button(QDialogButtonBox.Apply).clicked.connect(self.apply)
        for kind, text in ((QDialogButtonBox.Ok, tr("Tamam")), (QDialogButtonBox.Cancel, tr("Vazgeç")),
                           (QDialogButtonBox.Apply, tr("Uygula"))):
            self.buttons.button(kind).setText(text)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(*([theme.SPACE["lg"]] * 4))
        lay.setSpacing(theme.SPACE["md"])
        lay.addLayout(form)
        lay.addLayout(note_row)
        lay.addWidget(self.error)
        lay.addStretch(1)
        lay.addWidget(self.buttons)
        self.setMinimumWidth(theme.SHELL["dialog_w"])

        self.load(self._snapshot)
        self.language.currentIndexChanged.connect(self._update_note)
        self._update_note()

    # --- values <-> widgets --------------------------------------------------------
    def load(self, state: dict) -> None:
        """Show ``state`` (as returned by ``MainWindow.preferences_state``) in the controls."""
        self.language.setCurrentIndex(max(0, self.language.findData(state["language"])))
        self.theme.setCurrentIndex(max(0, self.theme.findData(state["theme"])))
        self.folder.setText(state["default_dir"])
        self.show_tip.setChecked(not state["tip_dismissed"])
        self._refresh_recent(len(state["recent"]))

    def _refresh_recent(self, n: int) -> None:
        self.recent_count.setText(PREF_RECENT_COUNT.format(n=n))
        self.clear_recent.setEnabled(n > 0)

    def _mark_clear_recent(self) -> None:
        self._clear_recent = True
        self._refresh_recent(0)

    def _browse(self) -> None:
        start = self.folder.text().strip() or str(self.main.browse_dir())
        path = QFileDialog.getExistingDirectory(self, PREF_FOLDER_DIALOG, start)
        if path:
            self.folder.setText(path)

    def _update_note(self) -> None:
        """The restart note and button show while the chosen language is not the running one."""
        pending = self.language.currentData() != i18n.language()
        self.note.setVisible(pending)
        self.restart_btn.setVisible(pending)

    # --- actions ---------------------------------------------------------------------
    def apply(self) -> bool:
        """Store and apply the controls. False (nothing stored) when the folder does not exist."""
        folder = self.folder.text().strip()
        if folder and not Path(folder).is_dir():
            self.error.setText(PREF_FOLDER_MISSING.format(path=folder))
            self.error.show()
            return False
        self.error.hide()
        main = self.main
        main.set_theme_choice(self.theme.currentData())
        main.set_default_dir(folder)
        main.set_language_choice(self.language.currentData())
        if self.show_tip.isChecked() == main.start_tip_dismissed():
            main.set_start_tip_dismissed(not self.show_tip.isChecked())
        if self._clear_recent:
            main.clear_recent()
            self._clear_recent = False
        self._update_note()
        return True

    def accept(self) -> None:
        if self.apply():
            super().accept()

    def reject(self) -> None:
        """Cancel: whatever an Apply already stored is put back."""
        self.main.restore_preferences(self._snapshot)
        super().reject()

    def _restart(self) -> None:
        if self.apply() and self.main.restart_now():
            super().accept()
