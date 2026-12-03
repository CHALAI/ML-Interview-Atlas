# Amazon 面试备考 · 15 摩斯码编解码与 Word Break

[同类练习与自测](../study/01-algorithms.md#解析校验与切分)

**MLE / RS / RE · Hard · 电面、现场编码**。材料为 2026-03-21 的一则记录。练习约定输入字母为小写 `a–z`，有分隔符时用空白分开字母码，无分隔符时用给定词表恢复单词或词序列。词表中的词可以重复使用。 [ITU-R M.1677-1 字母表](https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-1-200910-I%21%21PDF-E.pdf#page=4)

## 从字母表到可行切点

1. **编码与带分隔符解码。** 分别查字母到码、码到字母两张表。`cab` 带分隔符时编码为 `-.-. .- -...`，拼接后为 `-.-..--...`。
2. **还原一个单词。** 把词表预编码为 `摩斯码 → 所有匹配单词`。例如 `a` 和 `et` 都编码为 `.-`，应返回两者。若面试只要求任意一个，则从候选里选一个。
3. **枚举多个单词。** 对信号下标建图，`i → j` 表示 `signal[i:j]` 是某个词的编码，这条边可对应多个词。先从末尾逆向标记能走到终点的下标，再从起点回溯。每个分支只沿可完成的切点走，到达末尾时产出一组单词。

```python
from string import ascii_lowercase

codes = (
    ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- "
    "-. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.."
).split()
MORSE = dict(zip(ascii_lowercase, codes, strict=True))
LETTERS = {code: letter for letter, code in MORSE.items()}


def encode(word, separator=""):
    return separator.join(MORSE[letter] for letter in word)


def decode_delimited(signal):
    return "".join(LETTERS[code] for code in signal.split())


def build_index(vocabulary):
    index = {}
    for word in sorted(set(vocabulary)):
        if not word:
            raise ValueError("vocabulary words must be nonempty")
        index.setdefault(encode(word), []).append(word)
    return index


def decode_word(signal, index):
    return tuple(index.get(signal, ()))


def decode_sentences(signal, index):
    lengths = sorted({len(code) for code in index})
    n = len(signal)
    reachable = [False] * (n + 1)
    reachable[n] = True
    edges = [[] for _ in range(n + 1)]
    for start in range(n - 1, -1, -1):
        for width in lengths:
            end = start + width
            if end > n:
                break
            if reachable[end]:
                words = index.get(signal[start:end])
                if words:
                    edges[start].append((end, words))
        reachable[start] = bool(edges[start])

    def choices(start):
        return ((end, word) for end, words in edges[start] for word in words)

    if n == 0:
        yield ()
        return
    path = []
    stack = [choices(0)]
    while stack:
        move = next(stack[-1], None)
        if move is None:
            stack.pop()
            if path:
                path.pop()
            continue
        end, word = move
        if end == n:
            yield (*path, word)
        else:
            path.append(word)
            stack.append(choices(end))


assert encode("cab") == "-.-..--..."
assert decode_delimited(encode("cab", " ")) == "cab"

index = build_index(["a", "et", "a"])
assert decode_word(".-", index) == ("a", "et")
assert set(decode_sentences(".-.-", index)) == {
    ("a", "a"), ("a", "et"), ("et", "a"), ("et", "et")
}

index = build_index(["hi", "ish"])
assert list(decode_sentences("....--.....", index)) == []
assert set(decode_sentences("." * 15, index)) == {("hi", "ish"), ("ish", "hi")}
assert list(decode_sentences("", index)) == [()]
assert next(decode_sentences("." * 1_500, build_index(["e"]))) == ("e",) * 1_500
```

`hi` 和 `ish` 分别编码为 6 个点和 9 个点。材料里的信号含横杠，对这个词表无解。15 个点能验证两种合法顺序，也能检查代码是否保留了所有结果。

**复杂度。** 设信号长度为 `n`，词码的不同长度集合为 `S`。整理出 `S` 后，动态规划最多尝试 `O(n·|S|)` 个切点。计入 Python 切片和哈希的字符成本，预处理时间上界为 `O(n + n·Σ_{w∈S} w)`。图用 `O(n)` 个节点，最多保留 `O(n·|S|)` 条边，并复用索引中的词列表。回溯时间随输出的总词数增长，解的数量最坏为指数级。也可用 `solve(i)` 缓存所有后缀句子，需为缓存的句子额外留空间。上面的生成器用一个最多 `O(n)` 深的显式栈逐条返回结果，能处理很长的单一路径。 [LC 140 · Word Break II](https://leetcode.com/problems/word-break-ii/)

上一题见 [14 · 环形仓库调货的最小成本](14-minimum-redistribution-cost-on-a-ring.md)。
