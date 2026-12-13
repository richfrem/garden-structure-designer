# Adversarial Red-Team Review Mode (`red-team-review`)

## Contents
- [Constraints](#constraints)
- [Workflow](#workflow)

## Constraints
- Runs **after** Stage 6 (`cut-list.json` and builder docs exist) and checks every deliverable against [drawing-review-criteria.md](../drawing-review-criteria.md).
- Verifies upstream `schema-validation`, `physics-validation`, and `visual-smoke` reports share the active `source_hash`, runs `svg_validator.py` and `drawing_content_validator.py` on all 8 SVGs, and checks DXF/cut-list parity.
- Writes `context/staging/drawing-red-team-report.json` (`may_claim_success: true|false`) and `outputs/drawing-red-team-report.md` bound to the active `revision_id` / `revision_hash`.

## Workflow
```bash
python3 scripts/run_drawing_red_team.py --svg-dir outputs --model context/staging/structure.json
```
