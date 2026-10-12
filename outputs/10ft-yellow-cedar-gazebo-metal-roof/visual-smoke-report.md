# Visual Smoke Test Report (SVG -> Browser Render)

**Schema:** garden-structure-designer/visual-smoke-report/1.1<br>
**Generated:** 2026-10-12T23:43:11.040244+00:00<br>
**Source Hash:** `f19fb02b33250219e51029eaf6950c406efc175c1115f9b4f38fcb656216c20d`<br>
**Revision:** `668fecec-3c2e-40e0-bdb3-9279b818f2cb` (`e2e0f539281009a2cf07c63c0ccabc6f426f281a5f503960196cb3f1901a0638`)<br>
**Structure:** `variants/metal/context/staging/structure.json`<br>
**SVG Dir:** `outputs/10ft-yellow-cedar-gazebo-metal-roof`<br>
**Out Dir:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke`<br>
**Baseline Dir:** `None`<br>
**Mode:** no-baseline<br>

**Run Command:**
`python3 plugins/garden-structure-designer/scripts/visual_svg_smoke_test.py --structure variants/metal/context/staging/structure.json --svg-dir outputs/10ft-yellow-cedar-gazebo-metal-roof`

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
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/drawing-plan-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-plan-view.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-plan-view.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1044`
- bbox_fill_ratio: `0.8769`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1369`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 5, 'beams': 37, 'rafters': 16}`
- hub_edge_density: `0.0314`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-plan-view.svg — re-rendered

---
### drawing-elevation-view
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/drawing-elevation-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-elevation-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0888`
- bbox_fill_ratio: `0.7683`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `703`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 15, 'beams': 53, 'rafters': 7}`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-elevation-view.svg — re-rendered

---
### drawing-isometric-view
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/drawing-isometric-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-isometric-view.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-isometric-view.hub.png`<br>
**Hub Clip (px):** `[660, 397, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1502`
- bbox_fill_ratio: `0.6272`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `2112`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 16, 'beams': 37, 'rafters': 15}`
- hub_edge_density: `0.0414`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-isometric-view.svg — re-rendered

---
### drawing-perspective-view
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/drawing-perspective-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-perspective-view.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/drawing-perspective-view.hub.png`<br>
**Hub Clip (px):** `[660, 397, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0720`
- bbox_fill_ratio: `0.6082`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `2779`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 30, 'beams': 96, 'rafters': 67}`
- hub_edge_density: `0.0858`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-perspective-view.svg — re-rendered

---
### blueprint-plan
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/blueprint-plan.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/blueprint-plan.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/blueprint-plan.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0470`
- bbox_fill_ratio: `0.9320`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `3250`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 9, 'beams': 41, 'rafters': 38}`
- hub_edge_density: `0.0754`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-plan.svg — re-rendered

---
### blueprint-elevation
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/blueprint-elevation.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/blueprint-elevation.png`<br>

#### Metrics
- non_bg_ratio: `0.0542`
- bbox_fill_ratio: `0.9320`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1287`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 22, 'beams': 63, 'rafters': 22}`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-elevation.svg — re-rendered

---
### blueprint-isometric
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/blueprint-isometric.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/blueprint-isometric.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/blueprint-isometric.hub.png`<br>
**Hub Clip (px):** `[660, 397, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0628`
- bbox_fill_ratio: `0.9248`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `4242`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 35, 'beams': 47, 'rafters': 48}`
- hub_edge_density: `0.1062`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-isometric.svg — re-rendered

---
### blueprint-component-isolation
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/blueprint-component-isolation.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/blueprint-component-isolation.png`<br>

#### Metrics
- non_bg_ratio: `0.4439`
- bbox_fill_ratio: `0.9538`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1475`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 41, 'beams': 208, 'rafters': 47}`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-component-isolation.svg — re-rendered

---

## Artifacts Produced
- JSON report: `variants/metal/context/staging/visual-smoke-report.json`
- This report: `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke-report.md`
- Screenshots: `outputs/10ft-yellow-cedar-gazebo-metal-roof/visual-smoke/<sheet>.png`
