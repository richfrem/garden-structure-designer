# Acceptance Criteria (`engineering-timber-structures`)

## Contents
- [Code & Constraints Gates](#code--constraints-gates)
- [Geometry, Topology & Physics Gates](#geometry-topology--physics-gates)

## Code & Constraints Gates
- `intent.jurisdiction` and design loads are explicitly confirmed before geometry runs.
- `cad_language_translator.py` writes `cad_constraints` matching `cad-constraints.schema.json` and sets `meta.lifecycle = CONSTRAINTS_DEFINED`.

## Geometry, Topology & Physics Gates
- `geometry_engine.py` solves all Z-planes, vertices, and compound cuts, setting `geometry._sealed = true` (`GEOMETRY_SEALED`) with zero inverted rafter tails.
- `topology_compiler.py` verifies `5N+1` (or `3N+1` without bracing) members and writes `geometry.joints.topology`.
- `structural_physics_validator.py` passes post slenderness ($L/d \le 50$), deflection ($L/240$), and footing bearing checks.
