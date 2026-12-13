# Fail-Closed Engineering & CAD Pipeline Stages

## Contents

- [Architecture & Transaction Authority](#architecture--transaction-authority)
- [Complete Stage Execution Matrix (Stages 0 → 8)](#complete-stage-execution-matrix-stages-0--8)
- [Revision Mode Rules](#revision-mode-rules)
- [Stop-and-Diagnose & Repair](#stop-and-diagnose--repair)

---

## Architecture & Transaction Authority

- **Authority**: Python owns design intent, structural math, coordinates, stable member IDs (`P1..PN`, `FT1..FTN`, `B1..BN`, `K1A..KNB`, `R1..RN`, `HUB`), connections, and fabrication quantities.
- **Single Data Bus**: `context/staging/structure.json` is the sole source of truth. Every canonical write goes through `structure_io.py` (`begin_transaction` / `commit_transaction`), stamping a new `revision_id` and `revision_hash` (`gsd-json-v1`) and purging stale derived artifacts.
- **No Shortcuts**: Every gate in Stages 0–8 is fail-closed. Never skip a stage, weaken a validator, or self-certify drawings.

---

## Complete Stage Execution Matrix (Stages 0 → 8)

Update `context/design-dashboard.md` as each stage completes or fails.

| Stage | Hub Skill (Mode) | Script(s) | Fail-Closed Exit Gate |
|---|---|---|---|
| **0** | `orchestrating-garden-designs` (`pipeline`) | `load_applicable_lessons.py` | Active lessons from `learning-registry.json` applied |
| **0.5** | `orchestrating-garden-designs` (`intake`) | `validate_intent.py`, `validate_topology_intent.py`, `schema_validator.py --strict --json-output ...` | 15 required keys verified; `RadialHubTopology` ($N \ge 5$); `schema-validation-report.json` written |
| **1a** | `engineering-timber-structures` (`cad-constraints`) | `cad_language_translator.py` | `cad_constraints` written; `meta.lifecycle = CONSTRAINTS_DEFINED` |
| **1b** | `engineering-timber-structures` (`building-code`, `geometry-and-topology`) | `geometry_engine.py` | `geometry._sealed = true`; zero code/height warnings |
| **2** | `engineering-timber-structures` (`geometry-and-topology`, `joinery-and-bracing`) | `topology_compiler.py`, `constraint_solver.py` | Solved arrays match intent; `geometry.joints.topology` locked |
| **3** | `engineering-timber-structures` (`physics-screening`) + `validation-agent` | `structural_physics_validator.py` | $L/d \le 50$, $L/240$, footing bearing PASS |
| **3.5** | `modeling-timber-cad` (`sculta-preflight`) | `sculta_generator.py` (`sculta-3d eval --scene --critique --strict`) | Watertight manifold (`ok=True`), intersection/clearance lint, `.glb`/`.step`/quad `.png`/3-view `.svg` |
| **4** | `modeling-timber-cad` (`solid-cad-build123d`, `option-c-drawings`, `dxf-exchange`) | `cad_backend_build123d.py`, `render_drawings.py`, `export_cad.py` | 8 SVGs (Option C HLR + WebGL) + `SB01-structure.dxf` & `SB02-plan.dxf` |
| **4.5** | `validation-agent` | Static XML + PNG vision proxy | Zero dimension drift; human PNG topology confirmation if renders exist |
| **5.5** | `verifying-construction-drawings` (`visual-smoke`) | `cross_artifact_validator.py` | Parsed DXF/SVG 1:1 member ID & `GSD` XDATA parity |
| **5.6** | `verifying-construction-drawings` (`visual-smoke`) | `visual_svg_smoke_test.py`, `hardcode_guard.py` | Raster CV smoke `PASS`; zero silent defaults |
| **6** | `compiling-construction-packages` (`cut-lists`, `builder-docs`) | `fabrication_builder.py`, `builder_docs_compiler.py` | Revision-bound `cut-list.json` + 3 builder docs |
| **6.5** | `compiling-construction-packages` (`pdf-compilation`) | `package_consistency_validator.py` | All 8 SVGs, 2 DXFs, cut list, and renders present |
| **5** | `verifying-construction-drawings` (`red-team-review`) + `drawing-red-team-agent` | `run_drawing_red_team.py` | `may_claim_success: true` bound to current revision |
| **7** | `compiling-construction-packages` (`pdf-compilation`) | `compile_package.py` | Compiled PDF + `outputs/package-manifest.json` |
| **8** | `orchestrating-garden-designs` (`triage-and-repair`) | `lesson_curator.py`, `failure_to_test.py`, `generate_quality_dashboard.py` | Lessons & regressions recorded; dashboard `COMPLETED` |

Also run `modeling-timber-cad` (`photorealistic-prompts`: `render_prompt_builder.py` → agent visual refinement against `sculta-preview/preview.png` into `render-prompt.txt` → `image-generator` saved under `outputs/<project>/high-resolution-image/hero_render_*.png`) prior to Stage 6.5/7 so the hero architectural render populates the **Page 1 Front Cover** of `design-package.pdf`.

---

## Revision Mode Rules

- Any user request to revise, restyle, or fix `outputs/` is a **full deterministic package revision** — never a presentation-only edit.
- Intent or geometry edits must go through `structure_io.py` / `reset_derived.py`, invalidating all prior staging reports, cut lists, SVGs, DXFs, and red-team approvals.
- Re-run Stages 1–8 cleanly so every output carries the active `revision_id` and `revision_hash`.

---

## Stop-and-Diagnose & Repair

Halt immediately and invoke the `obstacle-triage` skill (`run_obstacle_triage.py`) whenever:
- Reports or staging paths conflict (`PATH_SPLIT`, `STALE_APPROVAL`, `SOURCE_HASH_MISMATCH`)
- Stage 3.5 Sculta `--strict` detects a self-intersecting solid or missing watertight manifold (`ok=False`)
- `adversarial-drawing-reviewer` returns `FAIL`, `BLOCKED`, or `may_claim_success: false`
- Any SVG looks like placeholder geometry (`RENDERER_PLACEHOLDER_OUTPUT`)

Follow the single `recommended_next_action` emitted by `obstacle-triage` without weakening any validator.
