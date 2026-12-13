# Intake Normalization Mode (`intake`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Converts user conversation and reference images into `context/staging/structure.json` without silent defaults; missing or ambiguous values return clarification flags.
- Jurisdiction (`intent.jurisdiction`) must be confirmed before any structural computation.
- Supports `RadialHubTopology` ($N \ge 5$) and `OrthogonalGridTopology` (`rectangle`/`square`, $N \ge 4$); `HipRidgeTopology` fails closed with `TOPOLOGY_NOT_IMPLEMENTED`.
- All writes use `structure_io.py` transactions (`begin_transaction` / `commit_transaction`).

## Workflow
```bash
python3 scripts/validate_intent.py context/staging/structure.json
python3 scripts/validate_topology_intent.py context/staging/structure.json
```
Stop on any structured error (`GEOMETRY_INVALID`, `TOPOLOGY_CARDINALITY_MISMATCH`, `HUB_TYPE_MISMATCH`, `UNKNOWN_TOPOLOGY_FAMILY`, `TOPOLOGY_NOT_IMPLEMENTED`).
