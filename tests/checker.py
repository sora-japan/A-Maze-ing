"""迷路の妥当性チェッカー。

生成された Maze オブジェクトが課題 IV.4 の要件を満たしているかを検証する。
各チェック関数は違反を見つけた時点で CheckError を投げ、通過すれば何も返さない。

課題提供の maze_analyzer.py は出力ファイル (maze.txt) を読んで検証するが、
本モジュールは **メモリ上の Maze オブジェクトを直接検証** する。
インターフェース（width / height / has_wall / neighbor / pattern_cells）を
満たすオブジェクトなら、DummyMaze でも本物の mazegen.Maze でも
検証できる（ダックタイピング）。

想定する使い方:
    - B7 として、A の MazeGenerator のデバッグ支援に使う
    - 結合テスト（B8）で自動チェックに組み込む
    - 開発中の確認用スクリプトから呼び出す

実装済みチェック（PERFECT=True / False 両方で有効）:
    - 壁の整合性: 隣接セル間で同じ壁を共有していること
    - 外周の壁: 迷路の端が必ず壁で閉じられていること
    - 3x3 開放エリア禁止: 3x3 の連続した通路が無いこと
    - 連結性: 全通路セルが入口から到達可能（42 パターンは除外）

未実装（提供 maze_analyzer.py で代替可能）:
    - PERFECT=True の唯一経路判定
    - PERFECT=False の独立経路数 / 四隅中央 / 行き止まり数判定
    - これらは課題配布の tools/maze_analyzer.py が担う

公開 API:
    CheckError: 検証失敗時に投げる例外
    check_walls_correctness(maze): 壁の整合性
    check_out_walls(maze): 外周の壁
    check_big_space(maze): 3x3 以上の開放エリア無し
    check_connectivity(maze, entry): 全通路到達可能（42 パターン除外）

実行例（まとめて使う時）:
    source .venv/bin/activate
    python3 -c "
    from mazegen import MazeGenerator
    from tests.checker import (
        check_walls_correctness, check_out_walls,
        check_big_space, check_connectivity,
    )
    gen = MazeGenerator(20, 15, (0,0), (19,14), False, 42)
    m = gen.generate()
    check_walls_correctness(m)
    check_out_walls(m)
    check_big_space(m)
    check_connectivity(m, gen.entry)
    print('All checks PASSED')
    "
"""


from collections import deque
from typing import Any


class CheckError(Exception):
    """迷路の確認時に発生するエラー"""


def check_walls_correctness(maze: Any) -> None:
    """壁の整合性を検証する。

    隣接セル間で同じ壁を共有しているかをチェックする。
    (x, y) の東壁と (x+1, y) の西壁、
    (x, y) の南壁と (x, y+1) の北壁が一致している必要がある。

    Args:
        maze: 検証対象の迷路オブジェクト。
            width, height, has_wall((x, y), dir) を持つこと。

    Raises:
        CheckError: 壁情報に不整合がある場合。

    Example:
        python3 -c "
        from mazegen import MazeGenerator
        from tests.checker import check_walls_correctness
        m = MazeGenerator(20, 15, (0,0), (19,14), True, 42).generate()
        check_walls_correctness(m)
        print('OK')
        "
    """

    for y in range(maze.height):
        for x in range(maze.width - 1):
            if maze.has_wall((x, y), "E") != maze.has_wall((x + 1, y), "W"):
                raise CheckError(f"壁不整合: ({x}, {y}) .E != ({x + 1}, {y}).W")

    for y in range(maze.height - 1):
        for x in range(maze.width):
            if maze.has_wall((x, y), "S") != maze.has_wall((x, y + 1), "N"):
                raise CheckError(f"壁不整合: ({x}, {y}) .S != ({x}, {y + 1}).N)")


def check_out_walls(maze: Any) -> None:
    """迷路の外周がすべて壁で閉じているかを検証する。

    課題 IV.4: 「入口と出口は特定のセルであるため、外周部には壁が
    なければならない」。北辺・南辺・西辺・東辺の 4 辺を順に走査する。

    Args:
        maze: 検証対象の迷路オブジェクト。
            width, height, has_wall((x, y), dir) を持つこと。

    Raises:
        CheckError: 外周のどこかに壁が無い場合、位置を含むメッセージで。

    Example:
        python3 -c "
        from mazegen import MazeGenerator
        from tests.checker import check_out_walls
        m = MazeGenerator(20, 15, (0,0), (19,14), True, 42).generate()
        check_out_walls(m)
        print('OK')
        "
    """
    for x in range(maze.width):
        if not maze.has_wall((x, 0), "N"):
            raise CheckError(f"北側の外周の壁に穴あり: ({x}, 0)")

    for x in range(maze.width):
        if not maze.has_wall((x, maze.height - 1), "S"):
            raise CheckError(f"南側の外周の壁に穴あり: ({x}, {maze.height - 1})")

    for y in range(maze.height):
        if not maze.has_wall((0, y), "W"):
            raise CheckError(f"西側の外周の壁に穴あり: (0, {y})")

    for y in range(maze.height):
        if not maze.has_wall((maze.width - 1, y), "E"):
            raise CheckError(f"東側の外周の壁に穴あり: ({maze.width - 1}, {y})")


