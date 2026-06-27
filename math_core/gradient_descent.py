"""gradient_descent.py — 一维梯度下降。

不依赖 manim。GD demo 用它跑出一条轨迹，再把轨迹喂给 Manim 动画。
"""
from __future__ import annotations

from typing import Callable

import numpy as np


def gradient_descent(
    df: Callable[[float], float],
    x0: float,
    lr: float = 0.1,
    steps: int = 50,
) -> list[float]:
    """返回从 x0 开始、沿负梯度方向迭代 `steps` 步的轨迹。

    第 i 步:  x_{i+1} = x_i − lr · df(x_i)
    轨迹长度 = steps + 1 (含初始点)。
    """
    x = float(x0)
    trajectory = [x]
    for _ in range(steps):
        x = x - lr * df(x)
        trajectory.append(x)
    return trajectory


def default_parabola() -> tuple[Callable[[float], float], Callable[[float], float]]:
    """默认 demo 函数: f(x) = 0.5·(x − 3)² + 1, 在 x=3 处取最小值 1。"""
    f = lambda x: 0.5 * (x - 3) ** 2 + 1
    df = lambda x: x - 3
    return f, df
