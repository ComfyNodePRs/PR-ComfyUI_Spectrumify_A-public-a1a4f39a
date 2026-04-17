"""GIF export helpers for Spectrumify outputs."""

from __future__ import annotations

import os
from typing import Iterable, List, Sequence, Union

from PIL import Image

Frames = Union[Image.Image, Sequence[Image.Image], Iterable[Image.Image]]


def _coerce_frames(frames: Frames) -> List[Image.Image]:
    """Return a concrete list of RGB PIL frames from ``frames``."""

    if isinstance(frames, Image.Image):
        frames_list = [frames]
    else:
        frames_list = list(frames)

    if not frames_list:
        raise ValueError("save_as_gif requires at least one frame")

    out: List[Image.Image] = []
    for idx, frame in enumerate(frames_list):
        if not isinstance(frame, Image.Image):
            raise TypeError(
                f"frame at index {idx} is not a PIL.Image.Image ({type(frame)!r})"
            )
        out.append(frame.convert("RGB"))
    return out


def save_as_gif(
    frames: Frames,
    output_path: str,
    duration_ms: int = 500,
    loop: int = 0,
) -> str:
    """Save one or more PIL images as a GIF file.

    Args:
        frames: Either a single :class:`PIL.Image.Image` or an iterable of
            images. All frames are converted to RGB before being written.
        output_path: Destination path. Parent directories are created when
            needed.
        duration_ms: Frame duration in milliseconds (ignored for single-frame
            GIFs).
        loop: Animation loop count (``0`` means infinite; only used for
            multi-frame GIFs).

    Returns:
        The absolute ``output_path`` that was written.
    """

    if not isinstance(output_path, str) or not output_path:
        raise ValueError("output_path must be a non-empty string")
    if duration_ms <= 0:
        raise ValueError("duration_ms must be positive")
    if loop < 0:
        raise ValueError("loop must be >= 0")

    frames_list = _coerce_frames(frames)

    directory = os.path.dirname(os.path.abspath(output_path))
    if directory:
        os.makedirs(directory, exist_ok=True)

    if len(frames_list) == 1:
        frames_list[0].save(output_path, format="GIF")
    else:
        frames_list[0].save(
            output_path,
            format="GIF",
            save_all=True,
            append_images=frames_list[1:],
            duration=duration_ms,
            loop=loop,
            disposal=2,
        )
    return output_path


__all__ = ["save_as_gif"]
