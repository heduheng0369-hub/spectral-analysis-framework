#!/usr/bin/env python
"""
光谱分析框架 - 一站式光谱数据建模分析
======================================
支持：LIBS, NIR, Raman, UV-Vis 多种光谱技术
统一预处理、PCA降维、PLS建模、自动生成8张分析图

用法:
  python run.py                          # 运行所有项目
  python run.py iron_ore                 # 运行指定项目
  python run.py coal_ash wine_alcohol    # 运行多个项目

可用项目:
  iron_ore, soil_heavy_metal, coal_ash, wine_alcohol,
  wheat_protein, soil_organic, water_cod
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from projects import _all_projects
from framework.pipeline import run_project


def main():
    if len(sys.argv) > 1:
        names = [a for a in sys.argv[1:] if a in _all_projects]
        if not names:
            print(f"可用项目: {', '.join(_all_projects.keys())}")
            sys.exit(1)
    else:
        names = list(_all_projects.keys())

    for name in names:
        cfg = _all_projects[name]
        fig_dir = cfg.fig_dir or os.path.join(
            os.path.dirname(cfg.data_path), "..", "figures"
        )
        cfg.fig_dir = fig_dir
        run_project(cfg)
        print()


if __name__ == "__main__":
    main()
