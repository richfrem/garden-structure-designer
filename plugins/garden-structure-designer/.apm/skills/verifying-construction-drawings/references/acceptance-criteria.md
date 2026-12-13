# Acceptance Criteria (`verifying-construction-drawings`)

## Contents
- [DXF & Visual Smoke Gates](#dxf--visual-smoke-gates)
- [Adversarial Red-Team Gate](#adversarial-red-team-gate)

## DXF & Visual Smoke Gates
- `cross_artifact_validator.py` reports zero auditor errors, `$INSUNITS` parity, `GSD` XDATA parity, bounds within `0.01 mm`, and `SB02` `Z=0` planarity.
- `visual_svg_smoke_test.py` passes raster checks for all 8 SVGs and `hardcode_guard.py` reports zero silent defaults.

## Adversarial Red-Team Gate
- `run_drawing_red_team.py` runs after Stage 6 and writes `context/staging/drawing-red-team-report.json` with `may_claim_success: true` bound to the active `revision_id` and `revision_hash`.
- All 8 SVGs, parsed DXFs, and `cut-list.json` pass [drawing-review-criteria.md](drawing-review-criteria.md).
