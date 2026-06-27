"""scenes/gradient_descent/scene.py — 梯度下降动画。

7 个 phase:
  1. intro     标题 + 公式
  2. curve     抛物线
  3. start     起始点小球
  4. tangent   当前点切线 (梯度方向)
  5. step      一步迭代: 小球沿负梯度走到新位置
  6. converge  多步迭代 + 历史轨迹
  7. summary   收敛标记

复用 common/ 的 Axes / TitleCard / FormulaBoard / Subtitle / StatPanel。
通过本 demo 验证: 框架对 OLS 之外的算法同样适用。
"""
from __future__ import annotations

import sys
from pathlib import Path

# manim 加载场景文件时不会把项目根加入 sys.path, 这里手动加
_PROJECT_ROOT = str(Path(__file__).resolve().parents[2])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from manim import (
    Scene, ValueTracker, FadeIn, Write, Create,
    LaggedStartMap, smooth, DOWN, RIGHT, UP, Line, Dot,
)

from common.theme import Theme
from common.title import TitleCard
from common.formula import FormulaBoard
from common.subtitle import Subtitle
from common.axes import make_axes
from common.panel import StatPanel
from common.utils import load_config, subtitles_from_config

from math_core.gradient_descent import gradient_descent, default_parabola

from scenes.gradient_descent.objects import (
    make_loss_curve, make_ball, make_tangent_line, make_trajectory_segment,
)


CONFIG_PATH = Path(__file__).parent / "config.yaml"


class GDAnimation(Scene):
    def construct(self):
        cfg = load_config(CONFIG_PATH)
        self.theme = Theme
        self.subs = subtitles_from_config(cfg)

        # 目标函数 + 梯度
        self.f, self.df = default_parabola()

        opt = cfg["optimizer"]
        self.start_x = float(opt["start_x"])
        self.lr = float(opt["learning_rate"])
        self.steps = int(opt["steps"])
        # 预计算整条轨迹, phase 5/6 用
        self.trajectory_x = gradient_descent(self.df, self.start_x, self.lr, self.steps)

        # 当前 x 位置 tracker
        self.x_t = ValueTracker(self.start_x)
        self.formulas = cfg["formulas"]

        self._build_persistent_ui(cfg)

        self.next_section("intro");    self.phase_intro()
        self.next_section("curve");    self.phase_curve()
        self.next_section("start");    self.phase_start()
        self.next_section("tangent");  self.phase_tangent()
        self.next_section("step");     self.phase_step()
        self.next_section("converge"); self.phase_converge()
        self.next_section("summary");  self.phase_summary()

    # ── UI 构建 ──────────────────────────────────────────────────
    def _build_persistent_ui(self, cfg):
        self.title = TitleCard(cfg["title"], cfg.get("subtitle"), theme=self.theme)
        self.formula = FormulaBoard(self.formulas["intro"], theme=self.theme)
        self.formula.current.next_to(self.title, DOWN, buff=0.25)

        ax_cfg = cfg["axes"]
        self.axes = make_axes(
            x_range=tuple(ax_cfg["x_range"]),
            y_range=tuple(ax_cfg["y_range"]),
            x_length=8.0, y_length=4.8,
            theme=self.theme,
        )
        # 上移避开底部字幕
        self.axes.shift(UP * 0.5)
        self.x_min = float(ax_cfg["x_range"][0])
        self.x_max = float(ax_cfg["x_range"][1])

        self.curve = make_loss_curve(self.f, self.axes, self.x_min, self.x_max, theme=self.theme)
        self.ball = make_ball(self.x_t, self.f, self.axes, theme=self.theme)
        self.tangent = make_tangent_line(
            self.x_t, self.f, self.df, self.axes,
            self.x_min, self.x_max, theme=self.theme,
        )

        self.panel = StatPanel(
            items=[
                ("x", r"x_t", self.theme.ACCENT, 3,
                 lambda: self.x_t.get_value(), True),
                ("fx", r"f(x_t)", self.theme.WARNING, 3,
                 lambda: self.f(self.x_t.get_value()), True),
                ("grad", r"\nabla f(x_t)", self.theme.PRIMARY, 3,
                 lambda: self.df(self.x_t.get_value()), True),
            ],
            theme=self.theme,
        )
        self.panel.to_edge(RIGHT, buff=0.6).shift(DOWN * 0.2)

        self.subtitle = Subtitle(*self.subs[0], theme=self.theme)
        self.trajectory_group = None  # 在 phase_converge 中累积

    # ── 各 phase ────────────────────────────────────────────────
    def _switch_sub(self, idx: int):
        zh, en = self.subs[idx]
        return self.subtitle.update_text(zh, en)

    def phase_intro(self):
        self.play(FadeIn(self.title), Write(self.formula.current))
        self.play(FadeIn(self.subtitle))
        self.wait(1.0)

    def phase_curve(self):
        self.play(*self._switch_sub(1))
        self.play(self.formula.transform_to(self.formulas['curve']))
        self.play(Create(self.axes))
        self.play(Create(self.curve))
        self.wait(0.8)

    def phase_start(self):
        self.play(*self._switch_sub(2))
        self.play(FadeIn(self.ball), FadeIn(self.panel))
        self.wait(0.8)

    def phase_tangent(self):
        self.play(*self._switch_sub(3))
        self.play(self.formula.transform_to(self.formulas['tangent']))
        self.play(FadeIn(self.tangent))
        self.wait(1.0)

    def phase_step(self):
        """单步迭代: 小球沿负梯度方向走到下一步。"""
        self.play(*self._switch_sub(4))
        self.play(self.formula.transform_to(self.formulas['step']))
        next_x = self.trajectory_x[1]
        # 球 / 切线 / 面板 都会自动跟上
        self.play(self.x_t.animate.set_value(next_x), run_time=1.5, rate_func=smooth)
        self.wait(0.5)

    def phase_converge(self):
        """剩余多步迭代 + 历史轨迹折线。"""
        self.play(*self._switch_sub(5))

        # 轨迹点 (含起始点) 列表
        traj_pts = [(self.trajectory_x[0], self.f(self.trajectory_x[0]))]
        # 先把 step 阶段已经走过的第一段加入轨迹
        traj_pts.append((self.trajectory_x[1], self.f(self.trajectory_x[1])))

        # 从第 2 步开始迭代
        for i in range(2, len(self.trajectory_x)):
            target_x = self.trajectory_x[i]
            # 把上一段轨迹画出来
            seg = make_trajectory_segment(traj_pts[-2:], self.axes, theme=self.theme)
            self.add(seg)
            self.play(self.x_t.animate.set_value(target_x), run_time=0.35, rate_func=smooth)
            traj_pts.append((target_x, self.f(target_x)))

        # 把最后一段也补上
        seg = make_trajectory_segment(traj_pts[-2:], self.axes, theme=self.theme)
        self.add(seg)
        self.wait(0.5)

    def phase_summary(self):
        self.play(*self._switch_sub(6))
        self.play(self.formula.transform_to(
            self.formulas['converge'], color=self.theme.SUCCESS,
        ))
        # 把 always_redraw 的球换成静止的绿色球
        self.remove(self.ball)
        final_x = self.trajectory_x[-1]
        final_ball = Dot(
            self.axes.c2p(final_x, self.f(final_x)),
            radius=0.13, color=self.theme.SUCCESS,
        )
        self.play(FadeIn(final_ball))
        self.wait(2.0)
