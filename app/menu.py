"""対話メニューの実装。

迷路の表示・経路表示切替・壁色切替・終了を提供する対話ループ。
標準入出力 (input / print) を扱う唯一のモジュール
（display.py は文字列を返すだけで、入出力はここに集約）。

公開 API:
    run(maze): 対話ループを起動する
"""
from typing import Any

from app.display import to_text, WALL_COLORS


def _print_menu() -> None:
    """標準出力にメニューを表示する。"""
    print("=== A-Maze-ing ===")
    print("1. Re-generate a new maze")
    print("2. Show / Hide the shortest path")
    print("3. Rotate the wall colours")
    print("4. Quit")


def run(maze: Any) -> None:
    """対話メニューを起動する。

    ループ構造:
        1. 現在の状態（show_path, color_index）で迷路を描画
        2. メニュー表示
        3. ユーザー入力の受け取り
        4. 入力に応じて状態更新 or 終了
        5. ループ先頭に戻る（次の描画で状態反映）

    サポートする操作:
        '1' (Re-generate): 現状は未実装、メッセージのみ
        '2' (Show / Hide the shortest path): show_path のトグル
        '3' (Rotate the wall colours): color_index を次へ進める
        '4' (Quit): ループを抜けて関数を終了

    エラー処理:
        Ctrl-C (KeyboardInterrupt) と EOF (EOFError) は改行後に正常終了。
        1〜4 以外の入力は '"Invalid choice..."' を表示してループ継続。

    Args:
        maze: 描画対象の迷路オブジェクト（to_text に渡せるもの）。
            Any 型だが、実際には display.to_text が受け入れる形
            （width / height / has_wall / entry / exit / pattern_cells / solve）。
    """
    show_path = False
    color_index = 0
    while True:
        color = WALL_COLORS[color_index]
        print(to_text(maze, show_path, color))
        _print_menu()
        try:
            choice = input("Choice? (1-4): ")
        except (KeyboardInterrupt, EOFError):
            print()
            return

        if choice == "1":
            print("not yet")
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color_index = (color_index + 1) % len(WALL_COLORS)
        elif choice == "4":
            return
        else:
            print("Invalid choice. Please enter 1-4.")
