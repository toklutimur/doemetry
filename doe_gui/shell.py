# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Shell helpers of the main window: the header band (brand row over menu row), the command search box,
the keyboard shortcuts dialog, the sidebar's navigation button and the window background of a glass
theme. The search and the dialog read the window's menu actions (``menu_actions``); nothing here owns a
command, so there is nothing that can drift from the menus."""

from __future__ import annotations

from PySide6.QtCore import QRect, QRectF, QSize, QStringListModel, Qt
from PySide6.QtGui import (QAction, QColor, QFont, QIcon, QKeySequence, QLinearGradient, QPalette, QPainter, QPainterPath,
                           QPen, QPixmap, QRadialGradient)
from PySide6.QtWidgets import (QAbstractItemView, QCompleter, QDialog, QDialogButtonBox, QFrame, QHBoxLayout, QHeaderView,
                               QLabel, QLineEdit, QMenuBar, QPushButton, QSizePolicy, QTableWidget, QTableWidgetItem, QToolButton,
                               QVBoxLayout, QWidget)

from doe_gui import APP_NAME, icons, theme
from doe_gui.i18n import tr
from doe_gui.texts import (CLOSE_LABEL, SEARCH_NONE, SEARCH_PLACEHOLDER, SEARCH_TIP, SHORTCUTS_HEADERS, SHORTCUTS_NOTE,
                           SHORTCUTS_TITLE)


def clean_text(text: str) -> str:
    """A menu text without mnemonic markers ('&&' is a literal '&') and a trailing ellipsis."""
    out = text.replace("&&", "\0").replace("&", "").replace("\0", "&")
    return out.rstrip(". ").strip() if out.endswith("...") else out.strip()


def menu_actions(bar: QMenuBar) -> list[tuple[str, QAction]]:
    """Every real command in the menu bar as (label, action): separators and sub-menu headers are
    skipped, an action shown in two menus appears once, an item of a sub-menu is prefixed with the
    sub-menu's name ("Tema: Koyu"), disabled sub-menu items (the empty recent list) are left out."""
    out: list[tuple[str, QAction]] = []
    seen_actions: set[int] = set()
    seen_labels: set[str] = set()

    def walk(menu, prefix: str) -> None:
        for a in menu.actions():
            sub = a.menu()
            if sub is not None:
                walk(sub, clean_text(a.text()) + ": ")
                continue
            text = clean_text(a.text())
            if a.isSeparator() or not text or id(a) in seen_actions:
                continue
            if prefix and not a.isEnabled():
                continue
            label = prefix + text
            if label in seen_labels:
                continue
            seen_actions.add(id(a))
            seen_labels.add(label)
            out.append((label, a))

    for top in bar.actions():
        if top.menu() is not None:
            walk(top.menu(), "")
    walk(bar, "")   # a command that sits on the bar itself (Hakkında); walk() skips the menu headers' own entries
    return out


def shortcut_text(action: QAction) -> str:
    return ", ".join(s.toString(QKeySequence.NativeText) for s in action.shortcuts())


class ElidedLabel(QLabel):
    """A plain-text label that shortens its text with an ellipsis when the status bar is narrow
    (the full text stays in ``text()`` and the tooltip) instead of pushing the window wider or
    starving the message area."""

    def __init__(self, text: str = "", min_chars: int = 6, parent=None):
        super().__init__(text, parent)
        self.min_chars = min_chars
        self.setTextFormat(Qt.PlainText)

    def setText(self, text: str) -> None:
        super().setText(text)
        self.setToolTip(text)

    def minimumSizeHint(self) -> QSize:
        hint = super().sizeHint()
        return QSize(self.fontMetrics().horizontalAdvance("n" * self.min_chars) + 2 * self.margin(), hint.height())

    def paintEvent(self, event) -> None:
        QFrame.paintEvent(self, event)   # the style sheet's frame and background, no text
        p = QPainter(self)
        r = self.contentsRect().adjusted(self.margin(), 0, -self.margin(), 0)
        text = self.fontMetrics().elidedText(self.text(), Qt.ElideRight, r.width())
        self.style().drawItemText(p, r, int(self.alignment()), self.palette(), self.isEnabled(), text,
                                  QPalette.WindowText)


