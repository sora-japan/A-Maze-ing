"""A-Maze-ing の CLI エントリポイント。

課題 IV.2 の呼び出し形式:
    python3 a_maze_ing.py config.txt

全体の流れ:
    1. sys.argv の個数を検証（2 でなければ usage を出して exit 1）
    2. app.config.parse_config で設定ファイルを読み、MazeConfig を得る
    3. build_maze(seed) をローカル関数として定義
        - MazeGenerator で迷路を生成（PERFECT=True / False 両対応）
        - 42 パターンのセル座標は Maze.pattern_cells に自動で入る
        - solve で最短経路を計算し、maze に後付けする
            （maze.entry, maze.exit, maze.solve = lambda: path）
    4. 初期 seed（config.seed or 42）で初回迷路を生成
    5. regenerate コールバックを定義（新しいランダム seed で build_maze を呼ぶ）
    6. app.writer.write_maze で課題 IV.5 形式のファイルに書き出す
    7. app.menu.run(maze, regenerate) で対話メニューを起動
        - '1' で regenerate 呼び出し、新しい迷路に切り替わる
    8. 例外を一元キャッチして stderr に出力、exit code を返す
        - ConfigError / WriteError → 1
        - その他（想定外バグ）→ 2

依存の向き: a_maze_ing.py → app/ / mazegen/
（本ファイルは薄い司令塔として振る舞い、細かいロジックは各モジュールに委譲する）

後付け属性のハック:
    mazegen.Maze は entry / exit / solve を持たないため、ここで動的に属性を
    追加して display.py や writer.py が期待する形に揃えている。
    maze: Any の型ヒントで mypy --strict でも通るようにしている。
    将来 A が Maze にこれらを正式サポートしたら、該当 3 行と Any キャストを
    削除できる。
"""
import sys
from typing import Any
import random
from app.config import ConfigError, parse_config
from mazegen import MazeGenerator, solve
from app.writer import write_maze, WriteError
from app.menu import run
from mazegen import MazeGenError


def main() -> int:
    """CLI の処理を実行して終了コードを返す。

    sys.argv[1] を設定ファイルパスとして受け取り、以下の順で処理する:
        parse_config → build_maze (初回) → write_maze → menu.run(regenerate)

    ローカル関数:
        build_maze(seed): 指定 seed で MazeGenerator を実行し、solve で経路を
            計算、maze に entry/exit/solve を後付けして返す。
        regenerate(): ランダム seed で build_maze を呼ぶコールバック。
            menu.py の '1' 選択時に新しい迷路を取得するために渡す。

    maze に後付けするもの:
        - maze.entry / maze.exit: 入口・出口の座標（mazegen.Maze には無い）
        - maze.solve: 経路文字列を返すラムダ（クロージャで path を保持）

    Returns:
        0: 正常終了。
        1: 引数不正 / 設定エラー (ConfigError) / 書き出し失敗 (WriteError)。
        2: 予期しない例外（catch-all）。
    """
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <config_file>", file=sys.stderr)
        return 1

    try:
        config = parse_config(sys.argv[1])

        def build_maze(seed: int) -> Any:
            gen = MazeGenerator(
                config.width, config.height,
                config.entry, config.exit,
                config.perfect,
                seed,
            )
            maze: Any = gen.generate()
            maze.entry = gen.entry
            maze.exit = gen.exit
            path = solve(maze, config.entry, config.exit)
            maze.solve = lambda: path
            return maze

        initial_seed = config.seed if config.seed is not None else 42
        maze = build_maze(initial_seed)
        if not maze.pattern_cells:
            print("maze too small to place the '42'"
                  " pattern (needs at least 9x7) ")

        def regenerate() -> Any:
            """新しい seed で迷路を作り直す"""
            return build_maze(random.randint(0, 2**32 - 1))

        write_maze(maze, config.output_file)
        run(maze, regenerate)
        return 0
    except (ConfigError, WriteError, MazeGenError) as e:
        print(f"{e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected Error: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
