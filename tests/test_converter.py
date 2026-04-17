"""Tests for spectrumify.converter."""

from __future__ import annotations

import numpy as np
import pytest
from PIL import Image

from spectrumify.converter import (
    MAX_PIXEL_SCALE,
    SIZE_PRESETS,
    _ensure_rgb,
    _target_dimensions,
    quantize_image,
    spectrumify_image,
)
from spectrumify.palette import PALETTE_16, PALETTE_BW, PALETTE_GRAY


# ---------------------------------------------------------------------------
# _target_dimensions
# ---------------------------------------------------------------------------

def test_target_dimensions_landscape():
    assert _target_dimensions(200, 100, 100) == (100, 50)


def test_target_dimensions_portrait():
    assert _target_dimensions(100, 200, 80) == (80, 160)


def test_target_dimensions_square():
    assert _target_dimensions(500, 500, 80) == (80, 80)


def test_target_dimensions_tiny_height_clamped_to_one():
    new_w, new_h = _target_dimensions(100, 1, 10)
    assert new_h >= 1


def test_target_dimensions_zero_raises():
    with pytest.raises(ValueError):
        _target_dimensions(0, 100, 80)
    with pytest.raises(ValueError):
        _target_dimensions(100, 0, 80)


# ---------------------------------------------------------------------------
# _ensure_rgb
# ---------------------------------------------------------------------------

def test_ensure_rgb_passthrough_for_rgb():
    img = Image.new("RGB", (4, 4), (10, 20, 30))
    assert _ensure_rgb(img) is img


def test_ensure_rgb_converts_grayscale():
    img = Image.new("L", (4, 4), 128)
    out = _ensure_rgb(img)
    assert out.mode == "RGB"


def test_ensure_rgb_flattens_rgba_over_white():
    img = Image.new("RGBA", (2, 2), (255, 0, 0, 0))  # fully transparent red
    out = _ensure_rgb(img)
    assert out.mode == "RGB"
    # transparent areas should have flattened to white
    assert out.getpixel((0, 0)) == (255, 255, 255)


# ---------------------------------------------------------------------------
# quantize_image
# ---------------------------------------------------------------------------

def _all_pixels_in_palette(img: Image.Image, palette) -> bool:
    arr = np.array(img.convert("RGB"))
    unique = {tuple(p) for p in arr.reshape(-1, 3).tolist()}
    return unique.issubset({tuple(c) for c in palette})


def test_quantize_16colors_pixels_in_palette(sample_image_pil):
    out = quantize_image(sample_image_pil, "16")
    assert _all_pixels_in_palette(out, PALETTE_16)


def test_quantize_grayscale_pixels_in_palette(sample_image_pil):
    out = quantize_image(sample_image_pil, "gray")
    assert _all_pixels_in_palette(out, PALETTE_GRAY)


def test_quantize_bw_pixels_are_black_or_white(sample_image_pil):
    out = quantize_image(sample_image_pil, "bw")
    assert _all_pixels_in_palette(out, PALETTE_BW)


def test_quantize_bw_threshold_respected():
    img = Image.new("RGB", (2, 1), (0, 0, 0))
    img.putpixel((1, 0), (250, 250, 250))
    out = quantize_image(img, "bw")
    assert out.getpixel((0, 0)) == (0, 0, 0)
    assert out.getpixel((1, 0)) == (255, 255, 255)


def test_quantize_preserves_shape(sample_image_pil):
    out = quantize_image(sample_image_pil, "16")
    assert out.size == sample_image_pil.size
    assert out.mode == "RGB"


def test_quantize_unknown_mode_raises(sample_image_pil):
    with pytest.raises(ValueError):
        quantize_image(sample_image_pil, "not-a-mode")


def test_quantize_accepts_aliases(sample_image_pil):
    out = quantize_image(sample_image_pil, "Black & White")
    assert _all_pixels_in_palette(out, PALETTE_BW)


# ---------------------------------------------------------------------------
# spectrumify_image — sizes and aspect ratio
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "preset, width",
    [
        ("SMALL", SIZE_PRESETS["SMALL"]),
        ("MEDIUM", SIZE_PRESETS["MEDIUM"]),
        ("BIG", SIZE_PRESETS["BIG"]),
    ],
)
def test_spectrumify_returns_expected_width_for_scale_1(preset, width, sample_image_pil):
    out = spectrumify_image(sample_image_pil, width, "16", pixel_scale=1)
    assert out.width == width


