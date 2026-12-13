# Fabrication Cut-Lists Mode (`cut-lists`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- `fabrication_builder.py` replaces deprecated `cut_list_engine.py`; reads angles and extents strictly from `geometry.joints.resolved_model.constraints_resolved` and sealed `geometry`.
- Fails closed on missing angles and binds `outputs/fabrication/cut-list.json` (`fabrication-cut-list/1.0`) to the active `revision_id` / `revision_hash`.

## Workflow
```bash
python3 scripts/fabrication_builder.py context/staging/structure.json outputs/fabrication/cut-list.json
```
