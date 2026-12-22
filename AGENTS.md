# AGENTS.md: design-of-experiment

Python DoE tool (`doe/`), built from the published DoE literature (references in `docs/MANUAL.md`).

## Project rules
- Independent work: implement from the published literature only, never from another product's
  code, files or documentation, and never name a commercial DoE package in code, comments, docs,
  tests or UI (this repo is public). A value the literature leaves open gets the standard choice,
  documented in the docstring as "our choice".
- Stack: Python 3.13, numpy, scipy, pytest. No other runtime dependencies. Keep `scipy.stats`
  out of `doe/` (its import costs seconds per CLI call); use `scipy.special` instead. Tests may
  use `scipy.stats` as an independent reference.
- Layout: `doe/design` (designs, diagnostics), `doe/fit` (MLR/PLS/CV/ANOVA/refinement),
  `doe/optimize` (desirability, Nelder-Mead, Monte Carlo), `doe/cli.py` (`python -m doe`),
  `examples/` (one end-to-end example), `demos/` (illustrative demo projects, synthetic data), `tutorials/` (video scenarios, generated synthetic data), `tests/`, `doe_gui/` (Doemetry desktop app),
  `packaging/` (PyInstaller spec, Inno Setup script, build/installer-test scripts, icon, screenshots).
- `doe/design/ff_table.json` is generated data: never edit it by hand. Rebuild it with
  `python -m doe.design.gen_ff_table` after changing the search, and commit the regenerated file.
  `tests/test_design.py` recomputes every entry.
- `demos/*.doeproj` are generated data too: never edit them by hand. Change `demos/generate.py`, rerun
  `python demos/generate.py` and commit the files; `tests/test_demos.py` regenerates and compares every file. Their data is
  synthetic and must say so; no real brand, company, product or person names (`tests/test_forbidden_names.py`).
- `tutorials/<nn>_<key>/*` (design, synthetic data, fit/optimize configs) is generated data too: change
  `tutorials/generate.py`, rerun `python tutorials/generate.py` and commit; `tests/test_tutorials.py` regenerates and compares
  every file and checks the CLI recovers the planted model. `tutorials/README.md` is bilingual like the root one.
- `python tutorials/record_footage.py --all` (or `--scenario 01_tablet`) records the narrated videos `tutorials/<nn>_<key>/footage.mp4`
  (English by default, ElevenLabs voice, needs `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` (or `--voice-id`; the id is never committed) and ffmpeg; `--dry-run` drives the GUI offscreen without them).
  `--lang tr` runs the Turkish UI with `NARRATION_TR`/`EXPLAINER_TR` from `footage_script.py` and writes `footage_tr.mp4`; `--join [--lang tr]` joins the nine into `tutorials/tr_all.mp4` (`en_all.mp4`); `--tempo` (default 1.12) is the ffmpeg atempo applied to every sentence, `--model` defaults to `eleven_v4`. The videos and
  `tutorials/.narration_cache/` are git-ignored and outside the generated-data comparison; narration lives in `tutorials/footage_script.py`.
  The recorder drives the app in-process and never sends OS input; `tests/test_record_footage.py` checks the README numbers through it.
  `09_cake` is the general-audience video: motion graphics from `tutorials/motion_graphics.py` (QPainter offscreen, vivid theme colours, every number from the scenario; `tests/test_motion_graphics.py`), then the app recording, then a recipe card, joined with ffmpeg.
- Every module must be reachable from the CLI and covered by tests that check known results
  (published values, closed-form identities, analytic probabilities), not just that code runs.
- Code, comments, docs and commit messages are English. `README.md` (short, first person) and `docs/MANUAL.md` (the details) are bilingual: Turkish first,
  English second; update both halves together.

GUI rules: doe_gui/AGENTS.md (auto-loaded when working there).
- Binding outside `doe_gui/` (full text there): `doe_gui/engine.py` mirrors `doe/cli.py`; changing a `cmd_*` function means changing the mirror too (`tests/test_gui_engine.py`, `tests/test_formula.py`).
  `doe/constraints.py` is the one constraint model, `doe/formula.py` the one formula parser (no eval); `doe/progress.py` and `doe/terms.py` results stay bit-identical (watched vs unwatched; k = 2 qualitative == -1/+1 column).
  A new data file or runtime-only import goes into `packaging/Doemetry.spec`. After a visual change re-run `python packaging/screenshots.py` and commit the PNGs, one folder per theme (studio in `packaging/screenshots/` itself, dark in `packaging/screenshots/dark/`, light in `packaging/screenshots/light/`, vivid - "Canlı", the default theme - in `packaging/screenshots/vivid/`; the root folder stays the studio set).
  `doe/` must never import PySide6/matplotlib/openpyxl. Size caps live only in `doe/limits.py`. `packaging/make_icon.py` takes its colours from `theme`. `LICENSE`, `CITATION.cff` and `pyproject.toml` repeat the About-dialog credits (`tests/test_gui_about.py` enforces this).

## Gate
```
python -m pytest -q
```
Also run `python examples/run_example.py <dir>` after CLI or example changes.

GUI tests run headless (`QT_QPA_PLATFORM=offscreen`, set by the test module). After changes to
`doe_gui/`, `doe/` or `packaging/`, also build and test the installer (Windows):
```
powershell -ExecutionPolicy Bypass -File packaging/build.ps1          # PyInstaller + frozen --selftest + Inno Setup
powershell -ExecutionPolicy Bypass -File packaging/test_installer.ps1 # silent install, start 5 s, selftest, uninstall
```
`build.ps1` fails if the frozen `Doemetry.exe --selftest` does not reproduce the CLI results.

Build environment: this machine has no ready Python with the deps by default (no system Python has
PySide6/matplotlib/pyinstaller). The release env is pinned in `packaging/requirements-build.txt`
(Python 3.13); create it once and put it first on PATH before the gate and `build.ps1`:
```
py -3.13 -m venv <dir>
<dir>\Scripts\python -m pip install -r packaging/requirements-build.txt
$env:PATH = "<dir>\Scripts;" + $env:PATH
```
In a sandboxed run pytest cannot write `%TEMP%\pytest-of-<user>`: pass `--basetemp=<writable dir>`.
The full suite takes about 25 minutes; iterate on targeted tests and run it once at the end.

## Git
- Branch per change, conventional English commits with a body (why, what was rejected, what
  was left undone), one logical group per commit.
- Merge strategy: `--squash`.
- No deploy: this is a local library/CLI plus a desktop installer built locally
  (`dist/Doemetry-Setup-<version>.exe`): built locally, shipped as a GitHub Release asset, never committed.
  `.gitignore` ignores `build/`, `dist/`, the root self-test outputs and local notes (`.codex-relay/`, `ui-revisions/`).
  The narrated tutorial videos are Release assets too. Version: `doe_gui.__version__`.

## Definition of Done
1. Every module is reachable from the CLI and tested.
2. `python -m pytest -q` is green, and the tests check known results, not just that code runs.
3. Commits are conventional and in English, with a body that says why, what was rejected and what
   was left undone. Commit per logical group.
