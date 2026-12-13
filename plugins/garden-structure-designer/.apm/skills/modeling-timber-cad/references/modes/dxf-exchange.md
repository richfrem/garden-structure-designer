# DXF Exchange Mode (`dxf-exchange`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Uses `ExchangeWriter` port (`export_cad.py`): `CadcraftAdapter` primary (`vendor/cadcraft/target/release/cadcraft-cli`, 15 s deadline) with `EzdxfAdapter` audited fallback.
- Outputs `outputs/cad/SB01-structure.dxf` (3D mm) and `outputs/cad/SB02-plan.dxf` (XY plan Z=0 mm), `$INSUNITS = 4`, with `GSD` XDATA (`MEMBER_ID`, `ROLE`, `REVISION_ID`, `REVISION_HASH`, `SHEET_ID`).

## Workflow
```bash
python3 scripts/export_cad.py --structure context/staging/structure.json --output-dir outputs/cad [--writer auto|cadcraft|ezdxf] [--open]
python3 scripts/open_in_cadcraft.py outputs/cad/SB01-structure.dxf
```
