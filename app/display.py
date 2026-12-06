"""迷路のテキスト描画モジュール。

Maze オブジェクトから 2 文字/セル方式の ASCII 文字列を組み立てる。
壁には任意で ANSI カラーを、42 パターンにも別の色を適用できる。
入出力 (print/input) は行わない（文字列を返すだけ）。

受け入れる maze:
    ダックタイピングで判定。width / height / entry / exit /
    pattern_cells / has_wall((x, y), dir) / neighbor((x, y), dir) /
    solve() を持つオブジェクトなら動作する
    （DummyMaze でも、後付け属性を補った mazegen.Maze でも可）。

ANSI カラーの仕組み:
    壁文字を色付けする時は '<色コード><文字><リセットコード>' の並びにする。
    例: '\\033[31m+\\033[0m' で 赤い '+' になる。
    リセット (\\033[0m) を付けないと以降の表示まで色が引きずられるので、
    必ず色付けとリセットをペアで出力する。_paint 関数がこれを担う。

公開 API:
    to_text(maze, show_path=False, color="", pattern_color=""):
        迷路の文字列を返す
    WALL_COLORS: 色切替用の ANSI エスケープコード一覧
        （先頭が空文字 = ターミナルのデフォルト色）
    RESET: 色リセットコード
"""
from typing import Any


RESET = "\033[0m"
WALL_COLORS = ("", "\033[31m", "\033[32m", "\033[33m", "\033[34m")


def _paint(s: str, color: str) -> str:
    """文字列 s に ANSI カラーコードを適用した文字列を返す。

    ANSI カラーは '<色コード><文字><リセットコード>' の並びで指定する決まり。
    リセットが無いと以降の出力まで色が引きずられるため、f"{color}{s}{RESET}"
    の形で 3 要素を連結して返している。

    color が空文字の場合は s をそのまま返す（色付けなし）。

    Args:
        s: 色付け対象の文字列（例: '+', '|', '--'）。
        color: ANSI エスケープコード（例: '\\033[31m'）。
            空文字なら色付けなし。

    Returns:
        色付け済み文字列。color が空ならそのまま返す。
    """
    if color:
        return f"{color}{s}{RESET}"
    return s


def _wall_row(maze: Any, y: int, color: str = "") -> str:
    """y 行目のセルの北側に沿った壁ラインを生成する。

    各セルについて北に壁があれば '--'、通路なら '  ' を並べ、
    '+' で区切った 1 本の文字列を返す。壁文字（'+' と '--'）は
    color が指定されていれば ANSI カラーで色付けする。

    Args:
        maze: 描画対象の迷路オブジェクト。
        y: 対象となるセル行のインデックス（0 始まり）。
        color: 壁文字に適用する ANSI エスケープコード。
            空文字なら色付けなし。

    Returns:
        '+--+--+--+' のような壁ラインの文字列（色付き文字列を含むこともある）。
    """
    row = ""
    for x in range(maze.width):
        row += _paint("+", color)
        row += _paint("--", color) if maze.has_wall((x, y), "N") else "  "
    row += _paint("+", color)
    return row


def _cell_row(
        maze: Any,
        y: int,
        path_cells: set[tuple[int, int]] | None = None,
        color: str = "",
        pattern_color: str = ""
        ) -> str:
    """y 行目のセル中身ラインを生成する。

    各セルについて左の壁（西に壁があれば '|'、なければ ' '）と、
    セル内部の 2 文字分を並べ、最後に右端の壁を付けて返す。
    壁文字（'|'）は color、42 パターンマーカーは pattern_color で
    色付けする。

    セル内部の優先順位（上から順にマッチしたものを採用）:
        1. 入口 (maze.entry)                 → 'S '
        2. 出口 (maze.exit)                  → 'E '
        3. 42 パターン (maze.pattern_cells)  → '42'（色付き可）
        4. 経路 (path_cells に含まれる)      → '. '
        5. それ以外                          → '  '

    Args:
        maze: 描画対象の迷路オブジェクト。width, has_wall, entry, exit,
            pattern_cells を参照する（ダックタイピング）。
        y: 対象となるセル行のインデックス（0 始まり）。
        path_cells: 経路に含まれるセル座標の集合。None または空集合なら
            経路マークを表示しない。
        color: 壁文字に適用する ANSI エスケープコード。
            空文字なら色付けなし。
        pattern_color: 42 パターンマーカー '42' に適用する ANSI
            エスケープコード。空文字なら色付けなし。menu.py は
            壁色の次のインデックスを渡すことで壁と別色にしている。

    Returns:
        '|S       |' のようなセル中身ラインの文字列（色付き文字列を含むこともある）。
    """
    row = ""
    for x in range(maze.width):
        row += _paint("|", color) if maze.has_wall((x, y), "W") else " "
        if (x, y) == maze.entry:
            row += "S "
        elif (x, y) == maze.exit:
            row += "E "
        elif (x, y) in maze.pattern_cells:
            row += _paint("42", pattern_color)
        elif path_cells and (x, y) in path_cells:
            row += ". "
        else:
            row += "  "
    row += _paint("|", color)
    return row


