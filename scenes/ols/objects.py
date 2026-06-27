"""scenes/ols/objects.py — OLS 专用 mobject 工厂。

 RegressionLine / Residuals / ResidualSquares 都通过 `always_redraw`
 绑定到 (slope_tracker, intercept_tracker)，这样 Scene 里只要
 `self.play(slope.animate.set_value(...))` 就能让直线 + 残差 + 正方形
 + RSS 数字一起连续更新，不需要手动写 120 帧循环。
"""
from __future__ import annotations

from typing import Iterable

from manim import (
    VGroup, Line, DashedLine, Polygon, Dot, always_redraw, Axes,
)

from common.theme import Theme


def _fit_y(slope_tracker, intercept_tracker, x: float) -> float:
    return slope_tracker.get_value() * x + intercept_tracker.get_value()


def make_regression_line(
    slope_tracker,
    intercept_tracker,
    axes: Axes,
    x_min: float,
    x_max: float,
    theme: type[Theme] | None = None,
):
    """随 slope/intercept tracker 实时更新的拟合直线。"""
    t = theme or Theme
    return always_redraw(
        lambda: Line(
            axes.c2p(x_min, _fit_y(slope_tracker, intercept_tracker, x_min)),
            axes.c2p(x_max, _fit_y(slope_tracker, intercept_tracker, x_max)),
            color=t.ACCENT,
            stroke_width=5,
        )
    )


def make_data_points(points: Iterable[tuple[float, float]], axes: Axes,
                     theme: type[Theme] | None = None) -> VGroup:
    """静态数据点 VGroup（不随 tracker 变化）。"""
    t = theme or Theme
    return VGroup(*[
        Dot(axes.c2p(x, y), radius=0.08, color=t.FG)
        for x, y in points
    ])


def make_residuals(
    points: Iterable[tuple[float, float]],
    slope_tracker,
    intercept_tracker,
    axes: Axes,
    theme: type[Theme] | None = None,
):
    """残差虚线: 每个数据点到拟合线的垂直连线。

    每条虚线单独 always_redraw, 避免外层 VGroup.become 传播不稳定。
    """
    t = theme or Theme
    pts = list(points)

    def make_one(px, py):
        return always_redraw(
            lambda: DashedLine(
                axes.c2p(px, py),
                axes.c2p(px, _fit_y(slope_tracker, intercept_tracker, px)),
                color=t.PRIMARY, stroke_width=2, dash_length=0.12,
            )
        )

    return VGroup(*[make_one(x, y) for x, y in pts])


def make_residual_squares(
    points: Iterable[tuple[float, float]],
    slope_tracker,
    intercept_tracker,
    axes: Axes,
    theme: type[Theme] | None = None,
    aspect: float = 1.0,
):
    """残差正方形: 屏幕上的视觉正方形, 边长 = |y - ŷ|。

    由于 axes 的 x/y 单位像素长度通常不同 (例如 x_length=8 覆盖 10 个单位,
    y_length=4.8 覆盖 10 个单位, x 像素是 y 的 5/3 倍), 直接用
    math 坐标的 side 当 x 方向边长会得到扁长方形。
    aspect = y_unit_px / x_unit_px, x 方向边长 = side * aspect, 这样屏幕上宽=高。

    每个正方形单独 always_redraw, 避免外层 VGroup.become 传播不稳定
    (VGroup.become 对 Polygon 子对象的状态同步不可靠, 会导致直线旋转时
    正方形不更新)。
    """
    t = theme or Theme
    pts = list(points)

    def make_one(px, py):
        def build():
            y_fit = _fit_y(slope_tracker, intercept_tracker, px)
            r = py - y_fit
            side = abs(r)
            y_low = min(py, y_fit)
            y_high = max(py, y_fit)
            x_side = side * aspect   # 屏幕上等宽
            corners = [
                axes.c2p(px, y_low),
                axes.c2p(px + x_side, y_low),
                axes.c2p(px + x_side, y_high),
                axes.c2p(px, y_high),
            ]
            return Polygon(
                *corners,
                fill_color=t.PRIMARY,
                fill_opacity=0.25,
                stroke_color=t.PRIMARY,
                stroke_width=1,
                stroke_opacity=0.65,
            )
        return always_redraw(build)

    return VGroup(*[make_one(x, y) for x, y in pts])