class CommandSearch(QLineEdit):
    """The command search (it sits in the header band): completes over the menu actions' texts (any part of the text, any case) and
    runs the chosen one. Enter runs the only match or the exact one."""

    def __init__(self, bar: QMenuBar, notify=None, parent=None):
        super().__init__(parent)
        self.setObjectName("commandSearch")
        self.setPlaceholderText(SEARCH_PLACEHOLDER)
        self.setToolTip(SEARCH_TIP)
        self.setClearButtonEnabled(True)
        self._bar = bar
        self._notify = notify          # called with a Turkish message when a command is unavailable
        self._labels: dict[str, QAction] = {}
        self._model = QStringListModel(self)
        comp = QCompleter(self._model, self)
        comp.setCaseSensitivity(Qt.CaseInsensitive)
        comp.setFilterMode(Qt.MatchContains)
        comp.setCompletionMode(QCompleter.PopupCompletion)
        comp.activated[str].connect(self.run)
        self.setCompleter(comp)
        self.returnPressed.connect(self._enter)
        self.reload()

    def reload(self) -> None:
        """Re-read the menus (the recent-files list changes)."""
        self._labels = {label: a for label, a in menu_actions(self._bar)}
        self._model.setStringList(list(self._labels))

    def focusInEvent(self, event) -> None:
        self.reload()
        super().focusInEvent(event)

    def _enter(self) -> None:
        text = self.text().strip().casefold()
        if not text:
            return
        self.reload()
        exact = [lab for lab in self._labels if lab.casefold() == text]
        hits = exact or [lab for lab in self._labels if text in lab.casefold()]
        if len(hits) == 1:
            self.run(hits[0])

    def run(self, label: str) -> bool:
        """Trigger the action called ``label``; False (and a message) when it is unknown or disabled."""
        self.reload()
        action = self._labels.get(label)
        self.clear()
        if action is None or not action.isEnabled():
            if self._notify is not None:
                self._notify(SEARCH_NONE)
            return False
        self.clearFocus()
        action.trigger()
        return True


def shortcuts_dialog(bar: QMenuBar, parent=None) -> QDialog:
    """Yardım > Kısayollar: the menu commands that have a shortcut, as plain text."""
    dlg = QDialog(parent)
    dlg.setWindowTitle(SHORTCUTS_TITLE)
    lay = QVBoxLayout(dlg)
    rows = [(label, shortcut_text(a)) for label, a in menu_actions(bar) if a.shortcuts()]
    table = QTableWidget(len(rows), 2)
    table.setObjectName("shortcutsTable")
    table.setHorizontalHeaderLabels(list(SHORTCUTS_HEADERS))
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionMode(QAbstractItemView.NoSelection)
    for r, (label, keys) in enumerate(rows):
        for c, text in enumerate((label, keys)):
            item = QTableWidgetItem(text)   # item text is plain text
            item.setFlags(Qt.ItemIsEnabled)
            table.setItem(r, c, item)
    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
    table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
    lay.addWidget(table, 1)
    note = QLabel(SHORTCUTS_NOTE)
    note.setTextFormat(Qt.PlainText)
    note.setWordWrap(True)
    lay.addWidget(note)
    bb = QDialogButtonBox(QDialogButtonBox.Close)
    bb.rejected.connect(dlg.reject)
    bb.button(QDialogButtonBox.Close).setText(CLOSE_LABEL)
    lay.addWidget(bb)
    dlg.resize(theme.SHELL["dialog_w"], theme.SHELL["dialog_h"])
    return dlg


BRAND_TAGLINE = tr("Tasarla. Analiz et. Optimize et.")


