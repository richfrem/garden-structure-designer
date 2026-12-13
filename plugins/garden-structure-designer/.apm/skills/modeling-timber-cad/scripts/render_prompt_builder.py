#!/usr/bin/env python3
"""
render_prompt_builder.py
========================

Purpose:
    Deterministically builds a geometry-locked photorealistic prompt draft
    (``render-prompt.draft.txt``) from sealed ``structure.json`` inputs. Locks all
    structural counts, lumber dimensions, roof pitch/covering, hub presence,
    bracing counts, and negative exclusions so subsequent agent visual polish
    never drifts from the CAD model.

Layer: Execution / Pre-7 Photorealistic Visualization

Key Input Dependencies:
    - context/staging/structure.json (geometry._sealed == True)
    - strict_access.py (fail-closed field accessors)
    - path_utils.py (outputs_dir, staging_dir)

Key Functions:
    build_prompt_draft(structure) -> str
    write_prompt_draft(structure_path, out_path) -> Path
    main(argv=None) -> int

Usage Examples:
    python3 render_prompt_builder.py [structure.json] [render-prompt.draft.txt]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Optional

sys.path.append(str(Path(__file__).parent.resolve()))
from path_utils import outputs_dir, staging_dir
from strict_access import require, require_path

CONCEPT_DISCLAIMER = (
    "Visual concept only — construction geometry is governed by validated JSON/SVG artifacts."
)


def _format_radial_geometry(structure: dict[str, Any]) -> list[str]:
    """Builds strict polygonal parity and negative exclusion lines for RadialHubTopology."""
    sides = int(require_path(structure, "structure", "sides"))
    shape = str(require_path(structure, "structure", "shape"))
    radius_ft = float(require_path(structure, "layout", "inscribed_radius_ft"))
    post_count = int(require_path(structure, "layout", "post_count"))
    hub_type = str(require_path(structure, "hub", "type"))
    roof_pitch = str(require_path(structure, "roof", "pitch"))
    rafters = int(require_path(structure, "roof", "primary_rafters", "count"))
    overhang_ft = float(require_path(structure, "roof", "primary_rafters", "overhang_ft"))

    interior_deg = round((sides - 2) * 180.0 / sides, 1)
    step_deg = round(360.0 / sides, 1)
    excluded = [name for cnt, name in ((6, "hexagon"), (8, "octagon"), (5, "pentagon"), (4, "square")) if cnt != sides]
    lines = [
        f"Topology: RadialHubTopology — regular {shape} ({sides} sides, {sides} vertices)",
        f"Plan footprint: circumscribed radius {radius_ft:.2f} ft (post-to-post span across center ~ {radius_ft * 2:.2f} ft)",
        f"Corner interior angle = {interior_deg} deg; radial post spacing = {step_deg} deg",
        f"TOTAL POSTS = {post_count} (1 per vertex — NO extra perimeter posts, NO center post)",
        f"PRIMARY BEAM RING = {post_count} segments forming a closed {shape}",
        f"PRIMARY RAFTERS = {rafters} at {roof_pitch} pitch, overhang {overhang_ft * 12:.1f} in, converging on hub ({hub_type})",
    ]
    secondary = (structure.get("roof") or {}).get("secondary_rafters") or {}
    if secondary.get("enabled"):
        per_side = int(require(secondary, "count_per_side", "roof.secondary_rafters"))
        lines.append(f"SECONDARY JACK RAFTERS = {per_side} per roof bay ({per_side * sides} total), beveled into hips")
    else:
        lines.append("SECONDARY RAFTERS = NONE — NO intermediate jack-rafter tails along the eaves (smooth soffit/eave between the 6 corner hip rafters)")
    if excluded:
        neg = [f"NOT {'an' if name[0].lower() in 'aeiou' else 'a'} {name}" for name in excluded[:2]]
        lines.append("NEGATIVE GEOMETRY LOCK: " + ", ".join(neg))
    return lines


def _format_orthogonal_geometry(structure: dict[str, Any]) -> list[str]:
    """Builds strict bay/grid parity and negative exclusion lines for OrthogonalGridTopology."""
    layout = require(structure, "layout", "structure")
    post_count = int(require(layout, "post_count", "layout"))
    len_ft = float(require(layout, "length_ft", "layout"))
    wid_ft = float(require(layout, "width_ft", "layout"))
    grid = layout.get("grid")
    grid_desc = f"{int(grid['rows'])} rows x {int(grid['cols'])} cols" if isinstance(grid, dict) and "rows" in grid and "cols" in grid else f"{post_count} perimeter posts"
    roof_pitch = str(require_path(structure, "roof", "pitch"))
    rafters = int(require_path(structure, "roof", "primary_rafters", "count"))
    overhang_ft = float(require_path(structure, "roof", "primary_rafters", "overhang_ft"))
    beam_count = int(structure.get("members", {}).get("beams", {}).get("quantity") or post_count)
    return [
        f"Topology: OrthogonalGridTopology — rectangular open-frame grid ({grid_desc})",
        f"Plan footprint: {len_ft:.1f} ft x {wid_ft:.1f} ft outer post centerline frame",
        f"TOTAL POSTS = {post_count} vertical corner/bay columns in rectangular alignment",
        f"PRIMARY BEAMS = {beam_count} perimeter beam segments supporting overhead framing",
        f"PRIMARY RAFTERS = {rafters} parallel straight cross-rafters at {roof_pitch} pitch, cantilevered overhang {overhang_ft * 12:.1f} in",
        "APEX HUB = NONE — NO central hub block (parallel open-bay pergola rafters)",
        "NEGATIVE GEOMETRY LOCK: NOT a hexagon or octagon, NO diagonal hip roof, NO extra intermediate columns",
    ]


def build_prompt_draft(structure: dict[str, Any]) -> str:
    """Build a deterministic, geometry-locked prompt draft from a sealed structure dict."""
    geom = structure.get("geometry")
    if not isinstance(geom, dict) or not geom.get("_sealed"):
        raise ValueError("Cannot build photorealistic render prompt from unsealed structure geometry")

    family = str(require_path(structure, "meta", "topology_family"))
    species = str(require_path(structure, "materials", "primary"))
    stype = str(require_path(structure, "structure", "type"))
    jurisdiction = str(require_path(structure, "intent", "jurisdiction"))
    post_nom = str(require_path(structure, "members", "posts", "nominal_size"))
    post_w = float(require_path(structure, "members", "posts", "actual_width_in"))
    post_d = float(require_path(structure, "members", "posts", "actual_depth_in"))
    beam_nom = str(require_path(structure, "members", "beams", "nominal_size"))
    beam_w = float(require_path(structure, "members", "beams", "actual_width_in"))
    beam_d = float(require_path(structure, "members", "beams", "actual_depth_in"))
    rafter_nom = str(require_path(structure, "roof", "primary_rafters", "nominal_size"))
    rafter_w = float(require_path(structure, "roof", "primary_rafters", "actual_width_in"))
    rafter_d = float(require_path(structure, "roof", "primary_rafters", "actual_depth_in"))
    covering = str((structure.get("roof") or {}).get("covering") or "none")
    footing_d = float(require_path(structure, "footings", "diameter_in"))
    footing_type = str(require_path(structure, "footings", "type"))
    post_count = int(require_path(structure, "layout", "post_count"))

    geo_lines = _format_orthogonal_geometry(structure) if family == "OrthogonalGridTopology" else _format_radial_geometry(structure)

    bracing = structure.get("bracing") or {}
    if bracing.get("enabled"):
        brace = require(bracing, "brace", "bracing")
        b_nom = str(require(brace, "nominal_size", "bracing.brace"))
        per_post = int(require(brace, "count_per_post", "bracing.brace"))
        run_ft = float(require_path(brace, "constraints", "run_ft"))
        brace_line = f"TOTAL KNEE BRACES = {post_count * per_post} ({per_post} per post), {b_nom} {species}, {run_ft:.2f} ft run at 45 deg"
    else:
        brace_line = "KNEE BRACES = NONE (unbraced post-to-beam connections)"

    roof_finish_line = (
        f"ROOF ENVELOPE: Solid enclosed roof clad in {covering} over timber decking — DO NOT omit roof covering"
        if covering.lower() not in ("none", "open", "")
        else "ROOF ENVELOPE: OPEN TRELLIS — NO ROOFING PANELS, NO SHINGLES, open sky visible between rafters"
    )

    lines = [
        f"{stype.upper()} TIMBER FRAME — GEOMETRY-LOCKED RENDER PROMPT DRAFT",
        f"Project: {structure.get('meta', {}).get('project_name') or 'garden-structure'} | Region: {jurisdiction}",
        "",
        "=== ABSOLUTE GEOMETRY LOCK (DO NOT MODIFY NUMBERS OR TOPOLOGY) ===",
        *geo_lines,
        f"Lumber Species: {species}",
        f"Posts: {post_nom} ({post_w:.1f}\" x {post_d:.1f}\" actual) on {post_count}x {footing_d:.0f}\" {footing_type} piers with elevated metal post bases",
        f"Beams: {beam_nom} ({beam_w:.1f}\" x {beam_d:.1f}\" actual)",
        f"Rafters: {rafter_nom} ({rafter_w:.1f}\" x {rafter_d:.1f}\" actual)",
        brace_line,
        roof_finish_line,
        "",
        "=== SCENE / CAMERA / LIGHTING REFINEMENT SLOTS (AGENT POLISH AGAINST sculta-preview/preview.png) ===",
        "- Shot 1 (Hero Exterior 3/4 View): Specify lens focal length, yard ground surface (pavers/flagstone/garden beds), adjacent fencing/trees, golden-hour or crisp daylight sky.",
        "- Shot 2 (Interior Joinery & Overhead Detail): Frame upward toward rafters, beam-to-post housing, and knee bracing cleanly showing exact rafter/brace counts.",
        "- Cross-check generated PNGs against sculta-preview/preview.png before saving to high-resolution-image/*_render_*.png.",
        "",
        f"Disclaimer: {CONCEPT_DISCLAIMER}",
    ]
    return "\n".join(lines) + "\n"


def write_prompt_draft(structure_path: Path | str, out_path: Path | str) -> Path:
    """Read ``structure_path`` and write the geometry-locked draft prompt to ``out_path``."""
    s_path = Path(structure_path)
    o_path = Path(out_path)
    structure = json.loads(s_path.read_text(encoding="utf-8"))
    draft = build_prompt_draft(structure)
    o_path.parent.mkdir(parents=True, exist_ok=True)
    o_path.write_text(draft, encoding="utf-8")
    return o_path


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entrypoint writing ``render-prompt.draft.txt`` inside the active outputs directory."""
    parser = argparse.ArgumentParser(description="Build geometry-locked photorealistic render prompt draft.")
    parser.add_argument("structure", nargs="?", default=str(staging_dir() / "structure.json"), help="Path to sealed structure.json")
    parser.add_argument("out", nargs="?", default=str(outputs_dir() / "render-prompt.draft.txt"), help="Output draft prompt file")
    args = parser.parse_args(argv)
    out = write_prompt_draft(args.structure, args.out)
    print(f"Wrote geometry-locked prompt draft: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
