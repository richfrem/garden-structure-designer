---
name: compiling-construction-packages
description: "Generates revision-bound carpenter cut lists, lumber purchase lists, budgets, assembly guides, and final construction PDF packages. Use for Stages 6, 6.5, and 7 compilation."
allowed-tools: Read, Write, Bash
---

# Compiling Construction Packages

Transforms verified structural models and approved drawings into carpenter cut lists, procurement/assembly docs, consistency-checked manifests, and final compiled PDF construction packages.

## Contents

- [Constraints](#constraints)
- [Modes](#modes)
- [Quick start](#quick-start)
- [Workflow](#workflow)
- [Verification](#verification)
- [References](#references)

## Constraints

- **Fail-Closed Inputs**: Missing miter/bevel angles, section sizes, region, side counts, or brace data halt generation (`MISSING_INPUT`); never guess dimensions.
- **No Drawing/DXF Regeneration in Stage 7**: `compile_package.py` validates existing Stage 4 DXF bytes via `cross_artifact_validator.validate_dxf_artifacts` and embeds approved SVGs/PNGs—never regenerates CAD files.
- **Red-Team Pre-Flight**: Stage 7 requires `drawing-red-team-report.json` with `may_claim_success: true` bound to the active revision and at least one render in `outputs/high-resolution-image/`.

## Modes

| Mode | Stage | Script(s) | Reference |
|---|---|---|---|
| `cut-lists` | 6 | `fabrication_builder.py` → `outputs/fabrication/cut-list.json` | [cut-lists.md](references/modes/cut-lists.md) |
| `builder-docs` | 6 | `builder_docs_compiler.py`, `assembly_guide_validator.py` | [builder-docs.md](references/modes/builder-docs.md) |
| `pdf-compilation` | 6.5 / 7 | `package_consistency_validator.py`, `compile_package.py`, `embed_svgs.py` | [pdf-compilation.md](references/modes/pdf-compilation.md) |

## Quick start

```bash
python3 scripts/fabrication_builder.py context/staging/structure.json outputs
python3 scripts/builder_docs_compiler.py context/staging outputs
python3 scripts/package_consistency_validator.py --staging-dir context/staging --outputs-dir outputs
python3 scripts/compile_package.py context/staging outputs
```

## Workflow

1. Generate `outputs/fabrication/cut-list.json` and the 3 builder docs (`assembly-guide.md`, `budget-estimate.md`, `lumber-purchase-list.md`) in Stage 6.
2. Validate Stage 6.5 package consistency (`package_consistency_validator.py`), then hand off to `verifying-construction-drawings` (`red-team-review`).
3. After `may_claim_success: true` is issued, run `compile_package.py` to produce `<stem>_embedded.md`, compiled PDF, and `outputs/package-manifest.json`.

## Verification

- `pytest tests/test_fabrication_builder.py tests/test_builder_docs_compiler.py tests/test_compile_package_stage7.py tests/test_package_consistency_validator.py`

## References

- [Acceptance Criteria](references/acceptance-criteria.md): Stage 6–7 fabrication and compilation gates.
- [Document Compiler Acceptance Criteria](references/document-compiler-acceptance-criteria.md): Option A layout order, cut-list tables, and PDF assembly rules.
- Modes: [cut-lists](references/modes/cut-lists.md) • [builder-docs](references/modes/builder-docs.md) • [pdf-compilation](references/modes/pdf-compilation.md)
