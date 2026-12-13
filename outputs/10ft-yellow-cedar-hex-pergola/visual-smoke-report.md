# Visual Smoke Test Report (SVG -> Browser Render)

**Schema:** garden-structure-designer/visual-smoke-report/1.1<br>
**Generated:** 2026-12-13T04:43:56.938377+00:00<br>
**Source Hash:** `7f95408f56f0a5ad`<br>
**Revision:** `227854a5-088c-4dd1-87ef-99440f4c28e5` (`45de6cfef5a90de3ea499c34d8a4e36a5cb493637640ebd077867b7666d7dbe6`)<br>
**Structure:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/staging/structure.json`<br>
**SVG Dir:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola`<br>
**Out Dir:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke`<br>
**Baseline Dir:** `None`<br>
**Mode:** no-baseline<br>

**Run Command:**
`python3 scripts/visual_svg_smoke_test.py --structure /Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/staging/structure.json --svg-dir /Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola`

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
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/drawing-plan-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-plan-view.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-plan-view.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0625`
- bbox_fill_ratio: `0.6945`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1926`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 4, 'beams': 37, 'rafters': 38}`
- hub_edge_density: `0.0483`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-elevation-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/drawing-elevation-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-elevation-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0895`
- bbox_fill_ratio: `0.7788`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `703`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 15, 'beams': 51, 'rafters': 16}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-isometric-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/drawing-isometric-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-isometric-view.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-isometric-view.hub.png`<br>
**Hub Clip (px):** `[660, 406, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.1456`
- bbox_fill_ratio: `0.6455`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `2822`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 18, 'beams': 34, 'rafters': 24}`
- hub_edge_density: `0.0738`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-perspective-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/drawing-perspective-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-perspective-view.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/drawing-perspective-view.hub.png`<br>
**Hub Clip (px):** `[660, 406, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0700`
- bbox_fill_ratio: `0.6144`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `3893`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 32, 'beams': 83, 'rafters': 117}`
- hub_edge_density: `0.1064`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-plan
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/blueprint-plan.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/blueprint-plan.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/blueprint-plan.hub.png`<br>
**Hub Clip (px):** `[660, 440, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0503`
- bbox_fill_ratio: `0.6961`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `3881`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 5, 'beams': 40, 'rafters': 75}`
- hub_edge_density: `0.0881`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-elevation
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/blueprint-elevation.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/blueprint-elevation.png`<br>

#### Metrics
- non_bg_ratio: `0.0561`
- bbox_fill_ratio: `0.7788`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1288`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 23, 'beams': 58, 'rafters': 43}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-isometric
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/blueprint-isometric.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/blueprint-isometric.png`<br>
**Hub Crop PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/blueprint-isometric.hub.png`<br>
**Hub Clip (px):** `[660, 406, 280, 280]`<br>

#### Metrics
- non_bg_ratio: `0.0675`
- bbox_fill_ratio: `0.6462`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `4704`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 39, 'beams': 39, 'rafters': 69}`
- hub_edge_density: `0.1242`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-component-isolation
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/blueprint-component-isolation.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/blueprint-component-isolation.png`<br>

#### Metrics
- non_bg_ratio: `0.4404`
- bbox_fill_ratio: `0.9538`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `697`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 6, 'hub': 1, 'braces': 12}`
- detected_components: `{'posts': 51, 'beams': 193, 'rafters': 43}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---

## Artifacts Produced
- JSON report: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/staging/visual-smoke-report.json`
- This report: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke-report.md`
- Screenshots: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/10ft-yellow-cedar-hex-pergola/visual-smoke/<sheet>.png`
