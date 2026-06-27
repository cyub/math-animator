"""panel.py — 数据统计面板。

右侧一栏, 每行一个 label + 实时变化的 DecimalNumber。
DecimalNumber 通过 always_redraw 直接读取外部提供的 value 函数,
不需要中间 ValueTracker, 避免 updater 链路死循环。

label 可以是普通文本 (Text 渲染) 或 LaTeX (MathTex 渲染, 用于带下标/求和符的数学符号)。
通过 item 的第 6 个元素 label_is_tex=True 切换。

用法:
    panel = StatPanel([
        ("slope", "斜率 β₁", theme.ACCENT, 3, lambda: slope_t.get_value()),
        ("grad",  r"\nabla f(x_t)", theme.PRIMARY, 3, lambda: df(x), label_is_tex=True),
    ])
"""
from __future__ import annotations

from typing import Callable, Iterable

from manim import (
    VGroup, Text, MathTex, DecimalNumber, always_redraw,
    DOWN, LEFT, SurroundingRectangle, ManimColor,
)

from common.theme import Theme


class StatPanel(VGroup):
    """每个 item 是 (key, label, color, decimals, value_fn[, label_is_tex])。"""

    def __init__(
        self,
        items: Iterable[tuple],
        theme: type[Theme] | None = None,
        **kwargs,
    ):
        self.theme = theme or Theme
        rows = VGroup()

        for item in items:
            key, label, color, decimals, value_fn = item[:5]
            is_tex = item[5] if len(item) > 5 else False

            if is_tex:
                label_text = MathTex(label, color=self.theme.MUTED, font_size=28)
            else:
                label_text = Text(label, font=self.theme.TEXT_FONT, font_size=18,
                                  color=self.theme.MUTED)

            # DecimalNumber 直接 always_redraw 读取 value_fn(), 不经中间 tracker
            num = always_redraw(
                lambda t=label_text, c=color, d=decimals, fn=value_fn: DecimalNumber(
                    fn(),
                    num_decimal_places=d,
                    color=c or self.theme.FG,
                ).scale(0.7).next_to(t, DOWN, buff=0.1, aligned_edge=LEFT)
            )
            row = VGroup(label_text, num).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            rows.add(row)

        rows.arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        bg = SurroundingRectangle(rows, color=self.theme.MUTED, buff=0.3, stroke_width=1)
        super().__init__(bg, rows, **kwargs)
