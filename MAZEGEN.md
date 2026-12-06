# mazegen

迷路を生成し、入口から出口までの最短経路を求める Python パッケージです。
ほかのプロジェクトから `import` して再利用できます。

- 2 つの生成モード
  - `perfect=True`: 完全迷路（ループがなく、どの 2 マスの間も経路がちょうど 1 本）
  - `perfect=False`: ループが複数あり、行き止まりがほぼないボード（パックマン風のゲーム向け）
- 盤面の中央に、全方向を壁で閉じたマスで「42」を描く（盤面が 9x7 以上のとき）
- 同じ `seed` なら、毎回同じ迷路を生成する
- BFS による最短経路の探索
- Python 3.10 以上で動き、標準ライブラリ以外の依存はない

## インストール

```sh
pip install mazegen-1.0.0-py3-none-any.whl
```

### ソースからビルドする

`pyproject.toml` のあるディレクトリで、次を実行します。

```sh
python3 -m venv venv && source venv/bin/activate
pip install build
python3 -m build            # dist/ に .whl と .tar.gz ができる
pip install dist/mazegen-1.0.0-py3-none-any.whl
```

## 基本的な使い方

```python
from mazegen import MazeGenerator, solve

gen = MazeGenerator(
    width=20, height=15,
    entry=(0, 0), exit=(19, 14),
    perfect=True,
    seed=42,
)
maze = gen.generate()                    # Maze オブジェクトが返る

path = solve(maze, gen.entry, gen.exit)  # 最短経路
print(path)                              # 例: "EESENEEESE..."
```

1. `MazeGenerator` にパラメータを渡してインスタンスを作る。
2. `generate()` を呼ぶと、生成された迷路（`Maze`）が返る。
3. `solve()` に迷路と入口・出口を渡すと、最短経路が返る。

## パラメータ

`MazeGenerator(width, height, entry, exit, perfect, seed)` の引数は、すべて指定が必要です。位置引数でもキーワード引数でも渡せます。

| 引数 | 型 | 説明 |
|---|---|---|
| `width` | `int` | 横方向（x）のマスの数 |
| `height` | `int` | 縦方向（y）のマスの数 |
| `entry` | `tuple[int, int]` | 入口の座標 `(x, y)`。生成の開始位置にもなる |
| `exit` | `tuple[int, int]` | 出口の座標 `(x, y)` |
| `perfect` | `bool` | `True` で完全迷路、`False` でループのあるボード |
| `seed` | `int` | 乱数の seed。同じ値なら同じ迷路になる |

例: サイズ・モード・seed を変える。

```python
# 30x20 のループのあるボード
board = MazeGenerator(30, 20, (0, 0), (29, 19), False, 7).generate()

# 毎回違う迷路にしたい場合は、seed を乱数で決める
import random
maze = MazeGenerator(20, 15, (0, 0), (19, 14), True,
                     random.randint(0, 2**32 - 1)).generate()
```

### 座標

- 原点 `(0, 0)` は左上のマス。
- `x` は右方向、`y` は下方向に増える。

### 「42」パターン

- 7x5 マスの「42」を盤面の中央に置き、そのマスは 4 方向とも壁で閉じたままにする。
- 周囲に 1 マスずつ余白が必要なため、`width >= 9` かつ `height >= 7` のときだけ置く。
- それより小さい盤面では、パターンを置かずに生成する。`maze.pattern_cells` が空になるので、置けたかどうかはこれで判定できる。
- 入口・出口を「42」のマスに重ねることはできない。

## 生成された構造へのアクセス

`generate()` が返す `Maze` から、迷路の構造を読み取れます。

| 属性・メソッド | 内容 |
|---|---|
| `maze.width`、`maze.height` | 盤面のサイズ |
| `maze.grid[y][x]` | マスの壁を表す 4bit の整数（下表） |
| `maze.has_wall((x, y), d)` | マス `(x, y)` の方向 `d`（`"N"`/`"E"`/`"S"`/`"W"`）に壁があれば `True` |
| `maze.neighbor((x, y), d)` | 方向 `d` の隣のマスの座標（範囲の確認はしない） |
| `maze.range_judge((x, y))` | 座標が盤面の範囲内なら `True` |
| `maze.is_dead_end((x, y))` | 3 方向が壁で閉じた行き止まりなら `True` |
| `maze.pattern_cells` | 「42」の閉じたマスの座標の集合（置けなかった場合は空） |

`maze.grid[y][x]` の各ビットは、1 なら壁が閉じている、0 なら開いていることを表します。

| ビット | 値 | 方向 |
|---|---|---|
| 0 | `1` | 北（N） |
| 1 | `2` | 東（E） |
| 2 | `4` | 南（S） |
| 3 | `8` | 西（W） |

例: `0xD`（`1101`）は、北・南・西が閉じていて、東だけが開いているマスです。

隣り合うマスの壁は、常に両側で一致しています（あるマスの東に壁があれば、東隣のマスの西にも壁がある）。外周の壁は常に閉じています。

```python
maze = MazeGenerator(20, 15, (0, 0), (19, 14), True, 42).generate()

print(maze.width, maze.height)       # 20 15
print(hex(maze.grid[0][0]))          # 0xd
print(maze.has_wall((0, 0), "N"))    # True（外周なので北は必ず壁）
print(maze.has_wall((0, 0), "E"))    # False
print(len(maze.pattern_cells))       # 18

# 各マスを 16 進数 1 桁にして、1 行ずつ並べる
for row in maze.grid:
    print("".join(f"{cell:X}" for cell in row))
```

## 解（最短経路）へのアクセス

```python
from mazegen import solve

path = solve(maze, (0, 0), (19, 14))
```

- `solve(maze, entry, exit)` は、入口から出口までの最短経路を文字列で返します。
- 1 マス進むごとに、進んだ方向を `"N"`、`"E"`、`"S"`、`"W"` の 1 文字で表します（例: `"EESEN"`）。
- 入口・出口は、`generate()` に渡したものと同じ座標を渡してください（`gen.entry`、`gen.exit` でも取得できます）。

経路をたどってマスの座標に直す例:

```python
step = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
x, y = gen.entry
cells = [(x, y)]
for d in path:
    dx, dy = step[d]
    x, y = x + dx, y + dy
    cells.append((x, y))
# cells[-1] == gen.exit
```

## エラー

このパッケージは、エラーをすべて `MazeGenError` で投げます。呼び出し側は `MazeGenError` だけを捕まえれば十分です。

| 場面 | 原因 |
|---|---|
| `generate()` | 入口・出口が範囲外、入口と出口が同じ、入口・出口が「42」のマスと重なる |
| `solve()` | 入口と出口が同じ、入口から出口にたどり着けない |
| `has_wall()`、`is_dead_end()` | 座標が範囲外 |
| `remove_wall()` | 座標が範囲外、外周の壁を消そうとした |

```python
from mazegen import MazeGenerator, MazeGenError

try:
    MazeGenerator(20, 15, (0, 0), (0, 0), True, 1).generate()
except MazeGenError as e:
    print("error:", e)   # error: Entry and exit are the same: (0, 0)
```

## 公開している名前

```python
from mazegen import MazeGenerator, Maze, solve, MazeGenError
```

| 名前 | 役割 |
|---|---|
| `MazeGenerator` | 迷路を生成するクラス |
| `Maze` | 生成結果の盤面 |
| `solve` | 最短経路を求める関数 |
| `MazeGenError` | このパッケージが投げる例外 |

## ライセンス

MIT License。再利用・改変・再配布ができます。詳しくは `LICENSE.md` を参照してください。
