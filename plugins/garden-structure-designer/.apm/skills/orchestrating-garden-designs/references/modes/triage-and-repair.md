# Obstacle Triage & Repair Mode (`triage-and-repair`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Halts the pipeline whenever reports, paths, journals, or approvals conflict (`PATH_SPLIT`, `RECOVERY_REQUIRED`, `MISSING_STAGING_ARTIFACT`, `DASHBOARD_STALE_OR_WRONG_PATH`, `STALE_APPROVAL`, `RENDERER_PLACEHOLDER_OUTPUT`, `UNKNOWN_OBSTACLE`).
- Never weakens validators or claims PASS on conflicting evidence. If a C5 journal is stuck in `COMMITTING`, run `structure_io.recover_journals` first.
- `error_classifier.py` routes structured error codes to the owning hub (`orchestrating-garden-designs`, `engineering-timber-structures`, `modeling-timber-cad`, `verifying-construction-drawings`, `compiling-construction-packages`); non-retryable and human-review codes never auto-repair.

## Workflow
```bash
python3 scripts/run_obstacle_triage.py
python3 scripts/repair_orchestrator.py context/staging/drift_report.json
```
Writes `context/staging/obstacle-triage-report.json` and `outputs/obstacle-triage-report.md` with a single `recommended_next_action`.
