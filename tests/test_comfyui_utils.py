"""Tests for spectrumify.comfyui_utils (tensor <-> PIL conversions)."""

from __future__ import annotations

import numpy as np
import pytest
from PIL import Image

from spectrumify import comfyui_utils
from spectrumify.comfyui_utils import (
    batch_tensor_to_pils,
    pil_to_tensor,
    pils_to_tensor_batch,
    tensor_to_pil,
)


def test_tensor_to_pil_basic_shape():
    tensor = np.zeros((1, 10, 20, 3), dtype=np.float32)
    img = tensor_to_pil(tensor)
    assert isinstance(img, Image.Image)
    assert img.mode == "RGB"
    assert img.size == (20, 10)  # PIL uses (W, H)


def test_tensor_to_pil_values_roundtrip():
    arr = np.array([[[0.0, 0.5, 1.0]]], dtype=np.float32).reshape(1, 1, 1, 3)
    img = tensor_to_pil(arr)
    pixel = img.getpixel((0, 0))
    assert pixel[0] == 0
    assert 126 <= pixel[1] <= 128
    assert pixel[2] == 255


def test_tensor_to_pil_clips_out_of_range_values():
    arr = np.array([[[-0.5, 2.0, 0.5]]], dtype=np.float32).reshape(1, 1, 1, 3)
    img = tensor_to_pil(arr)
    r, g, b = img.getpixel((0, 0))
    assert r == 0
    assert g == 255
    assert 126 <= b <= 128


def test_tensor_to_pil_handles_3d_array():
    arr = np.zeros((5, 6, 3), dtype=np.float32)
    img = tensor_to_pil(arr)
    assert img.size == (6, 5)


def test_tensor_to_pil_handles_single_channel():
    arr = np.zeros((1, 4, 4, 1), dtype=np.float32)
    img = tensor_to_pil(arr)
    assert img.mode == "RGB"
    assert img.size == (4, 4)


def test_tensor_to_pil_handles_alpha_channel():
    arr = np.ones((1, 3, 3, 4), dtype=np.float32)
    img = tensor_to_pil(arr)
    assert img.mode == "RGB"


def test_tensor_to_pil_invalid_channel_count_raises():
    arr = np.zeros((1, 2, 2, 5), dtype=np.float32)
    with pytest.raises(ValueError):
        tensor_to_pil(arr)


def test_tensor_to_pil_invalid_shape_raises():
    arr = np.zeros((2, 2), dtype=np.float32)
    with pytest.raises(ValueError):
        tensor_to_pil(arr)


def test_tensor_to_pil_index_bounds():
    arr = np.zeros((2, 4, 4, 3), dtype=np.float32)
    with pytest.raises(IndexError):
        tensor_to_pil(arr, index=5)
    with pytest.raises(IndexError):
        tensor_to_pil(arr, index=-1)


def test_pil_to_tensor_shape_and_dtype():
    img = Image.new("RGB", (8, 6), (255, 128, 0))
    tensor = pil_to_tensor(img)
    arr = np.asarray(tensor) if hasattr(tensor, "shape") else np.array(tensor)
    assert arr.shape == (1, 6, 8, 3)
    assert arr.dtype == np.float32


def test_pil_to_tensor_values_in_0_1():
    img = Image.new("RGB", (4, 4), (255, 128, 0))
    tensor = pil_to_tensor(img)
    arr = np.asarray(tensor) if not isinstance(tensor, np.ndarray) else tensor
    assert arr.min() >= 0.0
    assert arr.max() <= 1.0
    assert pytest.approx(arr[0, 0, 0, 0], abs=1e-6) == 1.0
    assert pytest.approx(arr[0, 0, 0, 1], abs=1e-2) == 128.0 / 255.0
    assert pytest.approx(arr[0, 0, 0, 2], abs=1e-6) == 0.0


def test_pil_to_tensor_converts_rgba_to_rgb():
    img = Image.new("RGBA", (4, 4), (255, 0, 0, 0))
    tensor = pil_to_tensor(img)
    arr = np.asarray(tensor) if not isinstance(tensor, np.ndarray) else tensor
    assert arr.shape[-1] == 3


def test_pil_to_tensor_converts_grayscale_to_rgb():
    img = Image.new("L", (5, 5), 128)
    tensor = pil_to_tensor(img)
    arr = np.asarray(tensor) if not isinstance(tensor, np.ndarray) else tensor
    assert arr.shape == (1, 5, 5, 3)


def test_pil_to_tensor_rejects_non_pil():
    with pytest.raises(TypeError):
        pil_to_tensor("not an image")  # type: ignore[arg-type]


def test_roundtrip_tensor_pil_tensor():
    original = np.full((1, 8, 8, 3), 0.5, dtype=np.float32)
    pil = tensor_to_pil(original)
    out = pil_to_tensor(pil)
    arr = np.asarray(out) if not isinstance(out, np.ndarray) else out
    assert arr.shape == original.shape
    assert np.allclose(arr, original, atol=1.0 / 255 + 1e-6)


def test_batch_tensor_to_pils_length_matches_batch():
    arr = np.zeros((4, 6, 6, 3), dtype=np.float32)
    pils = batch_tensor_to_pils(arr)
    assert len(pils) == 4
    assert all(isinstance(p, Image.Image) for p in pils)
    assert all(p.size == (6, 6) for p in pils)


def test_pils_to_tensor_batch_stacks_correctly():
    images = [Image.new("RGB", (4, 5), (i * 10, 0, 0)) for i in range(3)]
    tensor = pils_to_tensor_batch(images)
    arr = np.asarray(tensor) if not isinstance(tensor, np.ndarray) else tensor
    assert arr.shape == (3, 5, 4, 3)


def test_pils_to_tensor_batch_empty_raises():
    with pytest.raises(ValueError):
        pils_to_tensor_batch([])


def test_pils_to_tensor_batch_mismatched_sizes_raises():
    images = [Image.new("RGB", (4, 4)), Image.new("RGB", (5, 5))]
    with pytest.raises(ValueError):
        pils_to_tensor_batch(images)


def test_torch_flag_is_bool():
    assert isinstance(comfyui_utils.TORCH_AVAILABLE, bool)
