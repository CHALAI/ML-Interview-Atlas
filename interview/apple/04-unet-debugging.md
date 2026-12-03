# Apple 面试备考 · 04 U-Net 调试

[同类练习与自测](../study/02-ml-foundations.md#4-用形状和证据定位故障)

**MLE · Medium · phone screen**。材料标为单次报告，日期为 2026-02-25。

## 题目与四处检查

修复给定的 PyTorch U-Net，使其符合原论文图 1 的示例。输入是 NCHW 排列的单张灰度图 `(1, 1, 572, 572)`，输出是 `(1, 2, 388, 388)`。尺寸取决于题设的输入、卷积 padding 和类别配置。 [Ronneberger 等，2015，图 1](https://arxiv.org/abs/1505.04597)

1. **输入张量**。测试应传入 `torch.randn(1, 1, 572, 572)`。每个 `3×3` valid 卷积在高、宽上各减 2，连续两层各减 4。`2×2`、步长 2 的池化将高、宽减半，解码端的 `2×2`、步长 2 转置卷积将两者翻倍。
2. **解码器布尔开关**。从 `forward` 确认布尔值控制哪个分支，再核对拼接后的通道数与下一层卷积的 `in_channels`。第一层转置卷积把 `1024` 通道降到 `512`，与 `512` 通道的 skip 沿 `dim=1` 拼接得到 `1024`。纯双线性上采样保留 `1024` 通道，拼接后是 `1536`。如果卷积声明接收 `1024` 通道，题中 `bilinear` 开关应设为 `False`。两种分支都要支持时，可按各自拼接宽度配置卷积。拼接前先把编码器 skip 中心裁剪到上采样后的 `H×W`，例如 `64×64 → 56×56`。
3. **最终卷积核**。用 `nn.Conv2d(64, num_classes, kernel_size=1)` 逐像素映射通道，保留 `388×388`。若误写成无 padding 的 `3×3`，输出会缩到 `386×386`。
4. **类别数**。按题意设 `num_classes=2`，每个像素输出细胞与背景的两个 logits。`CrossEntropyLoss` 直接接收这两个 logits，类别索引标签为 `torch.long`，形状 `[N, H, W]`。若题目约定单通道二分类表述，`BCEWithLogitsLoss` 使用一个 logit 和同形状 `[N, 1, H, W]` 的浮点 0/1 标签。 [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) · [PyTorch BCEWithLogitsLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html)

**再核对标签对齐。** 若原标注与输入图一样大，取与输出所覆盖的中央区域对齐的标签。原论文这个配置从 `572×572` 输出 `388×388`，因此每边裁 `(572−388)/2 = 92` 个像素。训练时保证图像与标签经过同样的空间变换，离散类别掩码用最近邻重采样。

## 尺寸追踪

表中省略固定的批次维 `N=1`，用 `C×S²` 表示 `C×S×S`。逐块打印输入、上采样后、拼接后与输出的形状，在第一处偏差定位问题。

| 阶段 | `C×H×W` |
| --- | --- |
| 输入 | `1×572²` |
| 编码 1，两次卷积 | `1×572² → 64×570² → 64×568²` |
| 编码 2，池化和两次卷积 | `64×284² → 128×282² → 128×280²` |
| 编码 3，池化和两次卷积 | `128×140² → 256×138² → 256×136²` |
| 编码 4，池化和两次卷积 | `256×68² → 512×66² → 512×64²` |
| 瓶颈，池化和两次卷积 | `512×32² → 1024×30² → 1024×28²` |
| 解码 1，上采样、裁剪拼接、两次卷积 | `512×56² → 1024×56² → 512×54² → 512×52²` |
| 解码 2，同上 | `256×104² → 512×104² → 256×102² → 256×100²` |
| 解码 3，同上 | `128×200² → 256×200² → 128×198² → 128×196²` |
| 解码 4，同上 | `64×392² → 128×392² → 64×390² → 64×388²` |
| 输出，`1×1` 卷积 | `2×388²` |

## PyTorch 示例

只取最后一级解码和分割头，按比例缩小特征通道，保留表中的空间尺寸。两种上采样方式分别拼出 4 与 6 个通道，因此各自按实际通道数构建卷积。

```python
import torch
from torch import nn


class DecoderBlock(nn.Module):
    def __init__(self, decoder_channels, skip_channels, *, bilinear=False):
        super().__init__()
        if bilinear:
            self.up = nn.Upsample(scale_factor=2, mode="bilinear", align_corners=False)
            up_channels = decoder_channels
        else:
            up_channels = skip_channels
            self.up = nn.ConvTranspose2d(decoder_channels, up_channels, 2, stride=2)

        self.refine = nn.Sequential(
            nn.Conv2d(up_channels + skip_channels, skip_channels, 3),
            nn.ReLU(),
            nn.Conv2d(skip_channels, skip_channels, 3),
            nn.ReLU(),
        )

    def forward(self, decoder, skip):
        decoder = self.up(decoder)
        height, width = decoder.shape[-2:]
        skip_height, skip_width = skip.shape[-2:]
        if skip_height < height or skip_width < width:
            raise ValueError("skip is smaller than the upsampled tensor")
        top = (skip_height - height) // 2
        left = (skip_width - width) // 2
        skip = skip[..., top : top + height, left : left + width]
        return self.refine(torch.cat((skip, decoder), dim=1))


decoder = torch.randn(1, 4, 196, 196)
skip = torch.randn(1, 2, 568, 568)
full_target = torch.zeros(1, 572, 572, dtype=torch.long)
full_target[:, 250:350, 250:350] = 1
target = full_target[:, 92:-92, 92:-92]

for bilinear, concat_channels in ((False, 4), (True, 6)):
    block = DecoderBlock(4, 2, bilinear=bilinear)
    head = nn.Conv2d(2, 2, kernel_size=1)
    assert block.refine[0].in_channels == concat_channels
    logits = head(block(decoder, skip))
    assert logits.shape == (1, 2, 388, 388)
    loss = nn.CrossEntropyLoss()(logits, target)
    loss.backward()
    assert torch.isfinite(loss) and torch.isfinite(head.weight.grad).all()
```

上一题见 [03 · 查询图像相似度搜索](03-query-image-similarity-search.md)。
