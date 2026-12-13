# Physics Screening Mode (`physics-screening`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Fail-closed Stage 3 engineering screening: post slenderness ($L/d \le 50$), beam deflection proxy ($L/240$), and footing bearing area vs. post area.
- Outputs `context/staging/physics-validation-report.json` bound to the current `source_hash`, `revision_id`, and `revision_hash`.

## Workflow
```bash
python3 scripts/structural_physics_validator.py context/staging/structure.json
```
Any `FAIL` or `BLOCKED` status halts the pipeline immediately.
