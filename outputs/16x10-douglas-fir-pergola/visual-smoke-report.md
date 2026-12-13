# Visual Smoke Test Report (SVG -> Browser Render)

**Schema:** garden-structure-designer/visual-smoke-report/1.1<br>
**Generated:** 2026-12-13T04:17:15.576797+00:00<br>
**Source Hash:** `42bdafe4471f9bb1`<br>
**Revision:** `efdb7b08-659c-4e7c-859c-68c3ba3ee4ae` (`2c2383ff6231a9bfafa9edab1521f80d41d6071695976e6d6f193e1aadcca04d`)<br>
**Structure:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/staging/structure.json`<br>
**SVG Dir:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola`<br>
**Out Dir:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke`<br>
**Baseline Dir:** `None`<br>
**Mode:** no-baseline<br>

**Run Command:**
`python3 scripts/visual_svg_smoke_test.py --structure /Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/staging/structure.json --svg-dir /Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola`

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
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/drawing-plan-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/drawing-plan-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0508`
- bbox_fill_ratio: `0.6759`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `432`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 10, 'beams': 40, 'rafters': 0}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-elevation-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/drawing-elevation-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/drawing-elevation-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0524`
- bbox_fill_ratio: `0.7099`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `516`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 15, 'beams': 46, 'rafters': 6}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-isometric-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/drawing-isometric-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/drawing-isometric-view.png`<br>

#### Metrics
- non_bg_ratio: `0.1546`
- bbox_fill_ratio: `0.7651`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `2560`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 11, 'beams': 33, 'rafters': 59}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### drawing-perspective-view
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/drawing-perspective-view.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/drawing-perspective-view.png`<br>

#### Metrics
- non_bg_ratio: `0.0722`
- bbox_fill_ratio: `0.6207`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `3551`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 19, 'beams': 70, 'rafters': 122}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-plan
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/blueprint-plan.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/blueprint-plan.png`<br>

#### Metrics
- non_bg_ratio: `0.0527`
- bbox_fill_ratio: `0.6775`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `823`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 20, 'beams': 35, 'rafters': 0}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-elevation
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/blueprint-elevation.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/blueprint-elevation.png`<br>

#### Metrics
- non_bg_ratio: `0.0451`
- bbox_fill_ratio: `0.7099`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `914`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 19, 'beams': 44, 'rafters': 7}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-isometric
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/blueprint-isometric.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/blueprint-isometric.png`<br>

#### Metrics
- non_bg_ratio: `0.0719`
- bbox_fill_ratio: `0.7665`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `4396`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 26, 'beams': 30, 'rafters': 80}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---
### blueprint-component-isolation
**Status:** **PASS**<br>
**SVG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/blueprint-component-isolation.svg`<br>
**PNG:** `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/blueprint-component-isolation.png`<br>

#### Metrics
- non_bg_ratio: `0.4353`
- bbox_fill_ratio: `0.9538`
- top_left_clustered: `False`
- cv_content_ratio: `1.0000`
- cv_hub_density: `1043`
- expected_topology: `{'posts': 6, 'beams': 6, 'rafters': 7, 'hub': 0, 'braces': 12}`
- detected_components: `{'posts': 30, 'beams': 115, 'rafters': 69}`

#### Failures
- *(none)*

#### Warnings
- *(none)*

---

## Artifacts Produced
- JSON report: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/staging/visual-smoke-report.json`
- This report: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke-report.md`
- Screenshots: `/Users/richardfremmerlid/Projects/hobby-projects/garden-structure-designer/outputs/16x10-douglas-fir-pergola/visual-smoke/<sheet>.png`
