"""Spectrumify core package: ZX Spectrum pixel-art pipeline for ComfyUI.

Exposes the palette primitives, the conversion pipeline, the GIF exporter
and the tensor<->PIL helpers used by the ComfyUI node.
"""

from __future__ import annotations

from .palette import (
    BW_THRESHOLD,
    PALETTE_16,
    PALETTE_BW,
    PALETTE_GRAY,
    find_nearest_color,
    get_palette,
    to_bw,
)
from .converter import quantize_image, spectrumify_image
from .gif_export import save_as_gif
from .comfyui_utils import (
    TORCH_AVAILABLE,
    batch_tensor_to_pils,
    pil_to_tensor,
    pils_to_tensor_batch,
    tensor_to_pil,
)

__all__ = [
    "BW_THRESHOLD",
    "PALETTE_16",
    "PALETTE_BW",
    "PALETTE_GRAY",
    "TORCH_AVAILABLE",
    "batch_tensor_to_pils",
    "find_nearest_color",
    "get_palette",
    "pil_to_tensor",
    "pils_to_tensor_batch",
    "quantize_image",
    "save_as_gif",
    "spectrumify_image",
    "tensor_to_pil",
    "to_bw",
]

__version__ = "0.1.0"
