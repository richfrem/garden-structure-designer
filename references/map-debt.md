# Map debt

## Finished gazebo dimensional and engineering binding

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-diagnostic
- Artifact affected: plugins/garden-structure-designer/scripts/geometry_engine.py; roof assembly modeling; jurisdiction design checks; obstacle triage taxonomy.
- Friction observed: Valid intake seals a candidate with inconsistent height fields and no finished roof covering/support, while screening cannot verify site-specific structural and foundation design.
- Why not fixed now: The defect spans inconsistent geometry, missing roofing/support representation and missing engineering checks. No safe bounded correction was established during this diagnostic; engineering approval cannot be inferred from a screening pass.
- Recommended fix: Bind finished roof edge and peak constraints in a single datum; add roofing/support/anchor design inputs and checks; write failing regression tests before production changes; expand triage codes for measured binding conflicts; rerun full independent QA.
- Evidence/repro: outputs/10ft-yellow-cedar-gazebo-cedar-roof/preflight-evidence.json; geometry diagnostic transaction candidate path and member extrema recorded there; context/staging/drift_report.json.
- Severity: L
- Repeat: YES (height and screening issues overlap orchestrator F-20 and existing documented calculation behavior)
- Status: ESCALATED

## Triage lacks geometric binding classification

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-diagnostic
- Artifact affected: plugins/garden-structure-designer/scripts/run_obstacle_triage.py
- Friction observed: Measured height/roof envelope conflicts return UNKNOWN_OBSTACLE rather than a specific geometry or engineering code.
- Why not fixed now: Taxonomy correction is deferred with the broader geometry repair; no production code was changed in this diagnostic.
- Recommended fix: Add revision-bound drift report detection and member-specific geometric-binding classifications with failing tests first.
- Evidence/repro: Run python3 plugins/garden-structure-designer/scripts/run_obstacle_triage.py with the new drift report; its original output was UNKNOWN_OBSTACLE/BLOCK_AND_REPORT; design-specific evidence is separately attached.
- Severity: M
- Repeat: NO
- Status: OPEN

## Target-aware finished roof geometry repair

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-geometry-repair
- Artifact affected: geometry_engine.py; cad_language_translator.py
- Friction observed: Earlier height summaries, hub maximum, roof bounds and post cuts contradicted intent, and translator silently defaulted brace run/stock and secondary counts.
- Why not fixed now: Fixed at source after meaningful failing regressions; remaining engineering and rendering gates are separate.
- Recommended fix: Preserve target-aware roof-envelope/normal-layer/backed-hip/post-standoff contracts in the downstream kernel and fabrication schedule.
- Evidence/repro: 49 focused tests pass; hardcode_guard passes both files; outputs/10ft-yellow-cedar-gazebo-cedar-roof/geometry-repair-evidence.json and geometry-stage-handoff.md.
- Severity: L
- Repeat: YES
- Status: RESOLVED (geometry binding and silent input fallback scope only; site engineering remains unresolved).

## Whole-assembly site rotation and decimal slope validation

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-site-rotation
- Artifact affected: geometry_engine.py; cad_language_translator.py; validate_intent.py; three pitch schemas.
- Friction observed: Unrotated geometry gave five bed posts/one patio post despite explicit four/two intent; integer-only pitch patterns rejected solver-derived rational slope.
- Why not fixed now: Fixed at source after failing regressions.
- Recommended fix: Preserve complete-assembly/reference-vector yaw covariance and finite decimal pitch support across downstream kernels/schemas.
- Evidence/repro: 94 focused tests pass; three-file hardcode guard pass; site-rotation-repair-evidence.json.
- Severity: L
- Repeat: NO
- Status: RESOLVED (diagram classification verified; field survey and structural checks remain pending).

## PDF SVG source leakage and viewport-ratio false failures

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-package-completion
- Artifact affected: `plugins/garden-structure-designer/scripts/embed_svgs.py`, `visual_svg_smoke_test.py`, regression tests, package QA workflow.
- Friction observed: Inline SVG markup appeared as literal text in compiled PDF output, and Quick Look's square raster could falsely flag a correctly sized 4:3 SVG as clipped.
- Why not fixed now: Fixed in this cycle using failing-first regression tests; no unresolved code change remains.
- Recommended fix: Keep vector SVGs embedded as `data:image/svg+xml;base64` images and prefer Chromium rasterization with exact requested viewport dimensions; retain tests for absence of raw SVG source and exact 1600×1200 pixels.
- Evidence/repro: `tests/test_embed_svgs.py`, `tests/test_compile_package.py`, `tests/test_visual_svg_smoke_test.py`; both final 11-page gazebo PDFs extract without `<svg`, `data-role`, `viewBox` or `<path` source text; both 8-sheet smoke reports PASS at 1600×1200.
- Severity: M
- Repeat: NO
- Status: RESOLVED

