# Google 与 Google DeepMind 面试备考

[学习路线](../study/README.md) · [English](../en/google/README.md)

[跨公司备考总览](../README.md)

## 概览

这组笔记面向机器学习工程师（MLE）和研究科学家（RS）。Google MLE 可以按算法编码、机器学习口述和系统设计三条线练。研究岗要能把问题、方法和证据连成一条线，并解释为什么替代方案可能成立。

- **Google。** 申请后由招聘团队评估匹配并联系候选人。这组经历记录涉及招聘测评、技术筛选、现场编码或系统设计、ML 专业讨论和行为面。准备时把这些当作可能出现的模块，具体顺序和轮数看岗位邀请。Google 的远程面试指南也说明工具会因面试形式而异。 [Google Careers · 申请流程](https://support.google.com/googlecareers/answer/6095391) · [Google · 远程面试指南](https://services.google.com/fh/files/misc/general_virtual_interviews_candidate_resource.pdf)
- **Google DeepMind。** 官方给出的典型流程为初聊、技能面、终面和招聘决定。技能面和准备要求随岗位而变。这里收录的 RS 论文陈述与答辩来自一则经历，可用它来练解释贡献、证据与局限。 [Google DeepMind · 面试流程](https://deepmind.google/careers/) · [Google DeepMind · 面试指南](https://storage.googleapis.com/deepmind-media/DeepMind.com/Assets/Docs/interviewing-at-google-deepmind.pdf)

## 先准备行为、项目和研究素材

先选一个你亲手做过的 ML 项目，准备 90 秒和 5 分钟两个版本，都讲清个人决策、比较基线、测量口径和一个失败案例。如果准备 RS 论文讨论，再选一项能答辩的研究工作，带上一项核心结果、一项局限和一个能区分两种解释的后续实验。行为面另准备协作分歧、困难反馈和信息不全时的决定，练习用 STAR 说明你做了什么、结果如何验证。 [Google DeepMind · 面试指南](https://storage.googleapis.com/deepmind-media/DeepMind.com/Assets/Docs/interviewing-at-google-deepmind.pdf)

| 模块 | 练习目标 |
| --- | --- |
| [17 · 行为面试（Googliness）](17-googliness-behavioral.md) | 从真实经历准备 STAR 故事和追问证据 |
| [18 · ML 基础与研究深挖](18-ml-domain-deep-dive.md) | 练白板推导、方向题，以及从概念回到自己的项目 |
| [20 · DeepMind RS 论文陈述与答辩](20-deepmind-research-paper-defense.md) | 练研究动机、替代设计、限制与答辩 |
| [19 · 招聘测评（Google Hiring Assessment）](19-google-hiring-assessment.md) | 了解记录中的非编程测评形式，用原创职场判断场景练习 |

## 具体技术练习

先做静态版本，再练追问改变一项约束。例如岛屿题改成逐步加陆地，Top-K 改成内存受限，信号传播改成最多拆一处障碍。设计题先定主指标和护栏，再从数据、模型、服务和线上验收走完一轮。各篇中的明确输入约定和示例用于练习，候选人记录中的变体以正文说明为准。

### 算法与数据结构

| 练习 | 重点 |
| --- | --- |
| [01 · 区间调度与资源分配](01-interval-scheduling.md) | 约定端点重合，再区分最少资源与时间安排 |
| [03 · 岛屿数量](03-number-of-islands.md) | 四邻接搜索，追问逐步加入陆地 |
| [05 · 大日志中的 Top-K 高频键](05-top-k-frequent.md) | 候选选择方法、外部排序与按键分片 |
| [10 · 切开项链，平分 D 和 R](10-necklace-equal-halves.md) | 环形窗口、等分可行条件 |
| [11 · 单调步长子数组的元素和](11-sum-good-subarrays.md) | 按右端点累计贡献，处理方向变化 |
| [12 · 用 runTest 找出所有坏对](12-find-all-bad-pairs.md) | 找出组内无坏对的分组，再比较组间配对和 oracle 调用量 |
| [13 · 常数时间查询区间内是否有重复](13-range-duplicate-check.md) | 上次出现位置、区间查询预处理 |
| [14 · 多源 BFS 与信号传播](14-multi-source-bfs.md) | 最近源、不可达点和全局共享的障碍移除选择 |
| [15 · 字符串解码](15-decode-string.md) | 嵌套栈、重复计数与输出长度 |

### ML 系统设计

- 用 Watch-next 推荐练候选召回、排序目标和线上评估。 [16 · ML 系统设计](16-ml-system-design.md)
