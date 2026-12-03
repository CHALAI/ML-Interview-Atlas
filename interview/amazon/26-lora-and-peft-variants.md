# Amazon 面试备考 · 26 LoRA 与 PEFT 变体

[同类练习与自测](../study/03-transformers.md#4-微调时追踪哪些权重在变)

**技术口试与实现练习 · RS / MLE · Medium**。一则记录（2026-03-29）提到 LoRA 和 PEFT。下面的 PyTorch 练习从冻结的线性层出发加入 LoRA，验证参数、梯度与合并输出，再讨论 rank、目标层和显存之间的取舍。

## 白板推导和 PyTorch 实现

对 `W₀[d_out,d_in]`，前向用 `W_eff = W₀ + (α/r)BA`。其中 `A[r,d_in]` 把输入投到低维，`B[d_out,r]` 再映回输出空间。冻结原权重与 bias，只训练 A、B。原矩阵有 `d_in·d_out` 个参数，适配器有 `r·(d_in+d_out)` 个。以 4,096 方阵和 `r=8` 为例，训练参数是 65,536 对 16,777,216，约占全量权重的 **0.39%**。LoRA 节省的是可训练参数、相应梯度和优化器状态，显存预算还要算基座和激活。 [LoRA 原论文](https://arxiv.org/abs/2106.09685)

```python
import torch
from torch import nn
from torch.nn import functional as F


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, rank: int, alpha: float):
        super().__init__()
        if rank < 1:
            raise ValueError("rank must be positive")
        self.base = base.requires_grad_(False)
        self.scale = alpha / rank
        self.a = nn.Parameter(base.weight.new_empty(rank, base.in_features))
        self.b = nn.Parameter(base.weight.new_zeros(base.out_features, rank))
        nn.init.kaiming_uniform_(self.a, a=5**0.5)

    def forward(self, x):
        return self.base(x) + self.scale * F.linear(F.linear(x, self.a), self.b)


torch.manual_seed(6)
block = nn.TransformerEncoderLayer(8, 2, dim_feedforward=16, dropout=0, batch_first=True)
block.requires_grad_(False)
x = torch.randn(2, 3, 8)
target = torch.randn_like(x)
baseline = block(x)
block.linear1 = LoRALinear(block.linear1, rank=2, alpha=4)
adapter = block.linear1
torch.testing.assert_close(block(x), baseline)
assert {name for name, p in block.named_parameters() if p.requires_grad} == {
    "linear1.a", "linear1.b",
}

optimizer = torch.optim.SGD([adapter.a, adapter.b], lr=0.1)
F.mse_loss(block(x), target).backward()
assert adapter.base.weight.grad is None and adapter.base.bias.grad is None
assert adapter.b.grad.abs().sum() > 0
assert torch.count_nonzero(adapter.a.grad) == 0  # 第一轮 B 仍是零。
optimizer.step()
optimizer.zero_grad()
F.mse_loss(block(x), target).backward()
assert adapter.a.grad.abs().sum() > 0
merged_weight = adapter.base.weight + adapter.scale * (adapter.b @ adapter.a)
torch.testing.assert_close(adapter(x), F.linear(x, merged_weight, adapter.base.bias))
```

示例用 Transformer 层的训练路径核对梯度。部署前，用支持适配器的推理路径对照输出，或先合并权重再对照。

## Rank、目标层和变体

**怎么起步？** 对常见 7B 级模型，可以从 `r ∈ {8,16,32}` 和 `α=2r` 的练习配置开始，后者把普通 LoRA 的倍率固定为 2。先固定 rank，对比只挂 Q/V 与再挂 K/O、MLP 的结果，再扫 rank 和学习率。rsLoRA 用 `α/√r`，切换时重新核对有效倍率。大域迁移或推理任务上，用相同数据和评估比较扩大目标层、提高 rank、部分解冻与全量微调，并分别测新任务与原有能力。 [rsLoRA 论文](https://arxiv.org/abs/2312.03732) · [PEFT LoRA 配置](https://huggingface.co/docs/peft/package_reference/lora)

**怎么和全量微调衔接？** 可以先全量微调得到领域基座，再冻结这个版本训练各任务适配器。若要沿某个 LoRA 结果继续全量微调，先把增量合并到它对应的基座版本，再解冻权重，用同一批输入核对合并前后的输出。

| 方法 | 改哪里 | 面试里的取舍 |
| --- | --- | --- |
| QLoRA | 冻结 4-bit NF4 基座，用 LoRA 更新。原论文用 BF16 计算，还量化部分量化常数 | 重点节省基座存储。实际峰值与耗时要看激活、反量化内核和硬件。 [论文](https://arxiv.org/html/2305.14314) |
| DoRA | 用 LoRA 改方向，额外训练每个输出通道的幅度 | 在相同 rank 下给更新多一条幅度自由度，另计范数运算和训练开销。 [论文 §4](https://arxiv.org/html/2402.09353#S4) |
| AdaLoRA | 用 SVD 形式参数化低秩更新，按重要性裁剪方向，动态分配各层的 rank 预算 | 预算固定但各层需求差异大时可试，需调裁剪时间表。 [论文](https://arxiv.org/abs/2303.10512) |
| IA³ | 用可学习向量逐通道缩放 K、V 与 FFN 的中间激活 | 可训练参数随通道数增长，留出集用来检验缩放形式是否够用。 [论文](https://arxiv.org/abs/2205.05638) |

**DoRA 怎么写？** 按 PyTorch 线性层的权重布局，令第 `i` 行 `uᵢ = (W₀ + ΔW)[i,:]`，有效行是 `mᵢ·uᵢ/‖uᵢ‖₂`。`mᵢ` 初始化为原行范数并参与训练。论文实现把分母的范数从梯度图分离，前向仍按当前 `uᵢ` 重算。 [DoRA §4.3](https://arxiv.org/html/2402.09353#S4.SS3)

```python
def dora_weight(w0, update, magnitude):
    direction = w0 + update
    norm = direction.norm(dim=1, keepdim=True).detach()
    return magnitude * direction / norm.clamp_min(torch.finfo(w0.dtype).tiny)


# 接在上面的 PyTorch 练习之后运行。
w0 = adapter.base.weight
magnitude = nn.Parameter(w0.norm(dim=1, keepdim=True))
torch.testing.assert_close(dora_weight(w0, torch.zeros_like(w0), magnitude), w0)
update = adapter.scale * (adapter.b @ adapter.a)
weight = dora_weight(w0, update, magnitude)
torch.testing.assert_close(weight.norm(dim=1, keepdim=True), magnitude)
```

这段 DoRA 练习显式构造有效矩阵，适合检查行范数和初始化。做真实训练的显存对比时，应测实际算子实现以及较长序列的激活开销。

**部署与 PPO。** 多租户可共用一个基座，按请求携带适配器 ID 并隔离运行。串行选择可用 `set_adapter`，支持的 LoRA 配置可用 `adapter_names` 混合推理，先核对变体和部署引擎。`add_weighted_adapter` 会生成组合适配器，`cat` 的新 rank 是各 rank 之和。稳定单版本可用 `merge_and_unload` 得到独立模型，量化配置先检查支持范围和合并前后精度。若用 PPO 更新 LoRA policy，policy 的适配器参与训练，基座和 reference 冻结。采样的旧 policy 也要绑定版本。 [PEFT · LoRA 前向源码](https://github.com/huggingface/peft/blob/main/src/peft/tuners/lora/layer.py) · [PEFT · 组合适配器源码](https://github.com/huggingface/peft/blob/main/src/peft/tuners/lora/model.py) · [PEFT · 合并与卸载](https://huggingface.co/docs/peft/main/conceptual_guides/lora)

上一题见 [25 · Science Application 开放题](25-science-application-ambiguous-problem.md)。
