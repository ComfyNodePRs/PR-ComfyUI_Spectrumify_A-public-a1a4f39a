"""ComfyUI entrypoint for the Spectrumify custom node."""

from __future__ import annotations

from .nodes import SpectrumifyNode

NODE_CLASS_MAPPINGS = {
    "SpectrumifyNode": SpectrumifyNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "SpectrumifyNode": "Spectrumify (ZX)",
}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
