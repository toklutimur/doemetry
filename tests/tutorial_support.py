# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""A tutorial (``tutorials/<nn>_<key>/``) as a GUI project, the way a user enters it: factors and
constraints from ``design.json``, responses (and derived formulas) from ``fit.json``, the measured
rows from ``data.csv`` and the goals from ``optimize.json``. The fit settings are left at the
project's defaults on purpose: a test reads what a new project does without touching a control."""

from __future__ import annotations

import csv
import json
from pathlib import Path

TUTORIALS = Path(__file__).resolve().parent.parent / "tutorials"

UNITS = {"CuttingSpeed": "m/dk", "Feed": "mm/dev", "DepthOfCut": "mm", "Ra": "µm", "RemovalRate": "cm3/dk",
         "Sugar": "g", "OvenTemp": "C", "BakeTime": "min", "Diameter": "cm"}


def _json(key: str, name: str) -> dict:
    return json.loads((TUTORIALS / key / name).read_text(encoding="utf-8"))


def tutorial_project(key: str):
    """A new ``Project`` holding tutorial ``key`` with its data; fit settings untouched."""
    from doe_gui.project import Project

    dcfg, fcfg, ocfg = _json(key, "design.json"), _json(key, "fit.json"), _json(key, "optimize.json")
    p = Project()
    p.name = key
    for f in dcfg["factors"]:
        if f.get("kind") == "categorical":
            p.factors.append({"name": f["name"], "unit": "", "kind": "categorical", "levels": list(f["levels"])})
        else:
            p.factors.append({"name": f["name"], "unit": UNITS.get(f["name"], ""), "kind": "continuous",
                              "low": float(f["low"]), "high": float(f["high"])})
    derived = fcfg.get("derived") or {}
    for r in fcfg["responses"]:
        d = {"name": r, "unit": UNITS.get(r, "")}
        if r in derived:
            d.update(formula=derived[r], derived=True)
        p.responses.append(d)
    p.constraints = [dict(c) for c in dcfg["design"].get("constraints", [])]
    qual = {f["name"] for f in p.factors if f["kind"] == "categorical"}
    with open(TUTORIALS / key / "data.csv", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out = {"run_order": int(row["run_order"]), "std_order": int(row["std_order"]),
                   "run_type": row.get("run_type", ""), "exp_name": f"N{row['std_order']}", "include": True}
            for f in p.factors:
                out[f["name"]] = row[f["name"]] if f["name"] in qual else float(row[f["name"]])
            for r in fcfg["responses"]:
                out[r] = float(row[r]) if row.get(r) not in (None, "") else None
            p.worksheet.append(out)
    p.recompute_derived()
    for name, g in ocfg["goals"].items():
        p.goals[name] = {"goal": g["goal"], "low": g.get("low"), "target": g.get("target"), "high": g.get("high"),
                         "weight": g.get("weight", 1), "critical": bool(g.get("critical"))}
    p.optimizer.update(scheme=ocfg.get("scheme", "distance"), bounds=ocfg.get("bounds", "clip"))
    return p


def window(tmp_path, name: str = "", theme_name: str | None = None):
    """A shown 1400x900 main window with its own settings file (and theme, when given)."""
    from PySide6.QtCore import QSettings

    from doe_gui.mainwindow import MainWindow

    settings = QSettings(str(tmp_path / f"s{name}.ini"), QSettings.IniFormat)
    if theme_name:
        settings.setValue("theme", theme_name)
    w = MainWindow(settings=settings, interactive=False)
    w.resize(1400, 900)
    w.show()
    return w


def settle(app, n: int = 6) -> None:
    for _ in range(n):
        app.processEvents()


def fit_and_optimize(win, app):
    """Click 'Modeli uydur' on Analiz, then 'Optimize et' on Optimizasyon, as a user does; returns the
    two pages."""
    from doe_gui.mainwindow import ANALYSIS, OPTIMIZE
    from doe_gui.pages.analysis_page import AnalysisPage
    from doe_gui.pages.optimize_page import OptimizePage

    win.go_to(ANALYSIS)
    ap = win.page(AnalysisPage)
    settle(app)
    ap.fit_btn.click()
    assert win.tasks.wait(300) and win.fits, win.messages
    ap.wait_charts()
    win.go_to(OPTIMIZE)
    op = win.page(OptimizePage)
    settle(app)
    op.opt_btn.click()
    assert win.tasks.wait(300) and win.opt_result, win.messages
    op.wait_charts()
    ap.wait_charts()
    settle(app)
    return ap, op
