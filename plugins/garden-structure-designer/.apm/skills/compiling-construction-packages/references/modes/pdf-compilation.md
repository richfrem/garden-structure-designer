# PDF Compilation Mode (`pdf-compilation`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- **Stage 6.5 (`package_consistency_validator.py`)**: Confirms all 8 SVGs, `SB01`/`SB02` DXFs, `cut-list.json` (same revision), and photorealistic renders exist.
- **Stage 7 (`compile_package.py` + `embed_svgs.py`)**: Confirms `drawing-red-team-report.json` has `may_claim_success: true` for current revision, re-validates existing DXF bytes (never regenerates), places the hero `*_render_*.png` (or `cad_iso_render_*.png`) render with spec summary and caption on the **Page 1 Front Cover** (`page-break-after: always`), embeds secondary views + all 8 SVGs + builder docs, compiles PDF via Chromium/`npx md-to-pdf`, and records SHA-256 + byte sizes in `outputs/package-manifest.json`. Pass `--recompose` when regenerating after cover renders change.

## Workflow
```bash
python3 scripts/package_consistency_validator.py
python3 scripts/compile_package.py context/staging outputs --recompose
```
