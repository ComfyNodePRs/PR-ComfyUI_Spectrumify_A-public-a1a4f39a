"""ZX Spectrum palettes and nearest-color primitives.

The palette values match the original spectrumify-public (JGF) source:
the ZX Spectrum hardware uses 170 for "dark" colours and 255 for "bright"
colours, with 85 appearing in the bright variants and gray_dark. The
grayscale palette is the 4-level set {0, 85, 170, 255} used by
spectrumify when rendering grayscale output.
"""

from __future__ import annotations

from typing import List, Sequence, Tuple

RGB = Tuple[int, int, int]


ZX_COLORS = {
    "ZX_BLACK":          (0,   0,   0),
    "ZX_BLUE_DARK":      (0,   0,   170),
    "ZX_RED_DARK":       (170, 0,   0),
    "ZX_MAGENTA_DARK":   (170, 0,   170),
    "ZX_GREEN_DARK":     (0,   170, 0),
    "ZX_CYAN":           (0,   170, 170),
    "ZX_BROWN":          (170, 85,  0),
    "ZX_GRAY_LIGHT":     (170, 170, 170),
    "ZX_GRAY_DARK":      (85,  85,  85),
    "ZX_BLUE_BRIGHT":    (85,  85,  255),
    "ZX_RED_BRIGHT":     (255, 85,  85),
    "ZX_MAGENTA_BRIGHT": (255, 85,  255),
    "ZX_GREEN_BRIGHT":   (85,  255, 85),
    "ZX_CYAN_BRIGHT":    (85,  255, 255),
    "ZX_YELLOW":         (255, 255, 85),
    "ZX_WHITE":          (255, 255, 255),
}

PALETTE_16: List[RGB] = list(ZX_COLORS.values())
PALETTE_GRAY: List[RGB] = [
    (0, 0, 0),
    (85, 85, 85),
    (170, 170, 170),
    (255, 255, 255),
]
PALETTE_BW: List[RGB] = [(0, 0, 0), (255, 255, 255)]

BW_THRESHOLD: int = 128

_COLOR_MODE_ALIASES = {
    "16": "16",
    "16_colors": "16",
    "16 colors": "16",
    "16colors": "16",
    "color": "16",
    "colors": "16",
    "gray": "gray",
    "grayscale": "gray",
    "greyscale": "gray",
    "grey": "gray",
    "bw": "bw",
    "black & white": "bw",
    "black and white": "bw",
    "b&w": "bw",
    "blackwhite": "bw",
}


def normalize_color_mode(color_mode: str) -> str:
    """Return the canonical color-mode key: '16', 'gray' or 'bw'."""

    if not isinstance(color_mode, str):
        raise TypeError("color_mode must be a string")
    key = color_mode.strip().lower()
    if key in _COLOR_MODE_ALIASES:
        return _COLOR_MODE_ALIASES[key]
    raise ValueError(
        f"Unknown color_mode {color_mode!r}. "
        "Expected one of: 16, grayscale, bw (aliases accepted)."
    )


def get_palette(color_mode: str) -> List[RGB]:
    """Return the palette list matching ``color_mode``.

    ``color_mode`` accepts any alias recognised by :func:`normalize_color_mode`.
    """

    canonical = normalize_color_mode(color_mode)
    if canonical == "16":
        return PALETTE_16
    if canonical == "gray":
        return PALETTE_GRAY
    return PALETTE_BW


def find_nearest_color(
    pixel_rgb: Sequence[int],
    palette: Sequence[RGB] | None = None,
) -> RGB:
    """Return the palette colour closest to ``pixel_rgb`` (Euclidean in RGB).

    ``palette`` defaults to :data:`PALETTE_16` when not provided.
    """

    if palette is None:
        palette = PALETTE_16
    if len(palette) == 0:
        raise ValueError("palette must contain at least one color")
    r, g, b = int(pixel_rgb[0]), int(pixel_rgb[1]), int(pixel_rgb[2])
    best: RGB = palette[0]
    best_dist = float("inf")
    for color in palette:
        cr, cg, cb = color
        d = (r - cr) ** 2 + (g - cg) ** 2 + (b - cb) ** 2
        if d < best_dist:
            best_dist = d
            best = (cr, cg, cb)
    return best


def luminance(pixel_rgb: Sequence[int]) -> float:
    """Return Rec. 601 luminance (0.299R + 0.587G + 0.114B)."""

    r, g, b = pixel_rgb[0], pixel_rgb[1], pixel_rgb[2]
    return 0.299 * float(r) + 0.587 * float(g) + 0.114 * float(b)


def to_bw(pixel_rgb: Sequence[int], threshold: int = BW_THRESHOLD) -> RGB:
    """Convert a pixel to black or white using a luminance threshold.

    Returns ``(255, 255, 255)`` when luminance is strictly greater than
    ``threshold``, otherwise ``(0, 0, 0)`` (matches the spec exactly).
    """

    return (255, 255, 255) if luminance(pixel_rgb) > threshold else (0, 0, 0)
