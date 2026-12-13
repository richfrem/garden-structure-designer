# ADR-003: 5-Hub APM Skill Consolidation and Sculta Stage 3.5 Pre-Flight

## Context
The `garden-structure-designer` plugin previously split 16 skills across symlinked micro-skill directories (`plugins/garden-structure-designer/skills/`) backed by a 521-entry `symlinks.json` manifest and a plugin-root `scripts/` directory, alongside conversational subagents (`interactive-designer.md`, `design-orchestrator.md`). This caused context bloat, symlink/copy-manifest friction under Microsoft APM, and non-portable path references. Additionally, geometric defects such as inverted overhanging rafter tails in `geometry_engine.py` were not caught early before heavy OpenCASCADE HLR and WebGL rendering ran.

## Decisions
1. **5 Gerund Modal Hub Skills (1-to-1 Ownership)**:
   - Consolidated all capabilities into 5 self-contained gerund skills under `plugins/garden-structure-designer/.apm/skills/` with `apm.yml` (`includes: auto`) and zero symlinks/copy manifests:
     1. `orchestrating-garden-designs` (interactive main-thread interview + pipeline orchestration, intake, triage & learning)
     2. `engineering-timber-structures` (building code, CAD constraints, geometry, topology, joinery, bracing, physics)
     3. `modeling-timber-cad` (Sculta pre-flight, `build123d` B-Rep, Option C HLR/WebGL drawings, DXF exchange, render prompts)
     4. `verifying-construction-drawings` (cross-artifact DXF/SVG parity, visual smoke, hardcode guard, adversarial red-team QA)
     5. `compiling-construction-packages` (fabrication cut-lists, builder docs, package consistency, PDF compilation)
   - Retained `validation-agent.agent.md` and `drawing-red-team-agent.agent.md` under `.apm/agents/` strictly as isolated adversarial reviewers.
2. **Stage 3.5 Sculta Pre-Flight (Decoupled CLI/MCP Boundary)**:
   - Integrated `sculta-3d` (`npx -y sculta-3d eval --scene --critique --strict`) via `sculta_generator.py` and `.mcp.json` as a ~20 ms watertight manifold and intersection pre-flight gate prior to Stage 4.
   - Kept Sculta strictly decoupled across a CLI/MCP subprocess boundary to preserve clean `GPL-3.0-or-later` licensing separation.
3. **Project-Scoped APM Distribution**:
   - Domain plugin installs target project scope only (`INSTALL.md`), never global harness directories.

## Consequences
- `apm pack --format claude-plugin` packages cleanly with zero warnings (193 files + `apm.lock.yaml`), passing `authoring-skills/audit_skill.py --strict` (both `--mode source` and `--mode installed`) and `authoring-plugins` structure/path audits.
- Cross-hub Python resolution uses `path_utils.find_script()` / `find_schema()` and `tests/conftest.py`.
