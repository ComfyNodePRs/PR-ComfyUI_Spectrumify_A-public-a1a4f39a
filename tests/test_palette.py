"""Tests for spectrumify.palette."""

from __future__ import annotations

import pytest

from spectrumify.palette import (
    BW_THRESHOLD,
    PALETTE_16,
    PALETTE_BW,
    PALETTE_GRAY,
    ZX_COLORS,
    find_nearest_color,
    get_palette,
    luminance,
    normalize_color_mode,
    to_bw,
)


# ---------------------------------------------------------------------------
# Palette definitions
# ---------------------------------------------------------------------------

def test_palette_16_has_16_entries():
    assert len(PALETTE_16) == 16


def test_palette_gray_has_4_entries():
    assert len(PALETTE_GRAY) == 4


def test_palette_bw_has_2_entries():
    assert PALETTE_BW == [(0, 0, 0), (255, 255, 255)]


def test_zx_colors_contains_all_canonical_names():
    expected = {
        "ZX_BLACK",
        "ZX_BLUE_DARK",
        "ZX_RED_DARK",
        "ZX_MAGENTA_DARK",
        "ZX_GREEN_DARK",
        "ZX_CYAN",
        "ZX_BROWN",
        "ZX_GRAY_LIGHT",
        "ZX_GRAY_DARK",
        "ZX_BLUE_BRIGHT",
        "ZX_RED_BRIGHT",
        "ZX_MAGENTA_BRIGHT",
        "ZX_GREEN_BRIGHT",
        "ZX_CYAN_BRIGHT",
        "ZX_YELLOW",
        "ZX_WHITE",
    }
    assert expected.issubset(ZX_COLORS.keys())


def test_palette_tuples_in_valid_range():
    for r, g, b in PALETTE_16 + PALETTE_GRAY + PALETTE_BW:
        assert 0 <= r <= 255
        assert 0 <= g <= 255
        assert 0 <= b <= 255


# ---------------------------------------------------------------------------
# find_nearest_color
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "pixel, expected",
    [
        # Pure primaries are closer to the "dark" ZX variants (distance 85)
        # than to the bright variants (distance 85*sqrt(2)).
        ((0, 0, 0), (0, 0, 0)),
        ((255, 255, 255), (255, 255, 255)),
        ((255, 0, 0), (170, 0, 0)),
        ((0, 255, 0), (0, 170, 0)),
        ((0, 0, 255), (0, 0, 170)),
        ((128, 128, 128), (170, 170, 170)),
        ((200, 200, 85), (255, 255, 85)),
        ((90, 90, 90), (85, 85, 85)),
    ],
)
def test_find_nearest_color_pure_colors(pixel, expected):
    assert find_nearest_color(pixel) == expected


def test_find_nearest_color_uses_default_palette():
    assert find_nearest_color((10, 10, 10)) == (0, 0, 0)


def test_find_nearest_color_with_gray_palette():
    assert find_nearest_color((200, 200, 200), PALETTE_GRAY) == (170, 170, 170)


def test_find_nearest_color_with_bw_palette():
    assert find_nearest_color((10, 20, 30), PALETTE_BW) == (0, 0, 0)
    assert find_nearest_color((200, 200, 200), PALETTE_BW) == (255, 255, 255)


def test_find_nearest_color_empty_palette_raises():
    with pytest.raises(ValueError):
        find_nearest_color((1, 2, 3), palette=[])


def test_find_nearest_color_accepts_list_pixel():
    assert find_nearest_color([0, 0, 0]) == (0, 0, 0)


# ---------------------------------------------------------------------------
# to_bw / luminance
# ---------------------------------------------------------------------------

def test_to_bw_bright_pixel_is_white():
    assert to_bw((250, 250, 250)) == (255, 255, 255)


def test_to_bw_dark_pixel_is_black():
    assert to_bw((5, 5, 5)) == (0, 0, 0)


def test_to_bw_threshold_exact_yields_black():
    # Threshold uses strict greater-than so exactly 128 -> black.
    assert to_bw((128, 128, 128)) == (0, 0, 0)


def test_to_bw_custom_threshold():
    assert to_bw((200, 200, 200), threshold=220) == (0, 0, 0)
    assert to_bw((200, 200, 200), threshold=150) == (255, 255, 255)


def test_luminance_pure_red():
    assert pytest.approx(luminance((255, 0, 0)), rel=1e-6) == 0.299 * 255


def test_luminance_pure_green():
    assert pytest.approx(luminance((0, 255, 0)), rel=1e-6) == 0.587 * 255


def test_luminance_pure_blue():
    assert pytest.approx(luminance((0, 0, 255)), rel=1e-6) == 0.114 * 255


def test_bw_threshold_constant_is_128():
    assert BW_THRESHOLD == 128


# ---------------------------------------------------------------------------
# get_palette / normalize_color_mode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "alias, expected",
    [
        ("16", "16"),
        ("16_colors", "16"),
        ("16 Colors", "16"),
        ("Color", "16"),
        ("gray", "gray"),
        ("Grayscale", "gray"),
        ("GREYSCALE", "gray"),
        ("bw", "bw"),
        ("Black & White", "bw"),
        ("B&W", "bw"),
    ],
)
def test_normalize_color_mode_accepts_aliases(alias, expected):
    assert normalize_color_mode(alias) == expected


def test_normalize_color_mode_rejects_unknown():
    with pytest.raises(ValueError):
        normalize_color_mode("rainbow")


def test_normalize_color_mode_requires_string():
    with pytest.raises(TypeError):
        normalize_color_mode(42)  # type: ignore[arg-type]


def test_get_palette_returns_correct_list():
    assert get_palette("16") is PALETTE_16
    assert get_palette("gray") is PALETTE_GRAY
    assert get_palette("bw") is PALETTE_BW


def test_get_palette_via_alias():
    assert get_palette("Black & White") is PALETTE_BW
