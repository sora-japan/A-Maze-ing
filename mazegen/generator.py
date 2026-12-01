"""迷路を生成する MazeGenerator クラス。"""

import random
from dataclasses import dataclass

from mazegen.maze import Maze
from mazegen.pattern import can_place_pattern, pattern_cells

DIRECTIONS = ["N", "E", "S", "W"]


@dataclass
class MazeGenerator:
    """設定にもとづいて迷路を生成するクラス。

    現在は PERFECT=True の完全迷路（入口から出口への道が1本だけの迷路）
    のみに対応している。perfect は受け取るが、まだ使っていない。

    Attributes:
        width: 横方向（x）のマスの数。
        height: 縦方向（y）のマスの数。
        entry: 入口の座標 (x, y)。迷路づくりの開始位置にも使う。
        exit: 出口の座標 (x, y)。
        perfect: 完全迷路を作るなら True。
        seed: 乱数の seed。同じ値なら毎回同じ迷路になる。
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    perfect: bool
    seed: int

    def generate(self) -> Maze:
        """DFS（深さ優先探索）で完全迷路を生成する。

        すべての壁が閉じた盤面から始め、entry のマスから
        まだ訪問していない隣のマスへランダムに進みながら壁を消していく。
        進める隣がなくなったら1つ前のマスに戻り、
        すべてのマスを訪問するまで繰り返す。
        再帰ではなく、スタックとループで実装している。

        盤面に「42」パターンを置ける大きさなら、DFS を始める前に
        パターンのマスを訪問済みとして扱い、壁が閉じたまま残るようにする。
        置けない大きさなら、パターンは省略し、pattern_cells は空のままにする。

        Returns:
            生成した迷路。

        Raises:
            ValueError: entry か exit が迷路の範囲外の場合、
                entry と exit が同じ場合、または
                entry か exit が「42」パターンのマスと重なっている場合。
        """
        maze = Maze(self.width, self.height)
        start = self.entry
        goal = self.exit
        if maze.range_judge(start) is False:
            raise ValueError(f"入口の位置が範囲外です: {start}")
        if maze.range_judge(goal) is False:
            raise ValueError(f"出口の位置が範囲外です: {goal}")
        if start == goal:
            raise ValueError(f"入口と出口の位置が同じです: {start}")
        visited = set()  # これまでに一度でも通ったマス全部
        if can_place_pattern(self.width, self.height) is True:
            cell_42 = pattern_cells(self.width, self.height)
            visited |= cell_42
            maze.pattern_cells = cell_42
            if start in cell_42:
                raise ValueError(
                    f"入口が「42」のマスと重なっています: {start}"
                )
            elif goal in cell_42:
                raise ValueError(f"出口が「42」のマスと重なっています: {goal}")
        stack = []  # スタートから今いるマスまでの道標
        stack.append(start)
        visited.add(start)
        rng = random.Random(self.seed)
        while stack:
            coordinates = stack[-1]
            direction_coordinates = []
            for direction in DIRECTIONS:
                neighbor = maze.neighbor(coordinates, direction)
                range_judge = maze.range_judge(neighbor)
                if neighbor in visited or range_judge is False:
                    continue
                direction_coordinates.append((direction, neighbor))
            if not direction_coordinates:
                coordinates = stack.pop()
                continue
            choice_direction, choice_coordinates = rng.choice(
                direction_coordinates
            )
            maze.remove_wall(coordinates, choice_direction)
            stack.append(choice_coordinates)
            visited.add(choice_coordinates)
        return maze


if __name__ == "__main__":
    width = 20
    height = 15
    entry = (0, 0)
    seed = 42
    exit = (2, 2)
    perfect = True
    maze_generate = MazeGenerator(width, height, entry, exit, perfect, seed)
    result = maze_generate.generate()
    print(result)