def _is_3x3_open(maze: Any, x: int, y: int) -> bool:
    """左上 (x, y) 起点の 3x3 エリアが完全な開放空間かを判定する。

    3x3 内部の壁は横 6 本・縦 6 本の合計 12 本。
    どれか 1 本でも壁があれば False、全て通路なら True を返す。

    Args:
        maze: 検証対象の迷路オブジェクト。
        x: 3x3 エリアの左上セルの x 座標。
        y: 3x3 エリアの左上セルの y 座標。

    Returns:
        12 本の内部壁がすべて通路なら True、1 本でも壁があれば False。
    """
    for dy in range(3):
        for dx in range(2):
            if maze.has_wall((x + dx, y + dy), "E"):
                return False

    for dy in range(2):
        for dx in range(3):
            if maze.has_wall((x + dx, y + dy), "S"):
                return False

    return True


def check_big_space(maze: Any) -> None:
    """3x3 以上の開放エリアが存在しないことを検証する。

    課題 IV.4: 「通路は 2 セルより広くできません。3x3 の開放エリアは
    決して許されません」。3x3 のサブエリアを全走査すれば、4x4 や 3x4
    等のより広い開放エリアも内部に 3x3 を含むので自動的に検出される。

    Args:
        maze: 検証対象の迷路オブジェクト。

    Raises:
        CheckError: 3x3 以上の開放エリアが見つかった場合、
            左上座標を含むメッセージで。

    Example:
        python3 -c "
        from mazegen import MazeGenerator
        from tests.checker import check_big_space
        m = MazeGenerator(20, 15, (0,0), (19,14), False, 42).generate()
        check_big_space(m)
        print('OK')
        "
    """
    for y in range(maze.height - 2):
        for x in range(maze.width - 2):
            if _is_3x3_open(maze, x, y):
                raise CheckError(
                    f"3x3 以上の開放エリア: 左上 ({x}, {y}) 〜 右下 ({x + 2}, {y + 2})"
                )


def check_connectivity(maze: Any, entry: tuple[int, int]) -> None:
    """全ての通路セルが入口から到達可能であるかを検証する。

    課題 IV.4 の「構造が完全な連結性を保証し、孤立したセルが存在しないこと」
    に対応。入口 (entry) から BFS で探索し、壁を通らずに到達できる
    全セルを visited に集める。最後に全セルを走査し、visited に含まれない
    セルがあれば CheckError を投げる。

    42 パターンのセル (maze.pattern_cells) は意図的に孤立しているため、
    到達不能でも正常扱いとしてスキップする。

    Args:
        maze: 検証対象の迷路オブジェクト。
            width / height / has_wall / neighbor / pattern_cells
            を持つこと。
        entry: 入口の座標 (x, y)。探索の起点。

    Raises:
        CheckError: 42 パターン以外に到達不能なセルがある場合、
            そのセルの座標を含むメッセージで。

    Example:
        python3 -c "
        from mazegen import MazeGenerator
        from tests.checker import check_connectivity
        gen = MazeGenerator(20, 15, (0,0), (19,14), False, 42)
        m = gen.generate()
        check_connectivity(m, gen.entry)
        print('OK')
        "
    """
    queue = deque([entry])
    visited = {entry}
    while queue:
        current = queue.popleft()
        for direction in "NWSE":
            if maze.has_wall(current, direction):
                continue
            next_cell = maze.neighbor(current, direction)
            nx, ny = next_cell
            if not (0 <= nx < maze.width and 0 <= ny < maze.height):
                continue
            if next_cell in visited:
                continue
            visited.add(next_cell)
            queue.append(next_cell)

    for y in range(maze.height):
        for x in range(maze.width):
            if (x, y) in maze.pattern_cells:
                continue
            if (x, y) not in visited:
                raise CheckError(f"到達不可能なセル: ({x}, {y})")
