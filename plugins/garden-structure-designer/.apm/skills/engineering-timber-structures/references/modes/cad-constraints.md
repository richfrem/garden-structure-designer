# CAD Constraints Mode (`cad-constraints`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Stage 1.5 translates human design intent into formal CAD constraints (`cad_constraints`) without computing final geometry.
- Must emit reference planes (`footing_top`, `post_base`, `beam_soffit`, `beam_top`, `roof_plane`, `hub_face`), `member_constraints`, and `proportion_rules`, setting `meta.lifecycle = CONSTRAINTS_DEFINED`.

## Workflow
```bash
python3 scripts/cad_language_translator.py context/staging/structure.json
```
Verify `cad_constraints` validates against `assets/schemas/cad-constraints.schema.json`.
