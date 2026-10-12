# Geometry stage handoff

Dimensional regression and fail-closed input checks pass for revision `bcdadf75-2445-40ff-a70d-efd998957e6b`. This resolves the initial height and finished-envelope geometric blockers documented in preflight evidence. It does not establish engineering adequacy or final drawing approval.

| Geometry datum | Solved value |
|---|---|
| Finished paving | Z = 0 ft |
| Concrete pier top | Z = 0.25 ft |
| Timber post base | Z = 0.3333333333 ft |
| Beam soffit / post top | Z = 7.8333333333 ft |
| Post actual cut length | 7.5 ft |
| Roof bearing / beam top | Z = 8.5 ft |
| Finished roof maximum height | Z = 11.5 ft |
| Maximum finished roof diameter | 126 in |
| Solved hip radial pitch | 6.37492939065:12 |

The main post/beam sections stay full 8 × 8 in. Footing diameter/embedment remain explicit provisional recommendations, not verified bearing/uplift/anchor design. The complete assembly is dynamically rotated 30 degrees: P1/P2 fall in the main patio reference rectangle and P3..P6 in beds, using the confirmed diagram edge dimensions. Real paver transition polygons still require field survey. See site-rotation-repair-evidence.json.

## Downstream binding contract

1. Consume `geometry.joints.resolved_model.members` for all 49 identities: 6 posts, 6 beams, 6 hip rafters, 12 braces, 1 hub, 6 footings, 6 deck envelopes and 6 roof covering envelopes. Main topology remains unchanged; panels are ancillary components, not additional framing.
2. Rafters have **14 vertices and 9 closed faces**, with backed top facets. Use their complete resolved profile; reconstructing the old 12-vertex flat hip profile loses the backing and penetrates the deck. `backing_angle_deg` and `backing_drop_ft` are member-specific fabrication inputs.
3. `geometry.joints.hub.top_z_ft` and `bottom_z_ft` define actual hub placement; do not centre it again on `Z_APEX`. Hub fits beneath all six roof facets.
4. Footings have explicit base/top endpoints. CAD kernel must use real cylinders with `footings.diameter_in` and those physical z intervals. Posts start at `Z_POST_BASE` and end at `Z_POST_TOP`; elevated hardware and engineering details require independent checks.
5. `geometry.roof_envelope.deck_bottom_outer_ring` plus `[0,0,deck_bottom_peak_z_ft]` define deck bottom triangles. Deck and roof prisms are already in `geometry.joints.roof_panels` and the resolved members as `Deck1..Deck6` / `Roof1..Roof6`. Each has 6 vertices and 5 closed faces. All projected SVG, DXF, GLB and QA identities must include these ancillary components.
6. Layer offsets use supplied **normal thicknesses**. Deck is 2 in; covering envelope includes the declared 0.75 in shingles, 0.25 in ventilation layer, and 0.03125 in underlayment. Their vertical offset is derived from the solved roof normal; no fixed vertical allowance is assumed. Panel outside xy remains the exact regular-hexagonal 126 in maximum envelope.
7. The `Roof` solids are disclosed assembly envelopes, not modeled individual shingles. Board/shingle procurement requires the panel schedule, grade/span and installation details; counts must not be inferred from six envelope solids.
8. `geometry.total_height.total_height_ft` and `resolved_max_height_ft` equal the finished covering maximum. `timber_max_height_ft` names the actual framing maximum; `Z_APEX` is a virtual intersection datum, not a visible physical peak. Compound-cut miter/bevel derive from the solved rafter axes and hub face normal for target-aware designs.

## Verification and remaining gates

94 focused tests passed, covering two peak targets, finished polygon containment, closed backed profiles, normal layer thickness, post/pier clearance, truthful post lengths, dynamic cuts and missing-input failures; legacy geometry/topology/constraint fixtures passed. Hardcode guard passes geometry_engine.py, cad_language_translator.py and validate_intent.py. Decimal pitch is accepted by intake and all three staging schema patterns. Canonical update used `structure_io.begin_transaction` and `commit_transaction`, with zero prior-file purge inventory and refreshed source hash.

Kernel member bounds must now agree with these vertices before drawing. Continue constraints/topology, physics screening, independent validation, solid-kernel HLR / depth-tested rendering, CAD exports, cross-artifact QA, fabrication and builder documents, independent red-team approval and compilation in the mandated order. Site-specific snow/wind/member capacity, roof-deck adequacy/fastening, foundation/uplift/anchors and zoning remain unverified; do not invent approvals.
