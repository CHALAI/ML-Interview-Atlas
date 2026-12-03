# Google 面试备考 · 15 字符串解码

[同类练习与自测](../study/01-algorithms.md#解析校验与切分)

**编程练习 · MLE/SWE · Medium**。材料报告日期为 2026-07-29。

把每个 `k[group]` 展开为 `group` 的解码结果重复 `k` 次。组可以嵌套，`k` 可以有多位。题目保证输入合法，只包含小写英文字母、方括号和用于表示正整数重复次数的数字。方括号成对出现，每个重复次数后面紧跟一个左括号，实现可以直接依赖这些条件。[LeetCode 394 · Decode String](https://leetcode.com/problems/decode-string/)

## 用栈保存外层状态

用 `chunks` 保存当前层已经解码的片段。读到数字就把它累积到 `count`，读到 `[` 就把 `(count, chunks)` 压栈并开始收集内层片段。读到 `]` 时，当前层已经收集完整。先拼接片段，再弹栈恢复外层，把重复后的字符串作为一个片段接在外层末尾。字母直接追加到当前层，扫描结束后拼接最外层片段。

以 `3[a2[c]]` 为例，第一个 `]` 把 `c` 展开为 `cc`，接在外层的 `a` 后面。第二个 `]` 把 `acc` 重复三次，得到 `accaccacc`。

## Python 实现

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

设输入长度为 `n`、输出长度为 `L`、各次遇到 `]` 时为拼接与重复所复制的字符总数为 `C`。扫描和最终输出的时间为 `O(n + L)`，计入中间复制后的总时间为 `O(n + L + C)`，峰值空间为 `O(n + L)`（含输出）。例如 `1[a` 嵌套 `d` 层后接 `m` 个 `b` 并闭合所有括号，每层都会把自己的 `a` 和内层结果拼起来，长度为 `m` 的后缀会被复制 `d` 次。

## 追问

- 如果语法改为 `(group){k}`，读到 `(` 时保存外层片段，读到 `)` 后先解析随后的 `{k}`，再把展开结果追加到外层。
- 如果支持转义，可以先用词法分析区分结构符号与字面字符。例如 `\[` 应作为普通左方括号交给解码器。
- 如果输出可能很大，可以先建语法树，用重复节点保存次数和子树，再遍历树并分块输出。若有输出配额，先自底向上计算长度。加法和乘法用 `限额 + 1` 作饱和值即可判断超限，避免在检查阶段就构造完整字符串。练习用 `100[100[a]]` 检查能否在分配 10,000 个字符前拒绝超过限额的输入。

上一题见 [14 · 多源 BFS](14-multi-source-bfs.md)。
