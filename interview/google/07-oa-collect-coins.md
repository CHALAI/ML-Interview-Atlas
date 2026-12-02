# Google 面试备考 · 07 一维棋盘收金币

**SWE Early Career / New Grad · OA · Medium**。材料记录频次为 Medium，最近一次为 2026-05-07。

给定长度 `n ≤ 100` 的字符串，`.` 是空格，`T` 是棋子，`C` 是金币。每次任选一枚棋子向右移动恰好 3 格，可以移动任意多次。可以跳过其他棋子和金币，落点必须在棋盘内且没有棋子。落在金币上就收走它，每枚金币只计一次。求最多能收多少枚金币。`"T..C..C.."` 的答案是 `2`，同一枚棋子依次落在下标 `3`、`6`。

## 按下标对 3 取余

每一步加 3，所以下标对 3 取余的结果始终相同。棋盘因此分成 3 条独立的轨道。一个金币要能被收走，初始棋盘上它的左边必须有一枚与它同轨的棋子。下面的移动顺序能一次收齐所有满足条件的金币。

在每条轨道内，按棋子初始位置从右到左处理。每枚棋子一直向右走，直到下一步越界或落点被占。对任意满足条件的金币，找它左侧最近的同轨**初始**棋子。这枚棋子与金币之间原本就没有同轨棋子。轮到它移动时，金币右侧的棋子已经处理过，仍在金币右侧。它左侧的棋子还没动，也不会挡路。因此它一定能走到该金币。这个论证对每枚金币都成立，所以一次从左往右扫描原始棋盘就能计出最优值。

## Python 实现

```python
def max_coins(board: str) -> int:
    seen_token = [False] * 3
    collected = 0

    for index, cell in enumerate(board):
        lane = index % 3
        if cell == "T":
            seen_token[lane] = True
        elif cell == "C" and seen_token[lane]:
            collected += 1

    return collected


assert max_coins("T..C..C..") == 2
assert max_coins("T..C..T..C..C") == 3  # 同轨道有两枚棋子
assert max_coins("C..C") == 0           # 没有棋子
assert max_coins("T.C") == 0            # 金币和棋子的余数不同
assert max_coins("C..T..C") == 1        # 棋子只能右移
assert max_coins("TT.C") == 1           # 可以跳过其他轨道上的棋子
```

时间复杂度为 `O(n)`，额外空间为 `O(1)`。`seen_token` 记录的是已经扫描到的初始棋子位置，收走一枚金币后无需清空该标记。

上一题见 [06 · Trie 前缀搜索与自动补全](06-trie-prefix-autocomplete.md)。
