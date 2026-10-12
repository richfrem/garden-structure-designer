#!/usr/bin/env python3
"""
fabrication_builder.py
======================

Purpose:
    Pure translator of the solved geometry (``geometry.joints.resolved_model``) into the
    fabrication cut list ``outputs/fabrication/cut-list.json`` (schema
    ``garden-structure-designer/fabrication-cut-list/1.0``). NO GEOMETRY SOLVING: stock
    lengths come from the solved member axes and cut angles from the sealed geometry
    block. Replaces the deprecated ``cut_list_engine.py``. Every angle and identity input
    is required; a missing value fails closed instead of falling back to a default.

Layer: Execution / Stage 6 Fabrication

Key Input Dependencies:
    - context/staging/structure.json: geometry.joints.resolved_model (constraints_resolved,
      members with p0/p1/axis_u/axis_w/axis_d/faces), geometry.compound_cut (rafter angles),
      geometry.beam_ring.beam_miter_deg (beam angles), meta.source_hash, meta.revision_id,
      meta.revision_hash
    - geometry_engine.py (vector helpers), path_utils.py, strict_access.py

Key Functions:
    build_cut_list(structure) -> dict
    main() -> None
    _cut_ends(member, role, geom) -> tuple[dict, dict]
    _stock_extents(member) -> dict; _roof_face(member, structure) -> dict

Usage Examples:
    python3 plugins/garden-structure-designer/scripts/fabrication_builder.py [structure.json]
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parent))
from geometry_engine import vlen, vsub, vdot, vcross
from constants import FABRICATION_STOCK_STEP_FT
from path_utils import outputs_dir, staging_dir
from strict_access import MissingInputError, require, require_path

SCHEMA = "garden-structure-designer/fabrication-cut-list/1.0"
STOCK_STEP_FT = FABRICATION_STOCK_STEP_FT  # disclosed procurement rounding increment


def _cut_ends(member: dict, role: str, geom: dict) -> tuple[dict, dict]:
    """Returns the (start, end) cut records for a member; angles are read from the sealed geometry."""
    p0, p1 = tuple(member["p0"]), tuple(member["p1"])
    start_cut = {
        "cut_id": f"{member['id']}-START",
        "end": "start",
        "angles": {"miter_deg": 0.0, "bevel_deg": 0.0},
        "plane": {"point": list(p0), "normal": list(member["faces"][0]["normal"])},
    }
    end_cut = {
        "cut_id": f"{member['id']}-END",
        "end": "end",
        "angles": {"miter_deg": 0.0, "bevel_deg": 0.0},
        "plane": {"point": list(p1), "normal": list(member["faces"][1]["normal"])},
    }
    if role == "rafter_primary":
        compound = require(geom, "compound_cut", "geometry")
        start_cut["type"] = "plumb_cut"
        end_cut["type"] = "compound_miter"
        end_cut["angles"] = {
            "miter_deg": abs(round(require(compound, "miter_deg", "geometry.compound_cut"), 2)),
            "bevel_deg": abs(round(require(compound, "bevel_deg", "geometry.compound_cut"), 2)),
        }
    elif role == "beam":
        beam_miter = abs(round(require(require(geom, "beam_ring", "geometry"), "beam_miter_deg", "geometry.beam_ring"), 2))
        start_cut["type"] = end_cut["type"] = "beam_miter"
        start_cut["angles"] = {"miter_deg": beam_miter, "bevel_deg": 0.0}
        end_cut["angles"] = {"miter_deg": beam_miter, "bevel_deg": 0.0}
    elif role == "brace":
        start_cut["type"] = end_cut["type"] = "joint_template_required"
        start_cut["angles"] = end_cut["angles"] = None
        start_cut["mates_to"], end_cut["mates_to"] = "post", "beam"
        start_cut["status"] = end_cut["status"] = "pending_engineered_connection_release"
    return start_cut, end_cut


# Measure stock along the explicit member axes, including both miter long points.
def _stock_extents(member: dict) -> dict:
    """Return the enclosing blank dimensions directly from solved member vertices."""
    vertices = require(member, "vertices", f"member {member['id']}")
    if not vertices:
        raise MissingInputError(f"MISSING_INPUT: member {member['id']}.vertices is empty")
    spans = []
    for name in ("axis_u", "axis_w", "axis_d"):
        axis = require(member, name, f"member {member['id']}")
        norm = vlen(axis)
        if not math.isclose(norm, 1.0, abs_tol=1e-5):
            raise MissingInputError(f"MISSING_INPUT: member {member['id']}.{name} is not a unit axis")
        projections = [vdot(vertex, axis) for vertex in vertices]
        spans.append(max(projections)-min(projections))
    return {"cut_length_ft": round(spans[0], 6),
            "order_length_ft": math.ceil(spans[0]/STOCK_STEP_FT)*STOCK_STEP_FT,
            "axis_length_ft": round(vlen(vsub(member["p1"],member["p0"])),6),
            "blank_width_in": round(spans[1]*12,6),
            "blank_depth_in": round(spans[2]*12,6),
            "procurement_type": "timber_blank"}


# Triangular envelopes identify roofing faces; decking is cut from parallel-eave boards.
def _roof_face(member: dict, structure: dict) -> dict:
    """Derive slope area and per-row board blanks from the actual face triangle."""
    p0,p1,peak = member["vertices"][:3]
    edge = vsub(p1,p0)
    to_peak = vsub(peak,p0)
    base = vlen(edge)
    area = vlen(vcross(edge,to_peak))/2
    slope_height = 2*area/base
    result = {"area_sqft": round(area,6), "eave_length_ft": round(base,6),
              "slope_height_ft": round(slope_height,6),
              "normal_thickness_in": require(member,"normal_thickness_ft",f"member {member['id']}")*12}
    if member["role"] == "roof_deck":
        board_width = float(require_path(structure,"roof","assembly","deck_board_width_in"))
        if board_width <= 0:
            raise MissingInputError("MISSING_INPUT: roof.assembly.deck_board_width_in must be positive")
        rows = []
        for row in range(math.ceil(slope_height/(board_width/12))):
            start = row*board_width/12
            end = min(slope_height,(row+1)*board_width/12)
            blank = base*(1-start/slope_height)
            rows.append({"row_id":f"{member['id']}-BOARD-{row+1}",
                         "offset_from_eave_ft":round(start,6),
                         "coverage_width_in":round((end-start)*12,6),
                         "blank_length_ft":round(blank,6),
                         "upper_edge_length_ft":round(base*(1-end/slope_height),6),
                         "order_length_ft":math.ceil(blank/STOCK_STEP_FT)*STOCK_STEP_FT})
        result["board_rows"] = rows
    return result


def build_cut_list(structure: dict[str, Any]) -> dict[str, Any]:
    """Translates the resolved model into a revision-bound cut list; raises MissingInputError when inputs are absent."""
    geom = require(structure, "geometry", "structure")
    resolved = require_path(structure, "geometry", "joints", "resolved_model")
    if not resolved.get("constraints_resolved"):
        raise MissingInputError("MISSING_INPUT: geometry.joints.resolved_model is not resolved (constraints_resolved is false)")
    meta = require(structure, "meta", "structure")

    members = []
    for member in resolved["members"]:
        role = member["role"]
        # Primary rafters carry R-prefixed ids; any other rafter keeps its role.
        role_mapped = "rafter_primary" if role == "rafter" and member["id"].startswith("R") else role
        p0, p1 = tuple(member["p0"]), tuple(member["p1"])
        stock = _stock_extents(member)
        start_cut, end_cut = _cut_ends(member, role_mapped, geom)
        members.append({
            "id": member["id"],
            "role": role_mapped,
            "axis": {"start": list(p0), "end": list(p1)},
            "stock": stock,
            "cuts": [start_cut, end_cut],
        })
        record = members[-1]
        if role in ("roof_deck","roof_covering"):
            stock["procurement_type"] = "site_assembled_deck_boards" if role == "roof_deck" else "roof_covering_by_area"
            stock["order_length_ft"] = None
            record["roof_face"] = _roof_face(member, structure)
            record["cuts"] = []
        elif role == "footing":
            stock["procurement_type"] = "cast_in_place_concrete"
            stock["order_length_ft"] = None
            record["cuts"] = []
        elif role_mapped == "rafter_primary" and "backing_angle_deg" in member:
            record["backing"] = {"angle_deg":member["backing_angle_deg"],
                                 "drop_in":require(member,"backing_drop_ft",f"member {member['id']}")*12,
                                 "instruction":"Back both upper arrises to the adjacent roof-face planes; retain the centre ridge."}

    return {
        "schema": SCHEMA,
        "units": "feet",
        "angle_units": "deg",
        "fabrication_release": "CONCEPT_PENDING_ENGINEERED_CONNECTION_AND_FOOTING_RELEASE",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_hash": require(meta, "source_hash", "meta"),
        "revision_id": require(meta, "revision_id", "meta"),
        "revision_hash": require(meta, "revision_hash", "meta"),
        "members": members,
    }


def main() -> None:
    """CLI entrypoint: reads structure.json (argv[1] or staging default) and writes outputs/fabrication/cut-list.json."""
    struct_path = sys.argv[1] if len(sys.argv) > 1 else str(staging_dir() / "structure.json")
    with open(struct_path, encoding="utf-8") as f:
        structure = json.load(f)
    try:
        out = build_cut_list(structure)
    except MissingInputError as error:
        print(f"fabrication_builder: {error}", file=sys.stderr)
        sys.exit(1)

    fab_base = Path(sys.argv[2]) if len(sys.argv) > 2 else outputs_dir()
    fab_dir = fab_base / "fabrication"
    fab_dir.mkdir(parents=True, exist_ok=True)
    out_file = fab_dir / "cut-list.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"  ✓ {out_file}")


if __name__ == "__main__":
    main()
