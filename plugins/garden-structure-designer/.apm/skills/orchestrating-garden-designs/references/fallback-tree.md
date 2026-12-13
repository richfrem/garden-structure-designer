# Fallback & Escalation Tree (`orchestrating-garden-designs`)

## Contents

- [Intake & Scope Failures](#intake--scope-failures)
- [Geometry, Sculta & Physics Failures](#geometry-sculta--physics-failures)
- [Drafting, QA & Packaging Failures](#drafting-qa--packaging-failures)

---

## Intake & Scope Failures

- **`TOPOLOGY_NOT_IMPLEMENTED` / `UNKNOWN_TOPOLOGY_FAMILY`**: Explain that only `RadialHubTopology` ($N \ge 5$) is currently enabled; ask the user whether to adapt to a polygonal radial layout ($N \ge 5$) or close the session cleanly via Block 4.
- **Missing Location or Timber Inputs**: Ask targeted follow-up questions in the main thread; never supply silent defaults.

## Geometry, Sculta & Physics Failures

- **Stage 3.5 Sculta Failure (`ok: false` or exit `3`)**: Inspect the Sculta JSON error (`PART_INTERSECTION`, `self-intersecting surface`, `non_manifold`). Run `obstacle-triage`, fix the upstream geometry/constraint source (`geometry_engine.py` or `structure.json` via transaction), and re-run from Stage 1.
- **Stage 3 Physics `FAIL` / `BLOCKED`**: Present exact slenderness/deflection/footing failure metrics to the user and ask for updated timber size, span, or footing adjustments before re-running.

## Drafting, QA & Packaging Failures

- **Independent Validator Unavailable**: Set status to `BLOCKED`. Only continue if the user explicitly overrides, in which case stamp all deliverables `DRAFT — INDEPENDENT QA NOT COMPLETED — NOT FOR CONSTRUCTION`.
- **Red-Team Rejection (`may_claim_success: false`) or `STALE_APPROVAL`**: Halt compilation, run `obstacle-triage`, address every `overall_required_fixes` item, and re-run Stages 4–5 cleanly on the current revision.
