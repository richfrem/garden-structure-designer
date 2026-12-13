# Visual Smoke Test Report (SVG -> Browser Render)

**Schema:** garden-structure-designer/visual-smoke-report/1.1<br>
**Generated:** 2026-12-13T04:04:16.752113+00:00<br>
**Source Hash:** `c61a81aadb10a128`<br>
**Revision:** `5dd3341f-df30-440a-bb68-72d5422be700` (`58656c3fb4bd210b87bb92787a055054617a957634b1975c9f3e97c3f554de5f`)<br>
**Structure:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/context/staging/structure.json`<br>
**SVG Dir:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo`<br>
**Out Dir:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke`<br>
**Baseline Dir:** `None`<br>
**Mode:** no-baseline<br>

**Run Command:**
`python3 scripts/visual_svg_smoke_test.py --structure /Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/context/staging/structure.json --svg-dir /Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo`

---

## STATUS: **PASS**
**may_claim_success:** `True`

### Summary
All sheets rendered and heuristics passed.

---

## Overall Failures
- *(none)*

## Overall Warnings
- *(none)*

---

# Per-Sheet Results
### drawing-plan-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/drawing-plan-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-plan-view.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-plan-view.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1044`
- bbox_fill_ratio: `0.8769`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `552`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 5, 'beams': 38, 'rafters': 7}`
- hub_edge_density: `0.0308`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-elevation-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/drawing-elevation-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-elevation-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0891`
- bbox_fill_ratio: `0.7683`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `703`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 14, 'beams': 59, 'rafters': 8}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-isometric-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/drawing-isometric-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-isometric-view.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-isometric-view.hub.png`<br>
**Hub Clip (px):** `[660, 400, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1513`
- bbox_fill_ratio: `0.6263`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1883`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 15, 'beams': 38, 'rafters': 14}`
- hub_edge_density: `0.0484`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-perspective-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/drawing-perspective-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-perspective-view.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/drawing-perspective-view.hub.png`<br>
**Hub Clip (px):** `[660, 400, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0719`
- bbox_fill_ratio: `0.6078`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `2761`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 21, 'beams': 94, 'rafters': 77}`
- hub_edge_density: `0.0903`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-plan
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/blueprint-plan.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/blueprint-plan.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/blueprint-plan.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0493`
- bbox_fill_ratio: `0.9320`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `4188`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 10, 'beams': 43, 'rafters': 48}`
- hub_edge_density: `0.0753`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-elevation
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/blueprint-elevation.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/blueprint-elevation.png`<br>

#### Metrics
- non_bg_ratio: `0.0549`
- bbox_fill_ratio: `0.9320`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1287`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 24, 'beams': 62, 'rafters': 22}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-isometric
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/blueprint-isometric.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/blueprint-isometric.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/blueprint-isometric.hub.png`<br>
**Hub Clip (px):** `[660, 400, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0648`
- bbox_fill_ratio: `0.9248`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `4379`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 37, 'beams': 45, 'rafters': 43}`
- hub_edge_density: `0.1082`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-component-isolation
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/blueprint-component-isolation.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/blueprint-component-isolation.png`<br>

#### Metrics
- non_bg_ratio: `0.4442`
- bbox_fill_ratio: `0.9538`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1475`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 41, 'beams': 209, 'rafters': 51}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---

## Artifacts Produced
- JSON report: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/context/staging/visual-smoke-report.json`
- This report: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke-report.md`
- Screenshots: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-gazebo/visual-smoke/<sheet>.png`
