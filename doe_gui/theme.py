# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""The design system: colour themes, type scale, spacing, radii, cards and stage accents.

Four themes: ``vivid`` (the default, "Canlı": a pale violet page, white cards, a deep violet brand band and
the decorative art set), ``studio`` (warm charcoal surfaces, soft ivory ink, a bronze / amber brand band and
primary buttons), ``dark`` (the 2.0 look: cool grey, a violet brand band; menu bar, toolbar, project tree
and status bar a step darker than the surface the pages sit on) and ``light`` (cool off-white surfaces, dark
ink text, white cards). All have the same token names; every pair in ``contrast_pairs`` is checked for each
(``tests/test_gui_theme.py``). The user picks ``Sistem / Açık / Koyu / Stüdyo / Canlı`` (``CHOICES``:
``system``, ``light``, ``dark``, ``studio``, ``vivid``) in the Görünüm menu; ``system`` follows the operating
system's app light/dark mode when the app starts (``system_theme``: OS light -> the default ``vivid``, OS dark
-> ``studio``, the dark theme that carries the brand) and the choice is an app setting (``QSettings`` key
``theme``), never project data.

Six accent hues are tokens (``violet``, ``cyan``, ``orange``, ``green``, ``pink``, ``yellow``), in
each theme the shade that reaches 3:1 on every surface; every page type has its own
(``PAGE_ACCENT``: factors cyan, responses orange, worksheet green, analysis violet, optimisation
pink, notes yellow), shown as the colour of its icon (``icon_color``) on the page tab and in the project
tree. The workflow stages (plan, runs, analysis, optimisation,
report) take their accent from the same table (``STAGE_ACCENT``). Focus rings, the active tab line
and selections use the accent (violet in dark and light, bronze in studio); primary buttons are a violet -> cyan
gradient (studio: bronze -> amber) (``primary`` ->
``primary_end``; both ends are checked against the white label, and since relative luminance is
convex along a straight sRGB line, no colour in between is lighter than the lighter end). Charts
use a categorical palette per theme (``CHARTS[...]["series"]``) and the perceptual ``plasma`` map
for contours. Older theme names resolve through ``normalize`` (``classic``, the 1.2-1.6 light
theme, opens ``light``).

Layout tokens (all themes): a type scale in points (``TYPE_PT``: display, title, subtitle,
body, caption), spacing on an 8 px grid (``SPACE``, with a 4 px half step), corner radii
(``RADIUS``: small, medium, large), motion (``MOTION``, used by ``doe_gui.anim``) and a card
style any page can opt into by giving a ``QFrame`` the property ``card="true"`` (and optionally
``stage="plan"`` etc. for an accent top edge). Changing a value here re-skins the app; no other
module holds a colour of the look.

Self-contained on purpose: ``apply`` forces the Fusion style, sets a complete QPalette and a
stylesheet that gives every widget class in use explicit foreground AND background colours.
Nothing is left to the operating system's palette: in 1.1 the stylesheet painted buttons and
group boxes white but took the text colour from the OS palette, so under Windows dark mode
the labels were white on white and the inputs black (the OS ``Base`` colour).

