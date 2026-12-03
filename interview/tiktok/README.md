# TikTok / ByteDance MLE 与 RS 面试备考

[学习路线](../study/README.md) · [English](../en/tiktok/README.md)

从其他公司的题型切换过来时，可先看统一的 [面试备考总览](../README.md)。

## 概览

TikTok 官方招聘 FAQ 说明流程随岗位、团队和地区变化。Early Careers 的典型流程是简历筛选、适用时完成在线测评、团队面试，以及通过后的 offer。具体岗位采用的测评、轮次和安排由招聘联系人告知。官方面试建议包括熟悉岗位说明、准备相关经历，以及说明为什么想加入。 [TikTok 招聘 FAQ](https://lifeattiktok.com/faq/?language=en) · [Early Careers FAQ](https://lifeattiktok.com/earlycareers/faq/?language=en) · [官方面试准备建议](https://lifeattiktok.com/interview)

本册面经涵盖 TikTok 的 Ads / Search、推荐、USDS 等背景，也收录 ByteDance 电商、AML 等团队的案例。候选人提到的轮次包括 OA、电面、现场编码或设计、研究讨论和招聘经理面试。有的技术筛选先追论文或简历，接着考 ML 基础和手写代码。OA 篇对应一则 RS 实习测评记录。目录里的题意来自面经，细化的输入约定、示例和解法供练习。

## 先准备行为面、项目与研究讨论

- **行为面与团队匹配。** 按分歧、模糊目标、失败、优先级和影响力整理真实故事。每个故事保留一个你亲自做的决定，以及可核对的结果。准备一个不同于常用项目的备用故事。和招聘经理聊交付时说清自己掌握了哪些决策，和更高层讨论时先交代用户问题、投入和已验证的影响，再根据追问补技术。中英文都用同一组事实练开场。
- **MLE 项目深挖。** 给两三个项目各做一张卡。用一条样本或请求串起数据、标签、特征、模型、损失、线上行为和告警。准备复现一个失败，说明当时排除了哪个假设，最后靠什么对照证实。成效要能说出基线、分母、时间窗口和用户切片。估算和实测分别标注。
- **RS 论文与安全项目。** 选一项自己能够讲透的贡献，用问题、主张、关键实验和限制开场。准备一组有竞争力的替代设计，以及控制预算、数据与评价口径的实验。安全项目补上策略或标签定义、误拒与漏拦成本、人工复核和灰度停止条件。把「我决定并实现的部分」说具体。

## 按面试形式找笔记

### 行为面和项目讨论

- [10 · 简历项目深挖](10-project-resume-deep-dive.md)
- [11 · 招聘经理终轮与行为面](11-hiring-manager-final-behavioral.md)
- [13 · LLM 安全项目深挖](13-llm-safety-project-deep-dive.md)

### 手写编码

- [01 · 手写注意力与二元交叉熵](01-self-attention-and-cross-entropy.md)
- [02 · K 个一组反转链表](02-reverse-nodes-k-group.md)
- [03 · 数组中的第 K 大元素](03-kth-largest-quickselect.md)
- [04 · 递减收益鱼塘的最大渔获](04-decaying-fishing-ponds.md)
- [06 · MinStack、MaxStack 与流式中位数](06-stacks-and-streaming-median.md)

### 在线测评

- [05 · CodeSignal ML / RS 综合 OA](05-codesignal-ml-oa.md)

### 系统设计

- [07 · 内容审核系统设计](07-content-moderation-system-design.md)
- [08 · Agent 工具调用系统设计](08-agent-tool-use-system-design.md)
- [09 · 召回到排序的动态 K](09-dynamic-k-retrieval.md)

### ML 基础口试

- [12 · MLE 基础口试](12-mle-oral-fundamentals.md)
