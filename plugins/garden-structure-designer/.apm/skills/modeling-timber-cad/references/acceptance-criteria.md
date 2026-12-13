# Acceptance Criteria (`modeling-timber-cad`)

## Contents
- [Sculta 3D Pre-Flight Gates](#sculta-3d-pre-flight-gates)
- [Option C CAD & DXF Gates](#option-c-cad--dxf-gates)

## Sculta 3D Pre-Flight Gates
- `sculta_generator.py` runs `npx -y sculta-3d eval --scene --critique --strict` with `ok: true` and zero missing `strict_access` fields.
- Non-empty `assembly.sculta`, `assembly.glb`, `assembly.step`, 4-view `preview.png`, and 3-view `blueprint.svg` exist in `outputs/sculta-preview/`.

## Option C CAD & DXF Gates
- `cad_backend_build123d.py` produces valid B-Rep `outputs/model.step` and `assembly.glb` (`RH_Z_UP` + SHA-256 manifest).
- `render_drawings.py` emits all 8 SVG sheets (`blueprint-*.svg` via OpenCASCADE HLR; `drawing-*.svg` via Three.js WebGL `>= 24`-bit depth) with `data-role`, `data-tag`, midpoint labels, and current revision title blocks.
- `export_cad.py` produces `outputs/cad/SB01-structure.dxf` and `SB02-plan.dxf` (`$INSUNITS = 4`, `GSD` XDATA).