Every colour in the GUI is a token of this module: the stylesheet, the icons (``icon``), the
charts (``CHARTS``) and the printed report (``REPORT``). ``tests/test_gui_theme.py`` checks that
the stylesheet uses only tokens and that no other ``doe_gui`` module writes a colour literal; the
readable pairs are listed in ``contrast_pairs`` (WCAG 2.x contrast ratio, >= 4.5 for text, >= 3
for disabled text, icons and other graphical marks).
"""

from __future__ import annotations

DEFAULT = "vivid"
NAMES = ("studio", "dark", "light", "vivid")
# what the user can pick (Görünüm > Tema): follow the OS, or one theme; "system" is the default
CHOICES = ("system", "light", "dark", "studio", "vivid")
DEFAULT_CHOICE = "system"
# names written by older settings: 1.2-1.6 had "classic" (a light theme) besides light and dark
LEGACY_NAMES = {"classic": "light"}
UI_FONTS = ("Segoe UI", "DejaVu Sans")  # VS Code on Windows uses Segoe UI; DejaVu ships with matplotlib
MONO_FONTS = ("Cascadia Mono", "Consolas", "DejaVu Sans Mono")
# type scale (pt): hero numbers and start-screen titles, page titles, section headings, body
# text, small notes
TYPE_PT = {"display": 20, "title": 14, "subtitle": 12, "body": 10, "caption": 9.5}
# the names the stylesheet used before 2.1 (kept: other modules may read them)
FONT_PT = {"body": TYPE_PT["body"], "small": TYPE_PT["caption"], "heading": TYPE_PT["subtitle"],
           "title": TYPE_PT["title"]}
# spacing (px) on an 8 px grid, with a 4 px half step for tight controls
SPACE = {"xs": 4, "sm": 8, "md": 16, "lg": 24, "xl": 32}
# corner radii (px): buttons and inputs, panels and tiles, cards
RADIUS = {"small": 3, "medium": 4, "large": 8}
# shell sizes (px): toolbar icons (large, label under the icon; a window lower than ``compact_h`` puts the label
# beside a ``toolbar_icon_compact`` icon so its page keeps the height), project tree icons, the widest the
# command search box grows, the status bar's message area never gets narrower than
SHELL = {"toolbar_icon": 28, "toolbar_icon_compact": 20, "compact_h": 780, "tree_icon": 18, "tree_indent": 10, "sidebar_w": 214, "shell_gap": 12, "nav_icon": 20,
         "nav_pad_v": 8, "nav_pad_h": 12, "nav_radius": 10, "search_max": 320, "search_wide": 280, "status_message_min": 108,
         "search_min": 120, "search_pad_v": 5, "search_pad_h": 14, "item_pad_v": 4, "item_pad_h": 10,
         "tree_pad_v": 3, "tree_pad_h": 2, "dialog_w": 480, "dialog_h": 460}
# motion (``doe_gui.anim``): durations in ms and the distance a slide travels, in px
MOTION = {"fast_ms": 120, "normal_ms": 180, "slide_px": SPACE["sm"], "count_ms": 700, "pulse_ms": 1600}
# dashboard sizes (px): the narrowest a design card gets before the row wraps, design card
# icon, the wizard's stage-header icon
DASH = {"card_min_w": 200,
        "card_icon": 32, "stage_icon": 28, "stroke": 2, "reflow_w": 900, "focus_inset": 2,
        # 2.5: the narrowest a chart card gets before the grid drops a column (Analiz), and the Proje Panosu
        # preview section: rows of the worksheet preview, chart height, narrowest preview card
        "grid_cell_min": 440, "preview_rows": 8, "preview_chart_h": 250, "preview_min_w": 320,
        # the "Örnek projeler" cards: the narrowest a demo card gets before the row wraps
        "demo_min_w": 200,
        # "Canlı" start page: the narrowest a template tile gets, rows of the recent list and of the items list
        "template_min_w": 132, "template_h": 118, "recent_rows": 5, "items_rows": 6,
        # the compact hero banner (its height, the share of the art's width the text keeps clear of) and the
        # narrowest card of the "Analiz ve Sonuçlar" row (four across in a wide window, then 2 x 2, then one)
        "hero_h": 112, "hero_art_share": 0.76, "analysis_min_w": 248}

# Table headers (px): the style sheet's section padding and border, plus a little slack for text that must
# fit a section (the Proje Panosu preview elides its headers with ``header_inset()``)
TABLE = {"header_pad_x": 6, "header_pad_y": 4, "header_border": 1, "header_slack": 2}


def header_inset() -> int:
    """Width a header section loses around its text: side padding on both sides, the border and the slack."""
    return 2 * TABLE["header_pad_x"] + TABLE["header_border"] + TABLE["header_slack"]


# Analiz (2.4): the desirability gauge (px) - arc thickness, needle width, hub radius, smallest size - and
# the share of the 0..1 scale where the arc turns warning / good (our choice, not a literature value)
GAUGE = {"stroke": 14, "needle": 3, "hub": 6, "min_w": 200, "min_h": 124, "pad": 12,
         "warn_below": 1 / 3, "good_from": 2 / 3,
         # 2.5: the compact gauge beside the Analiz selectors (a smaller arc, so a chart stays above the fold)
         "compact_w": 128, "compact_h": 66, "compact_stroke": 9, "compact_pad": 4,
         # 2.5 fix: the one-line gauge of the Analiz selector strip (arc left, number right), no taller than it
         "strip_w": 104, "strip_h": 34, "strip_stroke": 5, "strip_pad": 1, "strip_hub": 3,
         # the compact gauge: gap (px) between the hub dot and the number above it
         "compact_value_gap": 6}

# Phase 5 surface primitives (px). A raised panel (``QFrame[panel="true"]``) has a ``panel`` radius, a 1 px
# ``panel_border`` and the soft shadow of ``ELEVATION``; an inner tile or card inside a panel uses ``inner``; a
# field (line edit, spin box, combo) has the recessed ``field`` fill, the ``field`` radius and a ``focus`` px ring
# in the accent (the padding gives the extra pixel back, so a focused field keeps its size); a pill button or chip
# has the ``pill`` radius (<= half the control height: Qt drops a larger radius and draws square corners); a section header carries an icon tile of ``tile`` px (``tile_icon`` px glyph).
SURFACE = {"panel": 12, "inner": 8, "field": 6, "pill": 12, "chip_radius": 9, "tile": 28, "tile_icon": 16, "tile_radius": 8,
           "border": 1, "focus": 2, "pill_pad_v": 3, "pill_pad_h": 14, "chip_pad_v": 2, "chip_pad_h": 10}
# Qt style sheets have no box-shadow: ``elevate`` puts a QGraphicsDropShadowEffect (colour token ``panel_shadow``,
# this alpha 0..1) under a panel. blur and offset in px.
ELEVATION = {"blur": 22, "dy": 4, "alpha": 0.4}

# Phase 5 content pages (cards.py, the Experiment Sheet): px sizes. ``tile`` is the lettered tile that leads a
# factor / response card (``tile_radius`` its corner); ``action`` an icon-only row button (Cogalt / Sil) with a
# ``action_icon`` glyph; the coded axis of a factor (``RangeStrip``) is ``strip_h`` high, its bar ``track`` thick,
# its three stops ``stop`` px in radius with a ``ring`` px halo, ``tick`` the minor tick length, ``code_h`` the
# height of the coded -1 / 0 / +1 pills above it; ``legend_h`` the run-type legend row, ``kpi_gap`` the gap
# between the glyph tile and the text of a stacked summary chip (``cards.MetricChip`` with an icon: the
# Experiment Sheet's KPI chips; the start page's KPI tiles are gone).
CARD = {"tile": 40, "tile_radius": 10, "action": 30, "action_icon": 16, "strip_h": 62, "track": 4, "stop": 6,
        "ring": 2, "tick": 4, "code_h": 17, "legend_h": 26, "kpi_gap": 8}

# Window chrome (px): the brand mark in the header band, the gap between its parts, the vertical padding of the
# band's text actions (the horizontal one is ``SURFACE["pill_pad_h"]``, the radius ``SURFACE["pill"]``), the page
# tab's top radius / padding, the status bar's divider inset and segment padding, the band's padding
# the app icon (``packaging/make_icon.py``), one look for every theme: a retro lilac ("eflatun") tile, a diagonal
# ``tile`` -> ``tile_end`` gradient ruled like graph paper (``grid``, drawn at ``grid_alpha`` of 255), the letters
# and the flask's bubbles in ``ink`` over a hard offset ``shadow`` (the 1980s print look); ``liquid`` fills the
# flask that stands for the "o"
ICON = {"tile": "#c9a0ee", "tile_end": "#9a5ad2", "grid": "#ffffff", "grid_alpha": 70, "ink": "#ffffff",
        "shadow": "#4a1a78", "liquid": "#ff4f9a"}
CHROME = {"brand_mark": 24, "brand_gap": 8, "action_pad_v": 2, "tab_radius": 8, "tab_pad_v": 5, "tab_pad_h": 14,
          "divider_inset": 5, "segment_pad": 8, "band_pad_v": 3, "band_pad_h": 12,
          # "Canlı": the header band's round action buttons and the notification dot, the toolbar's radius and margin
          # and the start page's hero art width (the sidebar art takes the sidebar's width)
          "band_button": 28, "band_dot": 6, "toolbar_radius": 12, "toolbar_margin": 8, "art_hero_w": 840}

# token -> colour. Names describe the role, not the hue.
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#1f1f1f",             # editor surface: the pages
        "fg": "#cccccc",
        "fg_strong": "#e7e7e7",      # titles
        "muted": "#9d9d9d",          # hints, secondary text, inactive tabs
        "card": "#252525",           # group boxes, panels (a step above the surface)
        "border": "#2b2b2b",
        "sidebar": "#181818",        # the sidebar: home button, project tree
        "sidebar_fg": "#cccccc",
        # vivid accents (2.0): page colours, icons, chart series
        "violet": "#a78bfa",
        "cyan": "#22d3ee",
        "orange": "#fb923c",
        "green": "#4ade80",
        "pink": "#f472b6",
        "yellow": "#facc15",
        "accent": "#a78bfa",         # focus border, tab line, selected tile edge (the violet accent)
        "view": "#1f1f1f",           # tables, lists, text views
        "input": "#313131",          # line edits, spin boxes, combo boxes
        "input_border": "#3c3c3c",
        "placeholder": "#a0a0a0",
        "button": "#313131",         # secondary buttons
        "button_fg": "#cccccc",
        "button_hover": "#3c3c3c",
        "button_pressed": "#2a2a2a",
        "button_border": "#3c3c3c",
        "primary": "#7c3aed",        # primary buttons (gradient start), check marks, current wizard step
        "primary_end": "#0e7490",    # primary buttons: gradient end (violet -> cyan)
        "primary_fg": "#ffffff",
        "primary_hover": "#6d28d9",
        "primary_hover_end": "#155e75",
        "primary_pressed": "#5b21b6",
        "primary_pressed_end": "#164e63",
        "disabled": "#262626",
        "disabled_fg": "#808080",
        "selection": "#3b2a6b",
        "selection_fg": "#ffffff",
        "hover": "#2a2d2e",
        "header": "#252526",         # table headers
        "header_fg": "#cccccc",
        "grid": "#2b2b2b",
        "alt_row": "#242424",
        "tooltip": "#202020",
        "tooltip_fg": "#cccccc",
        "status": "#181818",
        "status_fg": "#cccccc",
        "status_hover": "#2b2b2b",   # progress bar groove in the status bar
        "menu": "#1f1f1f",
        "menu_fg": "#cccccc",
        "menu_sel": "#6d28d9",
        "menu_sel_fg": "#ffffff",
        "error": "#f85149",
        "warning_fg": "#cca700",
        "link": "#22d3ee",
        "big_value": "#a78bfa",
        "help_bg": "#252526",        # page-help panel
        "help_fg": "#cccccc",
        "help_border": "#3c3c3c",
        "next_bg": "#251d3a",        # next-step strip
        "next_fg": "#e7e7e7",
        "response_bg": "#3b2a16",    # worksheet columns to fill in (an orange tint, the responses' hue)
        "tip_bg": "#3b2a16",         # dashboard "Hızlı Başlangıç" tip card (the same warm tint)
        "bad_bg": "#5a1d1d",         # optimizer cells that are not numbers
        "scroll": "#424242",
        "scroll_hover": "#4f4f4f",
        "mdi": "#181818",            # behind the pages (kept with the token set; no rule draws it since 2.9)
        "toolbar": "#2e1065",        # the brand band: menu bar + toolbar, a left-to-right gradient
        "toolbar_end": "#3b1578",    # ... to this colour (both ends are in ``contrast_pairs``)
        "toolbar_fg": "#f5f3ff",
        "toolbar_hover": "#5b21b6",
        "toolbar_pressed": "#1e0a4a",
        "toolbar_border": "#6d28d9", # the band's lower edge and its group separators
        "search": "#1e0a4a",         # the command search box on the band
        "search_border": "#7c3aed",
        "icon": "#cccccc",           # line icons without a colour of their own (``ICON_ACCENT``)
        "factor_head": "#0e3a44",    # worksheet/grid headers of factors (cyan tint, the factors' hue)
        "factor_head_fg": "#e7e7e7",
        "response_head": "#4a2810",  # ... and of responses (orange tint)
        "response_head_fg": "#e7e7e7",
        "excluded": "#3a3a3a",       # worksheet rows marked Hariç (>= 1.3:1 against the rows)
        "excluded_fg": "#c8c8c8",
        "derived": "#233424",        # worksheet cells computed by a formula (read-only)
        "derived_fg": "#cfe3c8",
        "heat_0": "#1d4e6b",
        "heat_0_fg": "#ffffff",
        "heat_1": "#1f5f5a",
        "heat_1_fg": "#ffffff",
        "heat_2": "#55611f",
        "heat_2_fg": "#ffffff",
        "heat_3": "#7a5418",
        "heat_3_fg": "#ffffff",
        "heat_4": "#8a3a22",
        "heat_4_fg": "#ffffff",
        "badge_fg": "#1f1f1f",
        "step_current": "#7c3aed",   # wizard chevrons: current / done or reachable / not yet
        "step_current_fg": "#ffffff",
        "step_done": "#3c3c3c",
        "step_done_fg": "#e7e7e7",
        "step_todo": "#252526",
        "step_todo_fg": "#9d9d9d",
        "tile": "#252526",           # objective and start tiles: flat cards
        "tile_fg": "#cccccc",
        "tile_border": "#3c3c3c",
        "tile_hover": "#2a2d2e",
        "tile_sel": "#3b2a6b",
        "tile_sel_fg": "#ffffff",
        "tile_sel_border": "#a78bfa",   # the frame of the "Canli" tile: the theme accent (the gradient tile is dormant here)
        "card_border": "#2b2b2b",    # opt-in cards (``card="true"``): edge and the lower "elevation" edge
        "card_shadow": "#121212",
        # Phase 5 surface primitives (see SURFACE / ELEVATION): ``panel`` is the raised fill and equals ``card``
        # (charts on a card are painted in the card colour); the border, shadow, recessed field, tinted pill,
        # solid (flat, no gradient) primary, outline and icon-tile colours complete the set
        "panel": "#252525",
        "panel_border": "#3a3a3a",
        "panel_shadow": "#000000",
        "field": "#181818",
        "field_border": "#444444",
        "pill_bg": "#3b2a6b",
        "pill_fg": "#e6dcff",
        "solid": "#6d28d9",
        "solid_hover": "#7c3aed",
        "solid_pressed": "#5b21b6",
        "solid_fg": "#ffffff",
        "outline": "#8b7bd8",
        "icon_tile": "#33304a",
        "band": "#2a2a2a",           # Experiment Sheet: the alternate (banded) row, a step the eye can see
        # Window chrome: the header band (brand, search, menu) sits on ``chrome``; its text,
        # the muted tagline and the hairline divider (also the status bar's segment divider)
        "chrome": "#141414",
        "chrome_fg": "#e7e7e7",
        "chrome_muted": "#a8a8a8",
        "chrome_divider": "#3a3a3a",
        # "Canlı" tokens: the far stop of the header band and of the selected start tile (equal to chrome in the three old themes: a flat band;
        # only the vivid theme's differs), the command search's text and placeholder on the band, the success tint
        "chrome_end": "#141414",
        "chrome_disabled": "#808080",   # disabled ink of the header band actions
        "chrome_hover": "#2a2d2e",      # hover tint of a control on the band (a round button, a focused action)
        "chrome_focus": "#a78bfa",      # its keyboard focus ring on the band
        # the start page's hero banner. In the three themes without an art set the hero is the header band's own
        # gradient, so these mirror the ``chrome`` tokens and the banner renders exactly as before; "Canlı" gives
        # it the mockup's pale lavender surface, a far lighter band than the header, with its own dark ink.
        "hero": "#141414",
        "hero_end": "#141414",
        "hero_fg": "#e7e7e7",
        "hero_muted": "#a8a8a8",
        "band_dot": "#f472b6",        # the dot on a band button: a warning waits (3:1 on both band stops)
        "search_fg": "#cccccc",
        "search_placeholder": "#a0a0a0",
        "tile_sel_end": "#2a1a52",
        "success_bg": "#233424",
        "success_fg": "#cfe3c8",
    },
    # light (2.1): cool off-white surfaces, white cards and inputs, dark slate ink; the accents
    # are the deeper shades of the same six hues (each 3:1 on every light surface)
    "light": {
        "bg": "#f8fafc",
        "fg": "#1e293b",
        "fg_strong": "#0f172a",
        "muted": "#475569",
        "card": "#ffffff",
        "border": "#e2e8f0",
        "sidebar": "#f1f5f9",
        "sidebar_fg": "#1e293b",
        "violet": "#7c3aed",
        "cyan": "#0e7490",
        "orange": "#c2410c",
        "green": "#15803d",
        "pink": "#be185d",
        "yellow": "#a16207",
        "accent": "#7c3aed",
        "view": "#ffffff",
        "input": "#ffffff",
        "input_border": "#cbd5e1",
        "placeholder": "#64748b",
        "button": "#f1f5f9",
        "button_fg": "#1e293b",
        "button_hover": "#e2e8f0",
        "button_pressed": "#cbd5e1",
        "button_border": "#cbd5e1",
        "primary": "#7c3aed",
        "primary_end": "#0e7490",
        "primary_fg": "#ffffff",
        "primary_hover": "#6d28d9",
        "primary_hover_end": "#155e75",
        "primary_pressed": "#5b21b6",
        "primary_pressed_end": "#164e63",
        "disabled": "#e2e8f0",
        "disabled_fg": "#64748b",
        "selection": "#ede9fe",
        "selection_fg": "#2e1065",
        "hover": "#e2e8f0",
        "header": "#f1f5f9",
        "header_fg": "#1e293b",
        "grid": "#e2e8f0",
        "alt_row": "#f8fafc",
        "tooltip": "#ffffff",
        "tooltip_fg": "#1e293b",
        "status": "#f1f5f9",
        "status_fg": "#334155",
        "status_hover": "#e2e8f0",
        "menu": "#ffffff",
        "menu_fg": "#1e293b",
        "menu_sel": "#6d28d9",
        "menu_sel_fg": "#ffffff",
        "error": "#b91c1c",
        "warning_fg": "#92400e",
        "link": "#0e7490",
        "big_value": "#6d28d9",
        "help_bg": "#f1f5f9",
        "help_fg": "#1e293b",
        "help_border": "#cbd5e1",
        "next_bg": "#f5f3ff",
        "next_fg": "#1e1b4b",
        "response_bg": "#fff7ed",
        "tip_bg": "#fff7ed",
        "bad_bg": "#fee2e2",
        "scroll": "#cbd5e1",
        "scroll_hover": "#94a3b8",
        "mdi": "#e9eef4",
        "toolbar": "#ede9fe",
        "toolbar_end": "#ddd6fe",
        "toolbar_fg": "#2e1065",
        "toolbar_hover": "#ddd6fe",
        "toolbar_pressed": "#c4b5fd",
        "toolbar_border": "#c4b5fd",
        "search": "#ffffff",
        "search_border": "#a78bfa",
        "icon": "#334155",
        "factor_head": "#cffafe",
        "factor_head_fg": "#164e63",
        "response_head": "#ffedd5",
        "response_head_fg": "#7c2d12",
        "excluded": "#d1d5db",
        "excluded_fg": "#374151",
        "derived": "#d1f7dc",
        "derived_fg": "#14532d",
        "heat_0": "#cfe6f5",
        "heat_0_fg": "#1e293b",
        "heat_1": "#cdeae0",
        "heat_1_fg": "#1e293b",
        "heat_2": "#ecefc0",
        "heat_2_fg": "#1e293b",
        "heat_3": "#f9dfa6",
        "heat_3_fg": "#1e293b",
        "heat_4": "#f6c3b0",
        "heat_4_fg": "#1e293b",
        "badge_fg": "#ffffff",
        "step_current": "#7c3aed",
        "step_current_fg": "#ffffff",
        "step_done": "#e2e8f0",
        "step_done_fg": "#1e293b",
        "step_todo": "#f1f5f9",
        "step_todo_fg": "#475569",
        "tile": "#ffffff",
        "tile_fg": "#1e293b",
        "tile_border": "#cbd5e1",
        "tile_hover": "#f1f5f9",
        "tile_sel": "#ede9fe",
        "tile_sel_fg": "#2e1065",
        "tile_sel_border": "#7c3aed",   # the frame of the "Canli" tile: the theme accent (the gradient tile is dormant here)
        "card_border": "#e2e8f0",
        "card_shadow": "#cbd5e1",
        "panel": "#ffffff",
        "panel_border": "#cbd5e1",
        "panel_shadow": "#64748b",
        "field": "#f8fafc",
        "field_border": "#b6c2d1",
        "pill_bg": "#ede9fe",
        "pill_fg": "#4c1d95",
        "solid": "#6d28d9",
        "solid_hover": "#5b21b6",
        "solid_pressed": "#4c1d95",
        "solid_fg": "#ffffff",
        "outline": "#7c3aed",
        "icon_tile": "#ede9fe",
        "band": "#eef2f7",
        # Window chrome: the header band (brand, search, menu) sits on ``chrome``; its text,
        # the muted tagline and the hairline divider (also the status bar's segment divider)
        "chrome": "#ffffff",
        "chrome_fg": "#1e293b",
        "chrome_muted": "#475569",
        "chrome_divider": "#cbd5e1",
        # "Canlı" tokens: the far stop of the header band and of the selected start tile (equal to chrome in the three old themes: a flat band;
        # only the vivid theme's differs), the command search's text and placeholder on the band, the success tint
        "chrome_end": "#ffffff",
        "chrome_disabled": "#64748b",   # disabled ink of the header band actions
        "chrome_hover": "#e2e8f0",      # hover tint of a control on the band (a round button, a focused action)
        "chrome_focus": "#7c3aed",      # its keyboard focus ring on the band
        # the start page's hero banner. In the three themes without an art set the hero is the header band's own
        # gradient, so these mirror the ``chrome`` tokens and the banner renders exactly as before; "Canlı" gives
        # it the mockup's pale lavender surface, a far lighter band than the header, with its own dark ink.
        "hero": "#ffffff",
        "hero_end": "#ffffff",
        "hero_fg": "#1e293b",
        "hero_muted": "#475569",
        "band_dot": "#be185d",        # the dot on a band button: a warning waits (3:1 on both band stops)
        "search_fg": "#1e293b",
        "search_placeholder": "#64748b",
        "tile_sel_end": "#fce7f3",
        "success_bg": "#dcfce7",
        "success_fg": "#14532d",
    },
    # studio (2.6): warm charcoal surfaces, soft ivory ink, a bronze / amber brand band and primary buttons;
    # the six accent hues keep their token names but are shifted warm (violet is a dusty mauve, no indigo)
    "studio": {
        "bg": "#1c1917",
        "fg": "#e8e2d9",
        "fg_strong": "#f5f0e8",
        "muted": "#a39a8e",
        "card": "#292420",
        "border": "#2e2927",
        "sidebar": "#161312",
        "sidebar_fg": "#e8e2d9",
        "violet": "#c8a2c8",
        "cyan": "#5eccc0",
        "orange": "#f0a060",
        "green": "#a8c97f",
        "pink": "#e3909b",
        "yellow": "#ebcb5e",
        "accent": "#d08c4a",
        "view": "#1c1917",
        "input": "#2a2624",
        "input_border": "#40382f",
        "placeholder": "#a0978b",
        "button": "#2f2a27",
        "button_fg": "#e8e2d9",
        "button_hover": "#3a3430",
        "button_pressed": "#262220",
        "button_border": "#40382f",
        "primary": "#8a4b1c",
        "primary_end": "#a8641f",
        "primary_fg": "#ffffff",
        "primary_hover": "#7a4018",
        "primary_hover_end": "#945616",
        "primary_pressed": "#6a3714",
        "primary_pressed_end": "#814a12",
        "disabled": "#26221f",
        "disabled_fg": "#8a8176",
        "selection": "#5a3a1c",
        "selection_fg": "#ffffff",
        "hover": "#2f2a27",
        "header": "#252120",
        "header_fg": "#e8e2d9",
        "grid": "#2e2927",
        "alt_row": "#211e1c",
        "tooltip": "#252120",
        "tooltip_fg": "#e8e2d9",
        "status": "#161312",
        "status_fg": "#e8e2d9",
        "status_hover": "#2e2927",
        "menu": "#1c1917",
        "menu_fg": "#e8e2d9",
        "menu_sel": "#8a4b1c",
        "menu_sel_fg": "#ffffff",
        "error": "#f0675d",
        "warning_fg": "#d9a441",
        "link": "#5eccc0",
        "big_value": "#d9954f",
        "help_bg": "#252120",
        "help_fg": "#e8e2d9",
        "help_border": "#40382f",
        "next_bg": "#2d2218",
        "next_fg": "#f5f0e8",
        "response_bg": "#3a2a18",
        "tip_bg": "#3a2a18",
        "bad_bg": "#5a2420",
        "scroll": "#4a423b",
        "scroll_hover": "#5a5148",
        "mdi": "#161312",
        "toolbar": "#3a2416",
        "toolbar_end": "#4a2e1a",
        "toolbar_fg": "#f7efe4",
        "toolbar_hover": "#6b4423",
        "toolbar_pressed": "#2a180c",
        "toolbar_border": "#8a5a2b",
        "search": "#2a190e",
        "search_border": "#b87333",
        "icon": "#d6cec3",
        "factor_head": "#1f3a36",
        "factor_head_fg": "#f5f0e8",
        "response_head": "#4a2d12",
        "response_head_fg": "#f5f0e8",
        "excluded": "#38322e",
        "excluded_fg": "#d6cec3",
        "derived": "#263424",
        "derived_fg": "#dbe8cf",
        "heat_0": "#1d4e5c",
        "heat_0_fg": "#f5f0e8",
        "heat_1": "#2a5a4a",
        "heat_1_fg": "#f5f0e8",
        "heat_2": "#5a5a1f",
        "heat_2_fg": "#f5f0e8",
        "heat_3": "#80561a",
        "heat_3_fg": "#f5f0e8",
        "heat_4": "#8a3a22",
        "heat_4_fg": "#f5f0e8",
        "badge_fg": "#1c1917",
        "step_current": "#8a4b1c",
        "step_current_fg": "#ffffff",
        "step_done": "#40382f",
        "step_done_fg": "#f5f0e8",
        "step_todo": "#252120",
        "step_todo_fg": "#a39a8e",
        "tile": "#252120",
        "tile_fg": "#e8e2d9",
        "tile_border": "#40382f",
        "tile_hover": "#2f2a27",
        "tile_sel": "#5a3a1c",
        "tile_sel_fg": "#ffffff",
        "tile_sel_border": "#d08c4a",   # the frame of the "Canli" tile: the theme accent (the gradient tile is dormant here)
        "card_border": "#2e2927",
        "card_shadow": "#0f0d0c",
        "panel": "#292420",
        "panel_border": "#3d352f",
        "panel_shadow": "#000000",
        "field": "#171412",
        "field_border": "#4a4036",
        "pill_bg": "#4a3320",
        "pill_fg": "#f3cfa4",
        "solid": "#9a5a22",
        "solid_hover": "#a2601f",
        "solid_pressed": "#7e4519",
        "solid_fg": "#ffffff",
        "outline": "#b07a45",
        "icon_tile": "#33291f",
        "band": "#27221f",
        # Window chrome: the header band (brand, search, menu) sits on ``chrome``; its text,
        # the muted tagline and the hairline divider (also the status bar's segment divider)
        "chrome": "#1f1a17",
        "chrome_fg": "#f5f0e8",
        "chrome_muted": "#b3a898",
        "chrome_divider": "#3d352f",
        # "Canlı" tokens: the far stop of the header band and of the selected start tile (equal to chrome in the three old themes: a flat band;
        # only the vivid theme's differs), the command search's text and placeholder on the band, the success tint
        "chrome_end": "#1f1a17",
        "chrome_disabled": "#8a8176",   # disabled ink of the header band actions
        "chrome_hover": "#2f2a27",      # hover tint of a control on the band (a round button, a focused action)
        "chrome_focus": "#d08c4a",      # its keyboard focus ring on the band
        # the start page's hero banner. In the three themes without an art set the hero is the header band's own
        # gradient, so these mirror the ``chrome`` tokens and the banner renders exactly as before; "Canlı" gives
        # it the mockup's pale lavender surface, a far lighter band than the header, with its own dark ink.
        "hero": "#1f1a17",
        "hero_end": "#1f1a17",
        "hero_fg": "#f5f0e8",
        "hero_muted": "#b3a898",
        "band_dot": "#e3909b",        # the dot on a band button: a warning waits (3:1 on both band stops)
        "search_fg": "#e8e2d9",
        "search_placeholder": "#a0978b",
        "tile_sel_end": "#4a3320",
        "success_bg": "#263424",
        "success_fg": "#dbe8cf",
    },
    # vivid ("Canlı"): lavender page, white cards, a violet header band and primary buttons; the six accent hues are
    # the proven ``light`` ones, the neutrals are violet-tinted
    "vivid": {
        "bg": "#f3f0ff",
        "fg": "#1e1b3a",
        "fg_strong": "#140f33",
        "muted": "#5b5680",
        "card": "#ffffff",
        "border": "#e4ddff",
        "sidebar": "#ede9fe",
        "sidebar_fg": "#2e2a45",
        "violet": "#7c3aed",
        "cyan": "#0e7490",
        "orange": "#c2410c",
        "green": "#15803d",
        "pink": "#be185d",
        "yellow": "#a16207",
        "accent": "#7c3aed",
        "view": "#ffffff",
        "input": "#ffffff",
        "input_border": "#c9bff0",
        "placeholder": "#6b6690",
        "button": "#ede9fe",
        "button_fg": "#2e2a45",
        "button_hover": "#ddd6fe",
        "button_pressed": "#c4b5fd",
        "button_border": "#c4b5fd",
        "primary": "#8054f8",
        "primary_end": "#4f2bc8",
        "primary_fg": "#ffffff",
        "primary_hover": "#6a48f0",
        "primary_hover_end": "#4322b0",
        "primary_pressed": "#5a38dc",
        "primary_pressed_end": "#381a9a",
        "disabled": "#e4ddff",
        "disabled_fg": "#6b6690",
        "selection": "#ddd6fe",
        "selection_fg": "#2e1065",
        "hover": "#e4ddff",
        "header": "#ede9fe",
        "header_fg": "#2e2a45",
        "grid": "#e4ddff",
        "alt_row": "#f8f6ff",
        "tooltip": "#ffffff",
        "tooltip_fg": "#2e2a45",
        "status": "#ede9fe",
        "status_fg": "#3b3560",
        "status_hover": "#ddd6fe",
        "menu": "#ffffff",
        "menu_fg": "#2e2a45",
        "menu_sel": "#6d28d9",
        "menu_sel_fg": "#ffffff",
        "error": "#b91c1c",
        "warning_fg": "#92400e",
        "link": "#0e7490",
        "big_value": "#6d28d9",
        "help_bg": "#ede9fe",
        "help_fg": "#2e2a45",
        "help_border": "#c4b5fd",
        "next_bg": "#f5f3ff",
        "next_fg": "#1e1b4b",
        "response_bg": "#fff7ed",
        "tip_bg": "#fff7ed",
        "bad_bg": "#fee2e2",
        "scroll": "#c4b5fd",
        "scroll_hover": "#a393e6",
        "mdi": "#e9e4ff",
        "toolbar": "#d9d4f6",
        "toolbar_end": "#b6d3f0",
        "toolbar_fg": "#2e2a45",
        "toolbar_hover": "#ece8fb",
        "toolbar_pressed": "#ddd6fe",
        "toolbar_border": "#e4ddff",
        "search": "#6b49f2",
        "search_border": "#8f74f5",
        "icon": "#3b3560",
        "factor_head": "#cffafe",
        "factor_head_fg": "#164e63",
        "response_head": "#ffedd5",
        "response_head_fg": "#7c2d12",
        "excluded": "#d1d5db",
        "excluded_fg": "#374151",
        "derived": "#d1f7dc",
        "derived_fg": "#14532d",
        "heat_0": "#cfe6f5",
        "heat_0_fg": "#1e293b",
        "heat_1": "#cdeae0",
        "heat_1_fg": "#1e293b",
        "heat_2": "#ecefc0",
        "heat_2_fg": "#1e293b",
        "heat_3": "#f9dfa6",
        "heat_3_fg": "#1e293b",
        "heat_4": "#f6c3b0",
        "heat_4_fg": "#1e293b",
        "badge_fg": "#ffffff",
        "step_current": "#7c3aed",
        "step_current_fg": "#ffffff",
        "step_done": "#e4ddff",
        "step_done_fg": "#2e2a45",
        "step_todo": "#ede9fe",
        "step_todo_fg": "#5b5680",
        "tile": "#ffffff",
        "tile_fg": "#2e2a45",
        "tile_border": "#c9bff0",
        "tile_hover": "#f3f0ff",
        "tile_sel": "#f2e3fd",
        "tile_sel_fg": "#2e1065",
        "tile_sel_border": "#a78bfa",   # the frame of the "Canli" tile: a lighter violet than the accent, so the tile's own dark ink keeps 4.5:1 on it
        "card_border": "#e4ddff",
        "card_shadow": "#c4b5fd",
        "panel": "#ffffff",
        "panel_border": "#c9bff0",
        "panel_shadow": "#6b6690",
        "field": "#f8f6ff",
        "field_border": "#b9acec",
        "pill_bg": "#ede9fe",
        "pill_fg": "#4c1d95",
        "solid": "#6d28d9",
        "solid_hover": "#5b21b6",
        "solid_pressed": "#4c1d95",
        "solid_fg": "#ffffff",
        "outline": "#7c3aed",
        "icon_tile": "#ede9fe",
        "band": "#ede9fe",
        "chrome": "#463d84",
        "chrome_fg": "#ffffff",
        "chrome_muted": "#e6dcff",
        "chrome_divider": "#7f75b8",
        "chrome_end": "#62569a",
        "chrome_disabled": "#c9bcff",   # disabled ink of the header band actions
        "chrome_hover": "#6a5fb0",      # hover tint of a control on the band (a round button, a focused action)
        "chrome_focus": "#efe9ff",      # its keyboard focus ring on the band (3:1 on the band's blue end too)
        # the start page's hero banner. In the three themes without an art set the hero is the header band's own
        # gradient, so these mirror the ``chrome`` tokens and the banner renders exactly as before; "Canlı" gives
        # it the mockup's violet gradient with white ink (both stops deep enough for 4.5:1 with the sub-line);
        # the pastel wave art supplies the pink and blue of the mockup's right half.
        "hero": "#5a3fd0",
        "hero_end": "#7050de",
        "hero_fg": "#ffffff",
        "hero_muted": "#f1ecff",
        "band_dot": "#fda4af",        # the dot on a band button: a warning waits (3:1 on both band stops)
        "search_fg": "#ffffff",
        "search_placeholder": "#f0ebff",
        "tile_sel_end": "#fce7f3",
        "success_bg": "#dcfce7",
        "success_fg": "#14532d",
    },
}

ACCENTS = ("violet", "cyan", "orange", "green", "pink", "yellow")
# the accent of each page type (keys: mainwindow.PAGE_ICONS)
PAGE_ACCENT = {"start": "violet", "factors": "cyan", "responses": "orange", "worksheet": "green",
               "analysis": "violet", "optimize": "pink", "notes": "yellow"}
# icon name -> accent; an icon not listed is drawn in the neutral "icon" token
ICON_ACCENT = {**PAGE_ACCENT, "wizard": "violet", "open": "yellow", "save": "cyan", "report": "orange",
               "example": "green", "screening": "cyan", "characterization": "orange", "rsm": "violet",
               "robustness": "green", "check": "green", "clock": "muted", "warning": "yellow"}
# the demo projects (start page "Örnek projeler", keys of ``texts.DEMO_CARDS``): one accent per domain for the
# card's top edge and its icon (``demo_<key>``), so the four cards tell apart at a glance
DEMO_ACCENT = {"cake": "pink", "synthesis": "cyan", "printing": "green", "coffee": "orange"}
ICON_ACCENT.update({f"demo_{key}": accent for key, accent in DEMO_ACCENT.items()})
# the workflow stages (plan -> runs -> analysis -> optimisation -> report) and the page or icon
# whose accent each one takes: a stage and its page can never drift apart
STAGE_SOURCE = {"plan": "factors", "runs": "worksheet", "analysis": "analysis", "optimize": "optimize",
                "report": "report"}
STAGE_ACCENT = {stage: ICON_ACCENT[src] for stage, src in STAGE_SOURCE.items()}


def stage_accent(stage: str, theme_name: str | None = None) -> str:
    """The accent colour of a workflow stage (``STAGE_ACCENT`` key)."""
    return color(STAGE_ACCENT.get(stage, "accent"), theme_name)


# Experiment Sheet (2.7): a run's type is a pill in the accent hue below (letters in ``badge_fg``), its status a dot
# in the tone below; the heatmap has HEAT_STEPS discrete steps (``heat_<i>`` with its own ``heat_<i>_fg``: a
# continuous ramp cannot keep every text readable). Our choice: five steps, cool to warm, equal-width bins.
RUN_TYPE_ACCENT = {"factorial": "cyan", "centre": "yellow", "axial": "orange", "edge": "pink", "optimal": "violet",
                   "screening": "green", "fraction": "violet", "imported": "muted"}
STATUS_TONE = {"completed": "green", "partial": "yellow", "pending": "muted"}
HEAT_STEPS = 5


def run_type_color(run_type: str, theme_name: str | None = None) -> str:
    """Pill colour of a run type (an unknown type gets the neutral ``muted``)."""
    return color(RUN_TYPE_ACCENT.get(run_type, "muted"), theme_name)


def status_color(status: str, theme_name: str | None = None) -> str:
    """Dot colour of a run status (``engine.row_status``)."""
    return color(STATUS_TONE.get(status, "muted"), theme_name)


def heat_step(value: float, lo: float, hi: float) -> int | None:
    """Heatmap step (0 .. HEAT_STEPS - 1) of ``value`` in [lo, hi] by equal-width bins; None when the range is
    empty (every value equal: nothing to grade) or a bound is missing. A value outside the range is clamped."""
    if lo is None or hi is None or not hi > lo:
        return None
    return max(0, min(HEAT_STEPS - 1, int((value - lo) / (hi - lo) * HEAT_STEPS)))


def heat_colors(step: int, theme_name: str | None = None) -> tuple[str, str]:
    """(background, foreground) of heatmap step ``step``."""
    return color(f"heat_{step}", theme_name), color(f"heat_{step}_fg", theme_name)


def icon_color(name: str, theme_name: str | None = None) -> str:
    """The colour of the line icon ``name``: its accent, or the neutral ``icon`` token."""
    return color(ICON_ACCENT.get(name, "icon"), theme_name)


def page_accent(icon_name: str, theme_name: str | None = None) -> str:
    """The accent colour of a page type (``mainwindow.PAGE_ICONS`` key)."""
    return color(PAGE_ACCENT.get(icon_name, "accent"), theme_name)


# --- "Canlı" widget style sheets (2.8) ---------------------------------------------------------
# The four themes share one application style sheet (``stylesheet``); the widgets below are new and would
# change that shared text for every theme, so each one gets its own small sheet from here instead. That
# keeps every colour, radius and padding in this module (the page and shell sources carry no literal) and
# leaves the application sheet of studio / dark / light untouched.

def hero_qss(theme_name: str | None = None) -> str:
    """The start page's hero banner: its own surface gradient (``hero`` -> ``hero_end``), the title in
    ``hero_fg`` and the sub-line in ``hero_muted``. The three themes without an art set set those four
    equal to the ``chrome`` ones, so their banner stays the header band's gradient; "Canlı" paints the
    mockup's violet band with white ink, which is a different surface from its header band. All four pairs
    are measured in ``contrast_pairs`` ("start page hero ...")."""
    t = tokens(theme_name)
    return ("QFrame#heroBanner { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 %(hero)s,"
            " stop:1 %(hero_end)s); border: none; border-radius: %(radius)spx; }"
            "QFrame#heroBanner QLabel { background: transparent; color: %(fg)s; }"
            "QFrame#heroBanner QLabel#heroTitle { color: %(fg)s; font-size: %(title)spt; font-weight: 700; }"
            "QFrame#heroBanner QLabel#heroText { color: %(muted)s; font-size: %(body)spt; }"
            % {"hero": t["hero"], "hero_end": t["hero_end"], "fg": t["hero_fg"],
               "muted": t["hero_muted"], "radius": SURFACE["panel"], "title": TYPE_PT["display"],
               "body": TYPE_PT["subtitle"]})


def chip_qss(kind: str = "info", theme_name: str | None = None) -> str:
    """A tinted pill label (``QLabel``), as ``QLabel#chip`` but in a chosen tone: ``info`` (pill_bg /
    pill_fg) or ``success`` (success_bg / success_fg). Used where one table or row needs two tones."""
    t = tokens(theme_name)
    bg, fg = ("success_bg", "success_fg") if kind == "success" else ("pill_bg", "pill_fg")
    return ("QLabel { background-color: %(bg)s; color: %(fg)s; border-radius: %(radius)spx; font-weight: 600;"
            " font-size: %(pt)spt; padding: %(pv)spx %(ph)spx; }"
            % {"bg": t[bg], "fg": t[fg], "radius": SURFACE["chip_radius"], "pt": TYPE_PT["caption"],
               "pv": SURFACE["chip_pad_v"], "ph": SURFACE["chip_pad_h"]})


def band_button_qss(theme_name: str | None = None) -> str:
    """A round glyph button on the header band (warnings / help / preferences): a chip of the band's
    hover tint at rest (so the glyph has a background of its own over the gradient) and the solid
    accent under the mouse; the focus ring is the band's. Both pairs are measured in
    ``contrast_pairs`` (``band button`` and ``band button, hover``)."""
    t = tokens(theme_name)
    box = CHROME["band_button"]
    return ("QToolButton { background-color: %(rest)s; border: none; border-radius: %(r)spx; color: %(fg)s;"
            " padding: 0px; margin: 0px;"
            " font-size: %(pt)spt;"
            " min-width: %(box)spx; max-width: %(box)spx; min-height: %(box)spx; max-height: %(box)spx; }"
            "QToolButton:hover { background-color: %(hover)s; color: %(hover_fg)s; }"
            "QToolButton:focus { border: %(focus)spx solid %(ring)s; }"
            % {"r": box // 2, "box": box, "rest": t["chrome_hover"], "hover": t["solid"],
               "hover_fg": t["solid_fg"], "ring": t["chrome_focus"],
               "focus": SURFACE["focus"], "fg": t["chrome_fg"], "pt": TYPE_PT["subtitle"]})


def band_dot_qss(theme_name: str | None = None) -> str:
    """The notification dot over a band button: a filled circle of ``band_dot`` px (3:1 on both stops
    of the band, ``contrast_pairs``)."""
    t = tokens(theme_name)
    d = CHROME["band_dot"]
    return ("QLabel { background-color: %(dot)s; border-radius: %(r)spx; min-width: %(d)spx; max-width: %(d)spx;"
            " min-height: %(d)spx; max-height: %(d)spx; }"
            % {"dot": t["band_dot"], "r": d // 2, "d": d})


def band_search_qss(theme_name: str | None = None) -> str:
    """The command search once it sits in the header band: the look the application sheet gives it in
    the toolbar (``QToolBar QLineEdit#commandSearch``), which stops matching after the reparent."""
    t = dict(tokens(theme_name))
    g = glass(theme_name)
    if g is not None:   # a translucent pill on the deep band
        t["search"], t["search_border"] = g["search"], g["search_edge"]
    return ("QLineEdit#commandSearch { color: %(fg)s; background-color: %(bg)s; border: %(bw)spx solid %(border)s;"
            " border-radius: %(radius)spx; padding: %(pv)spx %(ph)spx; min-width: %(min)spx; }"
            "QLineEdit#commandSearch:focus { border-color: %(focus)s; }"
            % {"fg": t["search_fg"], "bg": t["search"], "border": t["search_border"], "bw": SURFACE["border"],
               "radius": SPACE["md"], "pv": SHELL["search_pad_v"], "ph": SHELL["search_pad_h"],
               "min": SHELL["search_min"], "focus": t["chrome_focus"]})


# --- glass (2.9, "Canlı" only) -----------------------------------------------------------------
# The window paints an aurora (``shell.paint_aurora``) and the shell's surfaces - toolbar, sidebar, page panel,
# status bar - are translucent rounded panels over it. ``wash``: the diagonal base (stop, colour); ``glows``:
# (x, y, radius as fractions of the window, colour, alpha); ``band``: the deep strip under the brand row, fading
# out over ``band_fade`` px. Panel fills are ``rgba`` texts for the style sheet. A theme without an entry keeps
# its flat, opaque shell.
GLASS: dict[str, dict] = {
    "vivid": {
        "wash": ((0.0, "#a99fee"), (0.45, "#d8d3f8"), (1.0, "#e6b3ee")),
        "glows": ((0.0, 1.0, 0.42, "#8087d6", 0.85), (1.0, 1.0, 0.45, "#e58ae6", 0.75),
                  (1.0, 0.1, 0.38, "#8fd0f2", 0.8), (0.35, 0.12, 0.3, "#c9a3f2", 0.6)),
        "band": ((0.0, "#3a2f75"), (0.5, "#5a3f9e"), (1.0, "#4f7fbe")),
        "band_fade": 10,
        "panel": "rgba(255, 255, 255, 0.50)",          # toolbar, sidebar, status bar
        "panel_strong": "rgba(250, 248, 255, 0.80)",   # the page panel: text sits on it
        "edge": "rgba(255, 255, 255, 0.85)",
        "hover": "rgba(255, 255, 255, 0.60)",
        "line": "rgba(109, 40, 217, 0.18)",
        # the command search on the deep band: a darker inset, so its white ink keeps 4.5:1 over the band's
        # light (blue) end too - a white tint left the placeholder at 3.0:1 there
        "search": "rgba(24, 16, 64, 0.30)",
        "search_edge": "rgba(255, 255, 255, 0.45)",
        # the painted panel behind the menu row and the status bar; strong enough that the disabled ink of the
        # band's actions keeps 3:1 over the cyan glow in the top right corner (0.34 left it at 2.6:1)
        "fill": (255, 255, 255, 0.50),
        "stroke": (255, 255, 255, 0.85),
        "radius": 14,
    },
}


def glass(theme_name: str | None = None) -> dict | None:
    """The glass spec of a theme (``GLASS``), None for a theme with a flat shell."""
    return GLASS.get(normalize(theme_name) if theme_name else current())


def glass_qss(theme_name: str) -> str:
    """The rules that turn the shell of a glass theme into translucent panels over the window's aurora;
    appended to the application sheet (empty for the other themes, whose sheet stays as it was)."""
    g = GLASS.get(normalize(theme_name))
    if g is None:
        return ""
    t = dict(THEMES[normalize(theme_name)])
    t.update({f"g_{k}": v for k, v in g.items() if isinstance(v, (str, int))})
    t.update({"gap": SHELL["shell_gap"], "nav_pv": SHELL["nav_pad_v"], "nav_ph": SHELL["nav_pad_h"],
              "nav_r": SHELL["nav_radius"], "sm": SPACE["sm"], "xs": SPACE["xs"], "md": SPACE["md"],
              "pt_sub": TYPE_PT["subtitle"], "pt_cap": TYPE_PT["caption"], "tab_r": CHROME["tab_radius"] + 4,
              # the flat themes' vertical padding: 2 px more each side made the tab 4 px taller and left the page
              # 498 px of a 1024x700 window, under the 500 px the shell must leave it (tests/test_gui_layout.py)
              "tab_pv": CHROME["tab_pad_v"], "tab_ph": CHROME["tab_pad_h"]})
    grad = "qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, stop: 0 %s, stop: 1 %s)" % (t["primary"], t["primary_end"])
    t["pill"] = grad
    return """
QMainWindow#shell, #shellBody, #pageArea, QSplitter#shellSplitter { background: transparent; }
QSplitter#shellSplitter::handle { background: transparent; }
QSplitter#shellSplitter::handle:horizontal { width: %(gap)spx; }
#brandBand, #brandRow, #menuRow { background: transparent; border: none; }
#menuRow QMenuBar { color: %(toolbar_fg)s; }
#menuRow QMenuBar::item:selected { background-color: %(g_hover)s; color: %(toolbar_fg)s; }
#brandBand #menuRow QToolButton#bandAction { color: %(toolbar_fg)s; }
#brandBand #menuRow QToolButton#bandAction:hover { background-color: %(g_hover)s; }
#brandBand #menuRow QToolButton#bandAction:disabled { color: %(disabled_fg)s; }
QToolBar#mainToolbar { background: %(g_panel)s; border: 1px solid %(g_edge)s; border-radius: %(g_radius)spx;
                       margin: 0 %(gap)spx; padding: %(xs)spx %(sm)spx; spacing: %(xs)spx; }
QToolBar#mainToolbar QToolButton { min-width: 64px; }
QToolBar#mainToolbar QToolButton:hover { background-color: %(g_hover)s; }
QToolBar#mainToolbar::separator { background-color: %(g_line)s; }
#treePanel { background: %(g_panel)s; border: 1px solid %(g_edge)s; border-radius: %(g_radius)spx; }
#treePanel QLabel#art { background: transparent; }
#projectTree { background: transparent; border: none; }
#projectTree::item { border-radius: %(nav_r)spx; }
#projectTree::item:hover { background-color: %(g_hover)s; }
#projectTree::item:selected { background-color: %(g_panel_strong)s; border: none; color: %(fg_strong)s;
                              font-weight: 600; }
#projectTree::branch { background: transparent; }
#treeTitle { background: transparent; border: none; color: %(muted)s; font-size: %(pt_cap)spt; font-weight: 600;
             padding: %(sm)spx %(nav_ph)spx %(xs)spx %(nav_ph)spx; }
QPushButton#navItem:hover { background-color: %(g_hover)s; }
QPushButton#navItem:checked:hover { background: %(pill)s; }
QToolButton#pageTab { background: %(g_panel_strong)s; border: 1px solid %(g_edge)s; border-bottom: none;
                      border-top-left-radius: %(tab_r)spx; border-top-right-radius: %(tab_r)spx;
                      padding: %(tab_pv)spx %(tab_ph)spx; }
#pagePanel { background: %(g_panel_strong)s; border: 1px solid %(g_edge)s; border-radius: %(g_radius)spx; }
#pageStack, #pageStack > QWidget, #pageScroll, #pageScroll > QWidget, #pageScroll > QWidget > QWidget#pageContent {
    background: transparent; }
QStatusBar { background: transparent; border: none; }
#menuRow { margin-top: %(xs)spx; }
""" % t


def _rgba(value) -> tuple[int, int, int, float]:
    """A ``GLASS`` fill as (r, g, b, alpha): either the style sheet text ``rgba(r, g, b, a)`` or a tuple."""
    if isinstance(value, str):
        r, g, b, a = (part.strip() for part in value[value.index("(") + 1:value.rindex(")")].split(","))
        return int(r), int(g), int(b), float(a)
    return int(value[0]), int(value[1]), int(value[2]), float(value[3])


def over(fill, base: str) -> str:
    """The opaque colour of a translucent ``fill`` (a ``GLASS`` entry, text or tuple) painted over the opaque
    ``base`` (#rrggbb): what a glass panel really shows over one colour of the aurora."""
    r, g, b, a = _rgba(fill)
    under = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a * top + (1 - a) * low) for top, low in zip((r, g, b), under))


