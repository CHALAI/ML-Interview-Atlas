# ML Interview Atlas

**机器学习工程师与研究科学家面试实战指南。** 73 篇中英双语笔记，涵盖 Google、Apple、TikTok 和 Amazon。每篇都附上同类练习，方便你在换一个条件后，再试一次自己的解法。

[English](README.md) · [从 35 分钟入门练习开始](interview/study/README.md) · [按公司查阅](interview/README.md)

## 一次请求，值得给多少个候选打分？

召回给出 `a, b, c, d` 四个候选，完整排序的前两名是 `d, b`。只把前两个候选送去排序，打分量减半，第一名也被漏掉了。能不能在排序之前，判断哪些请求值得多算几个候选？

[![在 500 个留作测试的合成请求上，固定给 8 个候选打分，保留了完整排序前两名的 95.8%。自适应策略平均给 7.94 个候选打分，保留率为 93.3%。](interview/labs/retrieval-budget.zh.png)](interview/labs/retrieval-budget.ipynb)

在**候选预算实验**里，你会先手算四个候选，用校准集选出动态调整候选数的规则，再找到一条它判断失误的测试请求。这次模拟中，两种策略的平均打分量接近，自适应策略的第 95 百分位却达到 15 个候选，固定策略始终是 8 个。用 Python 3 的 Jupyter 内核和标准库即可复现。 [打开双语实验笔记本](interview/labs/retrieval-budget.ipynb)

## 按面试目标选路线

| 准备哪一轮 | 从这里开始 | 合上资料后试着做什么 |
| --- | --- | --- |
| 编码面试 | [算法](interview/study/01-algorithms.md) · [ML 基础](interview/study/02-ml-foundations.md) | 手算一个小例子，实现后改一条约束，再测一次。 |
| ML 系统设计 | [系统设计](interview/study/04-ml-systems.md) · [Transformer 与推理](interview/study/03-transformers.md) | 给定延迟预算，画出一次请求的路径，说清哪项测量结果会改变你的设计。 |
| 研究或项目深挖 | [项目与论文答辩](interview/study/05-interview-practice.md) | 从自己的工作中选一张图，讲清它支持哪项结论，再设计一个可能推翻这个结论的实验。 |

各公司概览标明面试记录与练习假设。题解、参考实现和合成实验都可以用来复练。 [Google / DeepMind](interview/google/README.md) · [Apple](interview/apple/README.md) · [TikTok / ByteDance](interview/tiktok/README.md) · [Amazon](interview/amazon/README.md)
