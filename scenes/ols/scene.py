"""scenes/ols/scene.py — 最小二乘法动画, 8 个 phase 顺序衔接。

布局:
    ┌─ Title + Formula (顶部)
    ├─ Axes + 数据点 + 拟合线 + 残差 + 正方形 (中央)
    ├─ StatPanel (右侧, 实时 β₁/β₀/RSS)
    └─ 双语字幕 (底部)

核心思路: 用 ValueTracker (slope_t, intercept_t) 驱动整条链路
    tracker → always_redraw(RegressionLine / Residuals / Squares)
            → StatPanel 内部 ValueTracker 的 updater → DecimalNumber 丝滑滚动
Scene 里只需要 `self.play(slope_t.animate.set_value(target))` 一次 play,
所有视觉元素会一起连续更新, 无需手写帧循环。
"""
from __future__ import annotations

import sys
from pathlib import Path

# manim 加载场景文件时不会把项目根加入 sys.path, 这里手动加, 让 `import common/` 能找到
_PROJECT_ROOT = str(Path(__file__).resolve().parents[2])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from manim import (
    Scene, ValueTracker, FadeIn, Write, Create, LaggedStartMap, AnimationGroup,
    smooth, Line, DOWN, UP, RIGHT,
)

from common.theme import Theme
from common.title import TitleCard
from common.formula import FormulaBoard
from common.subtitle import Subtitle
from common.axes import make_axes
from common.panel import StatPanel
from common.utils import load_config, points_from_config, subtitles_from_config

from math_core.ols import calculate_ols, residual_sum_of_squares

from scenes.ols.objects import (
    make_data_points, make_regression_line, make_residuals, make_residual_squares,
)


CONFIG_PATH = Path(__file__).parent / "config.yaml"