## SAW_SETTINGS numeric formatting disagreement

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-package-completion
- Artifact affected: `plugins/garden-structure-designer/scripts/cross_artifact_validator.py` and its tests.
- Friction observed: The validator compared JSON numeric angle values as strings and rejected the equivalent values `0.0` and `0` in both current packages.
- Why not fixed now: Fixed at source after a focused failing regression test.
- Recommended fix: Preserve float-based comparisons with an explicit 0.01-degree tolerance and regression coverage for equivalent formatting and true numeric mismatch.
- Evidence/repro: `tests/test_cross_artifact_validator_saw_settings.py`; both cedar and metal `cross_artifact_validator.py` package checks now PASS.
- Severity: M
- Repeat: NO
- Status: RESOLVED

## Missing self-evolution helper scripts

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-package-completion
- Artifact affected: repository self-evolution tooling (`distill_playbook.py`, `verify_evolution_receipt.py`).
- Friction observed: The policy references playbook-index and evolution-receipt helpers, but neither helper exists in the checked repository.
- Why not fixed now: Adding governance automation is outside this gazebo/package scope; playbook and index entries plus the cycle trace are recorded manually.
- Recommended fix: Provide maintained CLI helpers for deterministic playbook indexing and trace/receipt verification, then document their canonical invocation.
- Evidence/repro: `rg --files | rg 'distill_playbook|verify_evolution_receipt'` returns no paths; `.agent/rules/self-evolution-policy.md` names both capabilities.
- Severity: S
- Repeat: NO
- Status: OPEN

## New roof solids missing legacy depth-order priorities

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-package-completion
- Artifact affected: `plugins/garden-structure-designer/scripts/render_drawings.py` legacy depth-sort role bias map.
- Friction observed: The depth-sort helper raised `KeyError` for the new `roof_deck` and `roof_covering` member roles.
- Why not fixed now: Fixed by adding declared z-order priorities for both roof roles and rerunning the exposed regression.
- Recommended fix: Keep any future solid roles represented in depth-order priorities and cover them in role-aware renderer tests.
- Evidence/repro: `tests/test_hex_pergola_physical_geometry.py::test_3d_view_footings_clipped_at_grade` passes after the fix.
- Severity: S
- Repeat: NO
- Status: RESOLVED

## Isolated worktree CADcraft test prerequisite

- Logged date: 2026-10-12
- Cycle/Session ID: 10ft-yellow-cedar-gazebo-package-completion
- Artifact affected: `vendor/cadcraft` submodule initialization in isolated worktrees.
- Friction observed: The pinned CADcraft submodule was not initialized in the design worktree, causing its three probe tests to fail before exercising the probe.
- Why not fixed now: Initialized the exact gitlink revision in this worktree; durable setup instructions already describe the submodule prerequisite.
- Recommended fix: Initialize declared submodules when preparing worktrees used for repository-wide tests.
- Evidence/repro: `git submodule update --init vendor/cadcraft`; `tests/test_constraint_solver_probe.py` passes 4/4.
- Severity: S
- Repeat: NO
- Status: RESOLVED

## Geometry fidelity in photorealistic renders

- Logged date: 2026-12-12
- Cycle/Session ID: 10ft-yellow-cedar-hex-pergola-photorealistic-renders
- Artifact affected: `.apm/skills/modeling-timber-cad/references/modes/photorealistic-prompts.md` in the garden structure designer plugin.
- Friction observed: Image generation changed timber and joinery details despite the two CAD references and a geometry-locked prompt. The documented CAD-preserving fallback supplies untextured views.
- Why not fixed now: This request covers two final PNGs. Both use the existing member-indexed GLB for the structure and generated images for the environment and cedar texture.
- Recommended fix: Add a supported textured GLB render workflow with per-member visibility and source geometry checks.
- Evidence/repro: Compare the initial image generation shots made from `render-prompt.txt` to the CAD top view and member bounds in `assembly.glb.manifest.json` for the hex pergola.
- Severity: M
- Repeat: NO
- Status: OPEN
