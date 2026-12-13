# Geometry & Topology Mode (`geometry-and-topology`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Stage 1 (`geometry_engine.py`): Python owns all coordinates, stable member IDs (`P1..PN`, `FT1..FTN`, `B1..BN`, `K1A..KNB`, `R1..RN`, `HUB`), roof pitch, and compound cut angles. Sets `geometry._sealed = true` and `meta.lifecycle = GEOMETRY_SEALED`.
- Stage 2 (`topology_compiler.py`): Validates actual solved arrays (regular polygon posts, beam segments, hub faces, brace counts `2N` or `0`), rejects dangling endpoints (`DANGLING_CONNECTION_ENDPOINT`) or duplicate IDs (`DUPLICATE_MEMBER_ID`), and writes `geometry.joints.topology`.

## Workflow
```bash
python3 scripts/geometry_engine.py context/staging/structure.json
python3 scripts/topology_compiler.py context/staging/structure.json
```
If intent changes after sealing, run `reset_derived.py` before re-running Stage 1.
