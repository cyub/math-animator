"""title.py — 顶部标题卡。

开场用一个标题 + 副标题 / 主公式 FadeIn 出现，phase 结束时可淡出。
"""
from __future__ import annotations

from manim import Text, VGroup, UP, MathTex

from common.theme import Theme


class TitleCard(VGroup):
    def __init__(self, title: str, subtitle: str | None = None,
                 theme: type[Theme] | None = None, **kwargs):
        self.theme = theme or Theme
        self.title_text = Text(title, font=self.theme.TEXT_FONT, font_size=44,
                               color=self.theme.FG, weight="BOLD")
        children = [self.title_text]
        if subtitle:
            self.subtitle_text = Text(subtitle, font=self.theme.TEXT_FONT,
                                      font_size=22, color=self.theme.MUTED)
            children.append(self.subtitle_text)
        else:
            self.subtitle_text = None
        super().__init__(*children, **kwargs)
        self.arrange(UP, buff=0.2).to_edge(UP, buff=0.5)
