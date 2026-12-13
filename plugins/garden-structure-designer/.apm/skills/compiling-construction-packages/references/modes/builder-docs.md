# Builder Docs Mode (`builder-docs`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Generates `outputs/assembly-guide.md`, `outputs/budget-estimate.md`, and `outputs/lumber-purchase-list.md` from `structure.json` and `outputs/fabrication/cut-list.json`.
- Board feet derive strictly as `(actual_width * actual_depth / 12) * cut_length`; tripod hoisting text emits only when rafter count is divisible by 3.
- `assembly_guide_validator.py` checks saw miter/bevel settings, tripod instructions, and mandatory test-cut warnings.

## Workflow
```bash
python3 scripts/builder_docs_compiler.py context/staging outputs
python3 scripts/assembly_guide_validator.py outputs/assembly-guide.md context/staging/structure.json
```
