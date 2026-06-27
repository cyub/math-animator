"""subtitle.py — 中文字幕条。

底部一行中文字幕, 带半透明背景条, 避免与坐标轴标签重叠时看不清。
`update_text(zh)` 返回一个 Transform 动画切换文本。
原双语 API (zh, en) 仍保留参数签名以兼容 config, 但 en 不再显示。
"""
from __future__ import annotations

from manim import Text, VGroup, Transform, DOWN, SurroundingRectangle

from common.theme import Theme


class Subtitle(VGroup):
    def __init__(self, zh: str = "", en: str = "", theme: type[Theme] | None = None, **kwargs):
        self.theme = theme or Theme
        self.zh_text = Text(zh, font=self.theme.TEXT_FONT, font_size=32,
                            color=self.theme.FG, weight="BOLD")
        # 半透明背景条: 即使与坐标轴标签重叠也能看清字幕
        self.bg = SurroundingRectangle(
            self.zh_text, color=self.theme.BG, fill_color=self.theme.BG,
            fill_opacity=0.8, buff=0.15, stroke_width=0,
        )
        super().__init__(self.bg, self.zh_text, **kwargs)
        self.to_edge(DOWN, buff=0.4)

    def update_text(self, zh: str, en: str = ""):
        """返回动画列表: 把当前中文字幕原地变换为新文本, 背景条同步变形。"""
        new_zh = Text(zh, font=self.theme.TEXT_FONT, font_size=32,
                      color=self.theme.FG, weight="BOLD")
        new_zh.move_to(self.zh_text)
        new_bg = SurroundingRectangle(
            new_zh, color=self.theme.BG, fill_color=self.theme.BG,
            fill_opacity=0.8, buff=0.15, stroke_width=0,
        )
        new_bg.move_to(self.bg)
        return [Transform(self.zh_text, new_zh), Transform(self.bg, new_bg)]
