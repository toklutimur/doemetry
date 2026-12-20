# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Author credits (2.0; moved in 2.9): the 'Hakkında' dialog - an entry of the menu bar beside Yardım and the
credits' only place in the window (the start page carries none) -, the report footer, and the metadata files
that carry the same facts (pyproject, CITATION.cff, LICENSE)."""

import os
import platform
import re
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

import PySide6  # noqa: E402
from PySide6.QtCore import QSettings, Qt  # noqa: E402
from PySide6.QtWidgets import QDialog, QLabel, QPushButton  # noqa: E402

from doe_gui import APP_NAME, APP_NAME_EN, __version__, about, engine, report  # noqa: E402
from doe_gui.app import make_app  # noqa: E402
from doe_gui.mainwindow import MainWindow  # noqa: E402
from gui_support import dispose  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
AUTHOR = "Fırat Tekmanlı"
LINKS = [                      # what the About dialog links to, in display order
    "mailto:toklutimur@gmail.com",
    "https://github.com/toklutimur",
    "https://www.linkedin.com/in/tekmanli",
    "https://www.youtube.com/@toklutimuur",
    "https://buymeacoffee.com/toklutimur",
    "https://github.com/toklutimur/doemetry",
]


@pytest.fixture(scope="module")
def app():
    return make_app()


@pytest.fixture
def win(app, tmp_path):
    w = MainWindow(settings=QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat), interactive=False)
    yield w
    dispose(w)


def _hrefs(html: str) -> list[str]:
    """Every link target in document order (a list: a repeated link must show up as a repeat)."""
    return re.findall(r'href="([^"]+)"', html)


def test_about_facts():
    assert (APP_NAME, APP_NAME_EN, __version__) == ("Doemetry", "Doemetry", "2.2.0")
    assert about.ABOUT["author"] == AUTHOR and about.ABOUT["license"] == "MIT"
    assert about.all_links() == LINKS                   # display order, each one once
    assert about.credit_line() == "Doemetry 2.2 — Fırat Tekmanlı"


def test_hakkinda_sits_on_the_menu_bar_right_after_yardim_and_nowhere_else(win):
    """One home: an entry of the bar itself (one click), not a copy inside Yardım or any other menu."""
    bar = win.menuBar().actions()
    texts = [a.text() for a in bar]
    assert texts[-2:] == ["&Yardım", "Hakkında"] and bar[-1] is win.about_action
    assert win.about_action.menu() is None              # a plain action: clicking it opens the dialog
    inside = [a.text() for m in bar if m.menu() for a in m.menu().actions() if "akkında" in a.text()]
    assert inside == []
    assert [a.text() for a in win.findChildren(type(win.about_action)) if a.text() == "Hakkında"] == ["Hakkında"]
    assert win.search.run("Hakkında") is True           # the command search still reaches it
    assert win.findChild(QDialog, "aboutDialog") is not None


def test_about_dialog_opens_from_the_menu_bar_and_shows_every_fact_once(win, app):
    assert win.findChild(QDialog, "aboutDialog") is None
    win.about_action.trigger()                          # non-interactive: built, not exec'd
    dlg = win.findChild(QDialog, "aboutDialog")
    assert dlg is not None
    dlg.show()
    app.processEvents()
    try:
        assert dlg.isVisible() and dlg.windowTitle() == "Doemetry hakkında"
        body = dlg.findChild(QLabel, "aboutText")
        assert body.textFormat() == Qt.RichText and body.openExternalLinks()
        assert body.textInteractionFlags() & Qt.LinksAccessibleByMouse
        html = body.text()
        assert _hrefs(html) == LINKS                    # each link once, clickable, nothing else
        # a link is a logo plus a name inside one anchor: never a bare URL as text
        shown = {"mailto:toklutimur@gmail.com": "toklutimur@gmail.com", LINKS[1]: "@toklutimur",
                 LINKS[2]: "Fırat Tekmanlı", LINKS[3]: "@toklutimuur",
                 LINKS[4]: "Bana bir kahve ısmarla", LINKS[5]: "toklutimur/doemetry"}
        icons = ["mail", "github", "linkedin", "youtube", "coffee", "github"]
        for url, icon in zip(LINKS, icons):
            m = re.search(rf'<a href="{re.escape(url)}"><img src="[^"]*about_{icon}\.png"[^>]*>&nbsp;([^<]+)</a>', html)
            assert m and m.group(1) == shown[url], url
        assert not re.search(r">\s*https?://", html)
        assert [label for label, _ in about.ABOUT["links"]] == ["GitHub", "LinkedIn", "YouTube"]
        for key in icons:
            assert (ROOT / "doe_gui" / "assets" / f"about_{key}.png").is_file(), key
        for text in (f"<h2>Doemetry {__version__}</h2>", "<i>Tasarla. Analiz et. Optimize et.</i>",
                     f"<b>Geliştiren:</b> {AUTHOR}", f"<b>Lisans:</b> MIT — Copyright (c) 2026 {AUTHOR}",
                     f"<b>Atıf:</b> {about.citation()}", "<b>Neler yapar?</b>", "<b>Yöntem:</b>",
                     "<code>python -m doe</code>",
                     "<b>Üçüncü taraf lisansları:</b>", "<code>THIRD-PARTY-NOTICES.txt</code>",
                     f"<b>Bileşenler:</b> Python {platform.python_version()} · Qt (PySide6, LGPL) {PySide6.__version__}"):
            assert html.count(text) == 1, text
        assert html.count(AUTHOR) == 3 and html.count("toklutimur@gmail.com") == 2    # (the author is also the LinkedIn link text; the address is its own link text)
        # the wrapped text is not cut: the label is at least as tall as its text needs at its width
        assert body.height() >= body.heightForWidth(body.width()) > 0
        assert [b.text() for b in dlg.findChildren(QPushButton)] == ["Kapat"]
    finally:
        dlg.close()
        dlg.deleteLater()


def test_support_link_is_the_funding_file_and_is_labelled_per_language():
    """Buy Me a Coffee: one URL in ABOUT, the same one in .github/FUNDING.yml and pyproject, label per UI language."""
    from doe_gui import i18n

    url = "https://buymeacoffee.com/toklutimur"
    assert about.ABOUT["support"] == url
    assert (ROOT / ".github" / "FUNDING.yml").read_text(encoding="utf-8").splitlines() == ["buy_me_a_coffee: toklutimur"]
    assert f'Funding = "{url}"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    anchor = rf'<a href="{re.escape(url)}"><img src="[^"]*about_coffee\.png"[^>]*>&nbsp;([^<]+)</a>'
    labels = {}
    old = i18n.language()
    try:
        for code in ("tr", "en"):
            i18n.set_language(code)
            html = about.about_html()
            assert _hrefs(html).count(url) == 1
            labels[code] = re.search(anchor, html).group(1)
    finally:
        i18n.set_language(old)
    assert labels == {"tr": "Bana bir kahve ısmarla", "en": "Buy me a coffee"}


def test_the_citation_holds_the_citation_file_facts():
    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    title = re.search(r'^title: "(.+)"$', cff, re.M).group(1)
    year = re.search(r'^date-released: "(\d{4})-', cff, re.M).group(1)
    repo = re.search(r'^repository-code: "(.+)"$', cff, re.M).group(1)
    assert about.ABOUT["title"] == title and about.ABOUT["year"] == year and about.ABOUT["repo"] == repo
    assert f'email: "{about.ABOUT["email"]}"' in cff
    assert about.citation() == f"Tekmanlı, F. ({year}). {title} (version {__version__}). {repo}"


def test_components_are_the_versions_this_process_runs_on(monkeypatch):
    import matplotlib
    import numpy
    import openpyxl
    import scipy

    assert about.components() == [("Python", platform.python_version()), ("Qt (PySide6, LGPL)", PySide6.__version__),
                                  ("numpy", numpy.__version__), ("scipy", scipy.__version__),
                                  ("matplotlib", matplotlib.__version__), ("openpyxl", openpyxl.__version__)]
    # a package the build does not carry is left out, never shown as an error or an empty version
    from importlib import metadata

    real = metadata.version

    def version(name):
        if name == "openpyxl":
            raise metadata.PackageNotFoundError(name)
        return real(name)

    monkeypatch.setattr(metadata, "version", version)
    assert [n for n, _ in about.components()] == ["Python", "Qt (PySide6, LGPL)", "numpy", "scipy", "matplotlib"]
    assert "openpyxl" not in about.about_html()


def test_the_about_text_needs_no_numpy_scipy_or_engine():
    """The versions come from the package metadata: opening Hakkında on the start screen imports nothing heavy."""
    code = ("import sys; from doe_gui import about; about.about_html(); "
            "print(sorted(m for m in ('numpy', 'scipy', 'matplotlib', 'openpyxl', 'doe', 'doe_gui.engine')"
            " if m in sys.modules))")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120, cwd=ROOT)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip().splitlines()[-1] == "[]"


def test_the_start_page_carries_no_credits(win, app):
    """The author, the e-mail and the links live in Hakkında only (they used to be a line on the start page)."""
    from doe_gui.start_page import StartPage

    sp = win.page(StartPage)
    assert not hasattr(sp, "credits")
    needles = [AUTHOR, "Tekmanlı", about.ABOUT["email"], "Geliştiren", "href="] + [u.split("//")[-1] for u in LINKS]
    for lab in sp.findChildren(QLabel):
        assert not lab.openExternalLinks(), lab.objectName()
        for needle in needles:
            assert needle not in lab.text(), (needle, lab.text()[:60])
    assert not hasattr(about, "credits_html") and not hasattr(about, "links_html")


def test_report_carries_the_credit_line():
    p = engine.example_project()
    html, _ = report.build_report(p, None, None)
    assert about.credit_line() in html and about.ABOUT["repo"] in html
    assert report.page_credit() == about.credit_line()


def test_metadata_files_agree():
    lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert lic.startswith("MIT License") and f"Copyright (c) 2026 {AUTHOR}" in lic
    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert f'version: "{__version__}"' in cff and 'family-names: "Tekmanlı"' in cff and "license: MIT" in cff
    py = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{__version__}"' in py and AUTHOR in py and 'license = "MIT"' in py and 'license-files = ["LICENSE"]' in py
    iss = (ROOT / "packaging" / "installer.iss").read_bytes()
    assert iss.startswith(b"\xef\xbb\xbf")             # ISCC reads a script without a BOM as ANSI
    iss = iss.decode("utf-8-sig")
    assert f"AppPublisher={AUTHOR}" in iss and "LicenseFile=" in iss


def test_legacy_settings_migrate_once(tmp_path):
    """The ini written under the pre-rename app id is copied once to the new location, never overwritten."""
    from doe_gui import LEGACY_APP_ID, resources

    legacy = tmp_path / LEGACY_APP_ID / "old.ini"
    legacy.parent.mkdir()
    legacy.write_text("[General]\ntheme=dark\nlanguage=de\n", encoding="utf-8")
    new = tmp_path / "Doemetry" / "Doemetry.ini"
    assert resources.migrate_legacy_settings(new, legacy) is True
    st = QSettings(str(new), QSettings.IniFormat)
    assert st.value("theme") == "dark" and st.value("language") == "de"
    new.write_text("[General]\ntheme=light\n", encoding="utf-8")
    assert resources.migrate_legacy_settings(new, legacy) is False
    assert QSettings(str(new), QSettings.IniFormat).value("theme") == "light"
    assert resources.migrate_legacy_settings(tmp_path / "x" / "n.ini", tmp_path / "missing.ini") is False


def test_app_settings_runs_the_legacy_migration(tmp_path, monkeypatch):
    """app_settings() (used by MainWindow, i18n and the theme lookup) migrates before opening the ini."""
    from doe_gui import LEGACY_APP_ID, resources

    legacy = tmp_path / "legacy.ini"
    legacy.write_text("[General]\ntheme=dark\n", encoding="utf-8")
    new = tmp_path / "new" / "new.ini"
    monkeypatch.setattr(resources, "_settings_file", lambda app_id: legacy if app_id == LEGACY_APP_ID else new)

    assert resources.app_settings() is not None
    assert new.is_file()
    assert QSettings(str(new), QSettings.IniFormat).value("theme") == "dark"
