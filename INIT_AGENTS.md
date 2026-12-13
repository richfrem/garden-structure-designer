# INIT_AGENTS.md

## Overview & Agent Bootstrap
This document provides bootstrap procedures, operational workflows, and triage steps for agents running inside `garden-structure-designer`.

Canonical constraints, CAD invariants, and non-negotiables live in [`AGENTS.md`](AGENTS.md). System architecture lives in [`architecture.md`](architecture.md), and project-scoped installation lives in [`INSTALL.md`](INSTALL.md).

## Installation & Commands
```bash
# 1. Initialize CADCraft submodule & compile optional headless CLI
git submodule update --init --recursive
python3 plugins/garden-structure-designer/.apm/skills/modeling-timber-cad/scripts/build_cadcraft.py

# 2. Install plugin at project scope via APM (never --global)
apm install ./plugins/garden-structure-designer

# 3. Run Stage 3.5 Sculta Pre-Flight on context/staging/structure.json
python3 plugins/garden-structure-designer/.apm/skills/orchestrating-garden-designs/scripts/orchestrating_garden_designs.py --preflight-sculta

# 4. Run Stage 5 Adversarial Drawing Red-Team Gate
python3 plugins/garden-structure-designer/.apm/skills/verifying-construction-drawings/scripts/run_drawing_red_team.py --svg-dir outputs --model context/staging/structure.json --report-dir context/staging --md-dir outputs
```

## Stop-and-Diagnose Protocol

When a pipeline run produces contradictory, stale, missing, or poor outputs, STOP immediately and diagnose:

### 1. Mandatory Triggers
- Red-team report says `FAIL`, `BLOCKED`, or `may_claim_success: false`.
- Stage 3.5 Sculta `--strict` check reports `ok: false` or self-intersecting surfaces.
- Quality dashboard says `COMPLETED` while red-team/content reports say `FAIL`.
- Generated SVGs are placeholder-quality or blank.
- Required staging artifacts are missing or path-split.

### 2. Triage Inspection
```bash
python3 plugins/garden-structure-designer/.apm/skills/orchestrating-garden-designs/scripts/orchestrating_garden_designs.py --check-session
python3 plugins/garden-structure-designer/.apm/skills/orchestrating-garden-designs/scripts/run_obstacle_triage.py
cat context/staging/drawing-red-team-report.json 2>/dev/null || true
cat outputs/quality-dashboard.md 2>/dev/null || true
```

### 3. Obstacle Classification & Resolution
Classify the failure into one category:
`PATH_SPLIT`, `STALE_REPORT`, `RECOVERY_REQUIRED`, `RENDERER_PLACEHOLDER_OUTPUT`, `VALIDATOR_TOO_WEAK`, `VALIDATOR_TOO_STRICT`, `MISSING_STAGING_ARTIFACT`, `SOURCE_HASH_MISMATCH`, `DASHBOARD_STALE_OR_WRONG_PATH`, `PRODUCER_SELF_CERTIFICATION`, `SKILL_CONTRACT_INSUFFICIENT`, `RENDERER_IMPLEMENTATION_REQUIRED`, or `HUMAN_REVIEW_REQUIRED`.

- Fix paths/stale dashboards before rewriting generators.
- Never weaken a validator that is correctly catching errors.
- Never claim success if `may_claim_success: false`.
