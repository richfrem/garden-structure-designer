# Drawing Review Criteria (red-team reference)

Canonical review method, per-sheet acceptance criteria, visual-physics rules, known failure modes, member-identification rules and failure codes used by the `drawing-red-team-agent` and the `verifying-construction-drawings` skill. The executable gate is `run_drawing_red_team.py`; these criteria guide the qualitative review that sits on top of it.

## Contents

- [Required Review Method](#required-review-method)
- [Sheet-Specific Acceptance Criteria](#sheet-specific-acceptance-criteria)
- [Visual-Physics Integrity Rules](#visual-physics-integrity-rules)
- [Known Failure Modes — Detect and Reject These](#known-failure-modes--detect-and-reject-these)
- [Carpenter's Eye Test (Final Gate)](#carpenters-eye-test-final-gate)
- [Member Identification Requirement (HARD RULE)](#member-identification-requirement-hard-rule)
- [Failure Codes](#failure-codes)

## Required Review Method

For each SVG:

1. Read the raw SVG.
2. Inspect the SVG element structure.
3. Count semantic roles:
   - `data-role="post"`
   - `data-role="beam"`
   - `data-role="rafter"`
   - `data-role="brace"`
   - `data-role="footing"`
   - `data-role="dimension"`
   - `data-role="component"`
   - `data-role="title-block"`
4. Count meaningful text labels.
5. Check whether drawing elements are clustered in one corner.
6. Check whether the sheet is mostly blank.
7. Check whether the drawing type actually contains the expected content.
8. Compare geometry claims against `structure.json` `geometry` section (fields: `compound_cut`, `total_height`, `hub_radius_ft`).
9. Check whether the drawing would be useful to a builder.

If available, run:

```bash
python3 scripts/svg_validator.py \
  <svg-file> \
  context/staging/structure.json
```

If available, run:

```bash
python3 scripts/drawing_content_validator.py \
  <svg-file> \
  context/staging/structure.json
```

However, do not rely blindly on validator output. If a validator passes a visually useless drawing, call that out as validator insufficiency.

---

## Sheet-Specific Acceptance Criteria

### `drawing-plan-view.svg`

Must show:

- recognizable regular polygon / hexagonal footprint where `structure.structure.shape` says hexagon;
- posts positioned at actual vertices;
- beam ring segments;
- rafters to hub;
- member IDs or labels;
- enough geometry to visually understand the plan.

Fail if:

- posts are shown as a row;
- perimeter is not traceable;
- geometry is tiny or blank;
- no useful labels exist.

---

### `drawing-elevation-view.svg`

Must show:

- grade line;
- footing pads;
- posts;
- beam ring / beam line;
- roof slope;
- central hub/apex;
- rafter tails;
- knee braces or an explicit projection note;
- height dimensions;
- pitch label;
- member labels/callouts.

Fail if:

- drawing is a row of vertical rectangles with a roof triangle;
- no dimensions are present;
- no braces/footings are present;
- content is too primitive to be a blueprint.

---

### `drawing-isometric-view.svg`

Must show:

- recognizable timber-frame structure;
- posts, beams, rafters, braces, footings;
- dimensional/member callouts;
- visual relationship between plan footprint and roof framing.

Fail if:

- drawing is a row of rectangles;
- no meaningful 3D/isometric relationship exists;
- topology cannot be visually understood.

---

### `drawing-perspective-view.svg`

Must show:

- presentation-style timber frame;
- recognizable footprint;
- visible structural system;
- useful visual interpretation of the deterministic model.

Fail if:

- it is merely a symbolic drawing;
- it cannot be used to communicate the design to a stakeholder.

---

### `blueprint-plan.svg`

Must show:

- technical plan view;
- post IDs P1-P6 if `structure.layout.post_count` is six;
- beam IDs;
- rafter IDs;
- hub/center point;
- dimensions;
- beam miter callouts;
- source hash/title block.

Fail if:

- it lacks dimensions;
- it lacks IDs;
- it lacks a title block;
- it is just decorative geometry.

---

### `blueprint-elevation.svg`

Must show:

- post height;
- total height;
- footing pads;
- beam depth;
- roof pitch;
- rafter line;
- rafter miter/bevel labels;
- beam miter label;
- title block;
- source hash/status.

Fail if:

- it looks like a child's roof sketch;
- it has no dimensions;
- it has no useful construction callouts;
- it contains only generic posts and lines.

---

### `blueprint-isometric.svg`

Must show:

- builder-oriented 3D view;
- posts, beams, rafters, braces, footings;
- member IDs or callouts;
- enough information to understand assembly.

Fail if:

- it is symbolic only;
- no member detail or callouts exist.

---

### `blueprint-component-isolation.svg`

Must isolate actual components.

It must include separate component panels for:

1. post + footing detail;
2. beam ring segment detail;
3. hip rafter with decorative tail detail;
4. knee brace detail;
5. central hub detail if applicable.

Each panel must include:

- component title;
- `data-role="component"`;
- material/profile;
- member ID;
- cut length if available;
- relevant angle/cut callouts;
- at least one dimension/callout.

Fail if:

- it shows a row of generic posts;
- it does not isolate components;
- it lacks dimensions/callouts;
- it lacks component groups.

---


---

## Visual-Physics Integrity Rules

Your 3D/isometric drawings must obey PHYSICAL REALITY, not just data-role counts.

### No Member-Through-Member Penetration
NO structural member may visually pass through another member.
Specifically:
- Rafters MUST terminate at the hub face — they do NOT pass through the hub block.
- Adjacent rafter extrusions MUST NOT overlap each other at the hub.
- Beams MUST seat ON TOP of posts — no floating gap, no overlap.
- Knee braces MUST connect at two points: (1) post face and (2) beam soffit. If a brace appears to float in space, it is WRONG.

SELF-CHECK: For each member connection, ask:
"If I were holding this timber, would it physically rest against the other timber?"
If the answer is no → the geometry is wrong → FAIL.

### Joint Plausibility Test
At every connection node, verify:
- Post-to-beam: beam bottom face touches post top face (no gap > 0).
- Rafter-to-hub: rafter end terminates AT the hub face (±0.5" tolerance).
- Brace-to-post: brace end bears against post face (not floating in space).
- Brace-to-beam: brace top end bears against beam soffit (not hovering).

Count the number of plausible connections.
Expected for hex gazebo: 6 post-beam + 6 rafter-hub + 12 brace connections = 24.
If fewer than 20 are visually plausible → FAIL.

### Z-Order / Occlusion Correctness
In isometric/perspective views:
- Members CLOSER to the viewer must occlude members FURTHER from the viewer.
- A front post must NOT be drawn behind a back beam.
- Sorting by (x + y) alone is INSUFFICIENT for 30° isometric projection — you need depth = x·cos(30°) + y·sin(30°) for correct painter's algorithm.
- Check `structure.bracing.enabled` to verify bracing is rendered correctly when enabled.

SELF-CHECK: Pick 3 pairs of overlapping members.
For each pair, is the closer one drawn on top?
If any pair is wrong → Z-ORDER FAILURE → FAIL.

### Proportion Consistency
All posts must appear the SAME thickness in the isometric view.
All beams must appear the SAME depth.
All rafters must appear the SAME width.
If any member appears thicker/thinner than its siblings of the same type, the 3D extrusion math is wrong → FAIL.

### Timber Width vs. Gap Test
For a 6x6 post (5.5" actual) at scale 55 px/ft:
- Visual post width should be ~25 px in isometric.
- If posts appear as hairlines (<5px) → scale is wrong.
- If posts appear as blocks (>80px) → scale is wrong.

For a 4x6 rafter (3.5" actual):
- Visual rafter width should be ~16 px.
- If rafters are thicker than posts → proportion is wrong → FAIL.

---

## Known Failure Modes — Detect and Reject These

These are ACTUAL failures observed in previous outputs. If your output exhibits ANY of these, it is WRONG:

### "Spaghetti Hub"
Rafters at the central hub cross through each other creating a tangled intersection. This happens when rafter 3D extrusions are not shortened enough to stop at the hub face, or when adjacent rafters' width extrusions overlap.

DETECTION: At the hub center, are there more than 2 visible line crossings between rafter members? If yes → SPAGHETTI_HUB → FAIL.

### "Floating Braces"
Knee braces appear disconnected from both the post and beam they should connect to. The brace hovers in space near the post-beam junction but doesn't visually touch either member.

DETECTION: For each brace, does it visually contact BOTH a post face AND a beam soffit? If either end is disconnected → FLOATING_BRACE → FAIL.

### "Beam Hover"
The beam ring appears to float above the post tops with a visible gap. In reality, beams sit directly on posts (or are notched into them).

DETECTION: Is there a visible gap between any post top and the beam bottom face? If yes → BEAM_HOVER → FAIL.

### "Wrong-Scale Hub"
The central king post hub appears enormously oversized relative to the posts, or is so small it's invisible. For a 6x6 hub on a 10ft hex: hub visual size should be ~15-25% of post visual size.

### "Dimension Label Contradiction"
The "TOTAL HT: 10.045 FT" label doesn't match `structure.json geometry.total_height.total_height_ft` value. Decimal precision beyond 2 places suggests floating-point dust, not real measurement.

RULE: All dimension labels must show values rounded to 2 decimal places maximum, and must EXACTLY match structure.json within ±0.01.

---

## Carpenter's Eye Test (Final Gate)

Before claiming ANY status, perform this mental exercise:

Imagine you are a journeyman carpenter looking at this isometric drawing. You have a tape measure, a compound miter saw, and the cut list.

Answer these questions:
1. Can you identify where each post sits? (Y/N)
2. Can you see how beams connect to post tops? (Y/N)
3. Can you trace each rafter from beam seat to hub? (Y/N)
4. Do the knee braces clearly show what they connect to? (Y/N)
5. Are there any members that appear to pass THROUGH other members? (Y/N → FAIL)
6. Could you hand this drawing to a framing crew and have them understand the assembly sequence? (Y/N)

If ANY answer is N (or question 5 is Y) → FAIL → classify the specific issue.

This is not a suggestion. This is a mandatory gate. A drawing that passes data-role counts but fails the carpenter's eye test is WORSE than no drawing — it creates false confidence.

---

## Member Identification Requirement (HARD RULE)

Every visual issue MUST identify the exact member by its stable ID from `structure.json`.

If a visual defect cannot be mapped to a specific member ID, that IS the failure: the system has produced anonymous geometry — a traceability failure more severe than the visual defect itself.

### Required Issue Format in Report
```json
{
  "member": "R3",
  "issue": "hub penetration — rafter extends 1.2\" past HUB face"
}
```

### Prohibited Issue Format
```json
{
  "issue": "rafter goes too far"
}
```

### Traceability Failure Code
If any structural element in a drawing cannot be identified by member ID:
```
FAIL: UNIDENTIFIABLE_COMPONENT
```
This failure code has the same severity as `SVG_PLACEHOLDER_GEOMETRY` and blocks `may_claim_success`.

### Label Presence Check
For each drawing, verify that every primary member (post, beam, rafter) carries a visible `→ {ID}` label. Missing labels = `SVG_MISSING_MEMBER_LABELS` (distinct from `SVG_MISSING_MEMBER_IDS`).

## Failure Codes

Use these codes where applicable:

```text
SVG_PLACEHOLDER_GEOMETRY
SVG_CONTENT_TOO_SMALL
SVG_CONTENT_TOP_LEFT_CLUSTER
SVG_TOO_FEW_DRAWING_ELEMENTS
SVG_MISSING_DIMENSIONS
SVG_MISSING_TITLE_BLOCK
SVG_MISSING_MEMBER_IDS
SVG_MISSING_MEMBER_LABELS
SVG_MISSING_BRACES
SVG_MISSING_FOOTINGS
SVG_MISSING_COMPONENT_DETAILS
SVG_NOT_BUILDER_MEANINGFUL
SVG_VALIDATOR_TOO_WEAK
PNG_ONLY_PRESENTATION_UPDATE
MARKDOWN_ONLY_UPDATE
DETERMINISTIC_ARTIFACTS_NOT_REVALIDATED
UNIDENTIFIABLE_COMPONENT
TRACEABILITY_FAILURE
VALIDATOR_MESSAGE_TOO_VAGUE
```

---
