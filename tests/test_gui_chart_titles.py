# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""A chart title's statistic suffix is never shortened (2.2.0 review: the observed-predicted card on the
Analysis grid at 1400x900 read 'Observed vs predicted: R……= 0.998, N = 17)', the R2 cut in the middle)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")
pytest.importorskip("matplotlib")

from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from doe_gui import charts, engine  # noqa: E402
from doe_gui.app import make_app  # noqa: E402

LABEL = "Rise height of the sponge layer (mm)"   # long enough that every width below shortens the title


@pytest.fixture(scope="module")
def fr():
    make_app()
    return engine.fit_all(engine.example_project())["Yield"]


def _draw(fr, width: float) -> tuple[Figure, str]:
    fig = Figure(figsize=(width, 3.4), dpi=100, layout="constrained")
    FigureCanvasAgg(fig)
    charts.observed_vs_predicted(fig, fr, LABEL)
    fig.canvas.draw()
    return fig, fig.axes[0].get_title()


# 4.95 in = the 495 px card of the 1400x900 Analysis grid, 6.79 in = the 679 px card at 1024x700
@pytest.mark.parametrize("width", [3.0, 4.0, 4.95, 6.79])
def test_observed_predicted_title_keeps_the_whole_statistic(fr, width):
    s = fr.model.summary
    stat = f"  (R2 = {s['R2']:.3f}, N = {s['n']})"
    fig, title = _draw(fr, width)
    assert title.endswith(stat), title
    assert title.startswith(charts.tr("Gözlenen - tahmin: {}")[:3]), title   # the chart name's start stays
    lead = title[:-len(stat)]
    assert "…" not in stat and lead.count("…") <= 1, title   # one cut, in the lead only
    box = fig.axes[0].title.get_window_extent()
    # inside the figure, and within the 0.8 x width budget the title is centred in (over the axes)
    assert box.width <= 0.8 * fig.bbox.width and box.x0 >= fig.bbox.x0 and box.x1 <= fig.bbox.x1, (title, box)


def test_observed_predicted_title_is_whole_when_it_fits(fr):
    s = fr.model.summary
    full = charts.tr("Gözlenen - tahmin: {}").format(LABEL) + f"  (R2 = {s['R2']:.3f}, N = {s['n']})"
    assert _draw(fr, 12.0)[1] == full
