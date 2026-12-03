# Google Interview Prep · 15 Decode String

[Related practice and self-checks](../study/01-algorithms.md#parsing-validation-and-segmentation)

**Coding exercise · MLE/SWE · Medium**. The source report is dated 2026-07-29.

Expand each `k[group]` to `k` copies of the decoded `group`. Groups can nest, and `k` can have multiple digits. The input is guaranteed to be valid and contains only lowercase English letters, square brackets, and digits representing positive repetition counts. Brackets are balanced, and an opening bracket immediately follows each repetition count. The implementation can rely on these guarantees. [LeetCode 394 · Decode String](https://leetcode.com/problems/decode-string/)

## Save the outer state on a stack

Use `chunks` to store the decoded pieces at the current nesting level. On a digit, accumulate it in `count`. On `[`, push `(count, chunks)` onto the stack and start collecting the inner pieces. On `]`, the current level is complete. Join its pieces, pop the stack to restore the outer level, and append the repeated string as one piece at that level. Append letters directly to the current level. After the scan, join the outermost pieces.

In `3[a2[c]]`, the first `]` expands `c` into `cc` and appends it after the outer `a`. The second `]` repeats `acc` three times to produce `accaccacc`.

## Python implementation

```python
def decode_string(s: str) -> str:
    stack: list[tuple[int, list[str]]] = []
    chunks: list[str] = []
    count = 0

    for char in s:
        if "0" <= char <= "9":
            count = count * 10 + int(char)
        elif char == "[":
            stack.append((count, chunks))
            chunks = []
            count = 0
        elif char == "]":
            group = "".join(chunks)
            repeat, chunks = stack.pop()
            chunks.append(group * repeat)
        else:
            chunks.append(char)

    return "".join(chunks)


assert decode_string("3[a]2[bc]") == "aaabcbc"
assert decode_string("2[abc]3[cd]ef") == "abcabccdcdcdef"
assert decode_string("3[a2[c]]") == "accaccacc"
assert decode_string("12[x]") == "x" * 12
assert decode_string("2[2[ab]]x3[y]") == "ababababxyyy"
```

Let `n` be the input length, `L` the output length, and `C` the total number of characters copied while joining and repeating at each `]`. Scanning and producing the final output take `O(n + L)` time. Including intermediate copies, total time is `O(n + L + C)`. Peak space is `O(n + L)`, including the output. For example, nest `1[a` to a depth of `d`, append `m` copies of `b`, and close all brackets. Each level joins its own `a` to the inner result, so the length-`m` suffix is copied `d` times.

## Follow-ups

- If the syntax changes to `(group){k}`, save the outer pieces when you reach `(`. After `)`, parse the following `{k}` and append the expanded result to the outer level.
- If escapes are supported, tokenize the input first to distinguish syntax from literal characters. For example, pass `\[` to the decoder as a literal opening bracket.
- If the output can be very large, first build a syntax tree with repetition nodes that store the count and subtree. Then traverse the tree and emit the output in chunks. If there is an output quota, compute lengths from the bottom up first. Saturate addition and multiplication at `limit + 1` to detect an oversized result without constructing the full string during the check. Use `100[100[a]]` to test whether the decoder can reject an over-quota input before allocating 10,000 characters.

See the previous exercise, [14 · Multi-Source BFS](14-multi-source-bfs.md).
