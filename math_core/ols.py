"""ols.py — 最小二乘法解析解。

不依赖 manim，便于单独测试或换数据集。
"""
from __future__ import annotations

import numpy as np


def calculate_ols(points) -> tuple[float, float]:
    """对一组 (x, y) 点拟合 y = slope * x + intercept，返回 (slope, intercept)。

    使用解析公式:
        slope = (n·Σxy − Σx·Σy) / (n·Σx² − (Σx)²)
        intercept = (Σy − slope·Σx) / n
    """
    pts = np.asarray(points, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise ValueError(f"points 应是 (n, 2) 数组, 收到 shape={pts.shape}")
    n = pts.shape[0]
    if n < 2:
        raise ValueError("至少需要 2 个点才能拟合直线")

    x, y = pts[:, 0], pts[:, 1]
    sum_x = x.sum()
    sum_y = y.sum()
    sum_xy = (x * y).sum()
    sum_xx = (x * x).sum()
    denom = n * sum_xx - sum_x * sum_x
    if abs(denom) < 1e-12:
        raise ValueError("x 方差为 0，无法拟合")
    slope = (n * sum_xy - sum_x * sum_y) / denom
    intercept = (sum_y - slope * sum_x) / n
    return float(slope), float(intercept)


def residual_sum_of_squares(points, slope: float, intercept: float) -> float:
    """计算 RSS = Σ(y_i − ŷ_i)²。"""
    pts = np.asarray(points, dtype=float)
    y, y_hat = pts[:, 1], slope * pts[:, 0] + intercept
    return float(np.sum((y - y_hat) ** 2))
