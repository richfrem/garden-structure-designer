# Option C Dual-Path Drawings Mode (`option-c-drawings`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- **Blueprints (`blueprint-{plan,elevation,isometric,component-isolation}.svg`)**: Must project through OpenCASCADE C++ HLR (`cad_projection_hlr.py`).
- **Presentations (`drawing-{plan,elevation,isometric,perspective}-view.svg`)**: Must render via Three.js WebGL (`render_presentation_webgl.py`) with verified `>= 24`-bit depth buffer.
- All member roots carry `data-role`, `data-tag`, visible midpoint labels, and current `revision_id` / `revision_hash` title blocks.

## Workflow
```bash
python3 scripts/render_drawings.py context/staging/structure.json
```
Produces all 8 SVG sheets in `outputs/`.
