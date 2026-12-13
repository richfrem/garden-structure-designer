# Solid CAD (`build123d`) Mode (`solid-cad-build123d`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Python owns all 3D geometry; `cad_backend_build123d.py` fails closed on missing section sizes, `structure.sides`, or `Z_APEX`.
- `cad_export_glb.py` exports native `RH_Z_UP` `assembly.glb` with companion `assembly.glb.manifest.json` (SHA-256 + member bounds).

## Workflow
```bash
python3 scripts/cad_backend_build123d.py context/staging/structure.json outputs/model.step
```
Verify `cad_scene.build_structure_scene` and `outputs/model.step` complete without contract errors.