def _bottom_row(maze: Any, color: str = "") -> str:
    """迷路の下辺となる壁ラインを生成する。

    最下段セル（y = height - 1）の南側の壁情報から 1 本の壁ラインを作る。
    壁文字（'+' と '--'）は color が指定されていれば ANSI カラーで色付けする。

    Args:
        maze: 描画対象の迷路オブジェクト。
        color: 壁文字に適用する ANSI エスケープコード。
            空文字なら色付けなし。

    Returns:
        '+--+--+--+' のような下辺の壁ライン文字列（色付き文字列を含むこともある）。
    """
    y = maze.height - 1
    row = ""
    for x in range(maze.width):
        row += _paint("+", color)
        row += _paint("--", color) if maze.has_wall((x, y), "S") else "  "
    row += _paint("+", color)
    return row


def _path_cells(maze: Any) -> set[tuple[int, int]]:
    """入口から出口への経路に含まれるセル座標の集合を返す。

    maze.solve() が返す方向文字列 'EESWWSEE...' を 1 文字ずつ辿り、
    入口から順に通過したセル座標を集合に記録する。
    描画側は (x, y) in cells の高速判定だけで経路セルか判別できる。

    座標系の前提:
        画面座標系（原点は左上、y は下方向が正）を使用する。
        MOVE_MAP の (dx, dy) は 1 マス進む時の座標変化量。
            N (北・上方向) → (0, -1)  y が減る
            E (東・右方向) → (1, 0)   x が増える
            S (南・下方向) → (0, 1)   y が増える
            W (西・左方向) → (-1, 0)  x が減る

    Args:
        maze: 経路情報 (solve) と入口 (entry) を持つ迷路オブジェクト。

    Returns:
        経路上のセル座標 (x, y) の集合。入口セルも含む。
    """
    MOVE_MAP = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    x, y = maze.entry
    cells = {(x, y)}
    for direction in maze.solve():
        dx, dy = MOVE_MAP[direction]
        x += dx
        y += dy
        cells.add((x, y))
    return cells


def to_text(maze: Any, show_path: bool = False,
            color: str = "", pattern_color: str = "") -> str:
    """迷路を 2 文字/セル方式のテキスト表現に変換して返す。

    各 y 行について '壁ライン → セル中身ライン' の 2 行を並べ、
    最後に下辺の壁ラインを付加して 1 枚の絵として組み立てる。
    show_path が True の場合、入口から出口への経路を '. ' で重ね表示する。
    壁文字と 42 パターン ('42') はそれぞれ color, pattern_color で
    独立して色付けできる（入口 'S'・出口 'E'・経路 '. ' は色付けしない）。

    Args:
        maze: 描画対象の迷路オブジェクト。width / height / entry / exit /
            pattern_cells / has_wall / neighbor / solve を参照する
            （ダックタイピング）。
        show_path: True の時、_path_cells で算出した経路セルに '. ' を
            重ねて表示する。入口 'S' と出口 'E' は経路より優先される。
        color: 壁文字に適用する ANSI エスケープコード。
            WALL_COLORS の要素を渡す想定。空文字なら色付けなし。
        pattern_color: 42 パターン ('42' マーカー) に適用する ANSI
            エスケープコード。menu.py では壁色の「次のインデックス」の色を
            渡して壁と別色にしている。空文字なら色付けなし。

    Returns:
        改行区切りで 1 枚にまとまった迷路のテキスト表現。
    """
    lines: list[str] = []
    path_cells = _path_cells(maze) if show_path else set()
    for y in range(maze.height):
        lines.append(_wall_row(maze, y, color))
        lines.append(_cell_row(maze, y, path_cells, color, pattern_color))
    lines.append(_bottom_row(maze, color))
    return "\n".join(lines)


if __name__ == "__main__":
    from tests.fixtures.dummy_maze import make_small_maze
    maze = make_small_maze()
    maze.pattern_cells = {(1, 1)}
    print(to_text(maze, show_path=True, color=WALL_COLORS[1],
                  pattern_color=WALL_COLORS[2]))
