"""theme.py — 全局配色与字体主题。

3Blue1Brown 风格的深色背景 + 高饱和强调色。所有 demo 共用一份配色，
后续可在 config.yaml 里按 demo 覆盖。
"""
from __future__ import annotations

from manim import ManimColor, WHITE, BLACK, GREY, DARK_GREY, LIGHT_GREY, BLUE_D, RED_D, GREEN_D, YELLOW_D


class Theme:
    # 背景
    BG = ManimColor("#111111")
    FG = WHITE

    # 语义色
    PRIMARY = ManimColor("#0984e3")   # 蓝: 残差/曲线主色
    ACCENT = ManimColor("#d63031")    # 红: 拟合线/重点
    SUCCESS = ManimColor("#00b894")   # 绿: 最优/收敛
    WARNING = ManimColor("#fdcb6e")   # 黄: 高亮警示
    MUTED = ManimColor("#636e72")     # 灰: 标签/弱化文本

    # 残差方形: 半透明填充 + 同色描边
    SQUARE_FILL = ManimColor("#0984e3", alpha=0.25)
    SQUARE_STROKE = ManimColor("#0984e3", alpha=0.65)

    # 坐标系
    AXIS = ManimColor("#b2bec3")
    GRID = ManimColor("#3d4852")

    # 字体
    TEXT_FONT = "Helvetica"
    MATH_FONT = "LaTeX Math"

    @classmethod
    def override(cls, **kwargs) -> type:
        """返回一个子类，用 kwargs 中的颜色覆盖对应字段。"""
        return type("ThemedTheme", (cls,), kwargs)


DEFAULT_THEME = Theme
