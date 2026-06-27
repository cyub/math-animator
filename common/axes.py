"""axes.py — 坐标系工厂。

封装 Manim 的 Axes，给出 3b1b 风格的默认配置（细轴线、淡网格、暗背景）。
demo 只需调用 `make_axes(x_range, y_range)` 即可，不必每次都写一长串参数。
"""
from __future__ import annotations

from manim import Axes, ManimColor

from common.theme import Theme


def make_axes(
    x_range: tuple[float, float, float | None] = (0, 10, 1),
    y_range: tuple[float, float, float | None] = (0, 10, 1),
    x_length: float = 7.0,
    y_length: float = 5.0,
    theme: type[Theme] | None = None,
    include_labels: bool = True,
    include_ticks: bool = True,
) -> Axes:
    t = theme or Theme
    axes = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        axis_config={
            "color": t.AXIS,
            "stroke_width": 2,
            "include_ticks": include_ticks,
        },
        x_axis_config={"include_numbers": include_labels},
        y_axis_config={"include_numbers": include_labels},
        tips=False,
    )
    return axes
