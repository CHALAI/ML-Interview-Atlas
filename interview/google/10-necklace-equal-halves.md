# Google 面试备考 · 10 切开项链，平分 D 和 R

[同类练习与自测](../study/01-algorithms.md#滑动窗口连续段与环)

**编程练习 · MLE L4 · Hard**。材料来自 2026-05-03 的一条面经，练习采用两段分别平分每种珠子的约定。

给定一条只含 `D` 和 `R` 的环形项链，整条项链的 `D` 和 `R` 一样多。找两个切口，把项链分成等长的两段，且两段的 `D` 数相同、`R` 数也相同。切口用珠子下标表示，`i` 表示在第 `i` 颗珠子之前切。

先向面试官确认「D/R 数量相等」指两段之间分别相等，还是每段内部 `D = R`。在整条项链 `D = R` 且两段等长的前提下，两种读法等价。完整的环需要两个切口。若扣环已经打开并固定了一个接缝，只能在正对面再切一刀。此时有解当且仅当从接缝出发的前 `n // 2` 颗珠子恰有 `n // 4` 个 `D`，且 `n` 是正的 4 的倍数。

## 滑动窗口

设 `n` 为珠子总数，`h = n // 2`。每一段都得有 `n // 4` 个 `D` 和同样多的 `R`，所以 `n` 必须是正的 4 的倍数。整圈有一样多的 `D` 和 `R` 只保证了 `n` 为偶数，例如 `DDDRRR` 无法平分每种珠子。

令 `f(i)` 为从下标 `i` 开始、长度为 `h` 的环形窗口中的 `D` 数。窗口 `0` 和窗口 `h` 恰好互补，因此 `f(0) + f(h) = h`，两端要么已有一个等于目标 `h // 2`，要么分居目标两侧。窗口每移动一步只移出一颗珠子、移入一颗珠子，`D` 数最多变化 1，所以途中必定命中目标。命中后，窗口两端就是切口，剩下的半圈也各有 `n // 4` 个 `D` 和 `R`。

```python
def equal_necklace_cuts(necklace: str) -> tuple[int, int] | None:
    n = len(necklace)
    if n == 0 or n % 4 != 0:
        return None

    half = n // 2
    if necklace.count("D") != half or necklace.count("R") != half:
        return None

    target = n // 4
    d_count = sum(necklace[i] == "D" for i in range(half))
    for start in range(half + 1):
        end = (start + half) % n
        if d_count == target:
            return start, end
        d_count += int(necklace[end] == "D") - int(necklace[start] == "D")
    return None


assert equal_necklace_cuts("DRDR") == (0, 2)
assert equal_necklace_cuts("DDRR") == (1, 3)
assert equal_necklace_cuts("DDDRRR") is None
assert equal_necklace_cuts("DDDDRRRR") == (2, 6)
assert equal_necklace_cuts("DDDR") is None
```

只需检查起点 `0` 到 `h`。这已经覆盖证明里的两扇互补窗口。如果固定扣环，算法只需检查起点 `0` 的那扇窗口。时间复杂度 `O(n)`，额外空间复杂度 `O(1)`。

上一题见 [05 · 大日志中的 Top-K 高频键](05-top-k-frequent.md)。
