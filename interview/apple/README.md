# Apple · MLE / RS 面试备考

[学习路线](../study/README.md) · [English](../en/apple/README.md)

[返回总目录与通用准备](../README.md)

## 概览

先按目标团队选准备重点。Apple 的官方 ML 与 AI 岗位页涵盖视觉、搜索与知识、语音、基础模型和 ML 计算基础设施。申请偏 Vision 的岗位，可以优先练图像张量、检索和模型调试。搜索或 Siri 相关岗位可以优先练相关性、证据核验和产品指标。基础设施岗位可以从存储、数据吞吐和容量切进项目。 [Apple Careers · Machine Learning and AI](https://www.apple.com/careers/us/work-at-apple/teams/machine-learning-and-ai.html)

本目录的面经记录了技术电面、现场编码或系统设计，以及 hiring manager（HM）讨论。电面有手写 ML、调试现有模型和只谈方案的例子。项目深挖也可能发生在 HM 的技术筛选里。准备前向 recruiter 核实当前约到的轮次、是否需要现场编码，以及能否使用 NumPy、PyTorch 或已有骨架。目录里的题目来自面经，题设没给出的输入约定、容量数字和自测案例会在笔记中说明。

## 行为面和项目深挖先准备什么

- **团队匹配。** 准备一个「为什么这个团队」的具体回答。把岗位描述里的一项产品任务与自己交付过的工作连起来，再说清一个相关约束，例如端侧时延、标注成本、隐私或线上稳定性。
- **行为面。** 用真实经历准备一次优先级冲突、一次跨组阻塞和一次技术判断失误。交代自己当时掌握的信息、采取的动作、与谁对齐及结果如何核对。结果最好带上基线、时间窗口与分母。调试故事可以从一个真实的日志信号讲起。
- **项目深挖。** 先练一分钟架构图，沿请求路径讲一个自己写过的接口，再沿数据路径讲清训练、评估和发布。准备一处失败复现和一条能推翻原判断的对照。研究项目可把实验设定、最强基线与有效范围放在同一张卡上。

- 把协作、冲突和技术决策练成可追问的故事。 [16 · 优先级、协作与团队匹配](16-behavioral-prioritization-stakeholder-fit.md)
- 用架构图、真实接口和失败复现说明个人贡献。 [19 · ML 系统代码库深挖](19-ml-systems-codebase-deep-dive.md)

## 技术练习

### ML 编码与调试

- [02 · 词袋相似度搜索](02-bag-of-words-search.md) — 从原始文本构建稀疏词袋，按余弦相似度返回 top-k。
- [03 · 查询图像相似度搜索](03-query-image-similarity-search.md) — 分批编码图库，对查询归一化并取最近图像。
- [04 · U-Net 调试](04-unet-debugging.md) — 对照论文给定的输入输出追踪尺寸，核对上采样和跳跃连接。
- [05 · 在线文本分类与词向量更新](05-online-token-classification.md) — 从流式标签做一步 SGD，解释固定词桶的冲突。
- [06 · 从零实现图像滤波](06-image-filter-from-scratch.md) — 写出滑动核操作，明确卷积、互相关和边界处理。
- [07 · Transformer 多头注意力与掩码](07-transformer-attention-masks.md) — 跟踪张量形状，实现 padding 和因果掩码。
- [08 · 向量化 K-Means](08-vectorized-kmeans.md) — 完成向量化分配和更新，约定空簇和收敛条件。

### 通用编码与数据结构

- [01 · Kubernetes 服务过滤与依赖链](01-kubernetes-service-dependencies.md) — 处理属性过滤、上游和下游遍历，再讨论如何提供查询工具。
- [13 · 支持快照的键值存储](13-snapshot-map.md) — 用版本历史支持常数时间创建快照和历史查询。

### 系统设计

- [09 · 大规模媒体迁移与 GPU 数据管线](09-media-transfer-to-ml-compute.md) — 先算传输带宽，再设计可验收的入库和训练取数。
- [10 · RAG 聊天机器人](10-rag-chatbot-system-design.md) — 讲清摄取、检索、答案证据和权限变化后的行为。
- [11 · 流式聊天系统](11-streaming-chat-system-design.md) — 明确会话、停止生成、断线恢复与延迟指标。
- [12 · App Store 搜索](12-app-store-search.md) — 从召回与排序讲到冷启动、安装归因和线上验收。
- [14 · Apple News 搜索（无 ML）](14-apple-news-search-no-ml.md) — 用倒排索引、手写规则和稳定分页做首版。
- [15 · Siri 基于工具证据的语音回答](15-siri-grounded-response.md) — 用工具结果生成可核验的短答，并处理证据不足。

### ML 口试与场景讨论

- [17 · ML 基础与模型排错](17-ml-fundamentals-model-debugging.md) — 练基础概念、广告排序和线上指标异常排查。
- [18 · 数据中心存储需求预测](18-data-center-storage-forecasting.md) — 从预测口径和回测出发，讨论跨中心训练和新中心冷启动。
