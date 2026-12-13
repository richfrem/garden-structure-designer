# Sculta Pre-Flight Mode (`sculta-preflight`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Decoupled via CLI subprocess (`npx -y sculta-3d`) — never statically link GPL-3.0-or-later Rust code.
- Uses `strict_access` on `geometry.joints.resolved_model.members` (zero silent defaults).
- Fails closed on `ok: false` or non-manifold/self-intersecting solids (exit code `3`).

## Workflow
```bash
python3 scripts/sculta_generator.py context/staging/structure.json outputs/sculta-preview
```
Emits `assembly.sculta`, `sculta-critique.json`, `assembly.glb`, `assembly.step`, 4-view `preview.png`, and 3-view `blueprint.svg`.
