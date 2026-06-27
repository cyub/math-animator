"""render.py — demo 渲染入口。

用法:
    python render.py ols                  # 渲染 OLS demo (默认 1080p mp4)
    python render.py ols -q m             # 720p
    python render.py gd --format gif      # 梯度下降，输出 gif
    python render.py --list               # 列出所有可用 demo

实际调用 manim CLI。需要在项目根目录运行，以便 Python 能 import common/ 与 math_core/。
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

DEMOS: dict[str, tuple[str, str, str]] = {
    "ols": (
        "scenes/ols/scene.py",
        "OLSAnimation",
        "最小二乘法: 旋转直线使残差平方和最小",
    ),
    "gd": (
        "scenes/gradient_descent/scene.py",
        "GDAnimation",
        "梯度下降: 沿负梯度方向迭代逼近极小值",
    ),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Math Animation Framework 渲染入口")
    parser.add_argument("demo", nargs="?", choices=list(DEMOS) + [None],
                        help="要渲染的 demo 名称")
    parser.add_argument("-q", "--quality", default="h",
                        choices=["l", "m", "h", "k"],
                        help="渲染质量: l=480p m=720p h=1080p k=4k (默认 h)")
    parser.add_argument("--format", default="mp4",
                        choices=["mp4", "gif", "webm", "png"],
                        help="输出格式 (默认 mp4)")
    parser.add_argument("--preview", "-p", action="store_true",
                        help="渲染完后自动播放")
    parser.add_argument("--list", action="store_true",
                        help="列出所有可用 demo")
    parser.add_argument("--section", default=None,
                        help="只渲染指定 section (例如 intro/points/optimize)")
    args = parser.parse_args()

    if args.list or args.demo is None:
        print("可用 demo:")
        for name, (_, _, desc) in DEMOS.items():
            print(f"  {name:6s}  {desc}")
        if args.demo is None and not args.list:
            parser.print_help()
        return 0

    scene_file, scene_cls, _ = DEMOS[args.demo]
    project_root = Path(__file__).resolve().parent
    scene_path = project_root / scene_file

    if not scene_path.exists():
        print(f"错误: 找不到场景文件 {scene_path}", file=sys.stderr)
        return 1

    cmd = [
        "manim", "render",
        str(scene_path), scene_cls,
        f"-q{args.quality}",
        f"--format={args.format}",
    ]
    if args.preview:
        cmd.append("-p")
    if args.section:
        cmd += ["--from_animation", args.section, "--to_animation", args.section]

    print(f"$ {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, cwd=project_root, check=True).returncode
    except FileNotFoundError:
        print("错误: 找不到 manim 命令。请先 pip install -r requirements.txt。",
              file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as e:
        return e.returncode


if __name__ == "__main__":
    sys.exit(main())
