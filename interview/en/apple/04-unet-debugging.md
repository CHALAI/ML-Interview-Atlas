# Apple Interview Prep · 04 U-Net Debugging

[Related practice and self-checks](../study/02-ml-foundations.md#4-debug-from-shapes-and-evidence)

**MLE · Medium · phone screen**. The source identifies this as a single report dated 2026-02-25.

## Prompt and four checks

Fix the provided PyTorch U-Net to match the example in Figure 1 of the original paper. The input is a single grayscale image in NCHW layout, `(1, 1, 572, 572)`, and the output is `(1, 2, 388, 388)`. These dimensions depend on the input, convolution padding, and class configuration in the prompt. [Ronneberger et al. (2015), Figure 1](https://arxiv.org/abs/1505.04597)

1. **Input tensor.** The test should pass `torch.randn(1, 1, 572, 572)`. Each `3×3` valid convolution reduces the height and width by 2, so two consecutive layers reduce each by 4. `2×2` pooling with stride 2 halves both dimensions, and a `2×2` transposed convolution with stride 2 doubles them in the decoder.
2. **Decoder Boolean flag.** Check `forward` to see which branch the flag selects, then match the concatenated channel count to the next convolution's `in_channels`. The first transposed convolution reduces `1024` channels to `512`. Concatenating with the `512`-channel skip tensor along `dim=1` yields `1024` channels. Bilinear upsampling alone keeps `1024` channels, so concatenation yields `1536`. If the convolution expects `1024` channels, set the prompt's `bilinear` flag to `False`. To support both branches, configure the convolution using the concatenated channel count for each branch. Before concatenation, center-crop the encoder skip tensor to the upsampled `H×W`, for example `64×64 → 56×56`.
3. **Final convolution kernel.** Use `nn.Conv2d(64, num_classes, kernel_size=1)` to map channels at each pixel while preserving `388×388`. A `3×3` convolution with no padding would shrink the output to `386×386`.
4. **Number of classes.** Set `num_classes=2` as specified to produce two logits per pixel, one for cell and one for background. `CrossEntropyLoss` takes these logits directly and expects `torch.long` class-index targets of shape `[N, H, W]`. If the prompt specifies a single-channel binary formulation, `BCEWithLogitsLoss` uses one logit per pixel and floating-point 0/1 targets with the same `[N, 1, H, W]` shape. [PyTorch CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) · [PyTorch BCEWithLogitsLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCEWithLogitsLoss.html)

**Check target alignment as well.** If the original annotations match the input image size, crop them to the central region covered by the output. In this configuration, the original paper maps `572×572` to `388×388`, so crop `(572−388)/2 = 92` pixels from each side. During training, apply the same spatial transforms to the image and its annotations, and use nearest-neighbor resampling for discrete class masks.

## Shape trace

The table omits the fixed batch dimension `N=1` and uses `C×S²` for `C×S×S`. Print the input, upsampled, concatenated, and output shapes for each block and find where the first mismatch occurs.

| Stage | `C×H×W` |
| --- | --- |
| Input | `1×572²` |
| Encoder 1, two convolutions | `1×572² → 64×570² → 64×568²` |
| Encoder 2, pooling and two convolutions | `64×284² → 128×282² → 128×280²` |
| Encoder 3, pooling and two convolutions | `128×140² → 256×138² → 256×136²` |
| Encoder 4, pooling and two convolutions | `256×68² → 512×66² → 512×64²` |
| Bottleneck, pooling and two convolutions | `512×32² → 1024×30² → 1024×28²` |
| Decoder 1, upsample, crop and concatenate, then two convolutions | `512×56² → 1024×56² → 512×54² → 512×52²` |
| Decoder 2, same operations | `256×104² → 512×104² → 256×102² → 256×100²` |
| Decoder 3, same operations | `128×200² → 256×200² → 128×198² → 128×196²` |
| Decoder 4, same operations | `64×392² → 128×392² → 64×390² → 64×388²` |
| Output, `1×1` convolution | `2×388²` |

## PyTorch example

This example keeps the last decoder stage and the segmentation head. It scales down the feature channel counts while preserving the spatial dimensions in the table. After concatenation, the two upsampling methods yield 4 and 6 channels respectively, so each branch builds its convolution with the corresponding input channel count.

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

See the previous problem, [03 · Query Image Similarity Search](03-query-image-similarity-search.md).
