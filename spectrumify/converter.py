"""Spectrumify conversion pipeline.

1. Normalise input to RGB.
2. Downscale to the target width (Lanczos) preserving aspect ratio.
3. Quantize every pixel to the selected palette (vectorised numpy).
4. Upscale by ``pixel_scale`` with nearest-neighbour for the pixel-art look.
"""

from __future__ import annotations

from typing import Tuple

import numpy as np
from PIL import Image

from .palette import (
    BW_THRESHOLD,
    PALETTE_16,
    PALETTE_BW,
    PALETTE_GRAY,
    get_palette,
    normalize_color_mode,
)

# Pillow >=9.1 exposes the new ``Image.Resampling`` namespace. The old
# ``Image.LANCZOS`` alias is deprecated since Pillow 10 and scheduled for
# removal — this shim keeps us working on every Pillow that ComfyUI ships.
try:  # pragma: no cover - exercised by whichever Pillow is installed
    _LANCZOS = Image.Resampling.LANCZOS
    _NEAREST = Image.Resampling.NEAREST
except AttributeError:  # pragma: no cover - legacy Pillow fallback
    _LANCZOS = Image.LANCZOS  # type: ignore[attr-defined]
    _NEAREST = Image.NEAREST  # type: ignore[attr-defined]

SIZE_PRESETS = {
    "SMALL": 80,
    "MEDIUM": 153,
    "BIG": 256,
}

MIN_PIXEL_SCALE = 1
MAX_PIXEL_SCALE = 16


def _target_dimensions(width: int, height: int, target_width: int) -> Tuple[int, int]:
    """Return ``(new_w, new_h)`` for ``target_width`` preserving aspect ratio."""

    if width <= 0 or height <= 0:
        raise ValueError(f"image dimensions must be positive, got {(width, height)}")
    new_w = max(1, int(target_width))
    ratio = height / float(width)
    new_h = max(1, int(round(new_w * ratio)))
    return new_w, new_h


def _ensure_rgb(img: Image.Image) -> Image.Image:
    """Return a RGB copy of ``img`` handling alpha/gray/palette inputs."""

    if img.mode == "RGB":
        return img
    if img.mode == "RGBA":
        # Composite over white to avoid black halos on transparent pixels.
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[-1])
        return background
    return img.convert("RGB")


def quantize_image(img: Image.Image, color_mode: str) -> Image.Image:
    """Return a new PIL image quantised to the palette of ``color_mode``.

    Vectorised with numpy so it stays fast even on larger inputs. The
    input image is converted to RGB implicitly when needed.
    """

    mode = normalize_color_mode(color_mode)
    rgb = _ensure_rgb(img)
    arr = np.asarray(rgb, dtype=np.int32)

    if mode == "bw":
        lum = (
            0.299 * arr[..., 0]
            + 0.587 * arr[..., 1]
            + 0.114 * arr[..., 2]
        )
        mask = (lum > BW_THRESHOLD).astype(np.uint8) * 255
        out = np.stack([mask, mask, mask], axis=-1).astype(np.uint8)
        return Image.fromarray(out, mode="RGB")

    palette = PALETTE_GRAY if mode == "gray" else PALETTE_16
    pal = np.array(palette, dtype=np.int32)  # (N, 3)

    flat = arr.reshape(-1, 3)
    # distance matrix — safe at the target widths (<=256px) used by the node.
    diff = flat[:, None, :] - pal[None, :, :]
    dists = np.einsum("ijk,ijk->ij", diff, diff)
    idx = dists.argmin(axis=1)
    out_flat = pal[idx].astype(np.uint8)
    out = out_flat.reshape(arr.shape)
    return Image.fromarray(out, mode="RGB")


def spectrumify_image(
    img: Image.Image,
    target_width: int,
    color_mode: str,
    pixel_scale: int = 4,
) -> Image.Image:
    """Full Spectrumify pipeline on a PIL image.

    Args:
        img: Source image (any PIL mode).
        target_width: Width in pixels to downscale to (aspect preserved).
        color_mode: ``"16"``, ``"gray"`` or ``"bw"`` (aliases accepted).
        pixel_scale: Integer factor in ``[1, 16]`` for the final nearest
            upscale. Defaults to ``4``.

    Returns:
        A new RGB :class:`PIL.Image.Image` with the spectrumified result.
    """

    if not isinstance(img, Image.Image):
        raise TypeError("img must be a PIL.Image.Image instance")

    scale = int(pixel_scale)
    if scale < MIN_PIXEL_SCALE or scale > MAX_PIXEL_SCALE:
        raise ValueError(
            f"pixel_scale must be between {MIN_PIXEL_SCALE} and {MAX_PIXEL_SCALE}"
        )

    rgb = _ensure_rgb(img)
    new_w, new_h = _target_dimensions(rgb.width, rgb.height, target_width)

    if (new_w, new_h) != rgb.size:
        rgb = rgb.resize((new_w, new_h), _LANCZOS)

    quantized = quantize_image(rgb, color_mode)

    final_w = new_w * scale
    final_h = new_h * scale
    if scale == 1:
        return quantized
    return quantized.resize((final_w, final_h), _NEAREST)


__all__ = [
    "MAX_PIXEL_SCALE",
    "MIN_PIXEL_SCALE",
    "PALETTE_16",
    "PALETTE_BW",
    "PALETTE_GRAY",
    "SIZE_PRESETS",
    "quantize_image",
    "spectrumify_image",
]
