"""迷路を生成する MazeGenerator クラス。"""

import random
from dataclasses import dataclass

from mazegen.errors import MazeGenError
from mazegen.maze import Maze
from mazegen.pattern import can_place_pattern, pattern_cells

DIRECTIONS = ["N", "E", "S", "W"]


@dataclass
class MazeGenerator:
    """設定にもとづいて迷路を生成するクラス。

    PERFECT=True なら完全迷路（入口から出口への道が1本だけの迷路）を、
    PERFECT=False なら行き止まりをなくしてループを作った迷路を生成する。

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
        """DFS（深さ優先探索）で迷路を生成する。

        すべての壁が閉じた盤面から始め、entry のマスから
        まだ訪問していない隣のマスへランダムに進みながら壁を消していく。
        進める隣がなくなったら1つ前のマスに戻り、
        すべてのマスを訪問するまで繰り返す。
        再帰ではなく、スタックとループで実装している。

        盤面に「42」パターンを置ける大きさなら、DFS を始める前に
        パターンのマスを訪問済みとして扱い、壁が閉じたまま残るようにする。
        置けない大きさなら、パターンは省略し、pattern_cells は空のままにする。

        perfect が False の場合は、完全迷路を作ったあとに
        _remove_dead_ends で行き止まりをなくし、ループを作る。

        Returns:
            生成した迷路。

        Raises:
            MazeGenError: entry か exit が迷路の範囲外の場合、
                entry と exit が同じ場合、または
                entry か exit が「42」パターンのマスと重なっている場合。
        """
        maze = Maze(self.width, self.height)
        start = self.entry
        goal = self.exit
        if maze.range_judge(start) is False:
            raise MazeGenError(f"Entry out of range: {start}")
        if maze.range_judge(goal) is False:
            raise MazeGenError(f"Exit out of range: {goal}")
        if start == goal:
            raise MazeGenError(f"Entry and exit are the same: {start}")
        visited = set()  # これまでに一度でも通ったマス全部
        if can_place_pattern(self.width, self.height) is True:
            cell_42 = pattern_cells(self.width, self.height)
            visited |= cell_42
            maze.pattern_cells = cell_42
            if start in cell_42:
                raise MazeGenError(f"Entry overlaps the 42 pattern: {start}")
            elif goal in cell_42:
                raise MazeGenError(f"Exit overlaps the 42 pattern: {goal}")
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
        if self.perfect is False:
            self._remove_dead_ends(maze, rng)
        return maze

    def _remove_dead_ends(self, maze: Maze, rng: random.Random) -> None:
        """行き止まりのマスの壁を1枚ずつ消して、行き止まりをなくす。

        最初に全マスから行き止まりを集め、1つずつ処理する。
        前の処理で壁が消えて行き止まりでなくなったマスは飛ばす。
        閉じている壁のうち、外周でも「42」パターンに面してもいない壁から
        1枚をランダムに選んで消す。完全迷路の壁を消すので、
        消すたびにループが1つできる。

        消せる壁がないマスは、行き止まりのまま残る。
        今の「42」パターンの形では、パターンの中に2マス残る。

        Args:
            maze: DFS で生成した完全迷路。直接書き換える。
            rng: generate で作った乱数の道具。DFS の続きとして使う。
        """
        dead_ends = []
        for y in range(maze.height):
            for x in range(maze.width):
                if maze.is_dead_end((x, y)):
                    dead_ends.append((x, y))
        for dead_end in dead_ends:
            if maze.is_dead_end(dead_end) is False:
                continue
            removable_directions = []
            for direction in DIRECTIONS:
                if maze.has_wall(dead_end, direction) is False:
                    continue
                neighbor = maze.neighbor(dead_end, direction)
                if maze.range_judge(neighbor) is False:
                    continue
                if neighbor in maze.pattern_cells:
                    continue
                removable_directions.append(direction)
            if not removable_directions:
                continue
            choice_direction = rng.choice(removable_directions)
            maze.remove_wall(dead_end, choice_direction)


if __name__ == "__main__":
    width = 20
    height = 15
    entry = (0, 0)
    seed = 42
    exit = (2, 2)
    perfect = False
    maze_generate = MazeGenerator(width, height, entry, exit, perfect, seed)
    result = maze_generate.generate()
    print(result)
