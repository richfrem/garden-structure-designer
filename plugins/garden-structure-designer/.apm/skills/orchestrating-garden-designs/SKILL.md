---
name: orchestrating-garden-designs
description: "Orchestrates end-to-end garden structure design from interactive requirements intake through fail-closed CAD, Sculta pre-flight, red-team QA, and construction PDF compilation. Use when designing a pergola, gazebo, or pavilion from English prompts or running the full pipeline."
allowed-tools: Read, Write, Bash
---

# Orchestrating Garden Designs

Interactive, stateful pipeline controller for `garden-structure-designer`. Runs in the main thread to interview the user, lock `context/staging/structure.json`, and execute every fail-closed stage from 0 through 8 without shortcuts.

## Contents

- [Constraints](#constraints)
- [Quick start](#quick-start)
- [Workflow](#workflow)
- [Verification](#verification)
- [References](#references)

## Constraints

- **Main-Thread Interactive Intake**: Conduct Blocks 0–4 directly with the user; never isolate the interview inside a subagent.
- **Zero Silent Defaults**: Never invent missing dimensions, lumber sizes, roof pitches, hub types, or jurisdiction loads.
- **Topology Scope**: Supports `RadialHubTopology` ($N \ge 5$) and `OrthogonalGridTopology` (`rectangle`/`square`, $N \ge 4$); `HipRidgeTopology` remains reserved (`TOPOLOGY_NOT_IMPLEMENTED`).
- **Fail-Closed Gates & Isolation**: Every gate blocks downstream stages on failure. Never run `rm -rf outputs/*`, and never compile PDFs without `verifying-construction-drawings` approval (`may_claim_success: true`).
- **Simulation Mode**: For isolated dry-run testing without touching `context/` or `outputs/`, follow [simulation.md](references/modes/simulation.md) (`GSD_STAGING_DIR` + `GSD_OUTPUT_DIR`).

## Quick start

```bash
python3 scripts/orchestrating_garden_designs.py --check-session
python3 scripts/orchestrating_garden_designs.py --validate-intake
python3 scripts/orchestrating_garden_designs.py --preflight-sculta
```

## Workflow

1. **Interactive Intake & Archive Check**: Read [interview-protocol.md](references/interview-protocol.md) and [intake mode](references/modes/intake.md). Run `--check-session` (Block 0), record `**Dispatch Strategy:**` (Block 1), ask 1–2 progressive-disclosure questions at a time (Block 2), confirm the recap (Block 3), and validate `context/staging/structure.json`.
2. **Full Fail-Closed Pipeline (Stages 0 → 8)**: Read [pipeline-stages.md](references/pipeline-stages.md). Execute Stages 0–8 sequentially across `engineering-timber-structures`, `modeling-timber-cad` (including Stage 3.5 Sculta Pre-Flight), `verifying-construction-drawings`, and `compiling-construction-packages`, updating `context/design-dashboard.md` at each stage.
3. **Stop-and-Diagnose**: On any gate failure, conflict, or stale approval, halt and invoke [triage-and-repair](references/modes/triage-and-repair.md) per [fallback-tree.md](references/fallback-tree.md).

## Verification

Confirm every gate in [acceptance-criteria.md](references/acceptance-criteria.md) passes for the current `revision_id` and `revision_hash`:
- `outputs/sculta-preview/` has watertight `ok: true` and non-empty `.glb`, `.step`, `.svg`, and quad `.png`
- `outputs/quality-dashboard.md` reports `COMPLETED` with `outputs/package-manifest.json` and compiled PDF present

## References

- [Interview Protocol](references/interview-protocol.md): Session archive check, dispatch strategy, HITL interview questions, and early-exit handling.
- [Pipeline Stages](references/pipeline-stages.md): Complete Stages 0–8 skill/script matrix, revision rules, and stop-and-diagnose triggers.
- [Acceptance Criteria](references/acceptance-criteria.md): Required intake, Sculta, CAD, and package completion gates.
- [Fallback Tree](references/fallback-tree.md): Recovery paths for topology, Sculta, physics, and red-team failures.
- [Intake Mode](references/modes/intake.md) • [Triage & Repair Mode](references/modes/triage-and-repair.md) • [Simulation Mode](references/modes/simulation.md)
- Workflow diagram: [orchestrating-garden-designs-flow.mmd](orchestrating-garden-designs-flow.mmd)
