# Google Interview Prep · 10 Cut a Necklace to Split D and R Evenly

[Related practice and self-checks](../study/01-algorithms.md#sliding-windows-runs-and-rings)

**Coding exercise · MLE L4 · Hard.** Based on an interview report dated May 3, 2026. This exercise interprets an even split as giving each half the same number of beads of each type.

Given a circular necklace containing equal numbers of `D` and `R` beads and no other types, find two cuts that divide it into segments of equal length, with equal counts of `D` across the segments and equal counts of `R` across the segments. The cuts are given as bead indices, where `i` means a cut just before bead `i`.

Confirm with the interviewer whether “equal counts of D and R” means the counts of each type match across the two segments or the number of `D` beads equals the number of `R` beads within each segment. The two readings are equivalent when the necklace has equally many `D` and `R` beads and the segments are the same length. An intact necklace needs two cuts. If the clasp has already been opened and fixes one cut, the only possible second cut is directly opposite it. In that case, a solution exists exactly when `n` is a positive multiple of 4 and the first `n // 2` beads starting at the clasp contain exactly `n // 4` beads of type `D`.

## Sliding window

Let `n` be the total number of beads and `h = n // 2`. Each segment must contain `n // 4` beads of type `D` and the same number of type `R`, so `n` must be a positive multiple of 4. Equal numbers of `D` and `R` beads around the circle guarantee only that `n` is even. For example, `DDDRRR` cannot be split evenly by bead type.

Let `f(i)` count the `D` beads in the circular window of length `h` starting at index `i`. The windows starting at `0` and `h` are complementary, so `f(0) + f(h) = h`. Either one of these counts already equals the target `h // 2`, or the counts lie on opposite sides of the target. Each slide removes one bead and adds one bead, so the count changes by at most 1 and must reach the target along the way. At that point, the two ends of the window are the cuts. The other half also contains `n // 4` beads of each type.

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

It suffices to check starting indices from `0` through `h`. That range includes both complementary windows from the proof. If the clasp is fixed, check only the window starting at `0`. The time complexity is `O(n)`, and the extra space complexity is `O(1)`.

See the previous problem, [05 · Top-K Frequent Keys in Large Logs](05-top-k-frequent.md).
