## GUI rules (`doe_gui/`)
- The "no other runtime dependencies" rule is for `doe/`. The GUI may use PySide6, matplotlib and
  openpyxl (`pip install -e .[gui]`); `doe/` must never import them.
- The GUI computes nothing itself: designs, fits, optimisation and Monte Carlo go through
  `doe_gui/engine.py`, which mirrors `doe/cli.py` step by step. If you change a `cmd_*` function,
  change the mirror too; `tests/test_gui_engine.py` checks GUI == CLI on the example (atol 1e-12):
  design, designs (candidate comparison), fit (also with an `include` column) and optimize;
  `tests/test_formula.py` does the same for fit with `derived` formulas and `exclude`.
- One deliberate difference from the CLI: `engine.fit_all` skips a response with fewer than 2
  numeric values (the CLI fails on it), so a half-filled worksheet can be analysed; the Analiz
  page lists the skipped responses. A response cell holding text counts as missing in the GUI (the
  CLI fails on it); `engine.model_warnings` names every such cell (`engine.text_cells`). Every
  fitted response still equals the CLI's numbers.
- Size caps live only in `doe/limits.py` (engine-enforced); GUI spin boxes take their ranges from
  there (`tests/test_limits.py` checks GUI == engine).
- Shell: one page at a time in `MainWindow.stack` (a `QStackedWidget` inside `#pagePanel`) under the one
  `page_tab` (a tab-shaped label that names the current page; it takes neither mouse nor keyboard). The pages are
  listed in `mainwindow.PAGE_CLASSES` (start screen, factors, responses, worksheet, analysis, optimisation, notes)
  and built on first use by module name (`_page_at`; `go_to(index)` shows one); the start screen must
  not import numpy/scipy/the engine (startup test). `Doemetry.spec` collects every `doe_gui` module.
- The design wizard (`doe_gui/wizard.py`) edits a copy of the project; Bitir is one undo step
  ("Tasarım sihirbazı") through `MainWindow.apply_wizard`. Factor/response grids live in `grids.py`
  and are shared with the Faktörler/Yanıtlar pages.
- Project file format 6 (`project.py`): a new field gets a type check, a migration from older files
  and a test. Format 5 added `responses[].formula`, worksheet `excluded_for` and `optimizer.held`
  (sweet-spot held values, 1.6); format 6 (2.0) renamed the default desirability scheme to
  `distance` (`_from_checked` migrates older files). Loading strips spaces around names (`strip_names`, positional,
  through `rename_in`; a strip that would collide is left alone). Worksheet rows carry `exp_name`
  and `include`; excluded rows never reach the fit.
  A qualitative factor stores `levels` (2 to 50 texts); format 2 `low`/`high` levels are migrated.
  Linear constraints live in the top-level `constraints` list (format 1-3 `design.constraints` is
  moved up); `doe/constraints.py` is the one model (natural units, <= 20, quantitative factors only)
  and every design request, `optimize` and Monte Carlo take it; `MAX_CONSTRAINTS` is copied in
  `project.py` (no numpy) and a test keeps the two equal.
- `doe/formula.py` is the one formula parser (no eval; GUI and CLI use it).
  `doe/progress.py` is an optional thread-local progress/cancel hook: it never changes a result
  (watched and unwatched runs are bit-identical).
- Level edits go through `grids.level_edit`: a text in both lists keeps its runs (a reorder only
  changes the reference level); a new text in an old level's slot renames it, and cells, the fixed
  level and the held value follow.
- Qualitative factors with k levels are coded k - 1 sum-to-zero columns, first level = reference
  (`doe/terms.py`); k = 2 must stay bit-identical to the -1/+1 column. Pass `FactorSet.qual`
  (not `categorical_indices`) to every engine call that builds a model matrix.
- UI text is written in Turkish in the source with proper characters (`doe_gui/texts.py`); code and comments stay
  English. Technical abbreviations stay in their standard form (R2, Q2, CCF, D-Optimal, Frac Fac Res V+).
- UI languages (`doe_gui/i18n`): every user-visible text is `tr("Turkish text")`; the Turkish wording is the key
  and `i18n/en.py` / `i18n/de.py` hold `STRINGS = {turkish: translation}` (de falls back to en per key, en to the
  source). An f-string becomes `tr("... {name} ...").format(name=...)` with the same placeholders in every
  language. `tr()` takes a plain literal only. `tests/test_gui_i18n.py` fails on a bare UI literal
  (`tests/i18n_scan.py`: its `ALLOW` list holds the exceptions, e.g. format patterns, file names, HTML class
  names), on a `tr` key missing from or stale in `en.py`, and on placeholder / tag / line-break differences.
  The language is fixed per process (module-level texts resolve at import): `DOE_LANG` (tests pin `tr` in
  `tests/conftest.py`), else the stored `language` setting, else the OS locale (tr, de, en, otherwise en). A change
  in Düzen > Tercihler applies on restart (`MainWindow.restart_now`); there is no live retranslation. Tests that
  need English run `tests/i18n_probe.py` in a subprocess. `--selftest` forces Turkish. Engine error strings from
  `doe/` stay as the engine writes them. Numbers keep a decimal point in every language (`pages.base.fmt`).
  Worksheet header aliases (`project.HEADER_ALIASES`) accept the Turkish, English and German labels.