def toolbar_card_qss(theme_name: str | None = None) -> str:
    """The action toolbar as a floating card: rounded, inset from the window edge, no bottom border.
    Empty for a theme without an art set, which keeps the flat toolbar of studio, dark and light."""
    name = normalize(theme_name) if theme_name else current()
    if THEMES[name]["chrome"] == THEMES[name]["chrome_end"]:   # the flat-band themes keep the flat toolbar
        return ""
    # inset at the sides only: a vertical margin would cost the page those pixels, and the charts of
    # the Analiz page must stay above the fold at 1024x700 (tests/test_gui_polish.py)
    return ("QToolBar#mainToolbar { border: none; border-radius: %(r)spx; margin: 0 %(m)spx; }"
            % {"r": CHROME["toolbar_radius"], "m": CHROME["toolbar_margin"]})


# matplotlib colours: one style per screen theme, "print" for the report's charts (a printed page is white).
# Series (point, ref, sof, star) reach 3:1 against the chart background and differ from each other
# (tests/test_gui_theme.py). infeasible*: the hatched wash over the part of a contour / sweet-spot
# plot outside the constraints (fill with alpha, hatch and edge line opaque; the edge reaches 3:1
# against the background and the fill, as for a graphical object). marker_edge rings the optimum
# star, contour_line draws the iso-lines over the contour map (``cmap``: plasma, perceptual and colourful; its
# dark end needs light lines). ``series`` is the categorical palette, in the accent hues.
# surface_edge (with its alpha) draws the mesh lines of the 3D response surface; hover_edge is the
# ring of the contour's hover marker (a white dot with a dark ring reads on every plasma colour).
CHARTS: dict[str, dict] = {
    "dark": {"bg": "#1f1f1f", "fg": "#cccccc", "muted": "#9d9d9d", "grid": "#333333", "axis": "#6e6e6e",
             "point": "#22d3ee", "ref": "#fb923c", "insignificant": "#6e7681",
             "sof": {"R2": "#4ade80", "Q2": "#22d3ee", "validity": "#facc15", "repro": "#a78bfa"},
             "series": ("#a78bfa", "#22d3ee", "#fb923c", "#4ade80", "#f472b6", "#facc15"),
             "sweet": ("#831843", "#5b21b6", "#15803d"), "edge": "#cccccc", "star": "#f472b6",
             "marker_edge": "#ffffff", "contour_line": "#ffffff", "cmap": "plasma",
             "infeasible": "#0a0a0a", "infeasible_alpha": 0.7, "infeasible_edge": "#d4d4d4",
             "surface_edge": "#ffffff", "surface_edge_alpha": 0.18, "hover_edge": "#0a0a0a"},
    # the studio screen theme: warm paper (the studio card colour), ivory ink, the warm accent shades
    "studio": {"bg": "#292420", "fg": "#e8e2d9", "muted": "#a39a8e", "grid": "#352f2b", "axis": "#7a7066",
               "point": "#5eccc0", "ref": "#f0a060", "insignificant": "#7d746a",
               "sof": {"R2": "#a8c97f", "Q2": "#5eccc0", "validity": "#ebcb5e", "repro": "#c8a2c8"},
               "series": ("#c8a2c8", "#5eccc0", "#f0a060", "#a8c97f", "#e3909b", "#ebcb5e"),
               "sweet": ("#7a3b34", "#6b4423", "#4f7a2f"), "edge": "#e8e2d9", "star": "#e3909b",
               "marker_edge": "#ffffff", "contour_line": "#ffffff", "cmap": "plasma",
               "infeasible": "#0f0d0c", "infeasible_alpha": 0.7, "infeasible_edge": "#d6cec3",
               "surface_edge": "#ffffff", "surface_edge_alpha": 0.18, "hover_edge": "#0f0d0c"},
    # the light screen theme: the page surface, dark ink, the deeper accent shades
    "light": {"bg": "#f8fafc", "fg": "#1e293b", "muted": "#475569", "grid": "#e2e8f0", "axis": "#64748b",
              "point": "#0e7490", "ref": "#c2410c", "insignificant": "#94a3b8",
              "sof": {"R2": "#15803d", "Q2": "#0e7490", "validity": "#b45309", "repro": "#7c3aed"},
              "series": ("#7c3aed", "#0e7490", "#c2410c", "#15803d", "#be185d", "#a16207"),
              "sweet": ("#fbcfe8", "#ddd6fe", "#4ade80"), "edge": "#475569", "star": "#db2777",
              "marker_edge": "#ffffff", "contour_line": "#ffffff", "cmap": "plasma",
              "infeasible": "#94a3b8", "infeasible_alpha": 0.75, "infeasible_edge": "#1e293b",
              "surface_edge": "#1e293b", "surface_edge_alpha": 0.18, "hover_edge": "#0f172a"},
    # the vivid screen theme: the light chart palette on the lavender-tinted card colour
    "vivid": {"bg": "#ffffff", "fg": "#1e293b", "muted": "#475569", "grid": "#e2e8f0", "axis": "#64748b",
              "point": "#0e7490", "ref": "#c2410c", "insignificant": "#94a3b8",
              "sof": {"R2": "#15803d", "Q2": "#0e7490", "validity": "#b45309", "repro": "#7c3aed"},
              "series": ("#7c3aed", "#0e7490", "#c2410c", "#15803d", "#be185d", "#a16207"),
              "sweet": ("#fbcfe8", "#ddd6fe", "#4ade80"), "edge": "#475569", "star": "#db2777",
              "marker_edge": "#ffffff", "contour_line": "#ffffff", "cmap": "plasma",
              "infeasible": "#94a3b8", "infeasible_alpha": 0.75, "infeasible_edge": "#1e293b",
              "surface_edge": "#1e293b", "surface_edge_alpha": 0.18, "hover_edge": "#0f172a"},
    "print": {"bg": "#ffffff", "fg": "#1f1f1f", "muted": "#616161", "grid": "#e5e5e5", "axis": "#6e6e6e",
              "point": "#0e7490", "ref": "#c2410c", "insignificant": "#a0aab4",
              "sof": {"R2": "#15803d", "Q2": "#0e7490", "validity": "#b45309", "repro": "#7c3aed"},
              "series": ("#7c3aed", "#0e7490", "#c2410c", "#15803d", "#be185d", "#a16207"),
              "sweet": ("#fbcfe8", "#ddd6fe", "#4ade80"), "edge": "#616161", "star": "#db2777",
              "marker_edge": "#ffffff", "contour_line": "#ffffff", "cmap": "plasma",
              "infeasible": "#9e9e9e", "infeasible_alpha": 0.75, "infeasible_edge": "#212121",
              "surface_edge": "#1f1f1f", "surface_edge_alpha": 0.18, "hover_edge": "#0f172a"},
}

