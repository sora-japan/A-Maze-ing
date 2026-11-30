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


def pattern_position(width: int, height: int) -> tuple[int, int]:
    width_42 = len(PATTERN_42[0])
    height_42 = len(PATTERN_42)
    x = (width - width_42) // 2
    y = (height - height_42) // 2
    return (x, y)


if __name__ == "__main__":
    for pattern in PATTERN_42:
        print(pattern)
    print(len(PATTERN_42[0]))
    result = pattern_position(20, 15)
    print(result)