- Düzen > Tercihler (`doe_gui/preferences.py`, Ctrl+,, also in the command search): language, theme (the
  Görünüm > Tema entry stays), the default project folder (`default_dir`; the start of Open, Save as and the table
  import, `MainWindow.browse_dir`), the start tip and the recent list. They are app settings (QSettings), never
  project data. OK / Apply store, Cancel restores `MainWindow.preferences_state()`; `restart_now` offers to save,
  relaunches (`[exe]` frozen, `python -m doe_gui` from source) and skips the second save question on close.
  Other persisted values (`last_dir`, window geometry) stay internal.
- Engine calls run in `TaskRunner` (worker thread); errors reach the user as Turkish message boxes
  via `texts.error_message`, never as tracebacks.
- Text that can come from a project or an imported file (names, units, paths, engine messages) is
  shown as plain text: use `pages.base.plain_label()`, `Qt.PlainText` message boxes, or
  `html.escape()` inside deliberate rich text.
- A chip whose text can grow long (a long design name, German) is `pages.base.ChipLabel`, not
  `plain_label`: it paints an elided copy and keeps the full string in `text()`, the tooltip and the
  accessible name, so nothing is cut mid-token and no information is lost. Its `minimumSizeHint` is
  deliberately small, so a long text can never widen the card or change a grid's column count
  (`tests/test_gui_demos.py` measures the rendered advance against the width the card grants, per
  language and at 1024x700).
- A frozen build needs its data files listed in `packaging/Doemetry.spec` (`ff_table.json`,
  `examples/*`, `demos/*.doeproj`, `doe_gui/assets`). A new data file or a runtime-only import goes there too.