# The printed report (HTML / PDF): white paper, headings in a dark violet of the accent family. Text pairs are in
# ``report_pairs`` (checked like the UI pairs).
REPORT: dict[str, str] = {
    "text": "#1f1f1f", "title": "#6d28d9", "heading": "#6d28d9", "heading_rule": "#ddd6fe",
    "page": "#ffffff", "th_bg": "#f3f3f3", "cell_border": "#d4d4d4", "note": "#616161",
    "warn": "#b5200d", "good": "#1a7f37", "bad": "#b5200d", "mark": "#000000",
}


def report_pairs() -> list[tuple[str, str, str, float]]:
    """(what, foreground key, background key, minimum ratio) of the printed report."""
    return [("report text", "text", "page", 4.5), ("report title", "title", "page", 4.5),
            ("report headings", "heading", "page", 4.5), ("table headers", "text", "th_bg", 4.5),
            ("notes", "note", "page", 4.5), ("warnings", "warn", "page", 4.5),
            ("good values", "good", "page", 4.5), ("bad values", "bad", "page", 4.5),
            ("page header and numbers", "mark", "page", 4.5)]


def report_css() -> str:
    r = REPORT
    return f"""
body {{ font-family: 'Segoe UI', 'DejaVu Sans', Arial, sans-serif; font-size: 9pt; color: {r['text']}; }}
h1 {{ font-size: 17pt; font-weight: 600; color: {r['title']}; margin-bottom: 2px; }}
h2 {{ font-size: 13pt; font-weight: 600; color: {r['heading']}; margin-top: 16px;
      border-bottom: 1px solid {r['heading_rule']}; }}
h3 {{ font-size: 10.5pt; font-weight: 600; color: {r['text']}; margin-top: 10px; }}
table.t {{ border-collapse: collapse; margin: 4px 0 8px 0; }}
table.t th {{ background-color: {r['th_bg']}; font-weight: 600; text-align: left; }}
table.t th, table.t td {{ border: 1px solid {r['cell_border']}; padding: 2px 5px; }}
td.n {{ text-align: right; white-space: nowrap; }}
table.s8 th, table.s8 td {{ font-size: 8pt; }}
table.s7 th, table.s7 td {{ font-size: 7pt; padding: 1px 2px; }}
p.note {{ color: {r['note']}; }}
p.warn {{ color: {r['warn']}; }}
.good {{ color: {r['good']}; font-weight: 600; }}
.bad {{ color: {r['bad']}; font-weight: 600; }}
img {{ max-width: 100%; }}
"""


