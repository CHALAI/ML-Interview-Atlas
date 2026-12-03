# Amazon 面试备考

[学习路线](../study/README.md) · [English](../en/amazon/README.md)

## 概览

这组笔记面向 Applied Scientist、RS 和 MLE，另收录了少量 SDE 在线测评（OA）的练习。Amazon 的 Applied Scientist 官方指南把申请、技术电面和面试 loop 列为主要环节。指南描述技术电面通常为 60 分钟，依岗位可能安排一到两轮，loop 为四轮、每轮 55 分钟。考察内容包括解题与编码、知识深度与广度、技术分享，以及基于 Leadership Principles 的行为讨论。具体安排以岗位和邀请为准。 [Applied Scientist 官方备考指南](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/applied-scientist)

SDE 校园招聘有单独的 OA 指南。目录里的在线测评和个别候选人记录中的 FAR 读论文、开放式业务讨论，适合在确认面试安排时作为备考分支。涉及单场时长、追加小题和系统参数的内容，按各篇标出的面经记录或练习设定阅读。 [SDE 校园 OA 官方备考指南](https://atoz.amazon/en-us/jobs/hiring-process/online-assessment/university/software-development-engineer) · [跨公司通用准备](../README.md)

## 先准备行为面、项目与论文

- **Leadership Principles。** 先选一个自己推动过的决定、一次有证据的失败和一次分歧。把每段经历写成 STAR，补上个人行动、基线、结果和归因限制。用同一项目应对 Customer Obsession、Dive Deep 或 Deliver Results 时，按追问选择对应的决定和证据。 [Amazon 官方 Leadership Principles](https://www.aboutamazon.com/about-us/leadership-principles) · [19 · Leadership Principles 行为题](19-leadership-principles-behavioral.md)
- **GenAI。** 准备成功、失败和方案取舍三段经历。说明工具在哪一步给出了什么结果，你如何核验，哪些指标或失败样本改变了决策。讲多轮助手时，画出状态和工具边界，补上超时和错误输出的回归验证。 [18 · GenAI 使用与失败复盘](18-genai-usage-behavioral.md)
- **项目深挖。** 准备 90 秒和三分钟两个版本。先交代问题、基线、你的决策和可核对的结果，再沿数据、目标函数、对照实验和上线代价下钻。把实测效果与容量估算分别标清。 [20 · Applied Scientist / MLE 项目深挖](20-ml-project-deep-dive.md)
- **读论文与技术讨论。** 有指定论文时，先准备一张架构图、一个最关键的消融和一个同预算的后续实验。练习从论文证据推出部署时要测的延迟、吞吐和显存。 [24 · FAR 读论文与技术讨论](24-paper-read-deepseek-v3.md)

## 编码与 OA

- 反向依赖图、影响传播，以及拓扑排序与环检测。 [01 · 服务下线与拓扑排序](01-service-shutdown-topological-sort.md)
- 在小仓库中复现问题、缩小范围并验证修复。 [02 · AI 助手辅助的仓库修复](02-ai-assistant-repo-bug-fix.md)
- 用区间前缀和处理稀疏坐标，比较原始总额后再取模。 [03 · 连续 K 个钱袋的最大金额](03-max-money-k-consecutive-bags.md)
- 实现固定时间窗计数，追问可变窗口和迟到事件。 [06 · 广告近期点击计数](06-recent-ad-click-counter.md)
- 区分直属平均和全层级平均，后序聚合总额与人数。 [10 · 组织树薪资汇总](10-org-chart-salary-aggregation.md)
- 推导分桶状态转移，回溯边界，再讨论单调凸包。 [11 · GPU 文档分桶 DP](11-bucket-batching-dp.md)
- 递归处理对象与数组，明确子集并返回错误路径。 [12 · 递归 Schema 校验](12-recursive-schema-validation.md)
- 从守恒式推出顺逆两个方向的线性时间算法。 [14 · 环形仓库调货的最小成本](14-minimum-redistribution-cost-on-a-ring.md)
- 处理相同摩斯码的多种解码，再枚举单词切分。 [15 · 摩斯码编解码与 Word Break](15-morse-code-word-break.md)

## 机器学习编程

- 对照完整前向、增量前向和不同共享头数。 [04 · 多头注意力、KV Cache 与 GQA](04-multi-head-attention-kv-cache.md)
- 实现过程奖励聚合和组内归一化。 [05 · GRPO Notebook 练习](05-grpo-notebook-exercise.md)
- 按轴计算均值和方差，推导极大似然分母。 [07 · NumPy 均值、方差与极大似然](07-numpy-mean-and-variance-mle.md)
- 用循环版与向量化重采样对照均值分布和区间。 [08 · Bootstrap 均值与置信区间](08-bootstrap-mean-confidence-interval.md)
- 写出数值稳定的激活、归一化和带遮罩注意力。 [09 · 手写 Sigmoid、Softmax 与 Attention](09-handwrite-sigmoid-softmax-attention.md)
- 构造双向配对 logits，检查梯度和旋转不变性。 [13 · 手写 PyTorch InfoNCE](13-handwritten-infonce-pytorch.md)

## 系统设计与开放题

- 从召回讲到重排，设计共享库存下的线上实验。 [16 · 搜索排序与线上实验](16-search-ranking-experimentation.md)
- 估算语料吞吐，设计去重策略、可复现分片与训练读取。 [17 · 分布式训练数据管线](17-distributed-training-data-pipeline.md)
- 从业务澄清走到可检验的假设和最小实验。 [25 · Science Application 开放题](25-science-application-ambiguous-problem.md)

## 技术口试

- 写清注意力缩放和 RoPE，比较掩码与缓存开销。 [21 · Transformer 与 Attention 深挖](21-transformer-attention-deep-dive.md)
- 用公式说明回归、森林、优化器和 A/B 功效的假设。 [22 · 机器学习广度口试](22-ml-breadth-orals.md)
- 定义 CTR 归因并分析冷启动、稀疏特征与提升口径。 [23 · 音乐推荐与 CTR 建模](23-music-recommendation-ctr.md)
- 比较低秩预算、量化、目标层和适配器部署。 [26 · LoRA 与 PEFT 变体](26-lora-and-peft-variants.md)
- 对照 token 与序列裁剪、参考 KL 和 rollout 成本。 [27 · RLHF 中的 PPO、GRPO 与 GSPO](27-rlhf-ppo-grpo-gspo.md)
