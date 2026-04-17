"""ComfyUI node wrapper around the Spectrumify pipeline."""

from __future__ import annotations

import os
import random
import string
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image

from spectrumify.comfyui_utils import (
    TORCH_AVAILABLE,
    batch_tensor_to_pils,
    pils_to_tensor_batch,
)
from spectrumify.converter import (
    MAX_PIXEL_SCALE,
    MIN_PIXEL_SCALE,
    SIZE_PRESETS,
    spectrumify_image,
)
from spectrumify.gif_export import save_as_gif

if TORCH_AVAILABLE:  # pragma: no cover - depends on environment
    import torch  # type: ignore


SIZE_LABELS: Dict[str, int] = {
    "SMALL (80px)": SIZE_PRESETS["SMALL"],
    "MEDIUM (153px)": SIZE_PRESETS["MEDIUM"],
    "BIG (256px)": SIZE_PRESETS["BIG"],
}

COLOR_MODE_LABELS: Dict[str, str] = {
    "16 Colors": "16",
    "Grayscale": "gray",
    "Black & White": "bw",
}


def _random_suffix(length: int = 5) -> str:
    """Return a short hex-ish suffix for filenames (avoids browser caching)."""

    alphabet = string.hexdigits.lower()[:16]
    return "".join(random.choices(alphabet, k=length))


def _folder_paths_module():
    """Return ComfyUI's ``folder_paths`` module if importable, else ``None``."""

    try:  # pragma: no cover - exercised inside a running ComfyUI only
        import folder_paths  # type: ignore

        return folder_paths
    except Exception:
        return None


def _temp_directory() -> str:
    """Directory used for preview images (ComfyUI temp or a local fallback)."""

    fp = _folder_paths_module()
    if fp is not None and hasattr(fp, "get_temp_directory"):
        path = fp.get_temp_directory()
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp")
    os.makedirs(path, exist_ok=True)
    return path


def _output_directory() -> str:
    """Directory used for GIF outputs (ComfyUI output or a local fallback)."""

    fp = _folder_paths_module()
    if fp is not None and hasattr(fp, "get_output_directory"):
        path = fp.get_output_directory()
    else:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(path, exist_ok=True)
    return path


def _save_preview(
    pil_img: Image.Image,
    prefix: str,
    index: int,
    subfolder: str = "",
) -> Dict[str, str]:
    """Persist ``pil_img`` in ComfyUI's temp dir and return its UI descriptor."""

    base_dir = _temp_directory()
    target_dir = os.path.join(base_dir, subfolder) if subfolder else base_dir
    os.makedirs(target_dir, exist_ok=True)

    safe_prefix = "".join(
        c for c in (prefix or "Spectrumify") if c.isalnum() or c in "-_"
    ) or "Spectrumify"
    filename = f"{safe_prefix}_{_random_suffix()}_{index:05d}.png"
    pil_img.save(os.path.join(target_dir, filename), format="PNG", compress_level=1)
    return {"filename": filename, "subfolder": subfolder, "type": "temp"}


def _save_gif_output(
    frames: List[Image.Image],
    prefix: str,
) -> str:
    """Save ``frames`` as a GIF in the ComfyUI output directory."""

    out_dir = _output_directory()
    safe_prefix = "".join(
        c for c in (prefix or "Spectrumify") if c.isalnum() or c in "-_"
    ) or "Spectrumify"
    filename = f"{safe_prefix}_{_random_suffix()}.gif"
    path = os.path.join(out_dir, filename)
    save_as_gif(frames, path)
    return path


class SpectrumifyNode:
    """Convert an image to pixel-art with the ZX Spectrum palette.

    Output is a ``(B, H, W, 3)`` float32 tensor in ``[0, 1]`` and a preview
    image is stored in ComfyUI's temp folder so it is displayed inline.
    Optionally writes a GIF to the output folder.
    """

    CATEGORY = "image/transform"
    FUNCTION = "spectrumify"
    OUTPUT_NODE = True
    RETURN_TYPES: Tuple[str, ...] = ("IMAGE",)
    RETURN_NAMES: Tuple[str, ...] = ("spectrumified",)

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "image": ("IMAGE",),
                "size": (
                    list(SIZE_LABELS.keys()),
                    {"default": "MEDIUM (153px)"},
                ),
                "color_mode": (
                    list(COLOR_MODE_LABELS.keys()),
                    {"default": "16 Colors"},
                ),
                "pixel_scale": (
                    "INT",
                    {
                        "default": 4,
                        "min": MIN_PIXEL_SCALE,
                        "max": MAX_PIXEL_SCALE,
                        "step": 1,
                        "display": "slider",
                        "tooltip": "Size of each output pixel (NxN).",
                    },
                ),
            },
            "optional": {
                "save_gif": (
                    "BOOLEAN",
                    {"default": False, "label_on": "save", "label_off": "skip"},
                ),
                "filename_prefix": (
                    "STRING",
                    {"default": "Spectrumify"},
                ),
            },
        }

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------
    def spectrumify(
        self,
        image: Any,
        size: str,
        color_mode: str,
        pixel_scale: int,
        save_gif: bool = False,
        filename_prefix: str = "Spectrumify",
    ) -> Dict[str, Any]:
        """Run the pipeline on every frame in ``image`` and build a preview."""

        if size not in SIZE_LABELS:
            raise ValueError(
                f"Unknown size {size!r}; expected one of {list(SIZE_LABELS)}"
            )
        if color_mode not in COLOR_MODE_LABELS:
            raise ValueError(
                f"Unknown color_mode {color_mode!r}; "
                f"expected one of {list(COLOR_MODE_LABELS)}"
            )

        target_width = SIZE_LABELS[size]
        canonical_mode = COLOR_MODE_LABELS[color_mode]

        frames = batch_tensor_to_pils(image)
        processed: List[Image.Image] = [
            spectrumify_image(f, target_width, canonical_mode, int(pixel_scale))
            for f in frames
        ]

        output_tensor = pils_to_tensor_batch(processed)

        preview_descriptors: List[Dict[str, str]] = [
            _save_preview(pil, filename_prefix, idx)
            for idx, pil in enumerate(processed)
        ]

        if save_gif:
            try:
                _save_gif_output(processed, filename_prefix)
            except Exception as exc:  # pragma: no cover - I/O edge cases
                print(f"[Spectrumify] GIF export failed: {exc}")

        return {
            "ui": {"images": preview_descriptors},
            "result": (output_tensor,),
        }


__all__ = [
    "COLOR_MODE_LABELS",
    "SIZE_LABELS",
    "SpectrumifyNode",
]