_current = DEFAULT


def normalize(name: str | None = None) -> str:
    """The theme ``name`` stands for: ``vivid``, ``studio``, ``dark`` or ``light`` as such, ``classic``
    (the 1.2-1.6 light theme) as ``light``, anything else (empty, unknown, ``system`` unresolved) as
    the default (``vivid``, "Canlı")."""
    name = LEGACY_NAMES.get(str(name or ""), str(name or ""))
    return name if name in THEMES else DEFAULT


def normalize_choice(value) -> str:
    """The user's stored choice (``CHOICES``): a theme name, a legacy name mapped to its theme,
    or ``system`` for anything else (an empty or unknown setting follows the OS)."""
    value = LEGACY_NAMES.get(str(value or ""), str(value or ""))
    return value if value in CHOICES else DEFAULT_CHOICE


def system_theme(app=None) -> str:
    """The theme the operating system asks for: Qt's colour scheme (Windows: the "app mode"
    light/dark setting), ``DEFAULT`` when the platform does not say (the offscreen platform of
    the tests and the self-test always says nothing, so they stay deterministic)."""
    try:
        from PySide6.QtGui import QGuiApplication
    except ImportError:   # pragma: no cover - the GUI always has PySide6
        return DEFAULT
    app = app or QGuiApplication.instance()
    if app is None:
        return DEFAULT
    return theme_for_scheme(app.styleHints().colorScheme())


def theme_for_scheme(scheme) -> str:
    """The theme of a ``Qt.ColorScheme``: Light -> ``DEFAULT`` (``vivid``, a light violet theme),
    Dark -> studio (the default is light, so an OS dark mode must land on a dark theme),
    Unknown -> ``DEFAULT``."""
    from PySide6.QtCore import Qt

    return {Qt.ColorScheme.Light: DEFAULT, Qt.ColorScheme.Dark: "studio"}.get(scheme, DEFAULT)


def resolve(choice, app=None) -> str:
    """The theme to show for a stored choice: ``system`` asks the OS, the others are themes."""
    choice = normalize_choice(choice)
    return system_theme(app) if choice == "system" else normalize(choice)


def current() -> str:
    return _current


def tokens(name: str | None = None) -> dict[str, str]:
    return THEMES[normalize(name) if name else _current]


def color(token: str, name: str | None = None) -> str:
    return tokens(name)[token]


def chart_style(name: str | None = None) -> dict:
    """Chart colours: ``"print"`` for the report, the screen theme for anything else."""
    return CHARTS["print"] if name == "print" else CHARTS[normalize(name) if name else _current]


# --- contrast (WCAG 2.x) --------------------------------------------------------------
def _channel(c: int) -> float:
    s = c / 255.0
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast_ratio(a: str, b: str) -> float:
    la, lb = sorted((relative_luminance(a), relative_luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def contrast_pairs(name: str) -> list[tuple[str, str, str, float]]:
    """(what, foreground token, background token, minimum ratio) for every text/background
    combination the stylesheet produces."""
    text = 4.5
    pairs = [
        ("body text", "fg", "bg"), ("titles", "fg_strong", "bg"), ("hints", "muted", "bg"),
        ("text in group boxes", "fg", "card"), ("hints in group boxes", "muted", "card"),
        ("group box titles", "fg_strong", "card"),
        ("side bar", "sidebar_fg", "sidebar"), ("side bar title", "muted", "sidebar"),
        ("side bar hover", "sidebar_fg", "hover"), ("side bar selection", "selection_fg", "selection"),
        ("project tree", "fg", "sidebar"), ("tree title", "fg_strong", "sidebar"),
        ("inputs", "fg", "input"), ("placeholders", "placeholder", "input"),
        ("buttons", "button_fg", "button"), ("buttons, hover", "button_fg", "button_hover"),
        ("buttons, pressed", "button_fg", "button_pressed"),
        ("primary buttons", "primary_fg", "primary"), ("primary buttons, hover", "primary_fg", "primary_hover"),
        ("primary buttons, pressed", "primary_fg", "primary_pressed"),
        # the gradient's other end (no colour in between is lighter than the lighter end)
        ("primary buttons, gradient end", "primary_fg", "primary_end"),
        ("primary buttons, hover, gradient end", "primary_fg", "primary_hover_end"),
        ("primary buttons, pressed, gradient end", "primary_fg", "primary_pressed_end"),
        ("table selection", "selection_fg", "selection"), ("table rows", "fg", "view"),
        ("placeholders in grids", "placeholder", "view"), ("hints in lists", "muted", "view"),
        ("alternate table rows", "fg", "alt_row"), ("banded sheet rows", "fg", "band"), ("table headers", "header_fg", "header"),
        ("list hover", "fg", "hover"),
        ("tooltips", "tooltip_fg", "tooltip"), ("status bar", "status_fg", "status"),
        ("status bar hover", "status_fg", "status_hover"),
        ("menus", "menu_fg", "menu"), ("menu bar", "toolbar_fg", "toolbar"), ("menu bar, gradient end", "toolbar_fg", "toolbar_end"),
        ("menu bar hover", "toolbar_fg", "toolbar_hover"),
        ("menu selection", "menu_sel_fg", "menu_sel"),
        ("errors", "error", "bg"), ("errors in group boxes", "error", "card"),
        ("disabled-reason text", "warning_fg", "bg"), ("disabled-reason text in group boxes", "warning_fg", "card"),
        ("links", "link", "bg"), ("big values", "big_value", "card"), ("big values on page", "big_value", "bg"),
        ("page help", "help_fg", "help_bg"), ("next-step strip", "next_fg", "next_bg"),
        ("worksheet columns to fill", "fg", "response_bg"), ("invalid optimizer cells", "fg", "bad_bg"),
        ("tabs", "fg_strong", "bg"), ("inactive tabs", "muted", "bg"), ("inactive tabs, hover", "fg", "hover"),
        ("tabs in group boxes", "fg_strong", "card"), ("inactive tabs in group boxes", "muted", "card"),
        ("checked help button", "primary_fg", "primary"), ("help button", "link", "bg"),
        ("toolbar", "toolbar_fg", "toolbar"), ("toolbar, gradient end", "toolbar_fg", "toolbar_end"),
        ("toolbar hover", "toolbar_fg", "toolbar_hover"), ("toolbar pressed", "toolbar_fg", "toolbar_pressed"),
        ("factor column headers", "factor_head_fg", "factor_head"),
        ("response column headers", "response_head_fg", "response_head"),
        ("excluded worksheet rows", "excluded_fg", "excluded"),
        ("derived (formula) worksheet cells", "derived_fg", "derived"),
        ("current wizard step", "step_current_fg", "step_current"), ("done wizard step", "step_done_fg", "step_done"),
        ("wizard step not yet reachable", "step_todo_fg", "step_todo"),
        ("tiles", "tile_fg", "tile"), ("tiles, hover", "tile_fg", "tile_hover"),
        ("selected tile", "tile_sel_fg", "tile_sel"),
        ("text in panels", "fg", "card"), ("titles in panels", "fg_strong", "card"),
        ("hints in panels", "muted", "card"),
        # the shell (2.9): the sidebar's home button (idle, hover, lit) and the one tab that names the page
        ("sidebar home button", "fg", "sidebar"), ("sidebar home button, hover", "fg", "hover"),
        ("sidebar home button, lit", "primary_fg", "primary"),
        ("sidebar home button, lit, gradient end", "primary_fg", "primary_end"),
        ("page tab", "fg_strong", "bg"),
        # dashboard (2.3)
        ("tip card text", "fg", "tip_bg"), ("tip card title", "orange", "tip_bg"), ("tip card hints", "muted", "tip_bg"),
        ("hints on tiles", "muted", "tile"), ("hints on hovered tiles", "muted", "tile_hover"),
        ("hints on the selected tile", "tile_sel_fg", "tile_sel"),
        ("done step mark", "card", "green"),
        ("synthetic-data tag on a demo's Pano", "fg", "tip_bg"),
        # the start page's hero banner (2.8): both stops of its own surface carry the title and the sub-line
        ("start page hero title", "hero_fg", "hero"), ("start page hero title, gradient end", "hero_fg", "hero_end"),
        ("start page hero text", "hero_muted", "hero"), ("start page hero text, gradient end", "hero_muted", "hero_end"),
        # Analiz (2.4): segmented sub-tabs and the gauge's value text
        ("segments", "tile_fg", "tile"), ("segments, hover", "tile_fg", "tile_hover"),
        ("selected segment", "tile_sel_fg", "tile_sel"), ("gauge value", "fg_strong", "card"),
        ("gauge scale marks", "muted", "card"),
        # Experiment Sheet (2.7): the heatmap steps, the run-type pills, the summary chips
        *[(f"heatmap step {i}", f"heat_{i}_fg", f"heat_{i}") for i in range(HEAT_STEPS)],
        *[(f"run-type pill, {a}", "badge_fg", a) for a in dict.fromkeys(RUN_TYPE_ACCENT.values())],
        ("summary chips", "tile_fg", "tile"), ("summary chip captions", "muted", "tile"),
        # Phase 5 surfaces: raised panels, recessed fields, solid / outline pills, tinted chips
        ("text in raised panels", "fg", "panel"), ("titles in raised panels", "fg_strong", "panel"),
        ("helper text in raised panels", "muted", "panel"), ("errors in raised panels", "error", "panel"),
        ("inputs on a recessed field", "fg", "field"), ("placeholders on a recessed field", "placeholder", "field"),
        ("solid pills", "solid_fg", "solid"), ("solid pills, hover", "solid_fg", "solid_hover"),
        ("solid pills, pressed", "solid_fg", "solid_pressed"), ("tinted chips", "pill_fg", "pill_bg"),
        ("outline pills", "fg", "panel"), ("outline pills, hover", "fg", "hover"),
        ("text on inner tiles in panels", "fg", "tile"),
        # chrome: wordmark, tagline and menu bar on the header band, its round buttons (idle, under the mouse)
        ("brand wordmark and menu on the header band", "chrome_fg", "chrome"),
        ("brand tagline on the header band", "chrome_muted", "chrome"),
        ("band button", "chrome_fg", "chrome_hover"), ("band button, hover", "solid_fg", "solid"),
        # "Canlı": the band's far gradient stop, the command search's own text, the far stop of the selected tile
        ("brand wordmark on the header band, gradient end", "chrome_fg", "chrome_end"),
        ("brand tagline on the header band, gradient end", "chrome_muted", "chrome_end"),
        ("command search text", "search_fg", "search"), ("command search placeholder text", "search_placeholder", "search"),
        ("selected tile, gradient end", "tile_sel_fg", "tile_sel_end"), ("success chip", "success_fg", "success_bg"),
    ]
    out = [(what, fg, bg, text) for what, fg, bg in pairs]
    out += [("disabled buttons", "disabled_fg", "disabled", 3.0),
            ("disabled inputs", "disabled_fg", "input", 3.0),
            ("disabled tiles", "disabled_fg", "disabled", 3.0),
            # not text: the grey of a Hariç row must stand out from the normal rows
            ("excluded row tint against normal rows", "excluded", "view", 1.3),
            # a formula cell must look different from a cell to type into
            ("derived cell tint against normal rows", "derived", "view", 1.1),
            ("accent marks on panels (tab line, tile frame)", "accent", "card", 3.0),
            ("accent marks on the page (tab underline)", "accent", "bg", 3.0),
            ("selected tile frame (with a 3 px left edge)", "accent", "tile_sel", 1.5),
            ("toolbar icons", "icon", "toolbar", 3.0), ("toolbar icons, gradient end", "icon", "toolbar_end", 3.0),
            ("toolbar icons, hover", "icon", "toolbar_hover", 3.0),
            ("disabled toolbar buttons", "disabled_fg", "toolbar", 3.0),
            ("disabled toolbar buttons, gradient end", "disabled_fg", "toolbar_end", 3.0),
            ("command search frame", "search_border", "toolbar", 1.5),
            ("tree icons", "icon", "sidebar", 3.0),
            ("icons on the page", "icon", "bg", 3.0), ("icons on tiles", "icon", "tile", 3.0),
            ("icons on hovered tiles", "icon", "tile_hover", 3.0),
            ("icons on the selected tile", "tile_sel_fg", "tile_sel", 3.0),
            ("tip card frame", "orange", "tip_bg", 3.0),
            ("gauge needle", "fg_strong", "card", 3.0), ("gauge arc, low", "error", "card", 3.0),
            ("gauge arc, middle", "yellow", "card", 3.0), ("gauge arc, high", "green", "card", 3.0),
            ("gauge track", "tile_border", "card", 1.3), ("segment frame, selected", "accent", "tile_sel", 1.5),
            ("disabled icons", "disabled_fg", "bg", 3.0),
            # status dots are graphical objects on every row background (normal, alternate, excluded, chips)
            *[(f"status dot ({tone}) on {bg}", tone, bg, 3.0) for tone in dict.fromkeys(STATUS_TONE.values())
              for bg in ("view", "alt_row", "band", "excluded", "tile")],
            ("focus border", "accent", "input", 3.0),
            ("focus ring on a recessed field", "accent", "field", 3.0),
            ("disabled header band actions", "chrome_disabled", "chrome", 3.0),
            ("disabled header band actions, gradient end", "chrome_disabled", "chrome_end", 3.0),
            ("header band divider against the band", "chrome_divider", "chrome", 1.3),
            ("status bar divider against the bar", "chrome_divider", "status", 1.3),
            ("band button frame, focus", "chrome_focus", "chrome", 3.0),
            # the dot over a band button (a model warning waits) is not text: it is a graphical object on
            # the band, and on a graded band it may sit over either stop
            ("notification dot on the header band", "band_dot", "chrome", 3.0),
            ("notification dot on the header band, gradient end", "band_dot", "chrome_end", 3.0),
            ("outline pill frame", "outline", "panel", 3.0), ("solid pill frame", "solid", "panel", 1.3),
            ("raised panel edge against the page", "panel_border", "bg", 1.3),
            ("recessed field edge against its panel", "field_border", "panel", 1.3),
            ("check box frame on a recessed field", "muted", "field", 3.0), ("arrows on a recessed field", "fg", "field", 4.5),
            ("check box frame", "muted", "input", 3.0), ("check box frame in group boxes", "muted", "card", 3.0),
            ("check mark", "primary_fg", "primary", 4.5), ("arrows", "fg", "input", 4.5)]
    # every accent is an icon colour and a page mark (tab icon, tab line, list edge): 3:1 on each
    # surface it is drawn on (WCAG 1.4.11, graphical objects)
    for a in ACCENTS:
        for bg in ("bg", "card", "sidebar", "toolbar", "toolbar_end", "toolbar_hover", "tile", "tile_hover", "hover",
                   "panel", "icon_tile", "chrome"):
            out.append((f"{a} accent on {bg}", a, bg, 3.0))
    t = THEMES[normalize(name)]
    if glass(name) is None:
        # a flat shell: the menu bar and the band's text actions take the ``hover`` / ``button_pressed`` fills.
        # A glass theme re-dresses that row as a translucent panel over its aurora: those pairs depend on the
        # painted background and are measured on it (``over``; tests/test_gui_chrome.py).
        out += [("menu title and band action, hover", "chrome_fg", "hover", text),
                ("band action, pressed", "chrome_fg", "button_pressed", text)]
    if t["chrome"] != t["chrome_end"]:
        # A graded (violet) header band is a dark surface: the accent-on-chrome pairs assume a pale band, where the
        # accent hues sit on ``chrome``. Over a dark band every icon and label is ``chrome_fg`` (wordmark / tagline
        # pairs above, both stops) and the band's own pairs are re-aimed here.
        out = [p for p in out if not (p[2] == "chrome" and p[0].endswith("accent on chrome"))]
        out += [("band icons", "chrome_fg", "chrome", 3.0), ("band icons, gradient end", "chrome_fg", "chrome_end", 3.0),
                ("band divider, gradient end", "chrome_divider", "chrome_end", 1.3),
                # a focused band button may sit over either stop of the band gradient
                ("band button frame, focus, gradient end", "chrome_focus", "chrome_end", 3.0),
                # the "Canli" tile is the only gradient tile: its ink must also clear its own frame, which
                # the rendered pixels of a small tile reach into (tests/test_gui_theme.py)
                ("Canli tile ink on its own frame", "tile_sel_fg", "tile_sel_border", 4.5),
                ("Canli tile frame against the panel", "tile_sel_border", "panel", 1.5)]
    return out


# --- palette and stylesheet -----------------------------------------------------------
def palette(name: str):
    from PySide6.QtGui import QColor, QPalette

    t = THEMES[normalize(name)]
    p = QPalette()
    c = {k: QColor(v) for k, v in t.items()}
    roles = {
        QPalette.Window: c["bg"], QPalette.WindowText: c["fg"], QPalette.Base: c["input"],
        QPalette.AlternateBase: c["alt_row"], QPalette.ToolTipBase: c["tooltip"],
        QPalette.ToolTipText: c["tooltip_fg"], QPalette.PlaceholderText: c["placeholder"],
        QPalette.Text: c["fg"], QPalette.Button: c["button"], QPalette.ButtonText: c["button_fg"],
        QPalette.BrightText: c["error"], QPalette.Highlight: c["selection"],
        QPalette.HighlightedText: c["selection_fg"], QPalette.Link: c["link"], QPalette.LinkVisited: c["link"],
        QPalette.Light: c["button_hover"], QPalette.Midlight: c["button_hover"], QPalette.Mid: c["border"],
        QPalette.Dark: c["button_pressed"], QPalette.Shadow: c["sidebar"], QPalette.Accent: c["accent"],
    }
    for role, col in roles.items():
        p.setColor(QPalette.All, role, col)
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText, QPalette.HighlightedText):
        p.setColor(QPalette.Disabled, role, c["disabled_fg"])
    p.setColor(QPalette.Disabled, QPalette.Button, c["disabled"])
    return p


def elevate(widget, name: str | None = None) -> None:
    """Give a raised panel its soft shadow (``ELEVATION``, colour token ``panel_shadow``). Replaces an earlier
    effect, so calling it again after a theme switch re-colours the shadow."""
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import QGraphicsDropShadowEffect

    fx = widget.graphicsEffect()
    if not isinstance(fx, QGraphicsDropShadowEffect):
        fx = QGraphicsDropShadowEffect(widget)
        widget.setGraphicsEffect(fx)
    colour = QColor(color("panel_shadow", name))
    colour.setAlphaF(ELEVATION["alpha"])
    fx.setColor(colour)
    fx.setBlurRadius(ELEVATION["blur"])
    fx.setOffset(0, ELEVATION["dy"])


ARROW_PX = 9   # spin and combo arrows: drawn size (px)


def arrow_dir():
    """Where the arrow images of the stylesheet live (a per-user cache folder; the images are
    rebuilt from the tokens whenever one is missing)."""
    global _ARROW_FALLBACK
    import os
    import tempfile
    from pathlib import Path

    try:
        from PySide6.QtCore import QStandardPaths

        base = QStandardPaths.writableLocation(QStandardPaths.CacheLocation)
    except ImportError:
        base = ""
    if base:
        folder = Path(base) / "arrows"
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if os.access(folder, os.W_OK):
                return folder
        except OSError:
            pass
    # No usable per-user cache: one private folder per process (never a fixed shared name).
    if _ARROW_FALLBACK is None or not _ARROW_FALLBACK.is_dir():
        import atexit
        import shutil

        _ARROW_FALLBACK = Path(tempfile.mkdtemp(prefix="doemetry_arrows_"))
        atexit.register(shutil.rmtree, _ARROW_FALLBACK, ignore_errors=True)
    return _ARROW_FALLBACK


_ARROW_FALLBACK = None


def arrow_images(name: str) -> dict[str, str] | None:
    """Spin and combo arrows as image files in the theme's ``fg`` and ``disabled_fg``: with the
    arrow buttons styled flat (no bevel) a style sheet only draws an arrow from an image. Keys
    ``up``, ``down``, ``up_off``, ``down_off``; paths with forward slashes for ``url()``. None
    when the images cannot be written (then the arrow buttons keep Qt's default look)."""
    t = THEMES[normalize(name)]
    out = {}
    try:
        folder = arrow_dir()
        for key, ink in (("up", t["fg"]), ("down", t["fg"]), ("up_off", t["disabled_fg"]),
                         ("down_off", t["disabled_fg"])):
            direction = key.split("_")[0]
            path = folder / f"{direction}_{ink.lstrip('#')}.png"
            if not _arrow_ok(path):
                folder.mkdir(parents=True, exist_ok=True)
                _draw_arrow(path, direction, ink)
            out[key] = path.as_posix()
    except (OSError, ImportError):
        return None
    return out


def _arrow_ok(path) -> bool:
    """A cached arrow is reused only when it loads as an image of the expected size (a corrupt or
    truncated file is redrawn)."""
    from PySide6.QtGui import QImage

    if not path.is_file():
        return False
    img = QImage(str(path))
    return not img.isNull() and img.width() == ARROW_PX * 4 and img.height() == ARROW_PX * 4


def _draw_arrow(path, direction: str, ink: str) -> None:
    """A chevron (the same shape as the theme style's arrows) at 4x size, written atomically."""
    import os

    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPolygonF

    size = ARROW_PX * 4
    img = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor(ink), size * 0.16)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    c, h = size / 2, size * 0.32
    dy = -0.5 if direction == "up" else 0.5
    p.drawPolyline(QPolygonF([QPointF(c - h, c - dy * h), QPointF(c, c + dy * h), QPointF(c + h, c - dy * h)]))
    p.end()
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    if not img.save(str(tmp), "PNG"):
        raise OSError(f"cannot write {tmp}")
    os.replace(tmp, path)


