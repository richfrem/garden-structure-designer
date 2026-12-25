# ADR-004: Evaluation of SolidCraft (`tangency-labs/solidcraft`) vs. Sculta

## Context
Following the integration of `sculta-3d` as the Stage 3.5 pre-flight gate (see [ADR-003](003-apm-hub-consolidation-and-sculta.md)), we evaluated `tangency-labs/solidcraft` (pinned shallow checkout at commit `60baeb70ad071a78e53cc2eb83bac8f2b091dcc9`) to determine whether `garden-structure-designer` should adopt SolidCraft in its core pipeline.

## Evaluation Findings
SolidCraft is a full, history-based parametric 3D B-Rep CAD application written in Rust (69 crates, custom `solidcore` kernel, desktop/web UI, CAM/render stack, built-in `solidcraft-cli mcp --headless`, dual-licensed `MIT OR Apache-2.0`).

Compared directly against `garden-structure-designer` invariants (`AGENTS.md`, `architecture.md` C4):

| Dimension | Sculta (Stage 3.5 Pre-Flight) | SolidCraft (`60baeb70`) | Contract Fit |
|---|---|---|---|
| **Footprint & Speed** | ~1.7 MB native / ~0.8 MB WASM; ~20 ms zero-GPU eval | Full 69-crate Rust parametric CAD + `solidcore` B-Rep | Sculta fits a fast fail-closed pre-flight gate; SolidCraft overlaps Stage 4 (`build123d`/OCCT). |
| **DXF `APPID` / `XDATA`** | Not used for DXF exchange | `crates/io/src/dxf_out.rs` emits `APPID = ["ACAD"]` only; no custom `GSD` `XDATA` | Fails C4 requirement for registered `APPID GSD` XDATA on every top-level `INSERT` (`ExchangeWriter` remains authoritative). |
| **Semantic SVG Blueprints** | Diagnostic `blueprint.svg` preview only | `crates/feature-drawing` emits drawings with no `data-role` / `data-tag` attributes | Fails `AGENTS.md` #3 and C4 semantic SVG invariants (`cad_projection_hlr.py` remains authoritative). |
| **glTF Coordinate Frame** | Preview mesh only | `crates/io/src/glb.rs` converts internal Z-up mm to **Y-up metres** | Fails `AGENTS.md` #10 native `RH_Z_UP` exchange requirement (`cad_export_glb.py` remains authoritative). |
| **License** | `GPL-3.0-or-later` (CLI/MCP subprocess boundary) | `MIT OR Apache-2.0` | Permissive license is favorable for optional downstream tooling. |

## Decision
1. **No-Go for Core Pipeline Integration**: Do **not** integrate SolidCraft into Stage 3.5 (Sculta pre-flight) or Stage 4 (Option C dual-path `build123d`/OCCT HLR + Three.js WebGL + `ExchangeWriter` DXF). Adding a second B-Rep kernel would duplicate existing capabilities and introduce contract drift against `structure.json`, semantic SVGs, `GSD` XDATA DXFs, and `RH_Z_UP` GLB exchange.
2. **Preserve Single Authority**: `context/staging/structure.json` remains the sole canonical data bus, Python owns 3D structural geometry, Sculta handles Stage 3.5 pre-flight, and OpenCASCADE/`build123d` handles Stage 4 B-Rep and HLR blueprints.
3. **Revisit Triggers (Optional Companion Use Cases)**:
   - **Custom Steel Hardware / Joinery**: If future designs require fabricated steel gusset plates, post bases, or polygonal hub collars beyond off-the-shelf connectors, `crates/feature-sheet-metal` (flat-pattern DXF) and `crates/feature-frames` (weldment gussets/copes) are strong candidates as an isolated subprocess tool.
   - **Interactive Human Viewer**: `solidcraft-cli` / desktop / browser app may serve as an optional downstream STEP/GLB inspection viewer alongside `open_in_cadcraft.py`.
   - **Long-Term OCCT Replacement**: Re-evaluate only if reducing Python/OpenCASCADE (`build123d`) footprint becomes an explicit goal and SolidCraft adds custom DXF `XDATA`, semantic SVG tagging, and `RH_Z_UP` GLB export options.
