# Acceptance Criteria (`compiling-construction-packages`)

## Contents
- [Fabrication & Builder Docs Gates](#fabrication--builder-docs-gates)
- [Master Compilation Gates](#master-compilation-gates)

## Fabrication & Builder Docs Gates
- `fabrication_builder.py` emits revision-bound `outputs/fabrication/cut-list.json` with zero guessed angles or dimensions.
- `builder_docs_compiler.py` writes `outputs/assembly-guide.md`, `outputs/budget-estimate.md`, and `outputs/lumber-purchase-list.md` passing `assembly_guide_validator.py`.

## Master Compilation Gates
- `package_consistency_validator.py` confirms all 8 SVGs, 2 DXFs, `cut-list.json`, and photorealistic renders exist for the active revision.
- `compile_package.py` verifies `may_claim_success: true`, validates exact Stage 4 DXF bytes without regenerating them, embeds assets, compiles the PDF, and writes `outputs/package-manifest.json`.
