# ComfyUI_Spectrumify

A custom ComfyUI node that converts any input image into pixel-art using the
classic **ZX Spectrum** palette. The node is a clean-room reimplementation of
the conversion pipeline from
[spectrumify-public](https://github.com/JoseGomezFreelance/spectrumify-public)
by JGF, adapted to the ComfyUI tensor convention.

Three widths (`SMALL 80px`, `MEDIUM 153px`, `BIG 256px`), three colour modes
(`16 Colors`, `Grayscale`, `Black & White`) and a `pixel_scale` slider give you
the same **nine presentation modes** that spectrumify ships with, plus an
inline preview and optional GIF export.

## Screenshot

_Placeholder — drop a screenshot of the node wired in a ComfyUI workflow here._

```
┌────────────── Spectrumify (ZX) ──────────────┐
│ image ──────┐                                │
│             │  size:        MEDIUM (153px)   │
│             │  color_mode:  16 Colors        │
│             │  pixel_scale: [ ====4====  ]   │
│             │  save_gif:    ( ) skip         │
│             ▼                                │
│  spectrumified ─▶                            │
└──────────────────────────────────────────────┘
```
(ESTÁ EN LA CARPETA assets)


## Installation

### ComfyUI Manager

1. Open ComfyUI Manager.
2. Search for `Spectrumify` and click **Install**.
3. Restart ComfyUI.

### Manual

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/JoseGomezFreelance/ComfyUI_Spectrumify_A-public.git
cd ComfyUI_Spectrumify
pip install -r requirements.txt
```

Restart ComfyUI. The node appears under `image/transform` → **Spectrumify (ZX)**.

## Usage

Connect any `IMAGE` output to the `image` input and configure:

| Widget           | Values                                        | Description                                                                   |
|------------------|-----------------------------------------------|-------------------------------------------------------------------------------|
| `size`           | `SMALL (80px)`, `MEDIUM (153px)`, `BIG (256px)` | Downscaled width before quantisation. Height is computed preserving aspect.   |
| `color_mode`     | `16 Colors`, `Grayscale`, `Black & White`     | Palette used for nearest-neighbour quantisation.                              |
| `pixel_scale`    | `1..16`                                        | Integer upscale factor (nearest-neighbour) applied after quantisation.        |
| `save_gif`*      | `skip` / `save`                               | When `save`, writes an animated GIF (one frame per image in the batch) to the ComfyUI `output/` folder. |
| `filename_prefix`*| arbitrary text                               | Prefix for preview and GIF filenames. Non-alphanumeric characters are stripped. |

*optional inputs — accessible via the node's widget panel.

The output `spectrumified` is a standard `IMAGE` tensor (`B, H, W, 3` float32
in `[0, 1]`), ready for the rest of your workflow (e.g. saving, VAE encoding,
upscalers). The node is an `OUTPUT_NODE` so ComfyUI displays the result inline.

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest --cov=spectrumify --cov=nodes --cov-report=term-missing
```

The test suite does **not** depend on ComfyUI or torch: when torch is missing,
the tensor helpers transparently fall back to numpy arrays, so the pipeline
can be exercised in isolation.

## Credits

- Original conversion logic, palette and algorithm design: **JGF (José Gómez
  Freelance)** — [spectrumify-public](https://github.com/JoseGomezFreelance/spectrumify-public).
- ZX Spectrum hardware palette © Sinclair Research, 1982 (public reference).

## Speedrun

Este nodo se escribió en modo *speedrun*.
Tiempo total del cronómetro: **20 min 40 s**, en una única sesión de
Claude Code (Opus 1M Max) pilotada por JGF.

| Hito | Tiempo |
|---|---|
| Generación completa del paquete (código + tests + README + LICENSE) | ~10 min 43 s |
| Análisis de seguridad y reputación de dependencias ([docs/](docs/ComfyUI_Spectrumify_A_Analisis_Seguridad_Dependencias.md)) | ~entre 10:43 y 12:00 |
| Instalación de dependencias en `.venv` + primera pasada de pytest | incluido |
| Depuración de 14 fallos (shape BW, expectativas de paleta, importlib) | incluido |
| **144 tests verdes, 98,18 % de cobertura** | **20 min 40 s** |

Estimación del informe técnico interno: 2-4 horas. Resultado real: **~1/6 de ese
presupuesto**.

> Por cierto el tiempo en elaborar el informe interno original fue de 1 hora.

## License

Apache 2.0 — same as the upstream spectrumify-public project. See
[`LICENSE`](LICENSE) for the full text.
