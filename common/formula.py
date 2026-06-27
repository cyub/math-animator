"""formula.py — 公式板。

顶部居中显示一个 LaTeX 公式，支持 `transform_to(new_tex)` 切换公式。

用普通 `Transform` (点云变形) 而非 `TransformMatchingTex`: 后者依赖子串匹配,
连续多次切换时, self.current 内部子串结构是旧的, 匹配会失败并留下残影。
Transform 只关心 points, 每次都干净地变形到新公式。
"""
from __future__ import annotations

from manim import MathTex, Transform, UP

from common.theme import Theme


class FormulaBoard:
    """包装一个 MathTex mobject，便于在 phase 之间变换公式。"""

    def __init__(self, initial_tex: str, theme: type[Theme] | None = None):
        self.theme = theme or Theme
        self.current = MathTex(initial_tex, color=self.theme.PRIMARY, font_size=42)
        self.current.to_edge(UP, buff=0.8)

    def transform_to(self, new_tex: str, color=None):
        """返回一个动画: 把当前公式变形为 new_tex。

        调用方: `self.play(formula.transform_to("..."))`。
        Transform 原地修改 self.current 的 points, 不需手动更新引用。
        """
        target = MathTex(new_tex, color=color or self.theme.PRIMARY, font_size=42)
        target.move_to(self.current)
        return Transform(self.current, target)
