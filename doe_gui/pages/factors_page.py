# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Faktörler and Yanıtlar windows: the wizard's grids (``doe_gui.grids``) on the open project.
The Faktörler window also holds the constraint grid (``project.constraints``), visible while
the project has a constraint."""

from __future__ import annotations

from PySide6.QtWidgets import QVBoxLayout, QWidget

from doe_gui.cards import (CardsPage, DesignSpaceCard, FactorCardView, ResponseCardView, ViewModeSwitcher)
from doe_gui.grids import ConstraintGrid, FactorGrid, ResponseGrid
from doe_gui.pages.base import BasePage, plain_label
from doe_gui.i18n import tr


class _GridPage(BasePage):
    """Kart Görünümü (default) / Tablo Görünümü over one grid: the table view is the grid as it was; the
    cards edit through the same grid's ``edit_problem`` / ``apply`` (``cards.ItemCardView.commit_card``)."""

    grid_class = FactorGrid
    card_view_class = FactorCardView

    def __init__(self, main):
        super().__init__(main)
        self.grid = self.grid_class(lambda: self.main.project, before=main.record_undo, after=main.mark_dirty,
                                    message=main.show_message)
        self.cards = self.card_view_class(self.grid)
        self.side = self.make_side()
        self.cards_page = CardsPage(self.cards, self.side)
        self.switcher = ViewModeSwitcher(self.cards_page, self.grid)
        self.body.addWidget(self.switcher, 1)
        # the table edits the project without telling the cards: show them current when they come back
        self.switcher.currentChanged.connect(lambda _i: self.cards.refresh() if self.switcher.mode == "cards" else None)
        # the names tests and the help refer to
        self.table = self.grid.table
        self.errors = self.grid.errors
        self.add_btn = self.grid.new_btn
        self.remove_btn = self.grid.remove_btn

    def make_side(self):
        """The widget beside the cards (None: nothing)."""
        return None

    def refresh(self) -> None:
        self.grid.refresh()
        self.cards.refresh()

    def add_row(self, name: str | None = None) -> None:
        self.grid.add_row(name)
        self.cards.refresh()

    def remove_selected(self) -> None:
        self.grid.remove_selected()
        self.cards.refresh()

    def wait_charts(self, timeout_s: float = 120.0) -> bool:
        """Block until the design space is drawn (tests, the screenshot script)."""
        return self.side.wait_charts(timeout_s) if self.side is not None else True


class FactorsPage(_GridPage):
    title = tr("Faktörler")
    hint = (tr("İncelediğiniz değişkenler. Ayarlar sütununa nicel faktör için alt ve üst değeri (ör. 40 – 60), nitel "
            "faktör için seviyeleri virgülle ayırarak (ör. A, B, C) yazın. Ondalık ayırıcı olarak virgül veya nokta "
            "kullanılabilir."))
    grid_class = FactorGrid
    card_view_class = FactorCardView

    def make_side(self):
        return DesignSpaceCard(lambda: self.main.project)

    def __init__(self, main):
        super().__init__(main)
        self.cards.refreshed = self.side.refresh
        self.grid.after = self._factors_changed
        # shown only while the project has a constraint (Tasarım → Deney bölgesi kısıtı ekle adds
        # the first one), so a project without constraints looks as in 1.4
        self.constraint_section = QWidget()
        cl = QVBoxLayout(self.constraint_section)
        cl.setContentsMargins(0, 6, 0, 0)
        title = plain_label(tr("Kısıtlar (deney bölgesi)"))
        title.setObjectName("stepTitle")
        cl.addWidget(title)
        self.constraints = ConstraintGrid(lambda: self.main.project, before=main.record_undo,
                                          after=self._constraints_changed, message=main.show_message)
        self.constraints.setMinimumHeight(150)
        cl.addWidget(self.constraints)
        self.body.addWidget(self.constraint_section)
        self.constraint_table = self.constraints.table
        self.constraint_section.setVisible(bool(main.project.constraints))

    def _constraints_changed(self) -> None:
        # the fitted models do not depend on the constraints; only the optimum does
        self.main.opt_result = None
        self.main.mark_dirty(invalidate=False)
        self.constraint_section.setVisible(bool(self.main.project.constraints))

    def _factors_changed(self) -> None:
        self.main.mark_dirty()
        self.constraints.refresh()  # new, renamed or removed factors change the coefficient columns

    def refresh(self) -> None:
        super().refresh()
        self.constraints.refresh()
        self.constraint_section.setVisible(bool(self.main.project.constraints))


class ResponsesPage(_GridPage):
    title = tr("Yanıtlar")
    hint = (tr("Ölçeceğiniz sonuçlar (ör. verim, safsızlık). Her yanıt çalışma tablosunda yeşil başlıklı bir sütun "
            "olur; Amaç, Min, Hedef ve Maks optimizasyonda kullanılır."))
    grid_class = ResponseGrid
    card_view_class = ResponseCardView
