"""迷路を生成し、入口から出口までの最短経路を求めるパッケージ。"""

from mazegen.generator import MazeGenerator
from mazegen.solver import solve
from mazegen.maze import Maze

__all__ = ["MazeGenerator", "solve", "Maze"]

__version__ = "1.0.0"
