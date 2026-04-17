"""Tensor <-> PIL conversion helpers for ComfyUI.

ComfyUI represents images as float32 tensors with shape ``(B, H, W, C)``
in the range ``[0, 1]``. PIL uses uint8 images with shape ``(W, H)`` in
``[0, 255]``.

These helpers work both with torch tensors (the real ComfyUI runtime)
and plain numpy arrays (so the test suite can run without torch
installed, as required by the speedrun brief).
"""

from __future__ import annotations

from typing import Any, List, Sequence

import numpy as np
from PIL import Image

try:  # pragma: no cover - exercised by environment, not by tests
    import torch  # type: ignore

    TORCH_AVAILABLE = True
except Exception:  # pragma: no cover
    torch = None  # type: ignore
    TORCH_AVAILABLE = False


def _to_numpy(array: Any) -> np.ndarray:
    """Return ``array`` as a numpy array (detaching torch tensors)."""

    if hasattr(array, "detach"):
        array = array.detach()
    if hasattr(array, "cpu"):
        array = array.cpu()
    if hasattr(array, "numpy"):
        return array.numpy()
    return np.asarray(array)


def _ensure_batch(array: np.ndarray) -> np.ndarray:
    """Ensure a 4D ``(B, H, W, C)`` layout."""

    if array.ndim == 3:
        array = array[None, ...]
    if array.ndim != 4:
        raise ValueError(
            f"Expected image tensor with 3 or 4 dimensions, got shape {array.shape}"
        )
    return array


def tensor_to_pil(tensor: Any, index: int = 0) -> Image.Image:
    """Convert a ComfyUI image tensor to a :class:`PIL.Image.Image` in RGB.

    Accepts either a torch tensor or a numpy array of shape ``(B, H, W, C)``
    or ``(H, W, C)``. Alpha (C=4) is dropped; grayscale (C=1) is expanded
    to RGB. Values outside ``[0, 1]`` are clipped.
    """

    arr = _to_numpy(tensor)
    arr = _ensure_batch(arr)
    if index < 0 or index >= arr.shape[0]:
        raise IndexError(
            f"Tensor batch size is {arr.shape[0]}, requested index {index}"
        )

    frame = arr[index]
    frame = np.clip(frame * 255.0, 0.0, 255.0).astype(np.uint8)

    channels = frame.shape[-1] if frame.ndim == 3 else 1
    if frame.ndim == 2 or channels == 1:
        flat = frame.squeeze(-1) if frame.ndim == 3 else frame
        return Image.fromarray(flat, mode="L").convert("RGB")
    if channels == 3:
        return Image.fromarray(frame, mode="RGB")
    if channels == 4:
        return Image.fromarray(frame, mode="RGBA").convert("RGB")
    raise ValueError(f"Unsupported channel count: {channels}")


def batch_tensor_to_pils(tensor: Any) -> List[Image.Image]:
    """Convert every image in a batch tensor to a list of RGB PIL images."""

    arr = _ensure_batch(_to_numpy(tensor))
    return [tensor_to_pil(arr, index=i) for i in range(arr.shape[0])]


def pil_to_tensor(image: Image.Image) -> Any:
    """Convert a PIL image to a ComfyUI image tensor ``(1, H, W, 3)``.

    Returns a torch tensor when torch is available, otherwise a numpy
    array with the same shape/dtype. The tensor is always float32 in
    ``[0, 1]`` regardless of the input mode.
    """

    if not isinstance(image, Image.Image):
        raise TypeError("image must be a PIL.Image.Image instance")

    rgb = image.convert("RGB")
    arr = np.array(rgb, dtype=np.float32) / 255.0
    arr = np.expand_dims(arr, axis=0)

    if TORCH_AVAILABLE:
        return torch.from_numpy(arr)
    return arr


def pils_to_tensor_batch(images: Sequence[Image.Image]) -> Any:
    """Stack a sequence of PIL images into a single ``(B, H, W, 3)`` tensor.

    All images must have the same resolution (ComfyUI's convention). A
    ``ValueError`` is raised when the sizes differ.
    """

    if len(images) == 0:
        raise ValueError("images must contain at least one PIL image")

    first_size = images[0].size
    for idx, img in enumerate(images):
        if img.size != first_size:
            raise ValueError(
                f"All images must share the same size; image {idx} is "
                f"{img.size}, expected {first_size}"
            )

    tensors = [pil_to_tensor(img) for img in images]
    if TORCH_AVAILABLE:
        return torch.cat(tensors, dim=0)  # type: ignore[union-attr]
    return np.concatenate(tensors, axis=0)