def test_spectrumify_applies_pixel_scale(sample_image_pil):
    out = spectrumify_image(sample_image_pil, 80, "16", pixel_scale=4)
    assert out.width == 80 * 4
    assert out.height % 4 == 0


def test_spectrumify_pixel_scale_1_equals_quantize_size(sample_image_pil):
    out = spectrumify_image(sample_image_pil, 40, "gray", pixel_scale=1)
    assert out.size == (40, int(round(40 * sample_image_pil.height / sample_image_pil.width)))


def test_spectrumify_pixel_scale_8_multiplies_size(sample_image_pil):
    out = spectrumify_image(sample_image_pil, 32, "gray", pixel_scale=8)
    assert out.width == 32 * 8


def test_spectrumify_aspect_ratio_preserved_landscape():
    img = Image.new("RGB", (400, 200), (128, 64, 32))
    out = spectrumify_image(img, 80, "16", pixel_scale=1)
    assert out.size == (80, 40)


def test_spectrumify_aspect_ratio_preserved_portrait():
    img = Image.new("RGB", (120, 360), (128, 64, 32))
    out = spectrumify_image(img, 80, "16", pixel_scale=1)
    assert out.size == (80, 240)


# ---------------------------------------------------------------------------
# spectrumify_image — palette coverage
# ---------------------------------------------------------------------------

def test_spectrumify_16_colors_output_in_palette(sample_image_pil):
    out = spectrumify_image(sample_image_pil, 32, "16", pixel_scale=1)
    assert _all_pixels_in_palette(out, PALETTE_16)


def test_spectrumify_grayscale_output_in_palette(sample_image_pil):
    out = spectrumify_image(sample_image_pil, 32, "gray", pixel_scale=1)
    assert _all_pixels_in_palette(out, PALETTE_GRAY)


def test_spectrumify_bw_output_in_palette(sample_image_pil):
    out = spectrumify_image(sample_image_pil, 32, "bw", pixel_scale=1)
    assert _all_pixels_in_palette(out, PALETTE_BW)


# ---------------------------------------------------------------------------
# spectrumify_image — edge cases
# ---------------------------------------------------------------------------

def test_spectrumify_handles_alpha_input(rgba_image):
    out = spectrumify_image(rgba_image, 16, "16", pixel_scale=1)
    assert out.mode == "RGB"
    assert out.size[0] == 16


def test_spectrumify_handles_grayscale_input(grayscale_image):
    out = spectrumify_image(grayscale_image, 16, "bw", pixel_scale=1)
    assert out.mode == "RGB"


def test_spectrumify_handles_1x1_input(tiny_image):
    out = spectrumify_image(tiny_image, 80, "16", pixel_scale=2)
    assert out.size[0] == 80 * 2
    # aspect 1:1 → height equals width
    assert out.size[0] == out.size[1]


def test_spectrumify_handles_large_input(large_image):
    out = spectrumify_image(large_image, 153, "16", pixel_scale=1)
    assert out.width == 153


def test_spectrumify_rejects_non_pil_input():
    with pytest.raises(TypeError):
        spectrumify_image("not an image", 80, "16", pixel_scale=1)  # type: ignore[arg-type]


def test_spectrumify_rejects_invalid_pixel_scale(sample_image_pil):
    with pytest.raises(ValueError):
        spectrumify_image(sample_image_pil, 80, "16", pixel_scale=0)
    with pytest.raises(ValueError):
        spectrumify_image(sample_image_pil, 80, "16", pixel_scale=MAX_PIXEL_SCALE + 1)


def test_spectrumify_pure_red_maps_to_dark_red():
    # (255, 0, 0) is closer to (170, 0, 0) (dist 85) than to (255, 85, 85)
    # (dist 85*sqrt(2)) in the 16-colour ZX Spectrum palette.
    img = Image.new("RGB", (20, 20), (255, 0, 0))
    out = spectrumify_image(img, 10, "16", pixel_scale=1)
    arr = np.asarray(out)
    assert tuple(arr[0, 0].tolist()) == (170, 0, 0)


def test_spectrumify_pure_white_maps_to_white():
    img = Image.new("RGB", (20, 20), (255, 255, 255))
    out = spectrumify_image(img, 10, "16", pixel_scale=1)
    arr = np.asarray(out)
    assert tuple(arr[0, 0].tolist()) == (255, 255, 255)


def test_spectrumify_pure_black_maps_to_black():
    img = Image.new("RGB", (20, 20), (0, 0, 0))
    out = spectrumify_image(img, 10, "gray", pixel_scale=1)
    arr = np.asarray(out)
    assert tuple(arr[0, 0].tolist()) == (0, 0, 0)
