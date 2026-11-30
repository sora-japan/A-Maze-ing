"""開発用のダミー迷路。

A の mazegen.Maze が完成するまでの代用品として、display.py / writer.py
の開発・テストを先行して進めるために使う。インターフェースは A の Maze と
揃えており（座標はタプルで渡す）、将来は差し替えるだけで本番のコードが動く。
"""
from dataclasses import dataclass, field


_DELTAS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


@dataclass
class DummyMaze:
    """固定の壁情報と経路を持つ、テスト用の迷路。

    A の Maze とインターフェースを合わせており、座標はタプル (x, y)
    で扱う。cell() と pattern_cells / entry / exit / solve() は
    DummyMaze 独自の拡張で、本番の Maze 側に同等物が追加される想定。

    Attributes:
        width: 横方向のセル数。
        height: 縦方向のセル数。
        entry: 入口の座標 (x, y)。
        exit: 出口の座標 (x, y)。
        grid: grid[y][x] で参照できる 4bit の壁情報のリスト。
        pattern_cells: '42' パターンのセル座標の集合。空集合がデフォルト。
        path: solve() が返す経路文字列（N/E/S/W の列）。
    """
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    grid: list[list[int]]
    pattern_cells: set[tuple[int, int]] = field(default_factory=set)
    path: str = ""

    def cell(self, x: int, y: int) -> int:
        """(x, y) セルの壁情報を 4bit の int で返す。

        Args:
            x: マスの x 座標。
            y: マスの y 座標。

        Returns:
            4bit の壁情報。N=bit0, E=bit1, S=bit2, W=bit3。
        """
        return self.grid[y][x]

    def has_wall(self, coordinates: tuple[int, int], direction: str) -> bool:
        """指定したマスの、指定した方向の壁が閉じているかを判定する。

        座標の渡し方は A の Maze.has_wall と同じタプル形式。

        Args:
            coordinates: マスの座標 (x, y)。
            direction: 調べる方向。'N', 'E', 'S', 'W' のいずれか。

        Returns:
            壁が閉じていれば True、開いていれば False。
        """
        bit = {"N": 0, "E": 1, "S": 2, "W": 3}[direction]
        x, y = coordinates
        return bool(self.cell(x, y) & (1 << bit))

    def neighbor(
        self, coordinates: tuple[int, int], direction: str
    ) -> tuple[int, int]:
        """指定したマスから指定方向に 1 マス進んだ先の座標を返す。

        A の Maze.neighbor と同じインターフェース。範囲判定はしないので、
        迷路の外の座標を返すこともある（呼び出し側で範囲チェックする想定）。

        Args:
            coordinates: 元のマスの座標 (x, y)。
            direction: 進む方向。'N', 'E', 'S', 'W' のいずれか。

        Returns:
            隣のマスの座標 (x, y)。
        """
        x, y = coordinates
        dx, dy = _DELTAS[direction]
        return (x + dx, y + dy)

    def solve(self) -> str:
        """固定の経路文字列を返す。

        本番の Maze は BFS で最短経路を計算するが、ダミーはコンストラクタで
        渡された path をそのまま返すだけ。

        Returns:
            'EESWWSEE...' のような N/E/S/W の方向文字列。
        """
        return self.path


def make_small_maze() -> DummyMaze:
    """3x3 の一筆書き迷路を返すファクトリ関数。

    経路: (0,0)→(1,0)→(2,0)→(2,1)→(1,1)→(0,1)→(0,2)→(1,2)→(2,2)
    壁整合性チェック通過済み。

    Returns:
        3x3 の DummyMaze インスタンス。入口 (0,0)、出口 (2,2)、
        path は "EESWWSEE"。
    """
    grid = [
        [0b1101, 0b0101, 0b0011],
        [0b1001, 0b0101, 0b0110],
        [0b1100, 0b0101, 0b0111]
    ]
    return DummyMaze(
        width=3,
        height=3,
        entry=(0, 0),
        exit=(2, 2),
        grid=grid,
        path="EESWWSEE"
    )
