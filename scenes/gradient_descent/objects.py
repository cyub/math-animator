"""scenes/gradient_descent/objects.py — GD demo 专用 mobject 工厂。

复用 common/axes 与主题。新增:
  - LossCurve: 抛物线曲线本身
  - BallTracker: 始终停在 (x_t, f(x_t)) 的球 (always_redraw 跟随 x_t)
  - TangentLine: 当前点的切线 (always_redraw 跟随 x_t)
  - Trajectory: 历史轨迹折线 (随每步迭代 append)
"""
from __future__ import annotations

from typing import Callable

from manim import (
    VGroup, Dot, Line, always_redraw, Axes, ParametricFunction,
    DOWN, RIGHT,
)

from common.theme import Theme


def make_loss_curve(
    f: Callable[[float], float],
    axes: Axes,
    x_min: float,
    x_max: float,
    theme: type[Theme] | None = None,
) -> ParametricFunction:
    """目标函数曲线 f(x) 在 [x_min, x_max] 上的可视化。"""
    t = theme or Theme
    return ParametricFunction(
        lambda u: axes.c2p(u, f(u)),
        t_range=[x_min, x_max, 0.01],
        color=t.PRIMARY,
        stroke_width=4,
    )


def make_ball(
    x_tracker,
    f: Callable[[float], float],
    axes: Axes,
    theme: type[Theme] | None = None,
):
    """当前点的小球, 实时跟随 x_tracker。"""
    t = theme or Theme
    return always_redraw(
        lambda: Dot(
            axes.c2p(x_tracker.get_value(), f(x_tracker.get_value())),
            radius=0.12, color=t.ACCENT,
        )
    )


def make_tangent_line(
    x_tracker,
    f: Callable[[float], float],
    df: Callable[[float], float],
    axes: Axes,
    x_min: float,
    x_max: float,
    theme: type[Theme] | None = None,
):
    """当前点的切线, 斜率 = df(x_t), 实时跟随 x_tracker。"""
    t = theme or Theme
    return always_redraw(
        lambda: _tangent_at(x_tracker.get_value(), f, df, axes, x_min, x_max, t.WARNING)
    )


def _tangent_at(x0, f, df, axes, x_min, x_max, color):
    """画过 (x0, f(x0)) 斜率为 df(x0) 的切线段。"""
    slope = df(x0)
    y0 = f(x0)
    # 让切线横跨整个 axes x 范围, 但裁剪到可见区域
    x1, x2 = x_min, x_max
    y1 = y0 + slope * (x1 - x0)
    y2 = y0 + slope * (x2 - x0)
    return Line(
        axes.c2p(x1, y1), axes.c2p(x2, y2),
        color=color, stroke_width=2.5,
    )


def make_trajectory_segment(
    points: list[tuple[float, float]],
    axes: Axes,
    theme: type[Theme] | None = None,
) -> VGroup:
    """历史轨迹: 用折线连接每一步的 (x, f(x))。"""
    t = theme or Theme
    if len(points) < 2:
        return VGroup()
    segs = VGroup()
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        segs.add(Line(
            axes.c2p(x1, y1), axes.c2p(x2, y2),
            color=t.SUCCESS, stroke_width=2,
        ))
    return segs