def _arrow_rules(name: str) -> str:
    """Flat spin and combo arrow buttons with the theme's arrow images (Qt's default buttons
    have a black-alpha bevel: invisible on the dark theme, a hard grey line on the light one)."""
    img = arrow_images(name)
    if img is None:
        return ""
    px = ARROW_PX
    return f"""
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right; width: 18px;
                       border: none; background: transparent; }}
QComboBox::down-arrow {{ image: url({img['down']}); width: {px}px; height: {px}px; }}
QComboBox::down-arrow:disabled {{ image: url({img['down_off']}); }}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{ subcontrol-origin: border; width: 16px;
                                                              border: none; background: transparent; }}
QAbstractSpinBox::up-button {{ subcontrol-position: top right; }}
QAbstractSpinBox::down-button {{ subcontrol-position: bottom right; }}
QAbstractSpinBox::up-arrow {{ image: url({img['up']}); width: {px}px; height: {px}px; }}
QAbstractSpinBox::down-arrow {{ image: url({img['down']}); width: {px}px; height: {px}px; }}
QAbstractSpinBox::up-arrow:disabled, QAbstractSpinBox::up-arrow:off {{ image: url({img['up_off']}); }}
QAbstractSpinBox::down-arrow:disabled, QAbstractSpinBox::down-arrow:off {{ image: url({img['down_off']}); }}
"""


