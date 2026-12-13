---
name: verifying-construction-drawings
description: "Audits generated SVGs, parsed DXFs, cut lists, and visual smoke captures for dimension parity, hardcode prevention, and adversarial red-team sign-off. Use for Stages 5, 5.5, and 5.6 QA."
allowed-tools: Read, Write, Bash
---

# Verifying Construction Drawings

Independent verification and adversarial QA gate covering SVG semantics, parsed DXF parity, headless Chromium raster smoke checks, static hardcode audits, and final red-team approval (`may_claim_success: true`).

## Contents

- [Constraints](#constraints)
- [Modes](#modes)
- [Quick start](#quick-start)
- [Workflow](#workflow)
- [Verification](#verification)
- [References](#references)

## Constraints

- **No Producer Self-Certification**: Producers (`modeling-timber-cad`) may never claim PASS. Only `run_drawing_red_team.py` / `drawing-red-team-agent` issues `may_claim_success: true`.
- **Stage Ordering**: Cross-artifact parity (Stage 5.5) and visual smoke (Stage 5.6) gate Stage 6; final red-team review (Stage 5) runs **after** Stage 6 so it approves SVGs, parsed DXFs, and `cut-list.json` together.
- **Revision Binding**: Every report (`visual-smoke-report.json`, `drawing-red-team-report.json`) must match the active `revision_id` / `revision_hash`; stale approvals fail closed.

## Modes

| Mode | Stage | Script(s) | Reference |
|---|---|---|---|
| `visual-smoke` | 5.5 / 5.6 | `cross_artifact_validator.py`, `visual_svg_smoke_test.py`, `hardcode_guard.py` | [visual-smoke.md](references/modes/visual-smoke.md) |
| `red-team-review` | 5 (after 6) | `run_drawing_red_team.py`, `svg_validator.py`, `drawing_content_validator.py` | [red-team-review.md](references/modes/red-team-review.md) |

## Quick start

```bash
python3 scripts/cross_artifact_validator.py context/staging outputs
python3 scripts/visual_svg_smoke_test.py --svg-dir outputs --structure context/staging/structure.json --report-dir context/staging --md-dir outputs
python3 scripts/hardcode_guard.py
python3 scripts/run_drawing_red_team.py --svg-dir outputs --model context/staging/structure.json
```

## Workflow

1. Run Stage 5.5 DXF/SVG parity and Stage 5.6 visual smoke + hardcode guard per [visual-smoke.md](references/modes/visual-smoke.md).
2. After `compiling-construction-packages` produces `cut-list.json`, run Stage 5 adversarial red-team review per [red-team-review.md](references/modes/red-team-review.md).
3. Halt immediately and hand off to `orchestrating-garden-designs` (`triage-and-repair`) on any failure or `may_claim_success: false`.

## Verification

- `pytest tests/test_cross_artifact_c4_gates.py tests/test_visual_svg_smoke_test.py tests/test_drawing_content_validator.py tests/test_hardcode_guard.py`

## References

- [Acceptance Criteria](references/acceptance-criteria.md): Visual smoke, DXF parity, and red-team approval gates.
- [Drawing Review Criteria](references/drawing-review-criteria.md): Per-sheet structural checklists, visual-physics rules, and 6-point Carpenter's Eye Test.
- Modes: [visual-smoke](references/modes/visual-smoke.md) • [red-team-review](references/modes/red-team-review.md)
