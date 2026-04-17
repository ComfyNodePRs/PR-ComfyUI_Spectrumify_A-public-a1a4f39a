"""Tests for spectrumify.gif_export."""

from __future__ import annotations

import os

import pytest
from PIL import Image

from spectrumify.gif_export import save_as_gif


def test_save_single_frame_creates_file(tmp_path):
    img = Image.new("RGB", (8, 8), (255, 0, 0))
    out = tmp_path / "single.gif"
    save_as_gif(img, str(out))
    assert out.exists()
    with Image.open(out) as reopened:
        assert reopened.format == "GIF"
        assert reopened.size == (8, 8)


def test_save_multi_frame_creates_animated_gif(tmp_path):
    frames = [
        Image.new("RGB", (8, 8), (255, 0, 0)),
        Image.new("RGB", (8, 8), (0, 255, 0)),
        Image.new("RGB", (8, 8), (0, 0, 255)),
    ]
    out = tmp_path / "multi.gif"
    save_as_gif(frames, str(out), duration_ms=100)

    with Image.open(out) as reopened:
        assert reopened.format == "GIF"
        assert getattr(reopened, "n_frames", 1) == 3


def test_save_creates_parent_directory(tmp_path):
    out = tmp_path / "nested" / "deep" / "anim.gif"
    frame = Image.new("RGB", (4, 4), (100, 100, 100))
    save_as_gif(frame, str(out))
    assert out.exists()


def test_save_accepts_non_rgb_frames(tmp_path):
    img = Image.new("RGBA", (4, 4), (255, 0, 0, 200))
    out = tmp_path / "rgba.gif"
    save_as_gif(img, str(out))
    assert out.exists()


def test_save_empty_frames_raises(tmp_path):
    with pytest.raises(ValueError):
        save_as_gif([], str(tmp_path / "empty.gif"))


def test_save_requires_pil_frames(tmp_path):
    with pytest.raises(TypeError):
        save_as_gif(["not a PIL image"], str(tmp_path / "bad.gif"))  # type: ignore[list-item]


def test_save_rejects_empty_output_path():
    frame = Image.new("RGB", (2, 2), (0, 0, 0))
    with pytest.raises(ValueError):
        save_as_gif(frame, "")


def test_save_rejects_bad_duration(tmp_path):
    frame = Image.new("RGB", (2, 2), (0, 0, 0))
    with pytest.raises(ValueError):
        save_as_gif(frame, str(tmp_path / "bad.gif"), duration_ms=0)


def test_save_rejects_negative_loop(tmp_path):
    frame = Image.new("RGB", (2, 2), (0, 0, 0))
    with pytest.raises(ValueError):
        save_as_gif(frame, str(tmp_path / "bad.gif"), loop=-1)


def test_save_iterable_of_frames(tmp_path):
    def _gen():
        for color in [(10, 10, 10), (200, 200, 200)]:
            yield Image.new("RGB", (3, 3), color)

    out = tmp_path / "iter.gif"
    save_as_gif(_gen(), str(out))
    assert os.path.exists(out)
    with Image.open(out) as reopened:
        assert getattr(reopened, "n_frames", 1) == 2
