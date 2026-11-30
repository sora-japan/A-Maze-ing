"""迷路の中央に描く「42」パターンの形と、置く位置の計算。"""
# 順番	やること	ファイル
# 1	「42」の形をデータとして決める	pattern.py
# 2	盤面のどこに置くかを計算する。入らなければ「置けない」と返す	pattern.py
# 3	DFS が「42」のマスに入らないようにする	generator.py
# 4	入口や出口が「42」のマスに重なったらエラーにする	generator.py
# 5	「42」のマスの座標を、表示する側（Bさん）が使えるようにする	generator.py / maze.py

# 中央の定義は maze_analyzer.py で要確認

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
        ValueError: 盤面が小さく、パターンを置けない場合。
    """
    if can_place_pattern(width, height) is False:
        raise ValueError(f"入力された幅と高さでは42を表示できません: {width, height}")
    x = (width - PATTERN_WIDTH) // 2
    y = (height - PATTERN_HEIGHT) // 2
    return (x, y)


if __name__ == "__main__":
    for pattern in PATTERN_42:
        print(pattern)
    print(len(PATTERN_42[0]))
    result = pattern_position(20, 15)
    print(result)
    result = pattern_position(9, 7)
    print(result)
    result = pattern_position(8, 7)
    print(result)
