---
name: engineering-timber-structures
description: "Resolves building codes, CAD constraints, 3D geometry, topology graphs, joinery, knee bracing, and structural physics for garden timber structures. Use when running Stages 1 through 3 after intent normalization."
allowed-tools: Read, Write, Bash
---

# Engineering Timber Structures

Solves deterministic 3D structural geometry, formal CAD constraints, topology connections, joinery maps, knee bracing, and building-code/physics screening from `context/staging/structure.json`.

## Contents

- [Constraints](#constraints)
- [Modes](#modes)
- [Quick start](#quick-start)
- [Workflow](#workflow)
- [Verification](#verification)
- [References](#references)

## Constraints

- **Zero Silent Defaults**: Every section size, pitch, hub type, brace `run_ft`, and jurisdiction must come explicitly from `structure.json`; missing values fail closed.
- **Stage Ordering & Sealing**: `cad_language_translator.py` runs before `geometry_engine.py` seals `geometry._sealed = true`; `topology_compiler.py` validates solved arrays afterward.
- **Transactional Reset**: Any intent change requires `reset_derived.py` (`structure_io` CAS transaction) before re-solving.
- **Screening vs. Certification**: Stage 3 checks ($L/d \le 50$, $L/240$, bearing) are screening only, never licensed PE certification.

## Modes

| Mode | Stage | Primary Script / Output | Reference |
|---|---|---|---|
| `building-code` | 1 / 3 | `intent.jurisdiction` → `code` section | [building-code.md](references/modes/building-code.md) |
| `cad-constraints` | 1.5 | `cad_language_translator.py` → `cad_constraints` | [cad-constraints.md](references/modes/cad-constraints.md) |
| `geometry-and-topology` | 1–2 | `geometry_engine.py`, `topology_compiler.py` | [geometry-and-topology.md](references/modes/geometry-and-topology.md) |
| `joinery-and-bracing` | 2 | `constraint_solver.py`, `validate_connections.py` | [joinery-and-bracing.md](references/modes/joinery-and-bracing.md) |
| `physics-screening` | 3 | `structural_physics_validator.py` | [physics-screening.md](references/modes/physics-screening.md) |

## Quick start

```bash
python3 scripts/cad_language_translator.py context/staging/structure.json
python3 scripts/geometry_engine.py context/staging/structure.json
python3 scripts/topology_compiler.py context/staging/structure.json
python3 scripts/structural_physics_validator.py context/staging/structure.json
```

## Workflow

1. Confirm `intent.jurisdiction` and code load limits per [building-code.md](references/modes/building-code.md).
2. Define CAD reference planes and constraints (`CONSTRAINTS_DEFINED`), then seal geometry and compile topology (`GEOMETRY_SEALED`).
3. Annotate joinery/bracing connections and run Stage 3 physics screening before handing off to `modeling-timber-cad`.

## Verification

- `pytest tests/test_geometry_engine.py tests/test_topology_c2_contract.py tests/test_physics_validator_strict.py tests/test_constraint_solver.py`

## References

- [Acceptance Criteria](references/acceptance-criteria.md): Stage 1–3 validation gates.
- [Structural Domain Patterns](references/structural-domain-patterns.md): Polygon geometry, compound miter/bevel formulas, and member tolerances.
- Modes: [building-code](references/modes/building-code.md) • [cad-constraints](references/modes/cad-constraints.md) • [geometry-and-topology](references/modes/geometry-and-topology.md) • [joinery-and-bracing](references/modes/joinery-and-bracing.md) • [physics-screening](references/modes/physics-screening.md)
