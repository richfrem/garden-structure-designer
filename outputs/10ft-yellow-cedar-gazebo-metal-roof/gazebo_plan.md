# Yellow Cedar Hexagonal Gazebo — Standing-Seam Metal Roof Option

**Design package:** Standing-seam metal roof option / Saanich, British Columbia
**Model revision:** 668fecec-3c2e-40e0-bdb3-9279b818f2cb
**Revision hash:** e2e0f539281009a2cf07c63c0ccabc6f426f281a5f503960196cb3f1901a0638
**Model source hash:** f19fb02b33250219e51029eaf6950c406efc175c1115f9b4f38fcb656216c20d

> **DESIGN CONCEPT — NOT FOR CONSTRUCTION.** Metal roof panel profile and fastening design remain unselected; confirm panel weight, uplift resistance and compatibility with the timber roof assembly with the supplier and engineer. Geometry and graphics are not stamped structural drawings. Obtain BC engineer review of site loads, lumber grade, joint details, anchorage and footings before procurement or construction.

## Owner visual concept

![Illustrative generated standing-seam metal concept](./high-resolution-image/10ft-yellow-cedar-gazebo_metal-roof_render_concept.png)

This generated image is illustrative and may vary from the exact solved geometry. Dimensions, member counts and construction data come from this revision’s structure model and HLR blueprint sheets.

## Confirmed design intent

An open regular hexagonal gazebo framed in yellow cedar, maximum finished roof diameter 10 ft 6 in (126 in), with an 8 in radial eave projection beyond the unchanged 55 in post-center radius. Beam bearing elevation is 8 ft 6 in and finished peak is 11 ft 6 in above paving. It has 6 full actual 8 in square posts and six full actual 8 in square perimeter beams. Roof covering: provisional standing-seam metal panels over yellow cedar decking. Select panel profile, seam height, clips, fasteners, flashing, underlayment and ventilation detail with the metal-roof supplier and structural engineer. Flooring is the existing pavers; two post bases require paver removal/reinstatement and four footings land in beds, subject to field layout.

## Design and materials brief

[Read the design brief](./design-brief.md). This package uses the full-dimension stock requested. Confirm actual dimensions and structural grade with a supplier before ordering; a dressed or appearance-grade substitute is not approved by these drawings.

## Site layout and footing plan

[Read the post set-out and foundation notes](./site-placement.md). The existing circular paving is 98 in diameter, with confirmed nearest edge clearances 43 in to the left fence and 43 in to the south-facing fence. Four post locations are in beds; two pass through the continuous main patio. Fence-face dimensions are not property-line survey measurements.

![Confirmed yard dimensions](./site-references/dimensions-updated.png)

The six shown Sonotube footings are provisional 16 in diameter and 36 in below paving. The observed hard soil/rocks do not establish allowable bearing. Footing depth, reinforcement, frost protection, lateral and uplift capacity require site-specific review.

## Dimensioned drawings

The following sheets are generated from the sealed solved solids. Blueprints use OpenCASCADE hidden-line projection; shaded sheets come from the solid assembly. Stable member IDs are carried across the model, drawings, CAD and fabrication cut list.

## Blueprint Plan

![blueprint-plan.svg](./blueprint-plan.svg)

## Blueprint Elevation

![blueprint-elevation.svg](./blueprint-elevation.svg)

## Blueprint Isometric

![blueprint-isometric.svg](./blueprint-isometric.svg)

## Blueprint Component Isolation

![blueprint-component-isolation.svg](./blueprint-component-isolation.svg)

## Drawing Plan View

![drawing-plan-view.svg](./drawing-plan-view.svg)

## Drawing Elevation View

![drawing-elevation-view.svg](./drawing-elevation-view.svg)

## Drawing Isometric View

![drawing-isometric-view.svg](./drawing-isometric-view.svg)

## Drawing Perspective View

![drawing-perspective-view.svg](./drawing-perspective-view.svg)

## Fabrication schedule and assembly

- [Member cut list (JSON)](./fabrication/cut-list.json): 49 member IDs, including timber blanks, roof panel area envelopes and pier geometry; pending engineered connection release.
- [Lumber and hardware purchase list](./lumber-purchase-list.md): net quantities, rounded purchase lengths, board rows and provisional hardware.
- [Assembly guide](./assembly-guide.md): sequence, site work and unresolved joinery/connector templates.

The paired knee-brace layout gives twelve braces. Brace end angles remain unresolved until engineered timber-frame joint templates are chosen. Hip backing dimensions describe the solved geometric contact with six roof faces and do not verify member capacity or fastener design.

## Budget basis

[Budget estimate](./budget-estimate.md) uses explicitly identified planning allowances and supplier comparisons. It is not a quote or completed project total; labor, taxes, delivery, engineering and final connector/roof product costs need quotes.

## Site and code review

[Code and site review](./code-and-site-review.md) records Victoria Mt. Tolmie climatic values as regional reference only, and explains why the exact lot station, Saanich zone, property boundaries and permit conditions still need confirmation.

## Review status

The model is geometry-sealed. All eight topology/geometry constraints pass; strict schema, CAD export validation, Chromium drawing smoke checks, the machine drawing gate and independent revision-bound drawing review pass for revision `668fecec-3c2e-40e0-bdb3-9279b818f2cb`. The structural physics tool returns a beam stiffness-proxy warning; it is a screening proxy, not a calculated building-code deflection. This document is released as a **concept and procurement planning package only**, pending professional engineering, site-specific loads, roof product selection and connector/footing design.

## Supporting records

- [Engineering release limitations](./engineering-release-notes.md)
- [Site placement coordinates](./site-placement.md)
- [CAD exchange: SB01-structure.dxf and SB02-plan.dxf](./cad/)
- [3D solid assembly](./assembly.glb) and [verified manifest](./assembly.glb.manifest.json)
- [Independent drawing review](./independent-drawing-review.md) and [machine red-team report](./drawing-red-team-report.md)
- [High-resolution-image prompt and provenance](./high-resolution-image/)


## Metal option limits

The 1/16 in covering thickness is a geometric envelope assumption only. It does not represent seam height, panel gauge, clip layout, flashing, or installed dead load. The model uses the 10 ft 6 in finished roof width, 8 in radial eave projection and 11 ft 6 in finished peak. The structural engineer and selected manufacturer must verify support, thermal movement, snow, wind uplift, and hip/ridge detailing before purchase.


## Model snapshot

The valid revision-bound `structure.json` included beside this document is the authoritative model snapshot for this option.
