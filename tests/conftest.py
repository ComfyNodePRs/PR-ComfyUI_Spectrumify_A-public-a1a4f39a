"""Shared fixtures for the Spectrumify test suite."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

# Make sure the repository root is on sys.path so `import spectrumify` and
# `import nodes` work when pytest is launched from any directory.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


@pytest.fixture
def sample_image_pil() -> Image.Image:
    """100x100 RGB PIL image with a deterministic colour gradient."""

    arr = np.zeros((100, 100, 3), dtype=np.uint8)
    ys, xs = np.indices((100, 100))
    arr[..., 0] = (xs * 2) % 256
    arr[..., 1] = (ys * 2) % 256
    arr[..., 2] = (xs + ys) % 256
    return Image.fromarray(arr, mode="RGB")


@pytest.fixture
def small_rgb_pil() -> Image.Image:
    """Small 8x8 RGB image used for quick pipeline tests."""

    arr = np.arange(8 * 8 * 3, dtype=np.uint8).reshape(8, 8, 3)
    return Image.fromarray(arr, mode="RGB")


@pytest.fixture
def rgba_image() -> Image.Image:
    """20x20 RGBA image with a transparent stripe."""

    arr = np.full((20, 20, 4), 255, dtype=np.uint8)
    arr[:, :, 0] = 200
    arr[:, :, 1] = 40
    arr[:, :, 2] = 40
    arr[:, 5:15, 3] = 0  # transparent stripe
    return Image.fromarray(arr, mode="RGBA")


@pytest.fixture
def grayscale_image() -> Image.Image:
    """20x20 grayscale-mode PIL image."""

    arr = (np.random.default_rng(42).integers(0, 256, size=(20, 20))).astype(np.uint8)
    return Image.fromarray(arr, mode="L")


@pytest.fixture
def tiny_image() -> Image.Image:
    """1x1 RGB image (edge case)."""

    return Image.new("RGB", (1, 1), (123, 45, 67))


@pytest.fixture
def large_image() -> Image.Image:
    """1024x768 RGB image (proxy for a large input)."""

    rng = np.random.default_rng(123)
    arr = rng.integers(0, 256, size=(768, 1024, 3), dtype=np.int16).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


@pytest.fixture
def red_image() -> Image.Image:
    return Image.new("RGB", (40, 40), (255, 0, 0))


@pytest.fixture
def green_image() -> Image.Image:
    return Image.new("RGB", (40, 40), (0, 255, 0))


@pytest.fixture
def blue_image() -> Image.Image:
    return Image.new("RGB", (40, 40), (0, 0, 255))


@pytest.fixture
def white_image() -> Image.Image:
    return Image.new("RGB", (40, 40), (255, 255, 255))


@pytest.fixture
def black_image() -> Image.Image:
    return Image.new("RGB", (40, 40), (0, 0, 0))


@pytest.fixture
def sample_tensor_numpy() -> np.ndarray:
    """ComfyUI-style (1, H, W, 3) float32 numpy array in [0, 1]."""

    rng = np.random.default_rng(7)
    return rng.random((1, 32, 48, 3), dtype=np.float32)


@pytest.fixture
def batched_tensor_numpy() -> np.ndarray:
    """Batch of 3 frames with variable content."""

    rng = np.random.default_rng(11)
    return rng.random((3, 24, 40, 3), dtype=np.float32)


@pytest.fixture
def patched_comfy_dirs(tmp_path, monkeypatch):
    """Redirect the node's temp/output dirs to a pytest tmp_path."""

    import nodes as node_mod

    temp_dir = tmp_path / "temp"
    out_dir = tmp_path / "output"
    temp_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(node_mod, "_temp_directory", lambda: str(temp_dir))
    monkeypatch.setattr(node_mod, "_output_directory", lambda: str(out_dir))
    return {"temp": str(temp_dir), "output": str(out_dir)}


@pytest.fixture(autouse=True)
def _cleanup_local_temp_dirs(request):
    """Remove stray ``temp/`` / ``output/`` dirs created by the node fallback."""

    yield
    for name in ("temp", "output"):
        path = REPO_ROOT / name
        if path.exists() and path.is_dir():
            for entry in path.iterdir():
                try:
                    if entry.is_file():
                        entry.unlink()
                except OSError:
                    pass
            try:
                os.rmdir(path)
            except OSError:
                pass
