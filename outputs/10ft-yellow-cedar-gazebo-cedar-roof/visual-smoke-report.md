# Visual Smoke Test Report (SVG -> Browser Render)

**Schema:** garden-structure-designer/visual-smoke-report/1.1<br>
**Generated:** 2026-10-12T23:43:05.461225+00:00<br>
**Source Hash:** `f19fb02b33250219e51029eaf6950c406efc175c1115f9b4f38fcb656216c20d`<br>
**Revision:** `f1e26f4c-9b66-4597-a9cf-4d99cefaa24f` (`9a961a4d397c0b2e01ddc028ea480d1a8e9365bc2c47beb716f223f10374d7e7`)<br>
**Structure:** `context/staging/structure.json`<br>
**SVG Dir:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof`<br>
**Out Dir:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke`<br>
**Baseline Dir:** `None`<br>
**Mode:** no-baseline<br>

**Run Command:**
`python3 plugins/garden-structure-designer/scripts/visual_svg_smoke_test.py --structure context/staging/structure.json --svg-dir outputs/10ft-yellow-cedar-gazebo-cedar-roof`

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
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/drawing-plan-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-plan-view.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-plan-view.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1044`
- bbox_fill_ratio: `0.8769`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1091`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 6, 'beams': 36, 'rafters': 12}`
- hub_edge_density: `0.0171`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-plan-view.svg — re-rendered

---
### drawing-elevation-view
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/drawing-elevation-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-elevation-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0886`
- bbox_fill_ratio: `0.7683`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `703`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 14, 'beams': 56, 'rafters': 9}`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-elevation-view.svg — re-rendered

---
### drawing-isometric-view
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/drawing-isometric-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-isometric-view.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-isometric-view.hub.png`<br>
**Hub Clip (px):** `[660, 400, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1509`
- bbox_fill_ratio: `0.6272`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1900`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 15, 'beams': 35, 'rafters': 12}`
- hub_edge_density: `0.0336`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-isometric-view.svg — re-rendered

---
### drawing-perspective-view
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/drawing-perspective-view.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-perspective-view.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/drawing-perspective-view.hub.png`<br>
**Hub Clip (px):** `[660, 400, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0719`
- bbox_fill_ratio: `0.6082`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `2924`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 26, 'beams': 97, 'rafters': 87}`
- hub_edge_density: `0.0173`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for drawing-perspective-view.svg — re-rendered

---
### blueprint-plan
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/blueprint-plan.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/blueprint-plan.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/blueprint-plan.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0469`
- bbox_fill_ratio: `0.9320`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `3244`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 9, 'beams': 43, 'rafters': 41}`
- hub_edge_density: `0.0420`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-plan.svg — re-rendered

---
### blueprint-elevation
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/blueprint-elevation.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/blueprint-elevation.png`<br>

#### Metrics
- non_bg_ratio: `0.0542`
- bbox_fill_ratio: `0.9320`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1287`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 22, 'beams': 61, 'rafters': 26}`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-elevation.svg — re-rendered

---
### blueprint-isometric
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/blueprint-isometric.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/blueprint-isometric.png`<br>
**Hub Crop PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/blueprint-isometric.hub.png`<br>
**Hub Clip (px):** `[660, 400, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0627`
- bbox_fill_ratio: `0.9248`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `4238`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 36, 'beams': 44, 'rafters': 41}`
- hub_edge_density: `0.0743`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-isometric.svg — re-rendered

---
### blueprint-component-isolation
**Status:** **PASS**<br>
**SVG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/blueprint-component-isolation.svg`<br>
**PNG:** `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/blueprint-component-isolation.png`<br>

#### Metrics
- non_bg_ratio: `0.4440`
- bbox_fill_ratio: `0.9538`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1475`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 41, 'beams': 205, 'rafters': 48}`

#### Failures
- *(none)*

#### Warnings
- PNG_STALE_OR_MISSING: PNG was older than SVG for blueprint-component-isolation.svg — re-rendered

---

## Artifacts Produced
- JSON report: `context/staging/visual-smoke-report.json`
- This report: `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke-report.md`
- Screenshots: `outputs/10ft-yellow-cedar-gazebo-cedar-roof/visual-smoke/<sheet>.png`
