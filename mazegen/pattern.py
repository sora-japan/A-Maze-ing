"""迷路の中央に描く「42」パターンの形と、置く位置の計算。"""

from mazegen.errors import MazeGenError

PATTERN_42 = [
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
]

PATTERN_WIDTH = len(PATTERN_42[0])
PATTERN_HEIGHT = len(PATTERN_42)


def can_place_pattern(width: int, height: int) -> bool:
    """盤面に「42」パターンを置けるかを判定する。

    パターンの中の "." のマスが孤立しないように、
    パターンの上下左右に1マスずつ余白が取れる大きさを必要とする。

    Args:
        width: 盤面の横方向（x）のマスの数。
        height: 盤面の縦方向（y）のマスの数。

    Returns:
        置けるなら True、置けないなら False。
    """
    return (PATTERN_WIDTH + 2) <= width and (PATTERN_HEIGHT + 2) <= height


def pattern_position(width: int, height: int) -> tuple[int, int]:
    """「42」パターンを盤面の中央に置くときの、左上の角の座標を返す。

    Args:
        width: 盤面の横方向（x）のマスの数。
        height: 盤面の縦方向（y）のマスの数。

    Returns:
        パターンの左上の角の座標 (x, y)。

    Raises:
        MazeGenError: 盤面が小さく、パターンを置けない場合。
    """
    if can_place_pattern(width, height) is False:
        raise MazeGenError(f"Maze too small to draw 42: {width, height}")
    x = (width - PATTERN_WIDTH) // 2
    y = (height - PATTERN_HEIGHT) // 2
    return (x, y)


def pattern_cells(width: int, height: int) -> set[tuple[int, int]]:
    """「42」パターンの閉じたマスの座標を、盤面の座標で返す。

    パターンを盤面の中央に置いたときに、"#" にあたるマスの座標を集める。

    Args:
        width: 盤面の横方向（x）のマスの数。
        height: 盤面の縦方向（y）のマスの数。

    Returns:
        閉じたマスの座標 (x, y) の集合。

    Raises:
        MazeGenError: 盤面が小さく、パターンを置けない場合。
    """
    pattern_x, pattern_y = pattern_position(width, height)
    coordinates = set()
    for y, patterns in enumerate(PATTERN_42):
        for x, pattern in enumerate(patterns):
            if pattern == "#":
                coordinates.add((x + pattern_x, y + pattern_y))
    return coordinates


if __name__ == "__main__":
    result = pattern_cells(20, 15)
    print(result)
    print(len(result))