def stylesheet(name: str) -> str:
    t = dict(THEMES[normalize(name)])
    t["ui"] = ", ".join(f'"{f}"' for f in UI_FONTS)
    t["mono"] = ", ".join(f'"{f}"' for f in MONO_FONTS)
    t.update({f"pt_{k}": v for k, v in FONT_PT.items()})
    t.update({f"pt_{k}": v for k, v in TYPE_PT.items()})
    t.update({f"sp_{k}": v for k, v in SPACE.items()})
    t.update({f"sh_{k}": v for k, v in SHELL.items()})
    t.update({f"r_{k}": v for k, v in RADIUS.items()})
    t.update({f"tb_{k}": v for k, v in TABLE.items()})
    t.update({f"s_{k}": v for k, v in SURFACE.items()})
    t.update({f"c_{k}": v for k, v in CHROME.items()})
    # a staged or demo panel keeps the plain panel edge (the accent lives in its header's icon tile)
    t["panel_flat_rules"] = "\n".join(
        'QFrame[panel="true"][%s="%s"] { border: %spx solid %s; }' % (attr, key, SURFACE["border"], t["panel_border"])
        for attr, keys in (("stage", STAGE_ACCENT), ("demo", DEMO_ACCENT)) for key in keys)
    grad = "qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, stop: 0 %s, stop: 1 %s)"
    t["primary_grad"] = grad % (t["primary"], t["primary_end"])
    t["primary_hover_grad"] = grad % (t["primary_hover"], t["primary_hover_end"])
    t["primary_pressed_grad"] = grad % (t["primary_pressed"], t["primary_pressed_end"])
    t["band_grad"] = grad % (t["toolbar"], t["toolbar_end"])   # the action toolbar's band
    t["chrome_grad"] = grad % (t["chrome"], t["chrome_end"])   # the header band (flat where chrome_end == chrome)
    t["tile_sel_grad"] = grad % (t["tile_sel"], t["tile_sel_end"])   # the primary start tile
    # the bar beside a page title in the page's accent (BasePage sets the label's "accent")
    t["page_title_rules"] = "\n".join(
        '#pageTitle[accent="%s"] { border-left: 4px solid %s; padding-left: %spx; }' % (a, t[a], SPACE["sm"])
        for a in ACCENTS)
    t["arrow_rules"] = _arrow_rules(name)
    # opt-in cards with a workflow stage: the top edge in the stage's accent
    t["card_stage_rules"] = "\n".join(
        'QFrame[card="true"][stage="%s"] { border-top: 3px solid %s; }' % (st, t[a]) for st, a in STAGE_ACCENT.items())
    # ... and a demo card (start page "Örnek projeler"): the top edge in its domain's accent
    t["card_stage_rules"] += "\n" + "\n".join(
        'QFrame[card="true"][demo="%s"] { border-top: 3px solid %s; }' % (k, t[a]) for k, a in DEMO_ACCENT.items())
    return """
* { font-family: %(ui)s; font-size: %(pt_body)spt; }
QWidget { color: %(fg)s; background-color: %(bg)s; selection-background-color: %(selection)s;
          selection-color: %(selection_fg)s; }
QWidget:disabled { color: %(disabled_fg)s; }
QMainWindow, QDialog, QMessageBox, QStackedWidget { background-color: %(bg)s; }
QLabel { background: transparent; color: %(fg)s; }
QLabel:disabled { color: %(disabled_fg)s; }

/* toolbar, sidebar, page area (VS Code: activity/side bar darker than the editor) */
QToolBar { background: %(band_grad)s; border: none; border-bottom: 1px solid %(toolbar_border)s; spacing: 2px;
           padding: 4px %(sp_sm)spx; }
QToolBar QToolButton { color: %(toolbar_fg)s; background-color: transparent; border: 1px solid transparent;
                       border-radius: %(r_large)spx; padding: %(sh_item_pad_v)spx %(sh_item_pad_h)spx; }
QToolBar QToolButton:hover { background-color: %(toolbar_hover)s; }
QToolBar QToolButton:pressed { background-color: %(toolbar_pressed)s; }
QToolBar QToolButton:disabled { color: %(disabled_fg)s; }
QToolBar::separator { background-color: %(toolbar_border)s; width: 1px; margin: 6px 6px; }
QToolBar QWidget#toolbarSpacer { background: transparent; }
/* chrome: the header band (brand row over the menu bar and the window actions); the action toolbar below keeps its
   own, lighter band */
#brandBand { background: %(chrome_grad)s; border: none; border-bottom: 1px solid %(chrome_divider)s; }
#brandRow, #menuRow { background: transparent; }   /* the band's two rows show the band, not the page colour */
#brandBand QLabel { background: transparent; }
#brandWordmark { color: %(chrome_fg)s; font-size: %(pt_subtitle)spt; font-weight: 700; }
#brandTagline { color: %(chrome_muted)s; font-size: %(pt_caption)spt; font-style: italic; }
#brandBand QToolButton#bandAction { color: %(chrome_fg)s; background-color: transparent; border: 1px solid transparent;
                                    border-radius: %(s_pill)spx; padding: %(c_action_pad_v)spx %(s_pill_pad_h)spx; }
#brandBand QToolButton#bandAction:hover { background-color: %(hover)s; }
#brandBand QToolButton#bandAction:pressed { background-color: %(button_pressed)s; }
#brandBand QToolButton#bandAction:disabled { color: %(chrome_disabled)s; }
QToolBar QLineEdit#commandSearch { color: %(search_fg)s; background-color: %(search)s; border: 1px solid %(search_border)s;
                                   border-radius: %(sp_md)spx; padding: %(sh_search_pad_v)spx %(sh_search_pad_h)spx;
                                   min-width: %(sh_search_min)spx; }
#projectTree { background-color: %(sidebar)s; color: %(fg)s; border: none; }
#treeTitle { color: %(fg_strong)s; background-color: %(sidebar)s; font-weight: 600; padding: 6px 10px;
             border-bottom: 1px solid %(border)s; }
#treePanel { background-color: %(sidebar)s; border-right: 1px solid %(border)s; }
/* sidebar home button and the one page tab (2.9); a glass theme re-dresses their surfaces in glass_qss */
QPushButton#navItem { background-color: transparent; border: 1px solid transparent; border-radius: %(sh_nav_radius)spx;
                      color: %(fg)s; text-align: left; padding: %(sh_nav_pad_v)spx %(sh_nav_pad_h)spx;
                      font-size: %(pt_subtitle)spt; }
QPushButton#navItem:hover { background-color: %(hover)s; }
QPushButton#navItem:focus { border-color: %(accent)s; }
QPushButton#navItem:checked { background: %(primary_grad)s; color: %(primary_fg)s; font-weight: 600; }
QToolButton#pageTab { background-color: %(bg)s; border: 1px solid %(border)s; border-bottom: none;
                      border-top-left-radius: %(c_tab_radius)spx; border-top-right-radius: %(c_tab_radius)spx;
                      color: %(fg_strong)s; font-weight: 600; padding: %(c_tab_pad_v)spx %(c_tab_pad_h)spx; }
#pagePanel { background-color: %(bg)s; border: 1px solid %(border)s; }
#projectTree::item:selected { border-left: 3px solid %(accent)s; }
#projectTree::item { padding: %(sh_tree_pad_v)spx %(sh_tree_pad_h)spx; }

/* start screen and wizard: flat cards */
#startTitle { font-size: %(pt_title)spt; font-weight: 600; color: %(fg_strong)s; }
QToolButton#tile, QToolButton#startTile { color: %(tile_fg)s; background-color: %(tile)s;
                                          border: 1px solid %(tile_border)s; border-radius: %(s_inner)spx;
                                          font-weight: 600; padding: 8px 6px; }
QToolButton#startTile { padding: 10px 8px; }
QToolButton#tile:hover, QToolButton#startTile:hover { background-color: %(tile_hover)s; border-color: %(accent)s; }
QToolButton#tile[selected="true"], QToolButton#tile[selected="true"]:hover {
    color: %(tile_sel_fg)s; background-color: %(tile_sel)s; border: 1px solid %(accent)s;
    border-left: 3px solid %(accent)s; }
QToolButton#startTile:disabled { color: %(disabled_fg)s; background-color: %(disabled)s; border-color: %(border)s; }
#wizardPanel QLabel { background: transparent; }
QFrame#wizardPanel[card="true"], QFrame#tableCard[card="true"] { padding: %(sp_sm)spx; }
QFrame#wizardHeader[card="true"], QFrame#gaugeCard[card="true"] { padding: %(sp_xs)spx %(sp_md)spx; }
QFrame[card="true"] #cardStat { font-size: %(pt_title)spt; font-weight: 600; color: %(big_value)s; }
#wizardInfo { background-color: %(card)s; border: none; border-top: 1px solid %(border)s; }
#stepTitle { font-size: %(pt_heading)spt; font-weight: 600; color: %(fg_strong)s; }
#countLabel { color: %(muted)s; }

/* page header and texts */
#pageTitle { font-size: %(pt_title)spt; font-weight: 600; color: %(fg_strong)s; }
%(page_title_rules)s
#pageHint { color: %(muted)s; }
#errorText { color: %(error)s; }
#reasonText { color: %(warning_fg)s; font-size: %(pt_small)spt; }
#bigValue { font-size: %(pt_heading)spt; font-weight: 600; color: %(big_value)s; }
#helpText { color: %(fg)s; background-color: %(card)s; border: 1px solid %(border)s; border-radius: %(r_medium)spx;
            padding: %(sp_sm)spx; }
#helpButton { font-weight: 700; color: %(link)s; background-color: %(bg)s; border: 1px solid %(link)s;
              border-radius: 12px; min-width: 24px; min-height: 24px; max-width: 24px; max-height: 24px; }
#helpButton:hover { background-color: %(hover)s; }
#helpButton:checked { background-color: %(primary)s; color: %(primary_fg)s; border-color: %(primary)s; }
#helpPanel { background-color: %(help_bg)s; border: 1px solid %(help_border)s; border-radius: %(r_medium)spx; }
#helpPanel QLabel, #helpPanel QToolButton { color: %(help_fg)s; background: transparent; }
#helpBrowser { background-color: %(help_bg)s; color: %(help_fg)s; border: none; }
#nextStep { background-color: %(next_bg)s; border: 1px solid %(border)s; border-left: 3px solid %(accent)s;
            border-radius: %(r_medium)spx; }
#nextStep QLabel { color: %(next_fg)s; background: transparent; }
#overview { color: %(fg)s; }

/* group boxes (cards) */
QGroupBox { font-weight: 600; color: %(fg_strong)s; background-color: %(card)s; border: 1px solid %(border)s;
            border-radius: %(r_medium)spx; margin-top: 24px; padding: 8px 8px 8px 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 2px; padding: 0 4px 4px 4px; color: %(fg_strong)s;
                   background-color: transparent; }
QGroupBox QWidget { background-color: %(card)s; }
QGroupBox QLabel { font-weight: 400; }
QGroupBox QLineEdit, QGroupBox QPlainTextEdit, QGroupBox QTextEdit, QGroupBox QComboBox, QGroupBox QSpinBox,
QGroupBox QDoubleSpinBox { background-color: %(field)s; font-weight: 400; }
QGroupBox QTextBrowser, QGroupBox QListWidget, QGroupBox QTableWidget { background-color: %(view)s;
    font-weight: 400; }
QGroupBox QPushButton { background-color: %(button)s; }
QGroupBox QPushButton#primary { background: %(primary_grad)s; }

/* opt-in cards (2.1): a QFrame with card="true"; stage="plan|runs|analysis|optimize|report" adds an
   accent top edge. Qt style sheets have no shadow: a stronger lower edge stands in for elevation. */
QFrame[card="true"] { background-color: %(card)s; border: 1px solid %(card_border)s;
                      border-bottom: 2px solid %(card_shadow)s; border-radius: %(r_large)spx;
                      padding: %(sp_md)spx; }
/* a refused edit flashes the card (or table) border (grids.pulse_refusal, MOTION normal_ms) */
QFrame[card="true"][refused="true"] { border: 1px solid %(error)s; border-bottom: 2px solid %(error)s; }
QTableView[refused="true"] { border: 1px solid %(error)s; }
QFrame[card="true"] QLabel, QFrame[card="true"] QCheckBox, QFrame[card="true"] QRadioButton { background: transparent; }
QFrame[card="true"] #cardTitle { font-size: %(pt_subtitle)spt; font-weight: 600; color: %(fg_strong)s; }
QFrame[card="true"] #cardValue { font-size: %(pt_display)spt; font-weight: 600; color: %(big_value)s; }
QFrame[card="true"] #cardCaption { font-size: %(pt_caption)spt; color: %(muted)s; }
%(card_stage_rules)s

/* Analiz (2.4): segmented sub-tabs (the tile tokens: the selected segment is the selected tile) and
   the desirability gauge, which paints itself from the tokens */
QFrame#segmentBar { background: transparent; border: none; }
QPushButton#segment { color: %(tile_fg)s; background-color: %(tile)s; border: 1px solid %(tile_border)s;
                      border-left: none; border-radius: 0; padding: 5px %(sp_md)spx; min-height: 18px; }
QPushButton#segment:hover { background-color: %(tile_hover)s; }
QPushButton#segment:checked { color: %(tile_sel_fg)s; background-color: %(tile_sel)s; border-color: %(accent)s;
                              font-weight: 600; }
QPushButton#segment:focus { border: 1px solid %(accent)s; }
QPushButton#segment[edge="first"] { border-left: 1px solid %(tile_border)s; border-top-left-radius: %(r_medium)spx;
                                    border-bottom-left-radius: %(r_medium)spx; }
QPushButton#segment[edge="first"]:checked { border-left: 1px solid %(accent)s; }
QPushButton#segment[edge="last"] { border-top-right-radius: %(r_medium)spx; border-bottom-right-radius: %(r_medium)spx; }
QWidget#gauge { background: transparent; }
QWidget#cardPart { background: transparent; }   /* a plain container inside a card (cards.py) */

/* Experiment Sheet (2.7): summary chips (tile tokens; the dot is the row status colour, so a chip doubles as
   the legend of the table's status dots), the progress bar (its text is a label beside it) */
QFrame#sheetSummary[card="true"] { padding: %(sp_xs)spx %(sp_md)spx; }
QFrame#sheetChip { background-color: %(tile)s; border: 1px solid %(tile_border)s; border-radius: %(s_inner)spx; }
QFrame#sheetChip QLabel { background: transparent; color: %(tile_fg)s; }
QFrame#sheetChip QLabel#chipValue { font-weight: 600; }
QFrame#sheetChip QLabel#chipCaption { color: %(muted)s; }
QFrame#sheetChip QLabel#chipDot[tone="completed"] { color: %(green)s; }
QFrame#sheetChip QLabel#chipDot[tone="partial"] { color: %(yellow)s; }
QFrame#sheetChip QLabel#chipDot[tone="pending"] { color: %(muted)s; }
QProgressBar#sheetProgress { min-height: 10px; max-height: 10px; border-radius: %(r_small)spx; }
QProgressBar#sheetProgress::chunk { border-radius: %(r_small)spx; }

/* dashboard (2.3): design cards (hover and selected like the wizard's tiles), the tip card */
QFrame#designCard { background-color: %(tile)s; border: 1px solid %(tile_border)s; border-radius: %(r_large)spx; }
QFrame#designCard QLabel { background: transparent; color: %(tile_fg)s; }
QFrame#designCard #designBody { color: %(muted)s; }
QFrame#designCard:hover, QFrame#designCard:focus { background-color: %(tile_hover)s; border-color: %(accent)s; }
QFrame#designCard[selected="true"], QFrame#designCard[selected="true"]:hover {
    background-color: %(tile_sel)s; border: 1px solid %(accent)s; border-left: 3px solid %(accent)s; }
QFrame#designCard[selected="true"] QLabel, QFrame#designCard[selected="true"] #designBody { color: %(tile_sel_fg)s; }
QFrame#designCard #designTitle { font-size: %(pt_subtitle)spt; font-weight: 600; }
QFrame#tipCard { background-color: %(tip_bg)s; border: 1px solid %(orange)s; border-radius: %(s_panel)spx; }
QFrame#tipCard QLabel { background: transparent; color: %(fg)s; }
QFrame#tipCard #tipTitle { color: %(orange)s; font-weight: 600; font-size: %(pt_subtitle)spt; }
QFrame#tipCard #tipHint { color: %(muted)s; }
#welcomeTitle { font-size: %(pt_display)spt; font-weight: 600; color: %(fg_strong)s; }
QFrame[card="true"] #demoTitle { font-size: %(pt_subtitle)spt; font-weight: 600; color: %(fg_strong)s; }
QFrame#demoTag { background-color: %(tip_bg)s; border: 1px solid %(orange)s; border-left: 3px solid %(orange)s;
                 border-radius: %(r_medium)spx; }
QFrame#demoTag QLabel { background: transparent; color: %(fg)s; }

/* Phase 5 surfaces: a raised panel (QFrame[panel="true"], theme.elevate adds the shadow), its header (an icon tile,
   a title, a muted helper), tinted chips, solid / outline pills and the start tile that is the primary action */
QFrame[panel="true"] { background-color: %(panel)s; border: %(s_border)spx solid %(panel_border)s;
                       border-radius: %(s_panel)spx; padding: %(sp_md)spx; }
%(panel_flat_rules)s
QFrame[card="true"][inner="true"] { background-color: %(panel)s; border: %(s_border)spx solid %(panel_border)s;
                                    border-radius: %(s_inner)spx; padding: %(sp_md)spx; }
QFrame[panel="true"] QLabel { background: transparent; }
QFrame[panel="true"] #panelTitle { font-size: %(pt_title)spt; font-weight: 600; color: %(fg_strong)s; }
QFrame[panel="true"] #pageHint { font-size: %(pt_caption)spt; color: %(muted)s; }
QLabel#iconTile { background-color: %(icon_tile)s; border-radius: %(s_tile_radius)spx; }
QLabel#chip { background-color: %(pill_bg)s; color: %(pill_fg)s; border-radius: %(s_chip_radius)spx; font-weight: 600;
              font-size: %(pt_caption)spt; padding: %(s_chip_pad_v)spx %(s_chip_pad_h)spx; }
QFrame#demoCard[card="true"] { background-color: %(tile)s; border: %(s_border)spx solid %(tile_border)s;
                               border-radius: %(s_inner)spx; padding: %(sp_md)spx; }
QPushButton[pill="solid"] { color: %(solid_fg)s; background-color: %(solid)s; border: 1px solid %(solid)s;
                            border-radius: %(s_pill)spx; font-weight: 600; padding: %(s_pill_pad_v)spx %(s_pill_pad_h)spx; }
QPushButton[pill="solid"]:hover { background-color: %(solid_hover)s; border-color: %(solid_hover)s; }
QPushButton[pill="solid"]:pressed { background-color: %(solid_pressed)s; border-color: %(solid_pressed)s; }
QPushButton[pill="outline"] { color: %(fg)s; background-color: transparent; border: 1px solid %(outline)s;
                              border-radius: %(s_pill)spx; font-weight: 600;
                              padding: %(s_pill_pad_v)spx %(s_pill_pad_h)spx; }
QPushButton[pill="outline"]:hover { background-color: %(hover)s; }
QPushButton[pill="outline"]:pressed { background-color: %(button_pressed)s; }
QPushButton[pill]:focus { border: %(s_focus)spx solid %(accent)s; }
QPushButton[pill]:disabled { color: %(disabled_fg)s; background-color: %(disabled)s; border-color: %(border)s; }
QToolButton#startTile[primary="true"] { color: %(solid_fg)s; background-color: %(solid)s; border: 1px solid %(solid)s; }
/* "Canli": the gradient tile; dormant until the start page sets canli="true" (the plain primary tile keeps its look) */
QToolButton#startTile[primary="true"][canli="true"] { color: %(tile_sel_fg)s; background: %(tile_sel_grad)s;
    border: 2px solid %(tile_sel_border)s; }
QToolButton#startTile[primary="true"]:hover { background-color: %(solid_hover)s; border-color: %(solid_hover)s; }

/* Phase 5 content pages: a factor / response card is a raised panel (panel="true" item="true"), its name the
   heading (a quiet field that shows its box on hover and focus), its row actions icon-only tool buttons, its
   axis and curve insets (card="true" inner="true": the panel colour with its own edge) */
QFrame[panel="true"][refused="true"] { border: %(s_border)spx solid %(error)s; }
QFrame[panel="true"] #cardCaption { font-size: %(pt_caption)spt; color: %(muted)s; }
QFrame[panel="true"] #cardSub { font-size: %(pt_caption)spt; color: %(muted)s; }
QFrame[panel="true"] #cardTitle { font-size: %(pt_subtitle)spt; font-weight: 600; color: %(fg_strong)s; }
QLineEdit#cardName { color: %(fg_strong)s; background-color: transparent; border: %(s_border)spx solid transparent;
                     border-radius: %(s_field)spx; font-size: %(pt_subtitle)spt; font-weight: 600; padding: 2px 6px; }
QLineEdit#cardName:hover { border-color: %(field_border)s; }
QLineEdit#cardName:focus { background-color: %(field)s; border: %(s_focus)spx solid %(accent)s; padding: 1px 5px; }
QToolButton#rowAction { color: %(fg)s; background-color: transparent; border: %(s_border)spx solid transparent;
                        border-radius: %(s_field)spx; padding: 0; }
QToolButton#rowAction:hover { background-color: %(hover)s; border-color: %(panel_border)s; }
QToolButton#rowAction:pressed { background-color: %(button_pressed)s; }
QToolButton#rowAction:focus { border: %(s_focus)spx solid %(accent)s; }
QToolButton#rowAction[danger="true"]:hover { border-color: %(error)s; }
QFrame[card="true"][inner="true"] QLabel#cardCaption { font-size: %(pt_caption)spt; color: %(muted)s; }

/* Experiment Sheet: the KPI row and the table card take the raised-panel edge and radius (no top stage edge);
   a KPI chip is an icon tile beside a value over its caption */
QFrame#sheetSummary[card="true"], QFrame#tableCard[card="true"] { border: %(s_border)spx solid %(panel_border)s;
                                       border-radius: %(s_panel)spx; padding: %(sp_sm)spx %(sp_md)spx; }
QFrame#sheetChip QLabel#chipValue { font-size: %(pt_subtitle)spt; }
QFrame#sheetChip QLabel#chipCaption { font-size: %(pt_caption)spt; }
QFrame#sheetChip[stack="true"] { border-radius: %(s_inner)spx; }
QTableView#sheetTable { alternate-background-color: %(band)s; }
QFrame[card="true"][inner="true"][inset="true"] { padding: %(sp_sm)spx %(sp_md)spx; }

/* buttons: flat, 1 px border, hover only lightens */
QPushButton { color: %(button_fg)s; background-color: %(button)s; border: 1px solid %(button_border)s;
              border-radius: %(r_small)spx; padding: 5px 14px; min-height: 18px; }
QPushButton:hover { background-color: %(button_hover)s; }
QPushButton:pressed { background-color: %(button_pressed)s; }
QPushButton:focus { border: 1px solid %(accent)s; }
QPushButton:disabled { color: %(disabled_fg)s; background-color: %(disabled)s; border-color: %(border)s; }
QPushButton#primary, QPushButton#nextButton { color: %(primary_fg)s; background: %(primary_grad)s;
              border: 1px solid %(primary)s; font-weight: 600; padding: 6px 18px; }
QPushButton#primary:hover, QPushButton#nextButton:hover { background: %(primary_hover_grad)s;
              border-color: %(primary_hover)s; }
QPushButton#primary:pressed, QPushButton#nextButton:pressed { background: %(primary_pressed_grad)s; }
QPushButton#primary:focus, QPushButton#nextButton:focus { border: 1px solid %(fg_strong)s; }
QPushButton#primary:disabled { color: %(disabled_fg)s; background-color: %(disabled)s; border-color: %(border)s; }
QToolButton { color: %(button_fg)s; background-color: transparent; border: 1px solid transparent;
              border-radius: %(r_small)spx; padding: 3px 6px; }
QToolButton:hover { background-color: %(button_hover)s; }
QToolButton:pressed, QToolButton:checked { background-color: %(button_pressed)s; }
QToolButton:disabled { color: %(disabled_fg)s; }

/* inputs */
QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    color: %(fg)s; background-color: %(field)s; border: 1px solid %(field_border)s; border-radius: %(s_field)spx;
    padding: 3px 6px; selection-background-color: %(selection)s; selection-color: %(selection_fg)s; }
/* the focus ring is s_focus px: the padding gives the extra pixel back, the field keeps its size */
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus,
QComboBox:focus { border: %(s_focus)spx solid %(accent)s; padding-top: 2px; padding-bottom: 2px; padding-left: 5px; }
QLineEdit:disabled, QPlainTextEdit:disabled, QTextEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled,
QComboBox:disabled { color: %(disabled_fg)s; background-color: %(disabled)s; }
QComboBox { padding-right: 18px; }
%(arrow_rules)s
QComboBox QAbstractItemView { color: %(fg)s; background-color: %(menu)s; border: 1px solid %(border)s;
                              selection-background-color: %(menu_sel)s; selection-color: %(menu_sel_fg)s;
                              outline: none; }
QCheckBox, QRadioButton { color: %(fg)s; background: transparent; spacing: 6px; }
QCheckBox:disabled, QRadioButton:disabled { color: %(disabled_fg)s; }
QTextBrowser { color: %(fg)s; background-color: %(view)s; border: 1px solid %(border)s; }

/* lists, tables, trees */
QListWidget, QListView, QTreeView, QTreeWidget { color: %(fg)s; background-color: %(view)s;
    border: 1px solid %(border)s; outline: none; alternate-background-color: %(alt_row)s; }
QListWidget::item:hover, QTreeView::item:hover { background-color: %(hover)s; }
QListWidget::item:selected, QTreeView::item:selected { background-color: %(selection)s;
    color: %(selection_fg)s; }
QTableView, QTableWidget { color: %(fg)s; background-color: %(view)s; border: 1px solid %(border)s;
    gridline-color: %(grid)s; alternate-background-color: %(alt_row)s;
    selection-background-color: %(selection)s; selection-color: %(selection_fg)s; }
QTableView QTableCornerButton::section { background-color: %(header)s; border: none;
    border-right: 1px solid %(border)s; border-bottom: 1px solid %(border)s; }
QHeaderView { background-color: %(header)s; }
QHeaderView::section { color: %(header_fg)s; background-color: %(header)s; border: none;
    border-right: %(tb_header_border)spx solid %(border)s; border-bottom: %(tb_header_border)spx solid %(border)s;
    padding: %(tb_header_pad_y)spx %(tb_header_pad_x)spx;
    font-weight: 600; }

/* tabs: flat, the active one underlined in the accent */
QTabWidget::pane { border: 1px solid %(border)s; background-color: %(bg)s; top: -1px; }
QTabWidget > QWidget, QTabWidget QStackedWidget > QWidget { background-color: %(bg)s; }
QTabBar { background: transparent; }
QTabBar::tab { color: %(muted)s; background-color: transparent; border: none;
               border-bottom: 2px solid transparent; padding: 6px 14px; margin-right: 2px; }
QTabBar::tab:selected { color: %(fg_strong)s; background-color: transparent; border-bottom: 2px solid %(accent)s; }
QTabBar::tab:hover:!selected { color: %(fg)s; background-color: %(hover)s; }

/* scroll bars (thin, VS Code-like) */
QScrollBar:vertical { background: transparent; width: 12px; margin: 0; border: none; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 0; border: none; }
QScrollBar::handle:vertical { background-color: %(scroll)s; min-height: 24px; border-radius: 0; margin: 0 2px; }
QScrollBar::handle:horizontal { background-color: %(scroll)s; min-width: 24px; border-radius: 0; margin: 2px 0; }
QScrollBar::handle:hover { background-color: %(scroll_hover)s; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; border: none; background: none; }
QScrollBar::add-page, QScrollBar::sub-page { background: none; }
QScrollArea { border: none; background-color: %(bg)s; }

/* menus, tooltips, status bar, misc */
QMenuBar { color: %(chrome_fg)s; background: transparent; border: none; }
QMenuBar::item { background: transparent; padding: %(sh_item_pad_v)spx %(sh_item_pad_h)spx; border-radius: %(r_medium)spx; }
QMenuBar::item:selected { background-color: %(hover)s; color: %(chrome_fg)s; }
QMenu { color: %(menu_fg)s; background-color: %(menu)s; border: 1px solid %(border)s; padding: 4px; }
QMenu::item { padding: 5px 28px 5px 24px; background: transparent; border-radius: %(r_small)spx; }
QMenu::item:selected { background-color: %(menu_sel)s; color: %(menu_sel_fg)s; }
QMenu::item:disabled { color: %(disabled_fg)s; }
QMenu::separator { height: 1px; background-color: %(border)s; margin: 4px 8px; }
QToolTip { color: %(tooltip_fg)s; background-color: %(tooltip)s; border: 1px solid %(border)s; padding: 4px; }
QStatusBar { color: %(status_fg)s; background-color: %(status)s; border: none; border-top: 1px solid %(border)s; }
QStatusBar::item { border: none; }
QStatusBar QLabel { color: %(status_fg)s; background: transparent; padding: 0 8px; }
QStatusBar QLabel#statusSegment, QStatusBar QLabel#statusVersion {
    border-left: 1px solid %(chrome_divider)s; margin: %(c_divider_inset)spx 0; padding: 0 %(c_segment_pad)spx; }
QStatusBar QProgressBar { background-color: %(status_hover)s; border: none; border-radius: %(r_small)spx; max-height: 6px; }
QStatusBar QProgressBar::chunk { background: %(primary_grad)s; border-radius: %(r_small)spx; }
QProgressBar { color: %(fg)s; background-color: %(input)s; border: 1px solid %(border)s; border-radius: %(r_small)spx;
               text-align: center; }
QProgressBar::chunk { background: %(primary_grad)s; }
QSplitter { background-color: %(bg)s; }
QSplitter::handle { background-color: %(border)s; }
QSplitter::handle:hover { background-color: %(accent)s; }
QSplitter::handle:horizontal { width: 3px; }
QSplitter::handle:vertical { height: 3px; }
QDialogButtonBox QPushButton { min-width: 72px; }
""" % t + glass_qss(name)


