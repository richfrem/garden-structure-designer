# Photorealistic Prompts Mode (`photorealistic-prompts`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Use the **Hybrid workflow**: deterministic `.py` locks all CAD invariants, then the agent refines photography, framing, lighting, and site context from `sculta-preview/preview.png`.
- All geometry numbers (post count, sides/grid, hub type, roof pitch/covering, species, bracing, footings, and negative locks) MUST come **strictly** from sealed `structure.json` via `render_prompt_builder.py`. Follow the section layout in `references/example-hex-gazebo-prompt.md`.
- Stage 7 package compilation places the hero image (`hero_render_*.png`) on the **Page 1 Front Cover** of `design-package.pdf` and requires at least one rendered image in `outputs/high-resolution-image/*_render_*.png`.
- Renders are bound to one revision and must be regenerated after any committed revision change.

## Workflow
1. Run `python3 scripts/render_prompt_builder.py` against sealed `structure.json` to produce `outputs/<project>/render-prompt.draft.txt`.
2. Read `outputs/<project>/sculta-preview/preview.png` (and any confirmed yard photos under `inputs/yard/`), then refine scene composition, camera angles, lighting, and wood grain into `outputs/<project>/render-prompt.txt` without altering the locked geometry block.
3. Pass `outputs/<project>/render-prompt.txt` to `image-generator`, save resulting hero and joinery renders as `outputs/<project>/high-resolution-image/hero_render_*.png` and `joinery_render_*.png`, and visually audit them against `sculta-preview/preview.png` before approving PDF compilation.
4. Keep caption *"Visual concept only — construction geometry is governed by validated JSON/SVG artifacts."* on every concept render.
5. **CAD-Exact Fallback / Zero-Drift Cover Path**: When AI image-generation capacity is rate-limited (`HTTP 429`) or 100% member-count fidelity to blueprints is preferred over photographic illustration, promote `render-iso.png` → `high-resolution-image/cad_iso_render_1.png` and `sculta-preview/preview.png` → `high-resolution-image/cad_4view_render_2.png` (`compile_package.py` places `cad_iso_render_*` on Page 1 with caption *"Authoritative 3D CAD Solid Isometric View — 100% geometry-exact to validated JSON/SVG artifacts."*).