class BrandBand(QWidget):
    """The header band across the top of the window, two rows: ``brand_row`` (the app mark, the wordmark, the
    tagline, the command search and the round icon buttons, ``add_icon_action``) over ``menu_row`` (the menu bar,
    then the window-level text actions, ``add_action``). It only lays out widgets: the menu bar and the actions it
    is given keep owning every command."""

    def __init__(self, menu_bar: QMenuBar, mark: QPixmap | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("brandBand")
        self.setAttribute(Qt.WA_StyledBackground, True)   # a plain QWidget paints its style sheet background only with this
        gap = theme.CHROME["brand_gap"]
        rows = QVBoxLayout(self)
        rows.setContentsMargins(0, 0, 0, 0)
        rows.setSpacing(0)
        # row 1: the brand, the command search and the round buttons; row 2: the menu bar and the text actions
        self.brand_row = QWidget()
        self.brand_row.setObjectName("brandRow")
        self.menu_row = QWidget()
        self.menu_row.setObjectName("menuRow")
        rows.addWidget(self.brand_row)
        rows.addWidget(self.menu_row)
        lay = QHBoxLayout(self.brand_row)
        lay.setContentsMargins(theme.CHROME["band_pad_h"], theme.CHROME["band_pad_v"], theme.CHROME["band_pad_h"],
                               theme.CHROME["band_pad_v"])
        lay.setSpacing(gap)
        self.mark = QLabel()
        self.mark.setObjectName("brandMark")
        px = theme.CHROME["brand_mark"]
        self.mark.setFixedSize(px, px)
        if mark is not None and not mark.isNull():
            self.mark.setPixmap(mark.scaled(px * 2, px * 2, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.mark.setScaledContents(True)
        self.wordmark = QLabel(APP_NAME)
        self.wordmark.setObjectName("brandWordmark")
        self.tagline = QLabel(BRAND_TAGLINE)
        self.tagline.setObjectName("brandTagline")
        for w in (self.mark, self.wordmark):
            lay.addWidget(w)
        lay.addSpacing(theme.SPACE["md"])
        lay.addWidget(self.tagline)
        lay.addStretch(1)
        self.search_slot = QHBoxLayout()           # the command search sits right of the centre, before the buttons
        self.search_slot.setSpacing(theme.SPACE["xs"])
        lay.addLayout(self.search_slot)
        lay.addSpacing(theme.SPACE["md"])
        self.icon_row = QHBoxLayout()
        self.icon_row.setSpacing(theme.SPACE["sm"])
        lay.addLayout(self.icon_row)
        menus = QHBoxLayout(self.menu_row)
        menus.setContentsMargins(theme.CHROME["band_pad_h"], 0, theme.CHROME["band_pad_h"], 0)
        menus.setSpacing(gap)
        menus.addWidget(menu_bar)
        menus.addStretch(1)
        self.actions_row = QHBoxLayout()
        self.actions_row.setSpacing(theme.SPACE["xs"])
        menus.addLayout(self.actions_row)
        self.buttons: list[QToolButton] = []
        self.icon_buttons: list[BandButton] = []
        self.search: QWidget | None = None

    def add_action(self, action: QAction) -> QToolButton:
        """A flat window-level button that runs ``action`` (its text, enabled state and shortcut stay the action's)."""
        b = QToolButton()
        b.setObjectName("bandAction")
        b.setDefaultAction(action)
        b.setToolButtonStyle(Qt.ToolButtonTextOnly)
        b.setFocusPolicy(Qt.TabFocus)
        self.actions_row.addWidget(b)
        self.buttons.append(b)
        return b

    def add_search(self, widget) -> None:
        """Take the command search into the band's brand row. The application sheet only styles a search inside
        a toolbar, so the band gives it its own sheet (``theme.band_search_qss``)."""
        self.search = widget
        widget.setParent(self)
        self.search_slot.addWidget(widget)
        self.restyle()

    def add_icon_action(self, action: QAction, glyph: str) -> "BandButton":
        """A round glyph button at the right end of the band (warnings, help, preferences). It runs an
        action the menus already own; ``set_dot`` lights its notification dot."""
        b = BandButton(glyph)
        b.setDefaultAction(action)
        b.setToolTip(action.toolTip() or action.text())
        b.setAccessibleName(clean_text(action.text()))
        b.setToolButtonStyle(Qt.ToolButtonIconOnly)
        b.setFocusPolicy(Qt.TabFocus)
        self.icon_row.addWidget(b)
        self.icon_buttons.append(b)
        b.restyle()
        return b

    def restyle(self) -> None:
        """Re-apply the per-widget sheets of the band's own children after a theme switch."""
        if self.search is not None:
            self.search.setStyleSheet(theme.band_search_qss())
        for b in self.icon_buttons:
            b.restyle()


class NavButton(QPushButton):
    """One row of the sidebar's navigation: an icon and a text, left aligned; a checkable one is the lit pill of
    the page it stands for. It runs a slot the window already owns."""

    def __init__(self, text: str, icon_name: str, checkable: bool = False, parent=None):
        super().__init__(text, parent)
        self.setObjectName("navItem")
        self.icon_name = icon_name
        self.setCheckable(checkable)
        self.setCursor(Qt.PointingHandCursor)
        self.setIconSize(QSize(theme.SHELL["nav_icon"], theme.SHELL["nav_icon"]))
        self.toggled.connect(lambda _on: self.restyle())
        self.restyle()

    def restyle(self, theme_name: str | None = None) -> None:
        """The icon in the page's accent, in the pill's ink while checked."""
        self._theme = theme_name or getattr(self, "_theme", None)
        ink = (theme.color("solid_fg", self._theme) if self.isChecked()
               else theme.icon_color(self.icon_name, self._theme))
        self.setIcon(icons.icon(self.icon_name, ink, size=theme.SHELL["nav_icon"]))


class DecorSlot(QWidget):
    """The box of one decorative widget (the sidebar art): it asks for the widget's height but insists on none,
    so decoration never sets the smallest size of the window. The owner hides the slot when the room is short."""

    def __init__(self, widget: QWidget, parent=None):
        super().__init__(parent)
        self.setObjectName("decorSlot")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(widget)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)   # never taller than its widget

    def minimumSizeHint(self) -> QSize:
        return QSize(0, 0)


def paint_aurora(widget, spec: dict, band_bottom: int, panels=()) -> None:
    """Paint a glass theme's window background on ``widget``: a soft diagonal wash, three coloured glows and the
    deep band across the top that ends (fading) under ``band_bottom``. ``spec`` is ``theme.glass(name)``."""
    w, h = widget.width(), widget.height()
    p = QPainter(widget)
    p.setRenderHint(QPainter.Antialiasing)
    wash = QLinearGradient(0, 0, w, h)
    for stop, colour in spec["wash"]:
        wash.setColorAt(stop, QColor(colour))
    p.fillRect(0, 0, w, h, wash)
    for fx, fy, fr, colour, alpha in spec["glows"]:
        r = fr * max(w, h)
        glow = QRadialGradient(fx * w, fy * h, r)
        c = QColor(colour)
        c.setAlphaF(alpha)
        glow.setColorAt(0.0, c)
        c2 = QColor(colour)
        c2.setAlphaF(0.0)
        glow.setColorAt(1.0, c2)
        p.fillRect(0, 0, w, h, glow)
    fade = spec["band_fade"]
    top = QLinearGradient(0, 0, w, 0)
    for stop, colour in spec["band"]:
        top.setColorAt(stop, QColor(colour))
    p.fillRect(0, 0, w, band_bottom, top)
    # the band dissolves into the wash: the same gradient under a vertical alpha ramp
    strip = QPixmap(max(1, w), fade)
    strip.fill(Qt.transparent)
    sp = QPainter(strip)
    sp.fillRect(0, 0, w, fade, top)
    sp.setCompositionMode(QPainter.CompositionMode_DestinationIn)
    ramp = QLinearGradient(0, 0, 0, fade)
    ramp.setColorAt(0.0, QColor(0, 0, 0, 255))
    ramp.setColorAt(1.0, QColor(0, 0, 0, 0))
    sp.fillRect(0, 0, w, fade, ramp)
    sp.end()
    p.drawPixmap(0, band_bottom, strip)
    for rect in panels:   # painted glass panels (a widget whose own box cannot be inset by a style sheet)
        fill, stroke = QColor(*spec["fill"][:3]), QColor(*spec["stroke"][:3])
        fill.setAlphaF(spec["fill"][3])
        stroke.setAlphaF(spec["stroke"][3])
        p.setPen(QPen(stroke, 1))
        p.setBrush(fill)
        r = theme.SHELL["nav_radius"]
        p.drawRoundedRect(QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5), r, r)
    p.end()


class BandButton(QToolButton):
    """One of the band's round buttons, with a notification dot in its top right corner. The glyph is
    drawn into the button's icon in the band's own ink (``chrome_fg``) and, while the mouse is on the button,
    in the ink of the solid fill the style sheet puts under it (``solid_fg``: the band's ink is dark in a
    light flat theme and would vanish on that fill); the dot is a child label (``theme.band_dot_qss``). Every
    colour and size comes from ``theme``."""

    def __init__(self, glyph: str, parent=None):
        super().__init__(parent)
        self.setObjectName("bandIconAction")
        self.glyph = glyph
        self.setCursor(Qt.PointingHandCursor)
        box = theme.CHROME["band_button"]
        self.setFixedSize(box, box)       # a circle: the style sheet rounds it by half this box
        self.setIconSize(QSize(box, box))
        self.hot = False                  # the mouse is on the button: the style sheet's hover fill is under the glyph
        self.dot = QLabel(self)
        self.dot.setObjectName("bandDot")
        self.dot.hide()

    def set_dot(self, on: bool) -> None:
        self.dot.setVisible(bool(on))
        self._place_dot()

    def restyle(self) -> None:
        self.setStyleSheet(theme.band_button_qss())
        self._draw_glyph()
        self.setText("")                  # the icon carries the glyph; the action's text stays the tooltip
        self.dot.setStyleSheet(theme.band_dot_qss())
        self._place_dot()

    def _draw_glyph(self) -> None:
        self.setIcon(QIcon(self._glyph_pixmap("solid_fg" if self.hot and self.isEnabled() else "chrome_fg")))

    def enterEvent(self, event) -> None:
        super().enterEvent(event)
        self.hot = True
        self._draw_glyph()

    def leaveEvent(self, event) -> None:
        super().leaveEvent(event)
        self.hot = False
        self._draw_glyph()

    def _glyph_pixmap(self, token: str) -> QPixmap:
        """The glyph at the device's pixel ratio, in theme colour ``token``."""
        box = theme.CHROME["band_button"]
        dpr = self.devicePixelRatioF() or 1.0
        px = QPixmap(int(box * dpr), int(box * dpr))
        px.setDevicePixelRatio(dpr)
        px.fill(Qt.transparent)
        p = QPainter(px)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setRenderHint(QPainter.TextAntialiasing, True)
        font = QFont(self.font())
        font.setPointSizeF(theme.TYPE_PT["subtitle"])
        font.setBold(True)
        # The glyph is filled as an outline, not drawn as text: the warning sign and the gear fall back to a
        # colour emoji font on Windows, whose own colours would ignore the pen and leave the glyph orange / grey
        # instead of the band's ink. An outline carries no colour of its own, so it takes ``token`` whatever font
        # Qt falls back to.
        path = QPainterPath()
        path.addText(0, 0, font, self.glyph)
        r = path.boundingRect()
        path.translate(box / 2 - r.center().x(), box / 2 - r.center().y())
        p.fillPath(path, QColor(theme.color(token)))
        p.end()
        return px

    def _place_dot(self) -> None:
        d = theme.CHROME["band_dot"]
        self.dot.resize(d, d)
        self.dot.move(self.width() - d - theme.SURFACE["border"], theme.SURFACE["border"])

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._place_dot()
