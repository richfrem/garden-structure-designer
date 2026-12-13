# Interactive Intake & Interview Protocol

## Contents

- [Block 0 — Session Check & Multi-Project Archive](#block-0--session-check--multi-project-archive)
- [Block 1 — Dispatch Strategy](#block-1--dispatch-strategy)
- [Block 2 — Progressive-Disclosure Intake Interview](#block-2--progressive-disclosure-intake-interview)
- [Block 3 — Recap Confirmation & Transaction Seal](#block-3--recap-confirmation--transaction-seal)
- [Block 4 — Early Exit (Kill Session)](#block-4--early-exit-kill-session)
- [Dashboard Format (`context/design-dashboard.md`)](#dashboard-format-contextdesign-dashboardmd)

---

## Block 0 — Session Check & Multi-Project Archive

Run silently on every invocation before asking any design questions:

```bash
python3 scripts/orchestrating_garden_designs.py --check-session
```

If an active design (`context/design-dashboard.md` or `context/staging/structure.json`) or archived designs (`temp/pastoutputs/`) exist, present this menu:

> "It looks like you have active design artifacts: **[structure summary]**.
>
> 1. **Start fresh (Auto-archive & Clean)** — archive current `context/` and matching `outputs/<project>/` into `temp/pastoutputs/<project>-<timestamp>`, then reset staging via `reset_derived.py`.
> 2. **Load a past design** — restore a saved design from `temp/pastoutputs/<name>`.
> 3. **Resume** — continue the current active session.
> 4. **Review** — summarize what is currently captured."

- **Critical Isolation Rule**: Each project writes to its own `outputs/<project-name>/` directory. **NEVER** run `rm -rf outputs/*` or delete sibling project folders.
- **Transaction Reset**: On **Start fresh**, never hand-edit or truncate `context/staging/structure.json`; run `reset_derived.py` (`structure_io` CAS transaction).

---

## Block 1 — Dispatch Strategy

Ask once before intake questions and record the selection in `context/design-dashboard.md` as `**Dispatch Strategy:**`:

1. **GitHub Copilot Pro** (`copilot-cli`) — independent Stage 3 and Stage 4.5 QA delegated via Copilot CLI.
2. **Gemini CLI** (`gemini-cli`) — independent QA routed to Gemini CLI.
3. **Claude Subagents** (`claude-subagents`) — isolated subagent dispatch.
4. **Direct (Recommended for local runs)** (`direct`) — execute within current main session; note that independent external QA is skipped unless an external validator is invoked.

---

## Block 2 — Progressive-Disclosure Intake Interview

Ask **1–2 focused questions at a time** (never a wall of questions). Translate colloquial phrases (*"chunky rustic beams"*, *"steep roof"*) into concrete nominal lumber sizes and numeric pitches before proceeding. Never invent silent defaults.

1. **Structure & Topology**:
   - Type (`gazebo`, `pergola`, `pavilion`), plan shape, and side/post count (`RadialHubTopology`, integer $N \ge 5$).
   - Ask for any inspiration photos or site sketches (e.g., `inputs/design-ideas/`).
   - Confirm `RadialHubTopology` ($N \ge 5$, regular polygon + central hub) or `OrthogonalGridTopology` (`rectangle`/`square`, $N \ge 4$, `hub.type: "none"`). If the user requests ridge roof (`HipRidgeTopology`), inform them early that it remains reserved and fails closed (`TOPOLOGY_NOT_IMPLEMENTED`).
2. **Location & Jurisdiction**:
   - Ask city and province/state (`intent.jurisdiction`) to establish building code wind/snow loads via `engineering-timber-structures` (`building-code` mode).
3. **Dimensions, Height & Roof Pitch**:
   - Inscribed radius or span (`layout.inscribed_radius_ft`), post clear height (`Z_POST_TOP`), roof pitch (`roof.pitch`, e.g., `4:12` or `5:12`), and eave overhang (`overhang_ft`).
4. **Timber Species & Member Sizes**:
   - Wood species (`materials.primary`, e.g., Western Red Cedar, Alaskan Yellow Cedar, Douglas Fir).
   - Nominal & actual dimensions for `posts` (e.g., 6x6 → `5.5"×5.5"`, 8x8 → `7.5"×7.5"`), `beams`, and `rafters`.
5. **Hub Style & Rafter Tails**:
   - Hub style: `polygonal` ring/block (default recommendation), king post, or open compression ring (`hub.type`: `hexagonal_prism`, `octagonal_prism`, `polygonal_cylinder`).
   - Rafter tail: square cut, decorative scallop, or custom profile (`joinery.rafter_tail`).
6. **Foundation & Knee Bracing**:
   - Footing type: `sonotube` (concrete caisson, standard), `helical_pier`, or `grade_beam` + `diameter_in` / `depth_in`.
   - Knee braces: paired decorative (`2` per post, 45°), single structural, or none (`bracing.enabled`, `run_ft`, brace timber size).
7. **Drawing Style**:
   - `presentation` (warm cedar tones + WebGL shading) or `technical_blueprint` (steel-blue CAD style).

---

## Block 3 — Recap Confirmation & Transaction Seal

Before running geometry or CAD stages, present a complete recap table for explicit user confirmation:

> **Here is the design specification I captured:**
> - Structure / Sides / Radius: ...
> - Location / Code Jurisdiction: ...
> - Timber Sizes & Species: ...
> - Roof Pitch, Overhang & Hub: ...
> - Bracing & Footings: ...
>
> **Does this look right to lock into `context/staging/structure.json` and begin the engineering pipeline? (yes / adjust)**

On confirmation:
1. Validate and write `context/staging/structure.json` via `structure_io.py` and run `--validate-intake` per [intake mode](modes/intake.md).
2. Write initial `context/design-dashboard.md`.

---

## Block 4 — Early Exit (Kill Session)

If the user asks to stop or cancel at any point during intake:
1. Ask for confirmation: *"Got it — should I close the session? I'll save what we captured so it's not lost."*
2. On confirmation:
   - Write `context/design-dashboard.md` with `**Status:** Killed (Fail Fast)` and a one-sentence reason.
   - Write `context/design-killed-notes.md` with captured parameters and stop reason.

---

## Dashboard Format (`context/design-dashboard.md`)

```markdown
# Garden Structure Design Dashboard
**Status:** In Progress | Completed | Blocked | Killed (Fail Fast)
**Structure:** <sides>-sided <shape> <type> (<radius>ft radius)
**Location:** <city, region> (<jurisdiction>)
**Dispatch Strategy:** <copilot-cli | gemini-cli | claude-subagents | direct>
**Revision:** <revision_id> (<revision_hash_short>)

## Pipeline Stage Status
| Stage | Name | Status | Notes |
|---|---|---|---|
| 0–0.5 | Lessons & Intent Pre-Gate | PENDING | |
| 1–1.5 | Geometry & CAD Constraints | PENDING | |
| 2–3 | Topology & Physics QA | PENDING | |
| 3.5 | Sculta 3D Pre-Flight | PENDING | |
| 4–4.5 | Option C CAD & Blueprint QA | PENDING | |
| 5.5–5.6 | DXF Parity & Visual Smoke | PENDING | |
| 6–6.5 | Fabrication & Package QA | PENDING | |
| 5 | Adversarial Red-Team Gate | PENDING | |
| 7–8 | PDF Compilation & Learning | PENDING | |
```
