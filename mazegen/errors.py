"""mazegen パッケージで使う例外。"""


class MazeGenError(Exception):
    """mazegen パッケージが投げる例外。

    迷路の生成・操作・探索で起きるエラーをすべてこの型で投げる。
    呼び出し側は MazeGenError だけ捕まえればよい。
    """
