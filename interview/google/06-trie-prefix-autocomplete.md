# Google 面试备考 · 06 Trie 前缀搜索与自动补全

**SWE · Medium**。材料记录频次为 Medium，最近一次为 2026-07-02，出现在技术筛选和 onsite coding。

给定一组词，返回所有以查询串开头的词，默认按字典序。例：词库 `["apple", "app", "apricot", "banana"]`，查询 `"ap"`，得到 `["app", "apple", "apricot"]`。面试官说「输入几个字母」时，先确认这些字母必须位于词首，还是允许匹配词的中间。[LC 208](https://leetcode.com/problems/implement-trie-prefix-tree/) · [LC 1268](https://leetcode.com/problems/search-suggestions-system/)

## Python 实现

沿字符走到前缀对应的节点，再用 DFS 收集这个节点下面的词。节点记录完整词来表示词尾，同时省去输出时重建字符串。先收集当前节点上的词，子节点按字典序的逆序压栈，出栈时就会先遍历字典序较早的分支。

```python
class TrieNode:
    def __init__(self):
        self.children: dict[str, TrieNode] = {}
        self.word: str | None = None


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.word = word

    def _find(self, prefix: str) -> TrieNode | None:
        node = self.root
        for char in prefix:
            child = node.children.get(char)
            if child is None:
                return None
            node = child
        return node

    def search(self, word: str) -> bool:
        node = self._find(word)
        return node is not None and node.word is not None

    def search_prefix(self, prefix: str, limit: int | None = None) -> list[str]:
        if limit is not None and limit <= 0:
            return []
        start = self._find(prefix)
        if start is None:
            return []

        matches = []
        stack = [start]
        while stack:
            node = stack.pop()
            if node.word is not None:
                matches.append(node.word)
                if len(matches) == limit:
                    break
            for char in sorted(node.children, reverse=True):
                stack.append(node.children[char])
        return matches


trie = Trie()
for word in ["apple", "app", "apricot", "banana"]:
    trie.insert(word)

assert trie.search("app")
assert not trie.search("ap")
assert trie.search_prefix("ap") == ["app", "apple", "apricot"]
assert trie.search_prefix("app", limit=1) == ["app"]
assert trie.search_prefix("z") == []
```

设词库总字符数为 `S`，建树耗时和空间均为 `O(S)`。定位前缀耗时 `O(|prefix|)`。收集阶段按访问的节点和边计费，再加各节点对子字符排序的开销。字母表大小固定时，访问 `V` 个节点只需 `O(V)`。空前缀从根开始，重复插入同一个词只会保留一条结果。

## 常见追问

- **每输入一个字母就给出前三个推荐。** 如果词库相对固定且查询很多，先按字典序对词去重并排序。插入时沿路径给每个节点保留最早到达的 3 个词。查询时每输入一个字符就往下走一步，直接取节点缓存。代价是每个节点要为候选列表保留额外空间。
- **按词频排名。** 先定并列规则，比如频次相同按字典序。静态词频可以按排名顺序预建每节点的候选。频次可下降或词可删除时，需要从其他候选补足，只有原来的 Top-K 缓存不够。
- **删除与模糊搜索。** 删除先清掉该词的词尾标记，再向上清理无子节点、也不再是词尾的节点。若允许一次编辑，先问允许替换、插入、删除中的哪些操作，以及对齐的是整个词还是词的开头。

上一题见 [05 · 大日志中的 Top-K 高频键](05-top-k-frequent.md)。