- Örnek projeler (start page, `DemoCard`, `texts.DEMO_CARDS`): one card per demo in `demos/` (generated by
  `demos/generate.py`, never hand-edited), one button that opens the file of the UI language, English when it has none
  (`resources.demo_for_language`; `resources.demo_path` finds the file
  from source and in the frozen build `<_MEIPASS>/demos`). `MainWindow.open_demo` loads it as a new project
  with no path (Kaydet goes to Farklı kaydet: the bundled file is never written, no recent entry), then runs
  `engine.fit_all` + `engine.run_optimization` as one `run_job` (`tests/test_gui_demos.py`: equal to the
  engine's numbers from the file). `MainWindow.demo` is window state, never project data; while set, the Pano
  shows the synthetic-data tag (`texts.DEMO_TAG`; `#demoTag`, tip tokens). Card
  accents and icons: `theme.DEMO_ACCENT`, icons `demo_<key>`. The card counts are read from the file as
  plain JSON (no engine import at start-up).
- Reopening restores results: the file stores inputs only, so `MainWindow.open_project` ends with
  `restore_results()`, which refits (`engine.fit_all`) and, when a goal is set, re-optimises
  (`engine.run_optimization`, seeded) on a copy of the opened project as one background `run_job`; nothing is
  stored, so the numbers are bit-identical to the ones before saving (`tests/test_gui_results_restore.py`).
  An empty or incomplete sheet stays unfitted; a failed refit only sets the status (`texts.RESTORE_FAILED`).
  The restore (and the demo's fit, `open_demo`) runs through `_run_restore`: while it runs the start page, the
  recent list and the open/new actions (`_action(replaces=True)`) stay enabled, a project-replacing caller passes
  `_refuse_while_busy(replacing=True)` and `set_project` cancels the restore silently; a restore started while
  the cancelled worker still returns waits for `TaskRunner.stopped`. Any other job still refuses with the
  message. Warnings are those of 'Modeli uydur' (Analiz, the bell), named in the status (`texts.RESTORE_WARNINGS`),
  never as a box on open.
- `project.default_fit()` thins the model (`refine: True`, our choice: tutorials and the example fit that way);
  a saved file keeps the value it stores and a file without the key reads `project.LEGACY_REFINE` (False).
  The CLI default stays off: a config without `refine` gives the same numbers as before
  (`tests/test_gui_refine_default.py`).
- After a visual change, re-run `python packaging/screenshots.py` and commit the PNGs: the numbered
  set once per theme, `studio` in `packaging/screenshots/` itself, `dark` in `packaging/screenshots/dark/`,
  `light` in `packaging/screenshots/light/` and `vivid` ("Canlı", the default) in
  `packaging/screenshots/vivid/` (same file names; `--theme studio|dark|light|vivid` renders one set). The
  root folder is the studio set and stays studio even though the default moved: following the default would
  rename every file in the set (`screenshots.THEME_DIRS`). 26 shows
  Görünüm > Tema, 27-29 the start, Analiz and Optimizasyon pages at 1024x700 (every 1024x700 shot has the one-row
  toolbar: the window is lower than `SHELL["compact_h"]`), 31-32 the Analiz chart grid (1400x900)
  and its Pareto card (1024x700), 33 the Optimizasyon results card and 34 the Proje Panosu preview section (1400x900),
  35-36 the Örnek projeler section (1400x900, 1024x700), 37/38 the cake (TR) and coffee (EN) demos
  (`_pano`, `_analiz`, `_optimizasyon`).
  The set is pinned to Turkish (`DOE_LANG=tr` is set by the script). 39 is the Preferences dialog; `--lang en|de`
  renders only the language shots (`39_tercihler_<lang>`, `40_baslangic_<lang>`, `41_demo_analiz_<lang>`), one
  process per language because the language is fixed per process.
  A script step that follows a chart-affecting action calls `wait_charts()` (grids are async) first.
  Shots 11 (report timestamp) and 25 (Monte-Carlo progress fill) never reproduce byte-for-byte; every
  other PNG is deterministic, so a diff there is a real visual change, not render noise.
  47-49 are the Faktörler cards with the design-space panel (1400x1450, tall enough for every card to clear the
  next-step banner),
  the Yanıtlar cards with the desirability curves (1400x1450) and the design-space panel alone. 50 is the header
  (a crop from the window's top to the bottom of `page_tab`: the brand row, the menu row with Hakkında beside
  Yardım, the toolbar and the one page tab) and 51 one factor card (a crop). The pages open
  in Kart Görünümü, so shots 18 and 21, which type into the table, call `switcher.show_mode("table")` first.
- Four themes, `vivid` (2.8, "Canlı", **the default**: pale violet page, white cards, a deep violet brand band,
  the only theme with an art set and the only one with a glass shell, see the glass bullet), `studio` (2.6: warm charcoal / bronze), `dark` and `light` (2.1), with the same
  token names (`theme.THEMES`, `theme.CHARTS`); every contrast, rendered-readability and 1024x700 test runs for all
  four (`theme.NAMES`). The user
  picks Sistem / Açık / Koyu / Stüdyo / Canlı in Görünüm > Tema (`MainWindow.set_theme_choice`): an app setting
  (QSettings key `theme`, `theme.CHOICES`), never project data; `system` follows the OS app mode
  at start-up (`theme.system_theme`; offscreen it is always the default, `vivid`, so a fresh install opens in
  Canlı; an OS dark mode resolves to `studio`, because the default is a light theme and
  `theme.theme_for_scheme` must keep a dark OS on a dark theme). A switch is live
  (palette, stylesheet, icons, page cell colours via `refresh_all`, charts via
  `ChartCanvas.restyle`) and never touches the project, undo/redo or the unsaved mark.
- Surface vocabulary (Phase 5, `theme.py` only): `SURFACE` (panel / inner / field / pill / chip / tile radii and
  paddings, border, focus ring), `ELEVATION` (blur, dy, alpha of the soft shadow; `theme.elevate(widget)` applies it,
  Qt style sheets have no box-shadow), `CARD` (lettered icon tile, icon-only row action, coded-axis and legend sizes),
  `CHROME` (the brand mark and the band's gaps and paddings, its round buttons and dot, the page tab's radius and
  padding, the status bar's divider and segment padding, the floating toolbar's radius and margin, the hero art's
  width) and
  the colour tokens `panel`, `panel_border`, `band`, `chrome*` (the header band, `chrome_end` its far gradient
  stop), `hero` / `hero_end` / `hero_fg` / `hero_muted` (the start page's hero banner, applied through
  `theme.hero_qss`; they mirror the `chrome*` four in every theme without an art set), `search*`, `tile_sel*`
  and `success_bg` / `success_fg`. A raised panel
  is `QFrame[panel="true"]`, an inner tile `inner`, an input is recessed (`field`). Every colour, radius and shadow
  value lives in `theme.py`; page code takes a token and never writes a hex colour, a px radius or a shadow.
  Grep tests enforce it: `test_gui_theme.py::test_no_colour_literal_outside_the_theme_module`,
  `test_gui_start_page.py::test_start_page_source_has_no_colour_literal`,
  `test_gui_chrome.py::test_owned_sources_have_no_colour_radius_or_shadow_literal`,
  `test_gui_surfaces.py::test_content_page_sources_have_no_colour_radius_or_shadow_literal`. New token pairs go
  into `contrast_pairs`. Row actions on cards (Çoğalt / Sil) are icon-only buttons with a tooltip, never text.
- Design tokens live in `doe_gui/theme.py` beside the colours: type scale `TYPE_PT` (display,
  title, subtitle, body, caption), spacing `SPACE` (8 px grid, 4 px half step), radii `RADIUS`
  (small, medium, large), motion `MOTION`, the opt-in card style (`QFrame` with `card="true"`,
  optional `stage="plan|runs|analysis|optimize|report"`) and `STAGE_ACCENT` (derived from
  `PAGE_ACCENT`/`ICON_ACCENT`). Use a token, never a literal size or colour, for a new look.
- Animations go through `doe_gui/anim.py` (`fade_in`, `slide_in`, `animate_value`, `pulse`): a no-op
  returning `None` when off (`anim.set_enabled(False)`, `DOE_ANIMATIONS=0`, the offscreen platform, OS
  UI effects off), so tests, the self-test and screenshots stay deterministic. Motion contract (the
  new paths are covered by `tests/test_gui_motion.py`; (1) is a convention, not tested): (1) animate only through `anim.py`, never a raw `QPropertyAnimation`;
  (2) a new call sits inside 120-220 ms (`theme.MOTION`): the card / sheet / refusal call sites
  (`cards.py`, `worksheet_page.py`, `grids.pulse_refusal`) pass an explicit 180 ms; the gauge needle
  (`gauge.py`) predates the budget and keeps `animate_value`'s 700 ms default, so a new call passes its own
  duration; (3) every call must tolerate a `None` return: the no-op path is this
  app's reduced-motion support (OS effects off), there is no separate switch; (4) an animated path must
  reach the same final state with animations off as on (same text, geometry, property values).
  Where used: a page fades in when it replaces another one in the stack (`MainWindow.go_to`; showing the page that is
  already up does not fade; `tests/test_gui_anim.py`), as does the start page's analysis section when it first
  appears (`StartPage.update_preview`; 180 ms default; both predate this list); `ViewModeSwitcher._fade_page` (Factors / Responses
  view switch); `WorksheetPage._mode_changed` (the sheet's table); `WorksheetPage._count_to` (the
  total / completed / partial / pending chips and the progress bar; the factor / response / design
  chips set at once); `grids.pulse_refusal` (a `[refused="true"]` border on one refused edit: a
  card field, a table cell, a bad sheet cell text or a formula column). Errors from a pasted block
  show the message box only, no pulse (a paste reports N failures, not one refused edit).
  `ItemCardView.rebuilding` guards a card rebuild against a focus-out commit from a removed card.
- Dashboard shell (2.2, `doe_gui/shell.py`; rebuilt in 2.9 as a sidebar shell). Top to bottom: the header band
  (`shell.BrandBand`, the window's menu widget; `MainWindow.menuBar()` returns the real `QMenuBar` inside it), the
  toolbar, then a splitter of the sidebar (`tree_panel`) and the page area (`page_tab` over `#pagePanel` /
  `MainWindow.stack`), then the status bar. The native window frame stays.
  The band is two rows: `brand_row` (app mark, "Doemetry" wordmark, tagline, then the command search and the three
  round buttons at the right end) over `menu_row` (the menu bar, then the text actions Geri al / Yinele,
  `add_action`: the Düzen menu's own actions). Colours are the `chrome*` tokens.
  Menu bar: Dosya / Düzen / Tasarım / Analiz / Optimizasyon / Rapor / Görünüm / Yardım hold only real
  actions, and **Hakkında is an action on the bar itself, right after Yardım and not inside it** (its only home).
  `shell.menu_actions` is the one list (it also walks the bar's own actions, so the search finds Hakkında);
  `tests/test_gui_shell.py` checks each is connected.
  The command search box (Ctrl+Q; `BrandBand.add_search`, styled by `theme.band_search_qss` because the
  application sheet stops matching after the reparent) completes over those action texts and triggers the chosen
  one, and owns no command. The three round `shell.BandButton`s (`add_icon_action`: model warnings, page help,
  preferences) each run an action the menus already own; the warnings button carries the `bandDot` notification
  dot, lit by `set_dot` while the open project has `engine.model_warnings`. The band's "?" (F1,
  `page_help_action`) is the only help button on the screen: it toggles the current page's `help_panel`.
  Yardım > Kısayollar lists the actions that have a shortcut.
  The toolbar is four commands and no page: Yeni tasarım, Aç, Kaydet | Rapor (`toolbar_actions`,
  `toolbar_report`; tokens `toolbar`, `toolbar_end`, `toolbar_fg`, `toolbar_hover`, ...; in a graded theme
  `theme.toolbar_card_qss` draws it as a floating card - rounded, inset at the sides, no bottom border - while
  the flat-band themes keep the flat bar, and the inset is horizontal only so a page keeps its height at 1024x700).
  In a window lower than `theme.SHELL["compact_h"]` (780 px) `_fit_toolbar` makes it one row (labels beside
  `toolbar_icon_compact` icons; the same commands, order and texts) so the page keeps the height.
  The sidebar is the only place that opens a page: `nav_home` (a checkable `shell.NavButton`, lit on the start
  page), the "Projeler" title, then the tree - the project's name as a fold-only root over one flat row per
  `MainWindow.TREE_PAGES` entry in workflow order, with the factor / response / run counts (`_update_tree`;
  `tree_item(index)` finds a page row and is None for the start page). Under the tree the theme's sidebar art
  sits in a `shell.DecorSlot` (it asks for no minimum height, so decoration never sets the window's smallest
  size); `_fit_sidebar` shows it only while the panel holds the home button, the title, every tree row and the
  art's full height. The tree keeps `TREE_MIN_WIDTH`.
  The status bar's design, runs and R2 / adjusted R2 come from the project and the engine's fits
  (`_update_status_segments`), never computed there; long texts elide (`shell.ElidedLabel`). New shell
  colours and sizes are tokens (`theme.SHELL`), their pairs go into `contrast_pairs` (also at the
  gradient's far end and on hover).
  The save state has its own never-eliding status segment (`status_save`). Ctrl+Q is the search's key;
  Quit has no shortcut on Windows (`QKeySequence.Quit` is empty there) and gets Ctrl+Shift+Q only on a
  platform whose Quit key is Ctrl+Q.
  The module ribbon, the document tab strip (`TabStrip`, MDI sub-windows, close buttons), the sidebar's list of
  page shortcuts, the tree's stage groups (`TREE_STAGES`) and the toolbar's page buttons were removed in 2.9 and
  must not come back (`tests/test_gui_chrome.py`: `test_exactly_one_page_tab_and_it_names_the_current_page`,
  `test_every_page_is_reached_from_the_sidebar_and_from_nowhere_else_in_the_chrome`,
  `test_the_toolbar_holds_four_file_commands_and_no_page`; `tests/test_gui_shell.py::test_the_tree_is_the_project_with_one_flat_row_per_page`).
- Glass shell (2.9, `vivid` only): `theme.GLASS` holds a theme's glass spec and `theme.glass(name)` returns it
  (None for a flat theme). `MainWindow.paintEvent` paints the window background through `shell.paint_aurora`
  (a diagonal wash, coloured glows, the deep band under `brand_row` fading out, plus the two painted panels
  behind the menu row + toolbar and behind the status bar); `theme.glass_qss(name)`, appended to the application
  sheet, turns the toolbar, the sidebar, the page tab and the page panel into translucent rounded panels over it
  and is empty for the other themes. `studio`, `dark` and `light` have no `GLASS` entry: their shell stays flat
  and opaque and their sheet is unchanged (`test_gui_chrome.py::test_a_flat_theme_has_an_opaque_flat_shell`,
  `test_the_split_between_flat_and_glass_themes`). A token pair cannot describe text on a translucent panel, so
  contrast on glass is measured composited: `theme.over(fill, base)` gives the opaque colour of a `GLASS` fill
  over one aurora colour, `tests/gui_support.aurora_image(win)` renders the bare aurora at the window's size, and
  `test_gui_chrome.py::test_text_on_the_glass_shell_keeps_its_contrast_over_the_aurora` checks every shell text
  (4.5:1) and icon / disabled text / focus ring (3:1) against its panel's fill over each aurora pixel behind it
  (`test_a_glass_theme_paints_an_aurora_and_its_panels_are_translucent` checks the panels themselves,
  `test_gui_theme.py::test_over_composites_a_translucent_fill_and_reads_every_glass_fill` the helper). A new
  text on a glass panel gets a case there; a new glass fill goes into `GLASS`, never into page code.
- **Nothing is repeated on a screen** (the owner's standing design rule): every destination and command has one
  visible home - the sidebar for pages, the toolbar for the four file commands, the band for search / warnings /
  help / preferences, the menu bar for everything incl. Hakkında. Menus and the command search are the
  keyboard's copy and the only allowed repeat. A page shows no title and no "?" of its own (`BasePage` keeps the
  hidden `pageTitle` label for its accent property and `help_btn` as the holder of the help state; the tab names
  the page, the band's "?" opens the help), the next-step bar is text only (`next_btn` is never shown;
  `BasePage.guided = False` drops the bar on a page whose content already offers the step), no page has its own
  report button (Rapor lives on the toolbar and in the Rapor menu) and a chart card has one title (its header;
  the figure carries none). Enforced by `test_gui_help.py::test_no_page_shows_its_own_help_button_or_title`,
  `test_gui_dashboard.py::test_no_control_on_the_start_page_repeats_another` and
  `::test_the_templates_are_the_three_real_designs_and_the_wizard_has_one_home`,
  `test_gui_layout.py::test_every_page_fits_1024x700` (next step as text only, no `report_btn`),
  `test_gui_about.py::test_hakkinda_sits_on_the_menu_bar_right_after_yardim_and_nowhere_else` and
  `::test_the_start_page_carries_no_credits`,
  `test_gui_shell.py::test_hakkinda_is_on_the_menu_bar_beside_yardim_and_not_inside_it` and the three
  `test_gui_chrome.py` tests named in the shell bullet. Before adding a button, a link or a heading, find the
  existing home of that action or name and use it.
- Proje Panosu (2.3 / 2.8 / 2.9, `doe_gui/start_page.py` + `dashboard.py`): Qt only, no numpy/scipy/engine import
  (startup test; `charts`, `engine` and `cards.code_letter` are imported inside the function, once needed). Layout,
  top to bottom: the synthetic-data tag of an opened demo, a compact `HeroBanner` (`DASH["hero_h"]`; title, one
  line, `art.ArtLabel("hero")` behind its right side; colours from `theme.hero_qss`), then two rows of two panels -
  `top_row`: the three quick-start tiles | the `RecentRow` list; `row_b`: `templates_panel` (the three design
  templates as compact `dashboard.DesignCard`s, one per `CARD_SETTINGS` key) | the factor / response items
  table - then the full-width analysis section (see the preview bullet below), the dismissible tip, the demo
  cards and "Nasıl çalışır?". The page carries no credits (they live in Hakkında only) and `StartPage.guided =
  False`: no next-step bar, it would only repeat the quick-start tiles. The wizard and the file dialog have one
  control each on the page (the tiles): no "Diğer / Sihirbaz" card and no header link ("Tümünü gör") come back.
  The six-step progress panel (`Stepper`, `Ring`) and the four KPI tiles (`KpiTile`) were dropped
  in 2.8 and must not come back; `tests/test_gui_dashboard.py` asserts the page carries neither.
  `top_row` and `row_b` are side by side from `DASH["reflow_w"]`, stacked below; grids reflow through
  `dashboard.ReflowGrid`.
  A `RecentRow` shows file-system text only through `plain_label`; its menu opens or forgets (`forget_recent`).
  Design cards go through `MainWindow.generate_design(settings)` (the wizard's path: job, one undo step
  "Tasarım sihirbazı"; a project without valid factors and responses opens the wizard instead,
  `StartPage.choose_design`); they own no design logic, and `CARD_SETTINGS` are the only per-card values. The tip
  card's dismissal is the app setting `start_tip_dismissed` (never project data); Görünüm > "Başlangıç ipucunu
  göster" brings it back. Sizes are `theme.DASH` /
  `theme.CHROME`, the tip colour is token `tip_bg`; their pairs are in `contrast_pairs`.
- Art (`doe_gui/art.py`): Qt only, no colour. `ART_SET` binds a theme to an art set and only vivid has one, so
  every other theme renders unchanged; `ArtLabel` hides itself on a null pixmap (no set, missing file) or when
  the window is below `DASH["reflow_w"]` (x `share`); nobody calls its `setVisible`, `refresh()` decides. Two roles
  are placed: `hero` (the start page's `HeroBanner`) and `sidebar` (`MainWindow.art_sidebar` in `art_slot`, shown
  or hidden as a whole by `_fit_sidebar`). `art_hero.png` and `art_sidebar.png` are drawn by
  `packaging/make_art.py` (numpy + Pillow, a packaging-time tool, not a runtime import; no external image is
  read): the output is deterministic, so after changing the script rerun it and commit both files -
  `tests/test_gui_art.py::test_make_art_reproduces_the_committed_files` compares them with the script's output.
  The `ribbon` and `empty` roles still ship in `doe_gui/assets` (`art.ROLES`) but no widget places them
  (`test_the_placed_roles_are_the_script_drawn_ones`). The art provenance ledger (kept locally by the maintainer, not published in the repo) marks the two earlier generated
  hero / sidebar images `status: superseded` (history only); the `ribbon` / `empty` entries are still current.
  New generated art needs a ledger entry and its prompt in that local ledger (not published in the repo).
- Analiz (2.4, `pages/analysis_page.py`): `segmented.SegmentedTabs` (Grafikler / ANOVA / Katsayılar / Tanı; the
  hidden pages are `Ignored` for the size) over cards (`card="true"`, `stage="analysis"`). Grafikler is a
  `dashboard.ReflowGrid` of the 3D surface (`charts.surface`, `engine.contour_grid` with `SURFACE_N`), the contour,
  the Pareto (`charts.pareto` from `engine.pareto_rows`; a model without t values shows `PARETO_OLD_MODEL`, never
  a traceback) and observed-predicted: 2 columns wide, 1 below ~900 px (`GRID_CELL_MIN`). Factors not on the axes
  are held at the optimum (`engine.held_point`), else at the design centre. The contour's hover read-out is
  `charts.grid_value` (bilinear over the grid the chart was drawn from; the model is never evaluated while
  hovering). `gauge.Gauge` shows `desirability_01` (only when the optimum exists; `MainWindow.set_opt_result`
  calls `AnalysisPage.show_optimum`); its needle moves through `anim.animate_value` only. A `ChartCanvas(surface="card")`
  takes the card colour as its background; the 3D axes' panes and grid follow the theme (`charts._finish_3d`).
  `mpl_toolkits.mplot3d` is a hidden import in the spec. `packaging/screenshots.py` scrubs a status-bar path
  (temp, home, checkout) before every shot and fails if one is left (`scrub`, `leaks`; tested).
- Card language (2.5, `pages.base.card_frame`): Optimizasyon's results card (compact `Gauge` = the engine's
  `desirability_01`, the raw distance score beside it, both labelled in `texts.py`; `OPT_STATUS_DONE` names both),
  the worksheet's `tableCard` (header row + counts; still a `QTableView`, no per-row widgets) and the wizard's
  stage header (`wizardHeader`, `wizardPanel`; logic unchanged) all use `card="true"` and a stage. Sizes are
  `theme.DASH` / `theme.GAUGE` tokens (`grid_cell_min`, `preview_*`, `compact_*`).
  Its two result tables (best settings, predicted responses) size to their content: fixed height = every row,
  columns `ResizeToContents` with the name column stretching, ElideMiddle so a trailing "(formülden)" stays
  visible; they sit side by side when both fit and stack (`QBoxLayout.TopToBottom`, `STACK_SLACK` hysteresis)
  when not (`tests/test_gui_result_tables.py`: no scrollbar, no clipped column at 1400x900, all four themes).
  `engine.contour_grid` (Analiz contour, surface and infeasible field; Optimizasyon contour; the dashboard preview)
  never runs on the UI thread: a page-private `pages.base.LatestJob` (its own `TaskRunner`: no window lock, only the
  newest result is applied; the done callback re-checks `main.fits` / `main.opt_result`); tests and the screenshot
  script call the page's `wait_charts()` / `StartPage.wait_preview()`. `win.tasks.wait` does not cover them.
  A Pareto bar's hover (`ChartCanvas.bar_tip_at`, `fig.doe_bars`) shows the full term name, |t| and p; its value label
  never sits on the critical line. `ChartCanvas.paintEvent` fills the strip beyond the Agg buffer (a stale 1 px sliver).
  Analiz's gauge is the one-line `Gauge(strip=True)` (`GAUGE["strip_*"]`): its card is no taller than the selector strip
  beside it, so plot area stays above the fold at 1024x700 (`tests/test_gui_polish.py`). The status message is an
  `ElidedLabel` (ellipsis, full text in the tooltip); the preview table's headers are elided by hand (`HEADER_PAD`).
- Proje Panosu preview (2.5, rebuilt 2.9; `StartPage.update_preview`, driven by `update_dashboard`): the "Analiz ve
  Sonuçlar" section, shown only when the project has a worksheet, at the page's full width: one row of four cards
  drawn at once (`preview_grid`, `DASH["analysis_min_w"]`: four across, then 2 x 2, then one column) - the
  contour, the surface and the Pareto of the first fitted response and the optimisation summary - then the first
  `DASH["preview_rows"]` worksheet rows (a read-only item table). All from the engine's results: one background
  `engine.contour_grid` job feeds the contour and the surface, the Pareto reads `engine.pareto_rows`. Each card
  has one title, its header (the figures carry none). `analysis_tabs` (a `SegmentedTabs`) stays as a **hidden**
  holder of the active mode: `show_mode()` / `mode()` name the card the `preview_*` accessors read and scroll it
  into view; nothing is hidden by a mode. `charts` and `engine` are imported inside the
  function and only once a fit exists; `start_page.py` stays Qt-only at module level (startup test).
- Every page must stay usable at 1024x700 (`tests/test_gui_layout.py`): page content lives in
  `BasePage`'s scroll area, control rows that can be wide use `FlowLayout`, names in tables and
  combos go through `name_item` / `cap_columns` / `name_combo` (capped, full name in the tooltip).
- Colours live only in `doe_gui/theme.py` (tokens -> palette, stylesheet, chart colours; dark and
  light). Never hard-code a colour in a page and never leave a foreground to the OS palette (1.1's
  white-on-white buttons under Windows dark mode). A new text/background pair goes into
  `theme.contrast_pairs`; `tests/test_gui_theme.py` checks WCAG AA (every theme) and a dark-OS start.
  Accents (2.0): six hue tokens (a deeper shade per hue in `light`), `PAGE_ACCENT` per page type and
  `ICON_ACCENT` per icon (`theme.icon_color`); a
  new page or icon gets its entry there, and every accent is checked at 3:1 on each surface. The
  primary gradient's two ends are both in `contrast_pairs`. `packaging/make_icon.py` takes its
  colours from `theme` too.
- Credits (author, e-mail, links, licence, version, citation title) live only in `doe_gui/about.py` (`ABOUT`). The
  About dialog (`about_dialog`, opened by Hakkında on the menu bar) is the only place in the window that shows
  them - the start page has no credits line; the report/PDF footer reads `credit_line()`. The dialog body
  (`about_html`) says what the app does, lists the contact rows, source and licence, how to cite it
  (`about.citation()`: one language-independent reference built from the `CITATION.cff` facts) and the runtime
  versions (`about.components()`, read from package metadata, nothing heavy imported). `about.py` stays Qt only.
  `tests/test_gui_about.py` checks every link. `LICENSE`, `CITATION.cff` and `pyproject.toml` repeat
  the same facts (the test compares them). The Buy Me a Coffee support link (`ABOUT["support"]`) is a contact row
  (own icon, label per UI language) and is repeated in `.github/FUNDING.yml` and `[project.urls] Funding`.
- Tooltips and page help are static texts in `texts.TIPS` / `texts.PAGE_HELP` (rich text, never
  project data). The page help opens from the band's "?" / F1 (`MainWindow.toggle_page_help` ->
  `BasePage.show_help`); a page never shows a help button of its own. A disabled button's reason goes through
  `pages.base.set_reason` (escaped).
- Mutating actions call `main.record_undo(label)` just before changing the project (undo/redo).
  Undo snapshots are `mainwindow.copy_state` copies compared with `==` (no JSON keys, no full deepcopy
  of the worksheet: 5000-row tables must stay fast).
- Factor and response names are unique across both tables and the reserved columns, compared with
  `project.same_name` (case and Turkish letters folded, `fold_name`) for new or edited names only: the
  grids refuse a taken name before changing anything (`grids.name_problem`), and renames move keys by
  position, all at once (`project.rename_in`), never by looking a name up. A kind switch converts the worksheet values in
  the same undo step.
- Experiment Sheet (`pages/worksheet_page.py`, `pages/sheet_rail.py`): summary chips and progress come from
  `engine.sheet_summary`, the Statistics view from `engine.worksheet_stats`, coded columns (opt-in, read-only, the
  `derived` tint, column keys `CODED_PREFIX + factor`) from `engine.coded_columns`, the pill/dot status from
  `engine.row_status`. Data Table and Heatmap are one table with a heat flag (`theme.heat_step`, tokens `heat_0..4`,
  pairs in `contrast_pairs`). Filter / search rebuild `self.rows` and the model together (no proxy, no row hiding),
  so every editing path (`selected_cells`, `paste`, `copy_text`, `toggle_excluded_for`) addresses the shown rows;
  an edit that makes a row leave a filter keeps it until the next `refresh()`. View state (mode, search, filter,
  hidden columns, coded, panel) is never project data and never in undo; `_layout_key` includes the flags. The pill
  and dot are painted by `RunDelegate` inside the Deney No / Deney Adı cells (no new model columns, the first four
  logical columns stay fixed). `ColoredHeader(groups=...)` adds the band row and grows only when groups exist. The
  one chart panel (`SheetRail`) never fits by itself ("Modeli uydur" runs `engine.fit_all`), is hidden below
  `DASH["reflow_w"]` and goes back to its empty state when an edit clears the fits. It **starts collapsed**
  (`panel_on = False`) and must stay that way: an open panel at the default 1400x900 pushes the response
  columns behind a horizontal scroll, so the data-entry screen would ship clipped. Shots 42-46.
- The worksheet is model/view (`WorksheetModel`, `IncludeDelegate`): an edit repaints its rows, never
  rebuilds the table, and there are no per-row widgets. In `data()` and other per-cell code, Qt enums
  are module-level constants (an attribute lookup costs ~4 us in PySide6).
- Charts: `ChartCanvas` has a minimum height (`charts.CHART_MIN_PX`) and a pane is never smaller than its
  canvases (a low window scrolls); titles are one line (`charts._title`).
- Files are written through `project.write_atomic` (tmp + replace); an OSError reaches the user as a
  Turkish message (`project.file_error`), never as errno text.
- The report (`doe_gui/report.py`) escapes every project string; it is built in the worker thread
  and written (PDF via QTextDocument + QPdfWriter, QtGui only) in the UI thread. The frozen
  `--selftest` exports both formats. PDF pages get a header (title, date) and "Sayfa n / N" drawn as
  plain text (`report.pdf_steps`, `page_marks`); the body stays Qt's `print_` output. Its worksheet
  table holds the first `report.REPORT_ROWS` (100)
  runs: QTextDocument needed 17 s for 2000 rows in the UI thread. Charts label at most
  `charts.LABEL_POINTS_MAX` points; a save never redraws them.
- CSV/XLSX export neutralises formula triggers (`tabular._guard`); keep it when changing export.
- `fit.models` (per-response terms) mirrors the CLI's `models` key. One deliberate difference: the
  CLI rejects a key that is not a response, while the GUI ignores keys of removed responses. Renames
  go through `grids.apply_factor_items` / `apply_response_items`, which rename the keys and the
  factor names inside the terms (`grids.update_models`); a new place that stores factor names
  must be renamed there too.
- Factors / Yanıtlar card views (`cards.py`, used by `pages/factors_page.py`). Vocabulary: `MetricChip`
  (label + value), `Badge` (code letter A.. / Y1..), `StatusDot`, `RangeStrip` (-1 / 0 / +1 with the real
  values), `ChipList` (qualitative levels), `ViewModeSwitcher` (Kart / Tablo Görünümü over
  `segmented.SegmentedTabs`), `ItemCard` -> `FactorCard` / `ResponseCard`, `ItemCardView` ->
  `FactorCardView` / `ResponseCardView`, `CardsPage` (cards + side panel), `DesignSpaceCard`
  (`wait_charts()`); `part()` / `field()` build labelled inline fields. Reuse them, add no second chip or
  badge widget; the one QSS rule is `QWidget#cardPart`, colours come from theme keys, icons are not used.
  Cards edit inline (no dialog) and show a CCD alpha only when `design_result.info.alpha` exists.
  The cards and the table are two views of one grid: a card edit goes through the grid's `edit_problem`
  / `apply` via `grids.commit_edit` (refusal -> nothing changes; otherwise one `before` / `apply` / `after`
  step), never a second copy of the validation, rename or undo logic. A card commits only a real change
  (`ItemCard.fields()` vs the loaded tuple), so a focus change is no undo step. Contract future work must
  keep: `grids.read_factor` / `read_response` stay pure and widget-free, `ItemGrid.read_rows` is the
  override hook, `ResponseGrid` takes `goals=` explicitly, `ItemGrid.__init__` is unchanged, and the table
  view is the earlier grid untouched. The curve and the design-space plot are `engine.desirability_curve`
  and `charts.desirability` (its `goal` argument: a `target` goal draws a dotted vertical line at the
  peak of d, maximize / minimize draw none) / `charts.design_space` (box-aspect zoom 0.85 so the three
  axis labels stay whole; `surface()` keeps 0.95); a step after a chart-affecting action waits with
  `wait_charts()`.
