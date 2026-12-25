# ML Interview Atlas

**机器学习工程师与研究科学家面试实战指南。** 73 篇中英双语笔记，涵盖 Google、Apple、TikTok 和 Amazon。每篇都附上同类练习，方便你在换一个条件后，再试一次自己的解法。

[English](README.md) · [从 35 分钟入门练习开始](interview/study/README.md) · [按公司查阅](interview/README.md)

**[在线模拟练习](https://chalai.github.io/ML-Interview-Atlas/#zh/practice)** · [中英文题库](https://chalai.github.io/ML-Interview-Atlas/#zh/bank) · [排序实验](https://chalai.github.io/ML-Interview-Atlas/#zh/lab) · [Python 编程练习](practice/coding/README.zh-CN.md) · [离线版](https://github.com/CHALAI/ML-Interview-Atlas/releases/tag/v1.0.0)

## 先做一轮 20 分钟练习

试着讲清楚跨分片检索怎样合并候选、带冷却时间的烤箱怎样分配，以及怎样比较同一批读者的两次阅读用时。先写下自己的推理，再看参考解法。根据三项标准记录本次自评，系统会安排下次复习。

[![模拟练习页面，包含计时器、作答区、提示和三题练习清单](practice/atlas.zh.png)](https://chalai.github.io/ML-Interview-Atlas/#zh/practice)

73 篇笔记各配一道原创双语题，可按主题或公司筛选。另有 8 道可在本地运行的 [Python 编程题](practice/coding/README.zh-CN.md)，含起步代码、参考实现和 71 个检查点。[查看使用方法和数据说明](practice/README.md#中文使用说明)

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