class OLSAnimation(Scene):
    def construct(self):
        cfg = load_config(CONFIG_PATH)
        self.theme = Theme
        self.cfg = cfg
        self.points = points_from_config(cfg)
        self.subs = subtitles_from_config(cfg)

        target_slope, target_intercept = calculate_ols(self.points)
        self.target = (target_slope, target_intercept)
        self.formulas = cfg["formulas"]

        # 驱动整条链路的两个 tracker
        self.slope_t = ValueTracker(float(cfg["initial"]["slope"]))
        self.intercept_t = ValueTracker(float(cfg["initial"]["intercept"]))

        self._build_persistent_ui(cfg)

        # 8 个 phase 顺序执行
        self.next_section("intro");     self.phase_intro()
        self.next_section("points");    self.phase_points()
        self.next_section("line");      self.phase_line()
        self.next_section("residual");  self.phase_residual()
        self.next_section("square");    self.phase_square()
        self.next_section("rss");       self.phase_rss()
        self.next_section("optimize");  self.phase_optimize()
        self.next_section("summary");   self.phase_summary()

    # ── UI 构建 ──────────────────────────────────────────────────
    def _build_persistent_ui(self, cfg):
        # 顶部: 标题 + 公式
        self.title = TitleCard(cfg["title"], cfg.get("subtitle"), theme=self.theme)
        self.formula = FormulaBoard(self.formulas["intro"], theme=self.theme)
        self.formula.current.next_to(self.title, DOWN, buff=0.25)

        # 坐标系
        ax_cfg = cfg["axes"]
        x_lo, x_hi = float(ax_cfg["x_range"][0]), float(ax_cfg["x_range"][1])
        y_lo, y_hi = float(ax_cfg["y_range"][0]), float(ax_cfg["y_range"][1])
        x_length, y_length = 8.0, 4.8
        # x/y 单位像素比: 用于让残差正方形在屏幕上等宽等高
        aspect = (y_length / (y_hi - y_lo)) / (x_length / (x_hi - x_lo))
        self.aspect = aspect

        self.axes = make_axes(
            x_range=tuple(ax_cfg["x_range"]),
            y_range=tuple(ax_cfg["y_range"]),
            x_length=x_length, y_length=y_length,
            theme=self.theme,
        )
        # 上移避开底部字幕
        self.axes.shift(UP * 0.5)
        self.x_min, self.x_max = x_lo, x_hi

        # 静态数据点
        self.dots = make_data_points(self.points, self.axes, theme=self.theme)

        # 拟合线 / 残差 / 正方形 — 全部 always_redraw, 跟随 slope_t/intercept_t
        self.reg_line = make_regression_line(
            self.slope_t, self.intercept_t, self.axes,
            self.x_min, self.x_max, theme=self.theme,
        )
        self.residuals = make_residuals(
            self.points, self.slope_t, self.intercept_t, self.axes, theme=self.theme,
        )
        self.squares = make_residual_squares(
            self.points, self.slope_t, self.intercept_t, self.axes,
            theme=self.theme, aspect=aspect,
        )

        # 右侧统计面板: DecimalNumber 直接 always_redraw 读取主 tracker
        self.panel = StatPanel(
            items=[
                ("slope", "斜率 β₁", self.theme.ACCENT, 3,
                 lambda: self.slope_t.get_value()),
                ("intercept", "截距 β₀", self.theme.PRIMARY, 3,
                 lambda: self.intercept_t.get_value()),
                ("rss", "RSS", self.theme.WARNING, 3,
                 lambda: residual_sum_of_squares(
                     self.points, self.slope_t.get_value(), self.intercept_t.get_value())),
            ],
            theme=self.theme,
        )
        self.panel.to_edge(RIGHT, buff=0.6).shift(DOWN * 0.2)

        # 字幕
        self.subtitle = Subtitle(*self.subs[0], theme=self.theme)

    # ── 各 phase ────────────────────────────────────────────────
    def _switch_sub(self, idx: int):
        zh, en = self.subs[idx]
        return self.subtitle.update_text(zh, en)

    def phase_intro(self):
        self.play(FadeIn(self.title), Write(self.formula.current))
        self.play(FadeIn(self.subtitle))
        self.wait(1.0)

    def phase_points(self):
        self.play(*self._switch_sub(1))
        self.play(Create(self.axes))
        self.play(LaggedStartMap(FadeIn, self.dots, lag_ratio=0.15))
        self.wait(0.8)

    def phase_line(self):
        self.play(*self._switch_sub(2))
        self.play(FadeIn(self.reg_line))
        self.wait(1.0)

    def phase_residual(self):
        self.play(*self._switch_sub(3))
        self.play(self.formula.transform_to(self.formulas['residual']))
        # 注意: LaggedStartMap(FadeIn, ...) 会把 always_redraw 子 mobject 替换为
        # 无 updater 的静态副本, 导致后续 slope_t/intercept_t 动画时残差不更新。
        # 改用 AnimationGroup(*[FadeIn(m) for m in group]) 保留 always_redraw updater。
        self.play(AnimationGroup(
            *[FadeIn(m) for m in self.residuals], lag_ratio=0.08,
        ))
        self.wait(1.0)

    def phase_square(self):
        self.play(*self._switch_sub(4))
        self.play(self.formula.transform_to(self.formulas['square']))
        self.play(AnimationGroup(
            *[FadeIn(m) for m in self.squares], lag_ratio=0.08,
        ))
        self.wait(1.0)

    def phase_rss(self):
        self.play(*self._switch_sub(5))
        self.play(self.formula.transform_to(self.formulas['rss']))
        self.play(FadeIn(self.panel))
        self.wait(1.2)

    def phase_optimize(self):
        self.play(*self._switch_sub(6))
        target_slope, target_intercept = self.target
        # 一句 play: 所有 always_redraw 与 panel tracker 同步更新
        self.play(
            self.slope_t.animate.set_value(target_slope),
            self.intercept_t.animate.set_value(target_intercept),
            run_time=5.0,
            rate_func=smooth,
        )
        self.wait(0.8)

    def phase_summary(self):
        self.play(*self._switch_sub(7))
        self.play(self.formula.transform_to(
            self.formulas['done'], color=self.theme.SUCCESS,
        ))
        # always_redraw 每帧重建为 ACCENT, 直接 set_color 无效 — 换成静态绿色线
        self.remove(self.reg_line)
        s, b = self.slope_t.get_value(), self.intercept_t.get_value()
        green_line = Line(
            self.axes.c2p(self.x_min, s * self.x_min + b),
            self.axes.c2p(self.x_max, s * self.x_max + b),
            color=self.theme.SUCCESS, stroke_width=6,
        )
        self.play(FadeIn(green_line))
        self.wait(2.5)
