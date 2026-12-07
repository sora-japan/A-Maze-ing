"""A-Maze-ing の CLI エントリポイント。

課題 IV.2 の呼び出し形式:
    python3 a_maze_ing.py config.txt

全体の流れ:
    1. sys.argv の個数を検証（2 でなければ usage を出して exit 1）
    2. app.config.parse_config で設定ファイルを読み、MazeConfig を得る
    3. build_maze(seed) をローカル関数として定義
        - MazeGenerator で迷路を生成（PERFECT=True / False 両対応）
        - 42 パターンのセル座標は Maze.pattern_cells に自動で入る
        - solve で最短経路を計算し、(maze, path) の組で返す
    4. 初期 seed（config.seed or 42）で初回迷路を生成
    5. regenerate コールバックを定義（新しいランダム seed で build_maze を呼ぶ）
    6. app.writer.write_maze で課題 IV.5 形式のファイルに書き出す
    7. app.menu.run(maze, entry, exit, path, regenerate) で対話メニューを起動
        - '1' で regenerate 呼び出し、新しい迷路と経路に切り替わる
    8. 例外を一元キャッチして stderr に出力、exit code を返す
        - ConfigError / WriteError / MazeGenError → 1
        - その他（想定外バグ）→ 2
        - Ctrl-C (KeyboardInterrupt) → 130

依存パッケージ（pydantic）が無い場合は、import の時点で
"missing dependency" を表示して exit code 1 で終了する。

依存の向き: a_maze_ing.py → app/ / mazegen/
（本ファイルは薄い司令塔として振る舞い、細かいロジックは各モジュールに委譲する）

入口・出口・経路の受け渡し:
    mazegen.Maze は盤面（壁と 42 パターン）だけを持つ。入口・出口は
    config から、経路は solve の戻り値から取り、writer / menu / display に
    引数で渡す。
"""

import sys
import random

try:
    from app.config import ConfigError, parse_config
except ImportError as e:
    print(f"missing dependency: {e}", file=sys.stderr)
    sys.exit(1)
from mazegen import Maze, MazeGenerator, MazeGenError, solve
from app.writer import write_maze, WriteError
from app.menu import run


def main() -> int:
    """CLI の処理を実行して終了コードを返す。

    sys.argv[1] を設定ファイルパスとして受け取り、以下の順で処理する:
        parse_config → build_maze (初回) → write_maze → menu.run(regenerate)

    ローカル関数:
        build_maze(seed): 指定 seed で MazeGenerator を実行し、solve で経路を
            計算して (maze, path) を返す。
        regenerate(): ランダム seed で build_maze を呼ぶコールバック。
            menu.py の '1' 選択時に新しい迷路と経路を取得するために渡す。

    Returns:
        0: 正常終了。
        1: 引数不正 / 設定エラー (ConfigError) / 書き出し失敗 (WriteError) /
            迷路を生成できない (MazeGenError)。
        2: 予期しない例外（catch-all）。
        130: Ctrl-C (KeyboardInterrupt) で中断された。
    """
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <config_file>", file=sys.stderr)
        return 1

    try:
        config = parse_config(sys.argv[1])

        def build_maze(seed: int) -> tuple[Maze, str]:
            """指定 seed で迷路を生成し、迷路と最短経路を返す。

            Args:
                seed: 乱数の seed。

            Returns:
                (生成した迷路, 入口から出口への最短経路) の組。
            """
            gen = MazeGenerator(
                config.width,
                config.height,
                config.entry,
                config.exit,
                config.perfect,
                seed,
            )
            maze = gen.generate()
            path = solve(maze, config.entry, config.exit)
            return maze, path

        initial_seed = config.seed if config.seed is not None else 42
        maze, path = build_maze(initial_seed)
        if not maze.pattern_cells:
            print(
                "maze too small to place the '42'"
                " pattern (needs at least 9x7) "
            )

        def regenerate() -> tuple[Maze, str]:
            """新しい seed で迷路を作り直し、迷路と最短経路を返す。"""
            return build_maze(random.randint(0, 2**32 - 1))

        write_maze(maze, config.entry, config.exit, path, config.output_file)
        run(maze, config.entry, config.exit, path, regenerate)
        return 0
    except (ConfigError, WriteError, MazeGenError) as e:
        print(f"{e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected Error: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
