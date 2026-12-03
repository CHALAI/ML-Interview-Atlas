# Apple 面试备考 · 06 从零实现图像滤波

[同类练习与自测](../study/02-ml-foundations.md#4-用形状和证据定位故障)

**MLE · Medium**。材料标为单次报告，日期为 2025-12-02。正文称现场第 3 轮，阶段字段标为 `phone-screen`。

## 题目与约定

给定一张图和一个二维核，滑动窗口，对每个位置计算窗口与核的加权和。互相关直接使用原核，数学卷积先沿高和宽翻转核。高斯等中心对称核在两种操作下结果一样，验证时用非对称核。下方实现默认做互相关，灰度图用 `(H, W)`，彩色图用 `(H, W, C)`，同一个核独立处理每个通道。

- `stride` 是两个空间轴共用的正整数步长，默认为 1。
- `valid` 只取完整窗口。对每个轴，输入长为 `N`、核长为 `K`、步长为 `s` 时，输出长为 `(N - K) // s + 1`。此实现遇到 `K > N` 会报错。
- `same` 用零填充，输出长为 `ceil(N / s)`，因此步长为 1 时保留原高宽。令输出长为 `O`，总填充量为 `max((O - 1) * s + K - N, 0)`。将其尽量均分到两侧，余出来的一格放在下侧或右侧。

## NumPy 实现

像素和核在乘法前转成 `float64`，累加结果也保留为浮点。Sobel 等导数滤波会产生负值，计算梯度时保留符号。需要输出 `uint8` 图像时才裁剪到 `[0, 255]`，然后转换类型。

```python
from operator import index

import numpy as np


def filter2d(image, kernel, *, padding="same", stride=1, convolution=False):
    image = np.asarray(image, dtype=np.float64)
    kernel = np.asarray(kernel, dtype=np.float64)
    if image.ndim not in (2, 3) or image.size == 0:
        raise ValueError("expected a nonempty (H, W) or (H, W, C) image")
    if kernel.ndim != 2 or kernel.size == 0:
        raise ValueError("expected a nonempty 2D kernel")
    stride = index(stride)
    if stride < 1:
        raise ValueError("stride must be positive")

    grayscale = image.ndim == 2
    if grayscale:
        image = image[..., None]
    height, width, channels = image.shape
    kh, kw = kernel.shape

    if padding == "same":
        out_height = (height + stride - 1) // stride
        out_width = (width + stride - 1) // stride
        pad_h = max((out_height - 1) * stride + kh - height, 0)
        pad_w = max((out_width - 1) * stride + kw - width, 0)
        top, left = pad_h // 2, pad_w // 2
        image = np.pad(
            image, ((top, pad_h - top), (left, pad_w - left), (0, 0)), mode="constant"
        )
    elif padding == "valid":
        if kh > height or kw > width:
            raise ValueError("kernel is larger than the unpadded image")
        out_height = (height - kh) // stride + 1
        out_width = (width - kw) // stride + 1
    else:
        raise ValueError("padding must be 'same' or 'valid'")

    if convolution:
        kernel = kernel[::-1, ::-1]
    weights = kernel[..., None]
    output = np.empty((out_height, out_width, channels), dtype=np.float64)
    for row in range(out_height):
        i = row * stride
        for col in range(out_width):
            j = col * stride
            patch = image[i : i + kh, j : j + kw]
            output[row, col] = (patch * weights).sum(axis=(0, 1))
    return output[..., 0] if grayscale else output


image = np.array([[1, 2], [3, 4]], dtype=np.uint8)
kernel = np.array([[1, 2], [0, -1]])
np.testing.assert_array_equal(filter2d(image, kernel, padding="valid"), [[1]])
np.testing.assert_array_equal(
    filter2d(image, kernel, padding="valid", convolution=True), [[9]]
)
np.testing.assert_array_equal(filter2d(image, kernel), [[1, 2], [11, 4]])
color = np.stack((image, image * 2), axis=-1)
np.testing.assert_array_equal(filter2d(color, kernel, stride=2), [[[1, 2]]])
rectangle = np.arange(1, 16).reshape(3, 5)
np.testing.assert_array_equal(
    filter2d(rectangle, [[1, 1]], stride=2),
    [[3, 7, 5], [23, 27, 15]],
)

falling_edge = np.array([[255, 0, 0]], dtype=np.uint8)
gradient = filter2d(falling_edge, [[-1, 0, 1]], padding="valid")
np.testing.assert_array_equal(gradient, [[-255.0]])
image_u8 = np.clip(gradient, 0, 255).astype(np.uint8)
np.testing.assert_array_equal(image_u8, [[0]])
```

## 复杂度与追问

矩形样例的输出高宽为 `ceil(3/2) × ceil(5/2) = 2 × 3`，右侧独有一格零填充，故末列分别为 5 和 15。用这个例子检查偶数宽的核和非单位步长，可捕捉在左侧多补一格造成的对齐偏移。

输出为 `H_out × W_out × C` 时，滤波耗时 `O(H_out W_out C kH kW)`。浮点转换和零填充各线性扫描对应的数组。空间主要来自浮点输入、填充后的图像和输出，每次乘法另用 `O(C kH kW)` 临时空间。

- `sliding_window_view` 可以得到窗口视图，按步长抽取窗口，再批量归约。广播乘法会物化所有窗口的乘积。`im2col` 则把每个窗口展开成矩阵的一行，交给矩阵乘法，显式展开也有内存成本。[NumPy 滑窗文档](https://numpy.org/doc/stable/reference/generated/numpy.lib.stride_tricks.sliding_window_view.html)
- 若 `K = v hᵀ`，可先做水平一维滤波，再做垂直一维滤波。以步长 1 为例，单通道耗时从 `O(HW kH kW)` 降为 `O(HW (kH + kW))`。大核可考虑 FFT，先补零以求线性卷积，再按输出约定裁剪。
- 常见核有 `3×3` 均值核 `ones / 9`，高斯近似 `[1, 2, 1]` 的外积除以 16，以及 Sobel 横向梯度核 `[[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]`。纵向核取转置，梯度幅值可用 `np.hypot(gx, gy)`。

上一题见 [05 · 在线文本分类与词向量更新](05-online-token-classification.md)。
