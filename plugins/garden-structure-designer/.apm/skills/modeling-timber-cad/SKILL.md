---
name: modeling-timber-cad
description: "Generates 3D timber-frame solids and architectural drawings via Sculta pre-flight, build123d B-Rep, OpenCASCADE HLR blueprints, Three.js WebGL renders, DXF exchange, and photorealistic prompts. Use for Stage 3.5 and Stage 4 CAD modeling."
allowed-tools: Read, Write, Bash
---

# Modeling Timber CAD

Produces deterministic 3D solid assemblies, Option C Dual-Path SVG drawings, DXF CAD exports, and geometry-locked render prompts from sealed `context/staging/structure.json`.

## Contents

- [Constraints](#constraints)
- [Modes](#modes)
- [Quick start](#quick-start)
- [Workflow](#workflow)
- [Verification](#verification)
- [References](#references)

## Constraints

- **Authoritative Solid Kernel (Option C Dual-Path)**: Blueprints (`blueprint-*.svg`) MUST project via OpenCASCADE HLR (`HLRBRep_Algo`); shaded renderings (`drawing-*.svg`) MUST render via Three.js WebGL (`>= 24`-bit depth buffer). Painter's sorting is prohibited.
- **Stage 3.5 Sculta Pre-Flight**: Run `sculta_generator.py` (`--strict --critique`) before Stage 4 so inverted/non-manifold solids fail fast in ~15–20 ms.
- **Semantic SVGs & GLB Exchange**: Every SVG element carries `data-role` and `data-tag`; `assembly.glb` must be native `RH_Z_UP` with SHA-256 manifest.
- **No Self-Certification**: Never claim PASS; all outputs go to `verifying-construction-drawings` for red-team approval.

## Modes

| Mode | Stage | Script(s) | Reference |
|---|---|---|---|
| `sculta-preflight` | 3.5 | `sculta_generator.py` (`npx -y sculta-3d`) | [sculta-preflight.md](references/modes/sculta-preflight.md) |
| `solid-cad-build123d` | 4 | `cad_backend_build123d.py`, `cad_export_glb.py` | [solid-cad-build123d.md](references/modes/solid-cad-build123d.md) |
| `option-c-drawings` | 4 | `render_drawings.py`, `cad_projection_hlr.py` | [option-c-drawings.md](references/modes/option-c-drawings.md) |
| `dxf-exchange` | 4 | `export_cad.py` (`CadcraftAdapter` / `EzdxfAdapter`) | [dxf-exchange.md](references/modes/dxf-exchange.md) |
| `photorealistic-prompts` | Pre-7 | `render_prompt_builder.py` + Agent polish | [photorealistic-prompts.md](references/modes/photorealistic-prompts.md) |

## Quick start

```bash
python3 scripts/sculta_generator.py context/staging/structure.json outputs/sculta-preview
python3 scripts/cad_backend_build123d.py context/staging/structure.json outputs/model.step
python3 scripts/render_drawings.py context/staging/structure.json
python3 scripts/export_cad.py --structure context/staging/structure.json --output-dir outputs/cad
python3 scripts/render_prompt_builder.py context/staging/structure.json outputs/render-prompt.draft.txt
```

## Workflow

1. Run Stage 3.5 Sculta pre-flight (`--strict --critique`) and inspect `preview.png` / `blueprint.svg`.
2. Build B-Rep solids (`outputs/model.step`, `assembly.glb`) and render all 8 Option C SVG sheets.
3. Export `SB01-structure.dxf` and `SB02-plan.dxf`, run `render_prompt_builder.py` for the geometry-locked `render-prompt.draft.txt`, polish scene/lighting against `sculta-preview/preview.png` into `render-prompt.txt`, and generate `high-resolution-image/*_render_*.png` before handing off to `verifying-construction-drawings`.

## Verification

- `pytest tests/test_sculta_generator.py tests/test_cad_backend_build123d.py tests/test_dxf_export_pipeline.py tests/test_render_drawings_alignment.py tests/test_render_prompt_builder.py`

## References

- [Acceptance Criteria](references/acceptance-criteria.md): Sculta pre-flight and Option C CAD gates.
- [Drawing Generator Acceptance Criteria](references/drawing-generator-acceptance-criteria.md)
- [Example Hex Gazebo Prompt](references/example-hex-gazebo-prompt.md)
- Modes: [sculta-preflight](references/modes/sculta-preflight.md) • [solid-cad-build123d](references/modes/solid-cad-build123d.md) • [option-c-drawings](references/modes/option-c-drawings.md) • [dxf-exchange](references/modes/dxf-exchange.md) • [photorealistic-prompts](references/modes/photorealistic-prompts.md)
