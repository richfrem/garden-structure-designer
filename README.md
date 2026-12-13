# Garden Structure Designer

> **AI-native APM plugin that converts colloquial descriptions of garden structures into Sculta 3D pre-flights, OpenCASCADE B-Rep/HLR blueprints, DXF CAD files, cut lists, and structural construction PDF packages.**

[![Platform: APM](https://img.shields.io/badge/Platform-APM-blue.svg)](https://microsoft.github.io/apm/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)](https://www.python.org/)

---

## 🏗️ What It Does

`garden-structure-designer` is packaged as 5 cohesive APM modal hub skills (`plugins/garden-structure-designer/.apm/skills/`). The stateful **`orchestrating-garden-designs`** skill runs an interactive interview in the main thread (*"a 14ft octagonal cedar gazebo with steep roof and sturdy braces in Victoria, BC"*), normalizes `context/staging/structure.json`, and drives Stages 0–8 fail-closed through:
1. **`orchestrating-garden-designs`**: Interactive interview, intent/topology gates, lessons, triage & dashboard
2. **`engineering-timber-structures`**: Building codes, CAD constraints, 3D geometry (`geometry_engine.py`), topology graph, joinery, bracing, and physics screening
3. **`modeling-timber-cad`**: Stage 3.5 Sculta 3D pre-flight (`sculta-3d`), `build123d` B-Rep solids, Option C Dual-Path SVGs (OpenCASCADE HLR + Three.js WebGL), DXF exchange, and render prompts
4. **`verifying-construction-drawings`**: Cross-artifact DXF/SVG parity, visual smoke, `hardcode_guard.py`, and adversarial red-team QA (`may_claim_success: true`)
5. **`compiling-construction-packages`**: Revision-bound cut lists, lumber/budget/assembly docs, package consistency, and PDF compilation

```mermaid
flowchart TD
    User([👤 User Request]) -->|Progressive Interview| Orch[🎯 orchestrating-garden-designs Skill]
    Orch -->|Normalized Spec| Struct[("context/staging/structure.json")]
    Struct --> Eng["engineering-timber-structures (Stages 1–3)"]
    Eng --> Sculta["modeling-timber-cad: Stage 3.5 Sculta Pre-Flight"]
    Sculta --> CAD["modeling-timber-cad: Stage 4 Option C CAD & DXF"]
    CAD --> QA["verifying-construction-drawings (Stages 5, 5.5, 5.6)"]
    QA --> Pkg["compiling-construction-packages (Stages 6–7)"]
    Pkg --> PDF([📄 design-package.pdf & outputs/cad/*.dxf])
```

---

## 🖼️ Output Showcase (Verified Reference Packages)

Each generated package includes a cover-page **PDF construction book**, 8 **Option C SVGs** (OpenCASCADE HLR blueprints + Three.js shaded sheets), **`.dxf` / `.glb` / `.step` CAD exchanges**, cut/purchase lists, and assembly guides:

| Package | Front Cover Preview | Sculta 4-View Pre-Flight | Key Specs & Package |
|---|---|---|---|
| **10-ft Yellow Cedar Hex Gazebo**<br>(`RadialHubTopology`) | ![10ft Hex Gazebo](outputs/10ft-yellow-cedar-hex-gazebo/high-resolution-image/hero_render_1797135845888.png) | ![Gazebo Sculta 4-View](outputs/10ft-yellow-cedar-hex-gazebo/sculta-preview/preview.png) | 6× 8"×8" Yellow Cedar posts, 6 hip rafters (`6.37:12`), shingle roof envelope, 49 parts • [PDF Package](outputs/10ft-yellow-cedar-hex-gazebo/design-package.pdf) |
| **16×10 Douglas Fir Open Pergola**<br>(`OrthogonalGridTopology`) | ![16x10 Pergola](outputs/16x10-douglas-fir-pergola/high-resolution-image/hero_render_1797135415858.png) | ![Pergola Sculta 4-View](outputs/16x10-douglas-fir-pergola/sculta-preview/preview.png) | 2×3 bays (6×6 posts, 6×12 beams), 7 parallel 4×8 rafters (`0:12`), open sky trellis, 37 parts • [PDF Package](outputs/16x10-douglas-fir-pergola/design-package.pdf) |
| **10-ft Yellow Cedar Hex Open Pergola**<br>(`RadialHubTopology` + Jack Rafters) | ![10ft Hex Open Pergola](outputs/10ft-yellow-cedar-hex-pergola/high-resolution-image/hero_render_1.png) | ![Hex Pergola Sculta 4-View](outputs/10ft-yellow-cedar-hex-pergola/sculta-preview/preview.png) | 6× 8"×8" Yellow Cedar posts, `6:12` open hip + 12 beveled 4×4 jack rafters, CAD-projected 3600×2400 render, 49 parts • [PDF Package](outputs/10ft-yellow-cedar-hex-pergola/design-package.pdf) |

> *Photorealistic concept renders illustrate architectural context; structural geometry and cut lists are governed strictly by the validated CAD (`structure.json`, `blueprint-*.svg`, `.dxf`, and `assembly.glb`) artifacts.*

---

## 🚪 Quick Start

### Interactive Design (Recommended)
Invoke the **`orchestrating-garden-designs`** skill in your main conversation:
> *"I want to design a 14ft octagonal western red cedar gazebo with an 8:12 roof, decorative knee braces, and sonotube footings in Victoria, BC."*

### Automated CLI / Existing `structure.json`
```bash
# Run Stage 3.5 Sculta 3D pre-flight (.glb, .step, quad .png, 3-view .svg)
python3 plugins/garden-structure-designer/.apm/skills/orchestrating-garden-designs/scripts/orchestrating_garden_designs.py --preflight-sculta

# Generate geometry-locked photorealistic render prompt draft (pre-Stage 7)
python3 plugins/garden-structure-designer/.apm/skills/modeling-timber-cad/scripts/render_prompt_builder.py

# Run the programmatic pipeline (Stages 0–8)
python3 plugins/garden-structure-designer/.apm/skills/orchestrating-garden-designs/scripts/orchestrating_garden_designs.py --run-pipeline
```

---

## 📐 Deterministic CAD Kernel & Integrity Invariants

- **Zero Hallucinated Math**: Roof pitches, compound miter/bevel cuts, and member coordinates are calculated deterministically by `geometry_engine.py`.
- **Stage 3.5 Sculta Pre-Flight**: `sculta_generator.py` runs `npx -y sculta-3d eval --scene --critique --strict` (~20 ms) to catch non-manifold or self-intersecting solids and emit `.glb`, `.step`, quad `.png`, and 3-view `.svg` previews.
- **Option C Dual-Path 3D Solid Kernel**:
  - **Vector Blueprints (`blueprint-*.svg`)**: Projected through OpenCASCADE C++ Hidden Line Removal (`HLRBRep_Algo`).
  - **Shaded Presentations (`drawing-*.svg`)**: Rendered from solid `assembly.glb` via Three.js WebGL (`presentation_viewer/`) with $\ge 24$-bit depth testing.
- **Traceable Member IDs**: Every member carries a stable ID (`P1`, `B1`, `R1`, `HUB`, `FT1`, `K1A`) synced across `structure.json`, SVG `data-tag` attributes, DXF `GSD` XDATA, and cut lists.
- **Adversarial Red-Team QA**: Producers never self-certify; `drawing-red-team-agent` (`run_drawing_red_team.py`) issues `may_claim_success: true` bound to the active `revision_id` / `revision_hash`.

---

## 📦 Project-Scoped APM Installation

Install this domain plugin at **project scope** only (never `--global`) via Microsoft APM. See **[INSTALL.md](INSTALL.md)** for full instructions:

```bash
apm install ./plugins/garden-structure-designer
```

---

## 📚 Documentation & Architecture

- **[Project Installation Guide](INSTALL.md)**: Project-scoped APM installation and `.gitignore` hygiene.
- **[System Architecture](architecture.md)**: Deep dive into Stages 0–8, C1–C6 contracts, and transaction safety.
- **[Dependencies & 3GL Toolchains](DEPENDENCIES.md)**: Python, Rust (`vendor/cadcraft`), Node.js (`sculta-3d`, `md-to-pdf`), and OpenCASCADE details.
- **[Architecture Diagrams](docs/architecture/diagrams/README.md)**: System overview and runtime execution sequence Mermaid diagrams.
- **[ADR-003: 5-Hub APM & Sculta](docs/adr/003-apm-hub-consolidation-and-sculta.md)**: Architecture decision record for the 5-hub consolidation and Sculta pre-flight.
- **[Agent Root Instructions](AGENTS.md)** & **[Bootstrap & Triage](INIT_AGENTS.md)**.
