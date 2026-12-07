"""迷路の入口から出口までの最短経路を求める。"""
from collections import deque

from mazegen.errors import MazeGenError
from mazegen.maze import Maze
from mazegen.generator import MazeGenerator

DIRECTIONS = ["N", "E", "S", "W"]


def solve(maze: Maze, entry: tuple[int, int], exit: tuple[int, int]) -> str:
    """BFS（幅優先探索）で、入口から出口までの最短経路を求める。

    入口から近い順にマスを調べ、各マスに「どのマスから、どの方向で来たか」
    を記録する。出口までたどり着いたら、その記録を出口から入口へ逆にたどり、
    方向の文字を集めて逆順にしたものを経路として返す。
    外周の壁は必ず閉じているため、隣のマスの範囲は確認していない。

    Args:
        maze: 経路を探す迷路。
        entry: 入口の座標 (x, y)。
        exit: 出口の座標 (x, y)。

    Returns:
        入口から出口までの経路。1マス進むごとに、進んだ方向を
        'N'、'E'、'S'、'W' の1文字で表した文字列（例: "EESEN"）。

    Raises:
        MazeGenError: 入口と出口が同じ場合、入口が迷路の範囲外の場合、
            または入口から出口にたどり着けない場合（出口が範囲外の場合を含む）。
    """
    if entry == exit:
        raise MazeGenError(f"Entry and exit are the same: {entry}")
    came_from: dict[
        tuple[int, int], tuple[tuple[int, int], str] | None
    ] = {entry: None}
    queue = deque([entry])
    while queue:
        coordinates = queue.popleft()
        for direction in DIRECTIONS:
            neighbor = maze.neighbor(coordinates, direction)
            if neighbor in came_from.keys():
                continue
            if maze.has_wall(coordinates, direction) is True:
                continue
            came_from[neighbor] = (coordinates, direction)
            queue.append(neighbor)
    if exit not in came_from:
        raise MazeGenError(f"No path from entry to exit: {exit}")
    path = ""
    record = came_from[exit]
    while record is not None:
        coordinates, direction = record
        path += direction
        record = came_from[coordinates]
    return path[::-1]


if __name__ == "__main__":
    width = 4
    height = 4
    entry = (0, 0)
    seed = 42
    exit = (3, 0)
    perfect = True
    gen = MazeGenerator(width, height, entry, exit, perfect, seed)
    maze = gen.generate()
    print(gen.entry)
    print(gen.exit)
    print("===" * 30)
    path = solve(maze, gen.entry, gen.exit)
    print(path)
