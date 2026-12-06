"""対話メニューの実装。

迷路の表示・再生成・経路表示切替・壁色切替・終了を提供する対話ループ。
標準入出力 (input / print) を扱う唯一のモジュール
（display.py は文字列を返すだけで、入出力はここに集約）。

公開 API:
    run(maze, entry, exit, path, regenerate=None): 対話ループを起動する
"""
from typing import Callable

from app.display import to_text, WALL_COLORS
from mazegen import Maze


def _print_menu() -> None:
    """標準出力にメニューを表示する。"""
    print("=== A-Maze-ing ===")
    print("1. Re-generate a new maze")
    print("2. Show / Hide the shortest path")
    print("3. Rotate the wall colours")
    print("4. Quit")


def run(
        maze: Maze,
        entry: tuple[int, int],
        exit: tuple[int, int],
        path: str,
        regenerate: Callable[[], tuple[Maze, str]] | None = None
        ) -> None:
    """対話メニューを起動する。

    ループ構造:
        1. 現在の状態（show_path, color_index）で迷路を描画
            - 壁色: WALL_COLORS[color_index]
            - 42 パターン色: WALL_COLORS[(color_index + 1) % N]（壁と連動）
        2. メニュー表示
        3. ユーザー入力の受け取り
        4. 入力に応じて状態更新 or 終了
        5. ループ先頭に戻る（次の描画で状態反映）

    サポートする操作:
        '1' (Re-generate): regenerate コールバックで新しい迷路と経路を取得。
            入口・出口は変わらない。regenerate=None の場合は
            メッセージを出すだけ。
        '2' (Show / Hide the shortest path): show_path のトグル
        '3' (Rotate the wall colours): color_index を次へ進める。
            壁色と 42 パターン色が同時に循環する。
        '4' (Quit): ループを抜けて関数を終了

    エラー処理:
        Ctrl-C (KeyboardInterrupt) と EOF (EOFError) は改行後に正常終了。
        1〜4 以外の入力は '"Invalid choice..."' を表示してループ継続。

    Args:
        maze: 最初に描画する迷路。
        entry: 入口の座標 (x, y)。
        exit: 出口の座標 (x, y)。
        path: maze の入口から出口への最短経路。N/E/S/W の方向文字列。
        regenerate: 新しい迷路とその最短経路を (maze, path) で返す
            コールバック関数。
            '1' を押した時に呼び出される。None なら再生成機能無効。
            a_maze_ing.py がランダム seed で再生成する関数を渡す。
    """
    show_path = False
    color_index = 0
    while True:
        color = WALL_COLORS[color_index]
        pattern_color = WALL_COLORS[(color_index + 1) % len(WALL_COLORS)]
        print(to_text(maze, entry, exit, path, show_path,
                      color, pattern_color))
        _print_menu()
        try:
            choice = input("Choice? (1-4): ")
        except (KeyboardInterrupt, EOFError):
            print()
            return

        if choice == "1":
            if regenerate is None:
                print("Re-generate is not available "
                      "(needs a_maze_ing.py integration)")
            else:
                maze, path = regenerate()
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color_index = (color_index + 1) % len(WALL_COLORS)
        elif choice == "4":
            return
        else:
            print("Invalid choice. Please enter 1-4.")
