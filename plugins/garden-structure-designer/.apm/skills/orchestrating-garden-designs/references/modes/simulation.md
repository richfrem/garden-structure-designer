# End-to-End Simulation Protocol (`simulation`)

## Contents

- [Purpose & Isolation Rules](#purpose--isolation-rules)
- [Multi-Turn Requestor Simulation](#multi-turn-requestor-simulation)
- [Output Quality & Friction Evaluation](#output-quality--friction-evaluation)

---

## Purpose & Isolation Rules

- Test all 5 consolidated hub skills end-to-end against a realistic user prompt without mutating `context/staging/structure.json`, `context/design-dashboard.md`, or production `outputs/` folders.
- Set isolated staging and output directories via environment variables:
  ```bash
  export GSD_STAGING_DIR=/tmp/gsd-sim-<slug>/staging
  export GSD_OUTPUT_DIR=/tmp/gsd-sim-<slug>/outputs
  ```

## Multi-Turn Requestor Simulation

1. **Launch Agent Subagent**: Invoke a `self` subagent (inheriting the active model) instructed to read `orchestrating-garden-designs` (`SKILL.md` + `references/interview-protocol.md`) and run Blocks 0–3 in `/tmp/gsd-sim-<slug>/`.
2. **Play the Requestor**: Start with a colloquial prompt (e.g., *"chunky octagonal western red cedar gazebo in Victoria, BC with steep roof"*). Answer only the 1–2 progressive-disclosure questions asked per turn until Block 3 recap confirmation.
3. **Execute All 5 Hubs**: Confirm the recap and instruct the subagent to execute Stages 0 → 8 sequentially across all 5 hubs (`orchestrating-garden-designs` → `engineering-timber-structures` → `modeling-timber-cad` → `verifying-construction-drawings` → `compiling-construction-packages`).

## Output Quality & Friction Evaluation

Inspect every generated artifact and gate exit status:
- **Geometry & Sculta (`Stage 1–3.5`)**: Verify `constraint_solver.py` has 0 FAILs, `sculta-critique.json` reports `ok: true` with watertight manifolds, and `compound_cut` matches Pattern 5 for the actual $N$ and roof pitch.
- **CAD, Verification & Compilation (`Stages 4–7`)**: Verify `hardcode_guard.py` scans all 11 targets with 0 violations, `cross_artifact_validator.py` and `visual_svg_smoke_test.py` pass, `run_drawing_red_team.py` sets `may_claim_success: true`, and `compile_package.py` produces a non-empty PDF + `package-manifest.json`.
- **Refinement Loop**: Fix every script bug or skill-doc mismatch discovered during the run, then re-run simulation until clean.
