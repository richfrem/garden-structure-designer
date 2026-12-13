# Joinery & Bracing Mode (`joinery-and-bracing`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- **Joinery**: Assigns joint types and load-transfer notes per connection ID in `geometry.joints.topology.connections` without moving or adding members.
- **Bracing**: Defines `bracing.enabled`, timber section sizes, and `constraints` (`start_surface`, `end_surface`, `run_ft`). Enabled bracing requires exactly `2N` braces (`0` when disabled); brace geometry is solved exclusively by `geometry_engine.py`.

## Workflow
```bash
python3 scripts/constraint_solver.py context/staging/structure.json
python3 scripts/validate_connections.py context/staging/structure.json
```
Verify every connection ID in `joinery` matches `geometry.joints.topology.connections` and all brace endpoints contact `post_face` and `beam_soffit`.
