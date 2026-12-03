# Amazon Interview Prep · 15 Morse Code Encoding, Decoding, and Word Break

[Related practice and self-checks](../study/01-algorithms.md#parsing-validation-and-segmentation)

**MLE / RS / RE · Hard · Phone screen, live coding.** Based on an interview report dated 2026-03-21. In this exercise, the input alphabet is lowercase `a–z`. When delimiters are present, whitespace separates letter codes. When there are no delimiters, use a supplied vocabulary to recover a single word or a sequence of words. Each vocabulary word can be used repeatedly. [ITU-R M.1677-1 · Alphabet](https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-1-200910-I%21%21PDF-E.pdf#page=4)

## From the Alphabet to Feasible Split Points

1. **Encoding and delimited decoding.** Use a letter-to-code lookup table for encoding and a code-to-letter table for decoding. The delimited encoding of `cab` is `-.-. .- -...`, which becomes `-.-..--...` when concatenated.
2. **Recovering a single word.** Encode the vocabulary in advance and map each Morse code string to every matching word. Both `a` and `et` encode to `.-`, so return both. If the interviewer asks for any one match, choose one of the candidates.
3. **Enumerating word sequences.** Build a graph over signal indices. An edge `i → j` means `signal[i:j]` encodes a vocabulary word, and one edge can correspond to multiple words. Work backward from the end to mark which indices can reach it, then backtrack from the start. Follow only split points that permit a complete decoding, and yield a word sequence when you reach the end.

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

`hi` and `ish` encode to six and nine dots, respectively. The signal in the interview report contains dashes, so it has no solution with this vocabulary. A signal of 15 dots produces two valid orders and checks that the code retains both results.

**Complexity.** Let `n` be the signal length and `S` the set of distinct encoded word lengths. Given `S`, the dynamic program tries at most `O(n·|S|)` split points. Accounting for the per-character cost of Python slicing and hashing, preprocessing takes at most `O(n + n·Σ_{w∈S} w)` time. The graph has `O(n)` nodes and stores at most `O(n·|S|)` edges, reusing word lists from the index. Backtracking time grows with the total number of words in the output, and the number of solutions can be exponential. You can also cache every suffix sentence with `solve(i)`, which requires space for those cached sentences. The generator above uses an explicit stack of depth at most `O(n)` and yields results one at a time, so it can handle very long paths. [LC 140 · Word Break II](https://leetcode.com/problems/word-break-ii/)

See the previous question, [14 · Minimum Inventory Redistribution Cost on a Ring](14-minimum-redistribution-cost-on-a-ring.md).
