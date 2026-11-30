"""A-Maze-ing の CLI エントリポイント。

課題 IV.2 の呼び出し形式:
    python3 a_maze_ing.py config.txt

全体の流れ:
    1. sys.argv の個数を検証
    2. app.config.parse_config で設定ファイルを読む
    3. 迷路を生成（現在はダミー、A の MazeGenerator 完成後に差し替え予定）
    4. app.writer.write_maze でファイルに書き出す
    5. app.menu.run で対話メニューを起動
    6. 例外を一元キャッチして stderr に出力、exit code を返す

依存の向き: a_maze_ing.py → app/ → mazegen/
（本ファイルは薄い司令塔として振る舞い、細かいロジックは各モジュールに委譲する）
"""
import sys
from app.config import ConfigError, parse_config
from tests.fixtures.dummy_maze import make_small_maze
from app.writer import write_maze, WriteError
from app.menu import run


def main() -> int:
    """CLI の処理を実行して終了コードを返す。

    sys.argv[1] を設定ファイルパスとして受け取り、パーサー → 迷路生成 →
    書き出し → 対話メニューの順で呼び出す。

    Returns:
        0: 正常終了。
        1: 引数不正 / 設定エラー (ConfigError) / 書き出し失敗 (WriteError)。
    """
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <config_file>", file=sys.stderr)
        return 1

    try:
        config = parse_config(sys.argv[1])
        maze = make_small_maze()
        write_maze(maze, config.output_file)
        run(maze)
        return 0
    except (ConfigError, WriteError) as e:
        print(f"{e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected Error: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
