# Amazon Interview Prep · 26 LoRA and PEFT Variants

[Related practice and self-checks](../study/03-transformers.md#4-track-which-weights-change-during-fine-tuning)

**Technical interview and implementation exercise · RS / MLE · Medium**. An interview report dated 2026-03-29 mentions LoRA and PEFT. The PyTorch exercise adds LoRA to a frozen linear layer, checks its parameters, gradients, and merged output, then examines the trade-offs among rank, target layers, and GPU memory.

## Whiteboard derivation and PyTorch implementation

For `W₀[d_out,d_in]`, the forward pass uses `W_eff = W₀ + (α/r)BA`. Here, `A[r,d_in]` projects the input into a lower-dimensional space, and `B[d_out,r]` projects it back into the output space. Freeze the original weights and bias and train only A and B. The original matrix has `d_in·d_out` parameters, and the adapter has `r·(d_in+d_out)`. For a 4,096 × 4,096 weight matrix and `r=8`, that is 65,536 trainable parameters versus 16,777,216, about **0.39%** of the full weight matrix. LoRA reduces the number of trainable parameters and the memory needed for their gradients and optimizer state. The GPU memory budget still includes the base model and activations. [Original LoRA paper](https://arxiv.org/abs/2106.09685)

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
assert torch.count_nonzero(adapter.a.grad) == 0  # B is still zero on the first pass.
optimizer.step()
optimizer.zero_grad()
F.mse_loss(block(x), target).backward()
assert adapter.a.grad.abs().sum() > 0
merged_weight = adapter.base.weight + adapter.scale * (adapter.b @ adapter.a)
torch.testing.assert_close(adapter(x), F.linear(x, merged_weight, adapter.base.bias))
```

The example checks gradients through a Transformer layer's training path. Before deployment, compare outputs through an inference path that supports adapters, or merge the weights first and then compare outputs.

## Rank, target layers, and variants

**Where do you start?** For a typical 7B-scale model, start with the practice settings `r ∈ {8,16,32}` and `α=2r`, which fix the standard LoRA multiplier at 2. Hold rank fixed and compare adapting Q/V alone with also adapting K/O and MLP layers, then sweep rank and learning rate. rsLoRA uses `α/√r`, so check the effective multiplier when switching. For a large domain shift or a reasoning task, use the same data and evaluation to compare targeting more layers, increasing rank, partially unfreezing the model, and full fine-tuning. Measure performance on the new task and retention of existing capabilities separately. [rsLoRA paper](https://arxiv.org/abs/2312.03732) · [PEFT LoRA configuration](https://huggingface.co/docs/peft/package_reference/lora)

**How do you combine LoRA with full fine-tuning?** You can fully fine-tune a domain-specific base model, freeze that version, and train adapters for individual tasks. To continue with full fine-tuning from a LoRA result, merge the update into the corresponding base-model version, then unfreeze the weights. Verify pre- and post-merge outputs on the same inputs.

| Method | What it changes | Trade-offs to discuss |
| --- | --- | --- |
| QLoRA | Freezes a 4-bit NF4 base model and trains LoRA updates. The original paper uses BF16 computation and also quantizes some of the quantization constants | The main saving is base-model storage. Actual peak memory and runtime depend on activations, dequantization kernels, and hardware. [Paper](https://arxiv.org/html/2305.14314) |
| DoRA | Uses LoRA to adjust direction and learns an additional magnitude per output channel | Adds a magnitude degree of freedom at the same rank. Account for norm computation and training overhead. [Paper §4](https://arxiv.org/html/2402.09353#S4) |
| AdaLoRA | Parameterizes the low-rank update in SVD form, prunes directions by importance, and allocates the rank budget dynamically across layers | Try it when the budget is fixed and layers have very different needs. The pruning schedule needs tuning. [Paper](https://arxiv.org/abs/2303.10512) |
| IA³ | Uses learnable vectors to rescale K, V, and intermediate FFN activations channel by channel | Trainable parameters scale with the number of channels. Use a held-out set to check whether this form of scaling is expressive enough. [Paper](https://arxiv.org/abs/2205.05638) |

**How do you implement DoRA?** With PyTorch's linear weight layout, let row `i` be `uᵢ = (W₀ + ΔW)[i,:]`. The effective row is `mᵢ·uᵢ/‖uᵢ‖₂`. Initialize `mᵢ` to the original row norm and train it. In the paper's implementation, the denominator norm is detached from the gradient graph. The forward pass still recomputes the norm from the current `uᵢ`. [DoRA §4.3](https://arxiv.org/html/2402.09353#S4.SS3)

```python
def dora_weight(w0, update, magnitude):
    direction = w0 + update
    norm = direction.norm(dim=1, keepdim=True).detach()
    return magnitude * direction / norm.clamp_min(torch.finfo(w0.dtype).tiny)


# Run this after the PyTorch exercise above.
w0 = adapter.base.weight
magnitude = nn.Parameter(w0.norm(dim=1, keepdim=True))
torch.testing.assert_close(dora_weight(w0, torch.zeros_like(w0), magnitude), w0)
update = adapter.scale * (adapter.b @ adapter.a)
weight = dora_weight(w0, update, magnitude)
torch.testing.assert_close(weight.norm(dim=1, keepdim=True), magnitude)
```

This DoRA exercise constructs the effective matrix explicitly, which lets you check the row norms and initialization. To compare training memory in practice, measure the actual operator implementation and activation memory for longer sequences.

**Deployment and PPO.** Multiple tenants can share one base model, with each request carrying an adapter ID and running in isolation. Use `set_adapter` for serial adapter selection. Supported LoRA configurations can run mixed-adapter inference with `adapter_names`. Check the variant and serving engine first. `add_weighted_adapter` creates a combined adapter. The new rank for `cat` is the sum of the component ranks. For a stable single version, `merge_and_unload` produces a standalone model. For quantized configurations, check which combinations are supported and compare numerical accuracy before and after merging. If PPO updates a LoRA policy, train the policy adapter and freeze the base model and reference policy. Track the version of the old policy that generated the samples. [PEFT · LoRA forward source](https://github.com/huggingface/peft/blob/main/src/peft/tuners/lora/layer.py) · [PEFT · Combined adapter source](https://github.com/huggingface/peft/blob/main/src/peft/tuners/lora/model.py) · [PEFT · Merge and unload](https://huggingface.co/docs/peft/main/conceptual_guides/lora)

See the previous exercise, [25 · Open-Ended Science Application Problem](25-science-application-ambiguous-problem.md).
