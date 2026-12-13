# Building Code Mode (`building-code`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Never compute structural geometry or member sizing before confirming `intent.jurisdiction` and local snow/wind design loads.
- Screening checks verify height limits and tributary loads against `code`; any `BLOCKED`, `FAIL`, or `REQUIRES_ENGINEER_REVIEW` status halts the pipeline immediately.

## Workflow
1. Read user location from `structure.json` (`intent.jurisdiction`).
2. Populate/verify `code` ground snow load, wind pressure, and height limit fields via transaction authority (`structure_io.py`).
3. Confirm Stage 3 `structural_physics_validator.py` passes with zero code warnings.
