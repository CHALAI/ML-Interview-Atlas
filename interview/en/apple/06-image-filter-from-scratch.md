# Apple Interview Prep · 06 Image Filtering from Scratch

[Related practice and self-checks](../study/02-ml-foundations.md#4-debug-from-shapes-and-evidence)

**MLE · Medium**. The material cites a single report dated 2025-12-02. The body describes the third onsite round, while the stage field says `phone-screen`.

## Problem and conventions

Given an image and a two-dimensional kernel, slide a window over the image and compute a weighted sum of its pixels at each position. Cross-correlation uses the kernel as given. Mathematical convolution first flips it along both spatial axes. Centrally symmetric kernels, such as a Gaussian kernel, give the same result under both operations, so use an asymmetric kernel to test the difference. The implementation below defaults to cross-correlation. It accepts grayscale images in `(H, W)` layout and color images in `(H, W, C)` layout, and applies the same kernel independently to each channel.

- `stride` is a positive integer step size shared by both spatial axes. It defaults to 1.
- `valid` keeps only complete windows. On each axis, for an input length of `N`, a kernel length of `K`, and a stride of `s`, the output length is `(N - K) // s + 1`. This implementation raises an error when `K > N`.
- `same` uses zero padding and produces an output length of `ceil(N / s)`, preserving the original height and width when the stride is 1. Let `O` be the output length. The total padding is `max((O - 1) * s + K - N, 0)`. Split it as evenly as possible between the two sides, and put any extra pixel on the bottom or right.

## NumPy implementation

Convert the pixels and kernel to `float64` before multiplying, and keep the accumulated results in floating point. Derivative filters such as Sobel can produce negative values, so keep their sign when computing gradients. Clip to `[0, 255]` and cast only when you need a `uint8` output image.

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

## Complexity and follow-up questions

The rectangular example has output height and width `ceil(3/2) × ceil(5/2) = 2 × 3`. Its single column of zero padding lies on the right, so the entries in the last column are 5 and 15. This example combines an even-width kernel with a non-unit stride and catches the shift caused by assigning the extra padding to the left.

For an output of shape `H_out × W_out × C`, filtering takes `O(H_out W_out C kH kW)` time. Floating-point conversion and zero padding each take time linear in the size of the array involved. The floating-point input, padded image, and output account for most of the memory. Each multiplication uses an additional `O(C kH kW)` of temporary space.

- Use `sliding_window_view` to get a window view, select windows according to the stride, and reduce them in a batch. Broadcast multiplication materializes the products for all windows. `im2col` flattens each window into a row of a matrix and uses matrix multiplication. Explicitly materializing those rows also costs memory. [NumPy sliding window documentation](https://numpy.org/doc/stable/reference/generated/numpy.lib.stride_tricks.sliding_window_view.html)
- If `K = v hᵀ`, apply a horizontal one-dimensional filter followed by a vertical one. At stride 1, the per-channel time drops from `O(HW kH kW)` to `O(HW (kH + kW))`. For a large kernel, consider an FFT. Zero-pad first to obtain linear convolution, then crop according to the desired output convention.
- Common kernels include the `3×3` mean filter `ones / 9`, a Gaussian approximation given by the outer product of `[1, 2, 1]` with itself divided by 16, and the horizontal Sobel gradient kernel `[[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]`. Take the transpose for the vertical kernel and compute the gradient magnitude with `np.hypot(gx, gy)`.

See the previous problem, [05 · Online Text Classification and Word Embedding Updates](05-online-token-classification.md).