_STYLE = None


def _style():
    """Fusion with check boxes, radio buttons and arrows drawn in the theme's colours (Fusion
    derives them from the palette with low contrast on dark backgrounds; styling those
    sub-controls in QSS instead would need image files)."""
    global _STYLE
    if _STYLE is not None:
        return _STYLE
    from PySide6.QtCore import QPointF, QRectF, Qt
    from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
    from PySide6.QtWidgets import QProxyStyle, QStyle

    arrows = {QStyle.PE_IndicatorArrowDown: ((-1, -0.5), (0, 0.5), (1, -0.5)),
              QStyle.PE_IndicatorArrowUp: ((-1, 0.5), (0, -0.5), (1, 0.5)),
              QStyle.PE_IndicatorArrowLeft: ((0.5, -1), (-0.5, 0), (0.5, 1)),
              QStyle.PE_IndicatorArrowRight: ((-0.5, -1), (0.5, 0), (-0.5, 1))}
    # the stylesheet style asks for spin-box arrows with these (Fusion draws them in a colour
    # that vanishes on dark buttons, so the buttons looked empty)
    arrows[QStyle.PE_IndicatorSpinUp] = arrows[QStyle.PE_IndicatorSpinPlus] = arrows[QStyle.PE_IndicatorArrowUp]
    arrows[QStyle.PE_IndicatorSpinDown] = arrows[QStyle.PE_IndicatorSpinMinus] = arrows[QStyle.PE_IndicatorArrowDown]
    checks = (QStyle.PE_IndicatorCheckBox, QStyle.PE_IndicatorItemViewItemCheck)

    def chevron(painter, rect, element, enabled):
        t = THEMES[_current]
        r = QRectF(rect)
        half = max(3.0, min(4.5, min(r.width(), r.height()) / 3.5))
        c = r.center()
        pts = [QPointF(c.x() + dx * half, c.y() + dy * half) for dx, dy in arrows[element]]
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor(t["fg"] if enabled else t["disabled_fg"]), 1.6)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        painter.drawPolyline(QPolygonF(pts))
        painter.restore()

    class DoEStyle(QProxyStyle):
        def drawPrimitive(self, element, option, painter, widget=None):
            t = THEMES[_current]
            enabled = bool(option.state & QStyle.State_Enabled)
            if element in arrows:
                chevron(painter, option.rect, element, enabled)
                return
            if element in checks or element == QStyle.PE_IndicatorRadioButton:
                r = QRectF(option.rect)
                side = min(r.width(), r.height(), 16.0) - 1
                box = QRectF(r.center().x() - side / 2, r.center().y() - side / 2, side, side)
                on = bool(option.state & QStyle.State_On)
                partial = bool(option.state & QStyle.State_NoChange)
                fill = t["primary"] if (on or partial) and enabled else t["disabled"] if not enabled else t["input"]
                edge = t["primary"] if (on or partial) and enabled else t["disabled_fg"] if not enabled else t["muted"]
                painter.save()
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setPen(QPen(QColor(edge), 1))
                painter.setBrush(QColor(fill))
                mark = QColor(t["primary_fg"] if enabled else t["disabled_fg"])
                if element == QStyle.PE_IndicatorRadioButton:
                    painter.drawEllipse(box)
                    if on:
                        painter.setPen(Qt.NoPen)
                        painter.setBrush(mark)
                        painter.drawEllipse(box.center(), side / 5, side / 5)
                else:
                    painter.drawRoundedRect(box, 3, 3)
                    pen = QPen(mark, 1.8)
                    pen.setCapStyle(Qt.RoundCap)
                    pen.setJoinStyle(Qt.RoundJoin)
                    painter.setPen(pen)
                    x, y, w = box.x(), box.y(), box.width()
                    if partial:
                        painter.drawLine(QPointF(x + w * 0.25, y + w * 0.5), QPointF(x + w * 0.75, y + w * 0.5))
                    elif on:
                        painter.drawPolyline(QPolygonF([QPointF(x + w * 0.22, y + w * 0.52),
                                                        QPointF(x + w * 0.42, y + w * 0.72),
                                                        QPointF(x + w * 0.78, y + w * 0.3)]))
                painter.restore()
                return
            super().drawPrimitive(element, option, painter, widget)

    _STYLE = DoEStyle("Fusion")
    return _STYLE


def apply(app, name: str | None = None) -> str:
    """Force Fusion, set the palette and the stylesheet on ``app``. ``name`` is a theme or a
    user choice (``system`` asks the OS, ``resolve``). Returns the theme actually applied."""
    from PySide6.QtGui import QFont

    global _current
    name = resolve(name, app)
    _current = name
    if app.style() is not _style():
        app.setStyle(_style())
    font = QFont()
    font.setFamilies(list(UI_FONTS))
    font.setPointSizeF(TYPE_PT["body"])
    if app.font() != font:   # unchanged on a theme switch: no font-change walk over every widget
        app.setFont(font)
    app.setPalette(palette(name))
    app.setStyleSheet(stylesheet(name))
    app.setProperty("doe_theme", name)
    return name


def ensure(app, name: str | None) -> str:
    """Apply ``name`` (a theme or a choice) unless it is already the applied theme of ``app``
    (building a window must not re-polish the whole application when nothing changed)."""
    name = resolve(name, app)
    if app.property("doe_theme") == name and app.styleSheet():
        return name
    return apply(app, name)


def follow_os_changes(app) -> None:
    """When Windows switches between light and dark mode while the app runs, Qt hands out a new
    platform palette: put ours back so the look never depends on the OS palette. The theme
    itself stays (``system`` is resolved when the app starts and when the user picks it)."""
    hints = app.styleHints()
    if hasattr(hints, "colorSchemeChanged"):
        hints.colorSchemeChanged.connect(lambda *_: apply(app, _current))
