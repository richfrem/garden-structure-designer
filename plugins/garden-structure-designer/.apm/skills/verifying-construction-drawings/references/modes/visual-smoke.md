# Visual Smoke & Parity Mode (`visual-smoke`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- **Stage 5.5 (`cross_artifact_validator.py`)**: Parses `SB01-structure.dxf` and `SB02-plan.dxf` via `ezdxf`, verifying zero auditor errors, `$INSUNITS`, role layers/colors, `GSD` XDATA parity, bounds within `0.01 mm`, `SB02` `Z=0` planarity, and SVG/DXF dimension parity.
- **Stage 5.6 (`visual_svg_smoke_test.py` + `hardcode_guard.py`)**: Rasterizes all 8 SVGs via Playwright Chromium (`qlmanage` fallback), evaluates Canny/Hough topology, and scans Python scripts for forbidden silent defaults. Any failure sets `STATUS = BLOCKED` and `may_claim_success = False`.

## Workflow
```bash
python3 scripts/cross_artifact_validator.py context/staging outputs
python3 scripts/visual_svg_smoke_test.py --svg-dir outputs --structure context/staging/structure.json --report-dir context/staging --md-dir outputs
python3 scripts/hardcode_guard.py
```
