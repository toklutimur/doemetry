# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Notlar: project name, description, file path and an overview of the project."""

from __future__ import annotations

from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFormLayout, QGroupBox, QLabel, QLineEdit, QPlainTextEdit

from doe_gui.pages.base import BasePage, plain_label
from doe_gui.texts import OBJECTIVE_LABELS, design_label
from doe_gui.i18n import tr


class NotesPage(BasePage):
    title = tr("Notlar")
    hint = tr("Projenin adı ve açıklaması (amaç, malzeme, ölçüm yöntemi) ve projenin genel durumu.")

    def __init__(self, main):
        super().__init__(main)
        info = QGroupBox(tr("Proje bilgileri"))
        form = QFormLayout(info)
        # labels above their fields: readable at any window width, nothing hides a label
        form.setRowWrapPolicy(QFormLayout.WrapAllRows)
        form.setVerticalSpacing(4)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(tr("Örn. Reaksiyon verimi optimizasyonu"))
        self.name_edit.textEdited.connect(self._name_changed)
        self.notes_edit = QPlainTextEdit()
        self.notes_edit.setPlaceholderText(tr("Amaç, malzeme, ölçüm yöntemi gibi notlar..."))
        self.notes_edit.textChanged.connect(self._notes_changed)
        self.path_label = plain_label()
        self.path_label.setWordWrap(True)
        form.addRow(tr("Proje adı"), self.name_edit)
        form.addRow(tr("Açıklama"), self.notes_edit)
        form.addRow(tr("Dosya"), self.path_label)
        self.body.addWidget(info, 1)
        overview = QGroupBox(tr("Genel bakış"))
        ov = QFormLayout(overview)
        self.overview = QLabel()
        self.overview.setTextFormat(Qt.RichText)
        self.overview.setWordWrap(True)
        self.overview.setObjectName("overview")
        ov.addRow(self.overview)
        self.body.addWidget(overview)

    def _name_changed(self, text: str) -> None:
        if not self._loading:
            self.main.record_undo(tr("proje adı"), "name")
            self.project.name = text
            self.main.mark_dirty(invalidate=False)

    def _notes_changed(self) -> None:
        if not self._loading:
            self.main.record_undo(tr("açıklama"), "notes")
            self.project.notes = self.notes_edit.toPlainText()
            self.main.mark_dirty(invalidate=False)

    def refresh(self) -> None:
        self._loading = True
        p = self.project
        if self.name_edit.text() != p.name:
            self.name_edit.setText(p.name)
        if self.notes_edit.toPlainText() != p.notes:
            self.notes_edit.setPlainText(p.notes)
        self.path_label.setText(str(self.main.path) if self.main.path else tr("Henüz kaydedilmedi"))
        # rich text on purpose (bold captions); every interpolated value goes through escape()
        lines = [tr("<b>Faktörler ({0}):</b> ").format(len(p.factors))
                 + (escape(", ".join(p.label(n) for n in p.factor_names)) or "-"),
                 tr("<b>Yanıtlar ({0}):</b> ").format(len(p.responses))
                 + (escape(", ".join(p.label(n) for n in p.response_names)) or "-")]
        objective = p.design.get("objective") or ""
        if objective:
            lines.append(tr("<b>Amaç:</b> {0}").format(escape(OBJECTIVE_LABELS.get(objective, objective))))
        if p.design_result:
            lines.append(tr("<b>Tasarım:</b> {0}, {1} deney").format(escape(design_label(p.design)), len(p.worksheet)))
        else:
            lines.append(tr("<b>Tasarım:</b> henüz oluşturulmadı"))
        if p.worksheet and p.responses:
            filled = escape(", ".join(f"{n} {p.filled_count(n)}/{len(p.worksheet)}" for n in p.response_names))
            lines.append(tr("<b>Girilen ölçümler:</b> {filled}").format(filled=filled))
            excluded = len(p.worksheet) - len(p.included_rows())
            if excluded:
                lines.append(tr("<b>Hariç tutulan deney:</b> {excluded}").format(excluded=excluded))
        if self.main.fits:
            lines.append(tr("<b>Model:</b> uyduruldu (") + escape(", ".join(self.main.fits)) + ")")
        if self.main.opt_result:
            d = escape(f"{float(self.main.opt_result['desirability']):.2f}")
            lines.append(tr("<b>Optimizasyon:</b> toplam istenebilirlik {d}").format(d=d))
        self.overview.setText("<br>".join(lines))
        self._loading = False
