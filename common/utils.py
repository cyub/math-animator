"""utils.py — 杂项工具。

- ease 函数 (Manim 已有 rate_func，这里只补几个常用的)
- 数据加载: 从 config.yaml 读取点集 / 字幕 / 主题
- 数值与坐标的换算助手
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_config(yaml_path: str | Path) -> dict[str, Any]:
    """读取 demo 的 config.yaml。"""
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def points_from_config(cfg: dict) -> list[tuple[float, float]]:
    """从 config 取 points 列表，每项是 [x, y]。"""
    pts = cfg.get("points") or []
    return [(float(p[0]), float(p[1])) for p in pts]


def subtitles_from_config(cfg: dict) -> list[tuple[str, str]]:
    """从 config 取字幕脚本，每项 (zh, en)。"""
    subs = cfg.get("subtitles") or []
    out = []
    for s in subs:
        if isinstance(s, dict):
            out.append((s.get("zh", ""), s.get("en", "")))
        elif isinstance(s, (list, tuple)) and len(s) >= 2:
            out.append((str(s[0]), str(s[1])))
        else:
            out.append((str(s), ""))
    return out


def ease_out_cubic(t: float) -> float:
    return 1 - (1 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
