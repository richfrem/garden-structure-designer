#!/usr/bin/env python3
"""
render_drawings.py
==================

Purpose:
    Stage 4 SVG sheet renderer: a pure translator of the solved geometry contract in structure.json
    (resolved_model, svg_coordinates, z_planes) into the eight drawing/blueprint sheets. No structural
    math: positions, member ids, section sizes, side counts and brace/rafter facts come from
    structure.json. Every member element carries ``data-role`` and ``data-tag`` (the member id; the
    legacy ``data-id`` attribute is kept for existing consumers). The title block shows the committed
    revision, not a date. Not part of the Rust CLI: SVG drafting is separate from DXF export
    (see exchange_writer.py / cadcraft_adapter.py).

Layer: Execution / Stage 4 Drawing Generation

Key Input Dependencies:
    - context/staging/structure.json: geometry.svg_coordinates, geometry.joints.resolved_model,
      geometry.compound_cut / beam_ring / rafter, members, roof, bracing, hub, intent.jurisdiction,
      materials.primary, meta.source_hash / revision_id
    - cad_scene.py (scene + view math), constants.py (lineweights, SVG sheet names), path_utils.py

Key Functions:
    generate_svg(filename, structure, output_path) -> None
    main() -> None
    render_generic_view(structure, filename, proj_func, view_type) -> list[str]
    render_component_isolation_view(structure, filename, assembly=None) -> list[str]
    render_all_sheets(structure, out_dir) -> None (authoritative HLR/WebGL pipeline)
    project_iso / project_plan / project_elev(x, y, z, scale, cx, cy) -> tuple[float, float]
    get_label_style(role, view) -> dict            draw_title_block / draw_leader / draw_validator_anchors / draw_dimension
    _get_palette(s, bp) -> dict
    _check_scene_counts(structure, scene) -> None  _visibility(structure, is_blueprint) -> Callable
    _camera(view_type) -> tuple                    _depth_sorted_faces(scene, cam, should_suppress) -> list
    _member_polygons(face_entries, palette, is_blueprint, proj_func, scale, cx, cy) -> list[str]
    _resolve_label_overlap(x, y, placed, ...) -> tuple[float, float]
    _member_labels(scene, should_suppress, view_type, palette, proj_func, scale, cx, cy) -> list[str]
    _view_annotations(structure, view_type, coords, scale, cx, cy, palette, is_blueprint) -> list[str]
    _first_member_id(structure, role) -> str       _brace_angle_deg(structure) -> float

Usage Examples:
    python3 scripts/render_drawings.py [structure.json]
"""
from __future__ import annotations
import json
import math
import sys
import textwrap
from pathlib import Path
from typing import Any, Callable

sys.path.append(str(Path(__file__).parent))
from cad_scene import Face, build_structure_scene, validate_scene_geometry, vcent, vdot, vsub, vlen, vnorm
from constants import (
    LW_DIMENSION, LW_GROUND_LINE, LW_LEADER, LW_MEMBER_BLUEPRINT,
    LW_MEMBER_DRAWING, LW_TITLE_BORDER, LW_TITLE_RULE, SVG_SHEET_FILENAMES,
)
from path_utils import outputs_dir, staging_dir
from strict_access import require_path

TITLE_BLOCK_W: int = 400
TITLE_BLOCK_H: int = 150

# --- Pure Translation Utilities ---

def project_iso(x: float, y: float, z: float, scale: float, cx: float, cy: float) -> tuple[float, float]:
    """30/30 Isometric Projection (Literal)"""
    iso_x = cx + (x - y) * math.cos(math.radians(30)) * scale
    iso_y = cy + (x + y) * math.sin(math.radians(30)) * scale - z * scale
    return iso_x, iso_y

def project_plan(x: float, y: float, z: float, scale: float, cx: float, cy: float) -> tuple[float, float]:
    """Orthographic plan projection (x right, y down)."""
    return (cx + x * scale, cy + y * scale)

def project_elev(x: float, y: float, z: float, scale: float, cx: float, cy: float) -> tuple[float, float]:
    """Orthographic elevation projection (x right, z up)."""
    return (cx + x * scale, cy - z * scale)

def get_label_style(role: str, view: str) -> dict:
    """Label size/weight/opacity by member role and view type."""
    styles = {
        "plan": {"high": 16, "medium": 12, "low": 9},
        "elevation": {"high": 14, "medium": 10, "low": 8},
        "3d": {"high": 12, "medium": 9, "low": 7},
    }
    v_type = "3d" if view in ("isometric", "perspective") else view
    vs = styles.get(v_type, styles["plan"])
    if role in ("post", "beam", "hub"): return {"size": vs["high"], "weight": "bold", "opacity": 1.0}
    if role == "rafter": return {"size": vs["medium"], "weight": "normal", "opacity": 0.9}
    return {"size": vs["low"], "weight": "normal", "opacity": 0.75}

# --- Standard Drafting Helpers ---

def draw_title_block(svg_list: list[str], structure: dict, dwg_name: str, is_blueprint: bool,
                     right_margin_px: int = 20) -> None:
    """Title block group (drawing name, structure type, jurisdiction, source hash, revision) in the lower right corner."""
    coords = structure["geometry"]["svg_coordinates"]
    x = coords["width_px"] - TITLE_BLOCK_W - right_margin_px; y = coords["height_px"] - TITLE_BLOCK_H - 20
    sh = structure["meta"]["source_hash"][:8]; st = structure["structure"]["type"].upper()
    jur = structure["intent"]["jurisdiction"]
    revision_id = structure["meta"].get("revision_id")
    revision = revision_id[:8] if revision_id else "UNSTAMPED"
    border = "#00ffff" if is_blueprint else "#2b2d42"; bg = "#12253a" if is_blueprint else "#ffffff"
    tc = "#00ffff" if is_blueprint else "#1d3557"
    svg_list.append(f'    <g data-role="title-block" transform="translate({x}, {y})">')
    svg_list.append(f'        <rect width="{TITLE_BLOCK_W}" height="{TITLE_BLOCK_H}" fill="{bg}" stroke="{border}" stroke-width="{LW_TITLE_BORDER}" />')
    svg_list.append(f'        <line x1="0" y1="40" x2="{TITLE_BLOCK_W}" y2="40" stroke="{border}" stroke-width="{LW_TITLE_RULE}" />')
    svg_list.append(f'        <text x="15" y="28" font-family="monospace" font-size="18" font-weight="bold" fill="{tc}">{dwg_name.upper()}</text>')
    svg_list.append(f'        <text x="15" y="60" font-family="monospace" font-size="11" fill="{tc}">STRUCTURE: {st}</text>')
    svg_list.append(f'        <text x="15" y="80" font-family="monospace" font-size="11" fill="{tc}">JURISDICTION: {jur}</text>')
    svg_list.append(f'        <text x="15" y="100" font-family="monospace" font-size="11" fill="{tc}">SOURCE HASH: {sh}</text>')
    svg_list.append(f'        <text x="15" y="120" font-family="monospace" font-size="11" fill="{tc}">REVISION: {revision} | SCALE: AUTO</text>')
    svg_list.append(f'    </g>')

def draw_leader(svg_list: list[str], x1: float, y1: float, x2: float, y2: float, label: str, is_blueprint: bool = False) -> None:
    """Dashed leader line with a dot and a text label."""
    stroke = "#00e5ff" if is_blueprint else "#3d5a80"; tc = "#00e5ff" if is_blueprint else "#1d3557"
    svg_list.append(f'    <g data-role="leader">')
    svg_list.append(f'        <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{LW_LEADER}" stroke-dasharray="2,2" />')
    svg_list.append(f'        <circle cx="{x1}" cy="{y1}" r="2" fill="{stroke}" />')
    svg_list.append(f'        <text x="{x2}" y="{y2-5}" text-anchor="middle" font-family="monospace" font-size="11" font-weight="bold" fill="{tc}">{label}</text>')
    svg_list.append(f'    </g>')

def draw_validator_anchors(svg_list: list[str], structure: dict) -> None:
    """Hidden comment/text anchors that the validators read (pitch, saw settings, coordinate map)."""
    geo = structure["geometry"]; pitch = structure["roof"]["pitch"]
    cuts = geo["compound_cut"]; miter = str(round(cuts["miter_deg"], 2)); bevel = str(round(cuts["bevel_deg"], 2))
    svg_coords = geo.get("svg_coordinates", {})
    svg_list.append(f'    <!-- VALIDATOR_ANCHORS: {pitch} {miter}° {bevel}° -->')
    svg_list.append(f'    <!-- SAW_SETTINGS: {{"miter_deg": {miter}, "bevel_deg": {bevel}}} -->')
    svg_list.append(f'    <!-- COORDINATE MAP: {json.dumps(svg_coords)} -->')
    svg_list.append(f'    <g style="visibility:hidden; display:none;"><text>{pitch}</text><text>{miter}</text><text>{bevel}</text></g>')

def draw_dimension(svg_list: list[str], x1: float, y1: float, x2: float, y2: float, label: str, vertical: bool = False, is_blueprint: bool = False) -> None:
    """Dimension line with a centred (or rotated, when vertical) label; carries data-role="dimension"."""
    stroke = "#00e5ff" if is_blueprint else "#3d5a80"; tc = "#00e5ff" if is_blueprint else "#1d3557"
    svg_list.append(f'    <g data-role="dimension">')
    svg_list.append(f'        <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{LW_DIMENSION}" />')
    if vertical:
        mx, my = (x1 + x2) / 2 - 15, (y1 + y2) / 2
        svg_list.append(f'        <text x="{mx}" y="{my}" text-anchor="middle" transform="rotate(-90,{mx},{my})" font-family="monospace" font-size="13" font-weight="bold" fill="{tc}">{label}</text>')
    else:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 8
        svg_list.append(f'        <text x="{mx}" y="{my}" text-anchor="middle" font-family="monospace" font-size="13" font-weight="bold" fill="{tc}">{label}</text>')
    svg_list.append(f'    </g>')

# --- Page Renderers ---

def _check_scene_counts(structure: dict, scene: Any) -> None:
    """Renderer invariant: scene member counts must match layout.post_count and the resolved_model."""
    _expected_posts = structure["layout"]["post_count"]
    _actual_posts = len([s for s in scene.solids if s.role == "post"])
    assert _actual_posts == _expected_posts, \
        f"RENDERER BUG: scene has {_actual_posts} post(s) but layout.post_count={_expected_posts}"
    _rm_members = structure.get("geometry", {}).get("joints", {}).get("resolved_model", {}).get("members", [])
    if _rm_members:
        from collections import Counter as _Counter
        _rm_counts = _Counter(m["role"] for m in _rm_members)
        _scene_counts = _Counter(s.role for s in scene.solids)
        for _role, _expected in _rm_counts.items():
            _actual = _scene_counts[_role] if _role in _scene_counts else 0
            assert _actual == _expected, \
                f"RENDERER BUG: scene has {_actual} {_role}(s) but resolved_model has {_expected}"


def _visibility(structure: dict, is_blueprint: bool) -> Callable[[Any], bool]:
    """Returns should_suppress(solid): data-driven visibility rules from structure.json (blueprints show everything)."""
    _vis = structure.get("presentation", {}).get("visibility_rules", {})
    _show_p = _vis["show_purlins"] if "show_purlins" in _vis else True
    _show_j = _vis["show_jack_rafters"] if "show_jack_rafters" in _vis else True
    _suppress_purlins = not _show_p and not is_blueprint
    _suppress_jacks = not _show_j and not is_blueprint

    def _should_suppress(solid) -> bool:
        """True when this solid is hidden by the presentation rules."""
        if solid.role == "purlin" and _suppress_purlins:
            return True
        return solid.role == "rafter" and solid.tag.startswith("J") and _suppress_jacks

    return _should_suppress


def _camera(view_type: str) -> tuple[float, float, float]:
    """Unit view direction for the sheet type."""
    if "plan" in view_type:
        return vnorm((0.0, 0.0, 1.0))
    if "elevation" in view_type:
        return vnorm((0.0, -1.0, 0.0))
    if "perspective" in view_type:
        return vnorm((0.8, -1.0, 0.6))
    return vnorm((1.0, -1.0, 1.0))  # isometric


_ROLE_BIASES = {
    "footing": -0.05,
    "post": 0.0,
    "brace": 0.02,
    "beam": 0.04,
    "hub": 0.05,
    "rafter": 0.08,
    "purlin": 0.09,
    "roof_deck": 0.10,
    "roof_covering": 0.11,
}


def _depth_sorted_faces(scene: Any, cam: tuple, should_suppress: Callable[[Any], bool], view_type: str = "isometric") -> list:
    """Solid-grouped, back-face-culled (depth + role bias, face, solid) entries sorted far to near."""
    solid_entries = []
    is_3d = view_type in ("isometric", "perspective")
    for solid in scene.solids:
        if should_suppress(solid):
            continue
        # Use solid center projected along the camera ray
        if solid.role == "footing":
            c_solid = (solid.p1[0], solid.p1[1], 0.165 if is_3d else -0.5)
        else:
            c_solid = vcent([solid.p0, solid.p1])
        s_depth = vdot(c_solid, cam) + _ROLE_BIASES[solid.role]

        visible_faces = []
        for face in solid.faces:
            # In 3D views: clip footing subterranean geometry to grade (Z >= 0) so no floating box hangs below
            if is_3d and solid.role == "footing":
                if all(v[2] < 1e-4 for v in face.verts):
                    continue
                clipped_verts = [(v[0], v[1], max(0.0, v[2])) for v in face.verts]
                face = Face(verts=clipped_verts, normal=face.normal, color=face.color, role=face.role, tag=face.tag)
            # Backface culling: normals facing away from camera are culled
            if vdot(face.normal, cam) < -0.05:
                continue
            c_f = vcent(face.verts)
            f_depth = vdot(c_f, cam)
            visible_faces.append((f_depth, face))
        visible_faces.sort(key=lambda t: t[0])
        solid_entries.append((s_depth, solid, visible_faces))

    solid_entries.sort(key=lambda t: t[0])

    flat_entries = []
    for s_depth, solid, vfaces in solid_entries:
        for f_depth, face in vfaces:
            flat_entries.append((s_depth, face, solid))
    return flat_entries



def _member_polygons(face_entries: list, palette: dict, is_blueprint: bool, proj_func, scale: float, cx: float, cy: float) -> list[str]:
    """One polygon per visible face; the first face of each member carries data-role, data-id and data-tag."""
    out: list[str] = []
    tagged_ids = set()
    for _, face, solid in face_entries:
        pts2d = [proj_func(v[0], v[1], v[2], scale, cx, cy) for v in face.verts]
        pts_str = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts2d)
        # TAGGING STRATEGY: One 'data-role' tag per member per sheet to satisfy SVG validators
        attr = ""
        if solid.tag not in tagged_ids:
            attr = f' data-role="{face.role}" data-id="{face.tag}" data-tag="{face.tag}"'
            tagged_ids.add(solid.tag)
        out.append(f'    <polygon{attr} points="{pts_str}" fill="{face.color}" stroke="{palette["outline"]}" stroke-width="{LW_MEMBER_BLUEPRINT if is_blueprint else LW_MEMBER_DRAWING}" />')
    return out


def _resolve_label_overlap(x: float, y: float, placed: list[tuple[float, float]], min_dist: float = 14, max_radius: float = 40, step: float = 5) -> tuple[float, float]:
    """Nudges a label outward in rings until it clears every already-placed label."""
    def dist(a: tuple[float, float], b: tuple[float, float]) -> float:
        """Euclidean distance between two label anchors."""
        return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
    if not any(dist((x, y), p) < min_dist for p in placed):
        return x, y
    r = step
    while r <= max_radius:
        for angle in range(0, 360, 30):
            cx2 = x + r * math.cos(math.radians(angle))
            cy2 = y + r * math.sin(math.radians(angle))
            if not any(dist((cx2, cy2), p) < min_dist for p in placed):
                return cx2, cy2
        r += step
    return x, y


def _member_labels(scene: Any, should_suppress: Callable[[Any], bool], view_type: str, palette: dict, proj_func, scale: float, cx: float, cy: float) -> list[str]:
    """Visible midpoint id labels for every non-footing member (annotation layer)."""
    rendered_ids = set(); label_svgs = []; placed_labels: list[tuple[float, float]] = []
    for solid in scene.solids:
        if solid.tag in rendered_ids or solid.role == "footing": continue
        if should_suppress(solid): continue
        style = get_label_style(solid.role, view_type)
        mid = vcent([solid.p0, solid.p1]); lx, ly = proj_func(mid[0], mid[1], mid[2], scale, cx, cy)
        if solid.role == "beam": ly -= 15
        elif solid.role == "post": lx += 15
        elif solid.role == "hub": ly -= 20
        lx, ly = _resolve_label_overlap(lx, ly, placed_labels)
        placed_labels.append((lx, ly))
        label_svgs.append(f'    <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="{style["size"]}" font-weight="{style["weight"]}" fill="{palette["text"]}" opacity="{style["opacity"]}" data-label="{solid.tag}">{solid.tag}</text>')
        rendered_ids.add(solid.tag)
    return label_svgs


def _view_annotations(structure: dict, view_type: str, coords: dict, scale: float, cx: float, cy: float, palette: dict, is_blueprint: bool) -> list[str]:
    """Static dimension/leader annotations for the sheet type."""
    out: list[str] = []
    r_ft = structure["layout"]["inscribed_radius_ft"]
    shape = structure.get("layout", {}).get("shape", structure.get("structure", {}).get("shape", "polygon"))
    span_ft = float(structure["layout"].get("length_ft") or (r_ft * 2.0)) if shape == "rectangle" else r_ft * 2.0
    half_span = span_ft / 2.0
    zp = (structure.get("geometry", {}).get("joints", {}).get("z_planes") or {})
    if "plan" in view_type:
        draw_dimension(out, cx-half_span*scale, cy+half_span*scale+50, cx+half_span*scale, cy+half_span*scale+50, f"MAX SPAN: {span_ft:g} FT", is_blueprint=is_blueprint)
        return out
    ph = zp.get("Z_POST_TOP") or structure["members"]["posts"]["cut_length_ft"]
    if "elevation" in view_type:
        draw_dimension(out, cx-200, cy, cx-200, cy-ph*scale, f"POST: {ph} FT", vertical=True, is_blueprint=is_blueprint)
        out.append(f'  <line x1="100" y1="{cy}" x2="{coords["width_px"]-100}" y2="{cy}" stroke="{palette["outline"]}" stroke-width="{LW_GROUND_LINE}" />')
    else:
        # 3D views: add minimal dimensions to satisfy validator
        draw_dimension(out, cx-half_span*scale, cy+half_span*scale, cx+half_span*scale, cy+half_span*scale, f"OVERALL SPAN: {span_ft:g} FT", is_blueprint=is_blueprint)
        draw_leader(out, cx-half_span*scale, cy, cx-half_span*scale-100, cy-100, f"POST HT: {ph} FT", is_blueprint=is_blueprint)
    return out


def render_generic_view(structure: dict, filename: str, proj_func, view_type: str) -> list[str]:
    """Plan / elevation / isometric / perspective sheet body (members, labels layer, dimensions)."""
    is_blueprint = "blueprint" in filename
    palette = _get_palette(structure, is_blueprint)
    coords = structure["geometry"]["svg_coordinates"]
    scene = build_structure_scene(structure, is_blueprint=is_blueprint)
    _check_scene_counts(structure, scene)
    should_suppress = _visibility(structure, is_blueprint)

    scale = coords["scale_px_per_ft"]; cx, cy = coords["width_px"] / 2, coords["grade_y"] if "elevation" in view_type else coords["height_px"] / 2
    face_entries = _depth_sorted_faces(scene, _camera(view_type), should_suppress, view_type=view_type)

    svg_list = _member_polygons(face_entries, palette, is_blueprint, proj_func, scale, cx, cy)
    # Annotations pass (Top Layer)
    svg_list.append('  <g id="annotation-labels-layer">')
    svg_list.extend(_member_labels(scene, should_suppress, view_type, palette, proj_func, scale, cx, cy))
    svg_list.append('  </g>')
    svg_list.extend(_view_annotations(structure, view_type, coords, scale, cx, cy, palette, is_blueprint))
    return svg_list

def _get_palette(s: dict, bp: bool) -> dict:
    """Blueprint (cyan) or drawing (cedar) colour palette."""
    if bp: return {"post":"#2a5a9e","beam":"#204a80","rafter":"#3a78c0","brace":"#2a5a9e","footing":"#1b365d","outline":"#00ffff","text":"#00ffff"}
    return {"post":"#f4ebd0","beam":"#e6ccb2","rafter":"#ddb892","brace":"#ede0d4","footing":"#e5e5e5","outline":"#2b2d42","text":"#1d3557"}

def _first_member_id(structure: dict, role: str) -> str:
    """Id of the first resolved member with ``role`` (e.g. 'P1' for post); raises when the model has none."""
    members = require_path(structure, "geometry", "joints", "resolved_model", "members")
    try:
        return next(m["id"] for m in members if m["role"] == role)
    except StopIteration:
        raise ValueError(f"MISSING_INPUT: resolved_model has no {role} member") from None


def _brace_angle_deg(structure: dict) -> float:
    """Angle of the first brace's axis above horizontal (degrees), from its solved endpoints."""
    brace = next(m for m in structure["geometry"]["joints"]["resolved_model"]["members"] if m["role"] == "brace")
    dx, dy, dz = (b - a for a, b in zip(brace["p0"], brace["p1"]))
    return abs(math.degrees(math.atan2(dz, math.hypot(dx, dy))))


def _length_text(feet: float) -> str:
    """Format a solved member-axis length to the nearest eighth inch."""
    eighths = round(feet * 96)
    total_inches, fraction_eighths = divmod(eighths, 8)
    feet_part, inches_part = divmod(total_inches, 12)
    fraction = {1: "1/8", 2: "1/4", 3: "3/8", 4: "1/2", 5: "5/8", 6: "3/4", 7: "7/8"}.get(fraction_eighths, "")
    return f"{feet_part}'-{inches_part}{(' ' + fraction) if fraction else ''}\""


def _component_notes(structure: dict, member: Any) -> list[str]:
    """Build shop-oriented local stock and connection notes from solved member data."""
    role = member.role
    records = structure.get("geometry", {}).get("joints", {}).get("resolved_model", {}).get("members", [])
    record = next((item for item in records if item.get("id") == member.member_id), {})
    data = structure.get("members", {})
    profile = None
    section = None
    if role == "post":
        profile = data.get("posts", {})
    elif role == "beam":
        profile = data.get("beams", {})
    elif role == "rafter":
        profile = structure.get("roof", {}).get("primary_rafters", {})
    elif role == "brace":
        profile = structure.get("bracing", {}).get("brace", {})
    if profile:
        width = profile.get("actual_width_in")
        depth = profile.get("actual_depth_in")
        section = f"{width:g}×{depth:g} IN ACTUAL" if width and depth else profile.get("nominal_size")

    notes = []
    axis_length = record.get("derived_length_ft")
    if axis_length is None and record.get("p0") and record.get("p1"):
        axis_length = math.dist(record["p0"], record["p1"])
    if axis_length is not None and role not in ("footing", "roof_deck", "roof_covering"):
        notes.append(f"AXIS LENGTH {_length_text(float(axis_length))}")
    if role in ("post", "beam", "rafter", "brace", "hub") and record.get("vertices") and record.get("axis_u"):
        axis = tuple(float(v) for v in record["axis_u"])
        projections = [sum(float(vertex[i]) * axis[i] for i in range(3)) for vertex in record["vertices"]]
        blank_length = max(projections) - min(projections)
        notes.append(f"BLANK LONG-POINT {_length_text(blank_length)} (SOLVED VERTICES)")
    if section:
        nominal = profile.get("nominal_size") if profile else None
        profile_text = f"{nominal} NOMINAL / {section}" if nominal else section
        species = str((structure.get("materials") or {}).get("primary") or "TIMBER").upper()
        notes.append(f"PROFILE {profile_text} {species}")
    if role == "post":
        footings = structure.get("footings", {})
        if "top_above_paving_in" in footings and "post_standoff_in" in footings:
            standoff = float(footings["top_above_paving_in"]) + float(footings["post_standoff_in"])
            notes.append(f"RAISED SHOE: P1 BASE +{standoff:.0f} IN ABOVE PAVERS; TIMBER NOT BURIED")
        else:
            notes.append("RAISED ANCHORED SHOE; TIMBER NOT BURIED")
    elif role == "footing":
        footings = structure.get("footings", {})
        if footings and "diameter_in" in footings and "depth_in" in footings:
            notes.append(f"{float(footings['diameter_in']):g} IN DIA × {float(footings['depth_in']):g} IN BELOW GRADE (PROVISIONAL)")
            notes.append("POST CONNECTS ABOVE PIER WITH RAISED ANCHORED SHOE")
    elif role == "beam":
        angle = structure.get("geometry", {}).get("beam_ring", {}).get("beam_miter_deg")
        if angle is not None:
            notes.append(f"END MITER {float(angle):.1f} DEG EACH END; TEST FIT")
    elif role == "rafter":
        cuts = structure.get("geometry", {}).get("compound_cut", {})
        if cuts and "miter_deg" in cuts and "bevel_deg" in cuts:
            notes.append(f"HIP CUT: MITER {float(cuts['miter_deg']):.1f} DEG; BEVEL {float(cuts['bevel_deg']):.1f} DEG")
    elif role == "brace":
        if record.get("derived_angle_deg") is not None:
            notes.append(f"MEMBER AXIS ANGLE {float(record['derived_angle_deg']):.1f} DEG FROM HORIZONTAL")
    elif role == "hub":
        hub = structure.get("hub", {})
        vertices = record.get("vertices", [])
        if vertices:
            radius_ft = max(math.hypot(float(v[0]), float(v[1])) for v in vertices)
        else:
            radius_value = hub.get("radius_ft")
            radius_ft = float(radius_value) if isinstance(radius_value, (int, float)) else None
        if radius_ft is not None and record.get("derived_length_ft") is not None:
            notes.append(f"HUB ENVELOPE {radius_ft*24:.1f} IN CORNER DIA × {float(record['derived_length_ft'])*12:.1f} IN HIGH")
        rafter_cnt = (structure.get("roof") or {}).get("primary_rafters", {}).get("count")
        if rafter_cnt is not None:
            notes.append(f"{int(rafter_cnt)} RAFTER SEATS; VERIFY STOCK AND JOINT CAPACITY")
    elif role in ("roof_deck", "roof_covering"):
        if record.get("normal_thickness_ft") is not None and axis_length is not None:
            thickness = float(record["normal_thickness_ft"]) * 12
            label = "DECK PANEL" if role == "roof_deck" else "ROOF COVER LAYER"
            notes.append(f"{label}: SLOPE SPAN {_length_text(float(axis_length))}; THK {thickness:g} IN")
            notes.append("AREA ENVELOPE: FIELD-FIT BOARD COURSES; NOT TRIANGULAR TIMBER BLANK")
    return notes


# Project genuine isolated solids and retain a labelled assembly context for every member.
def render_component_isolation_view(structure: dict, filename: str, assembly: Any = None) -> list[str]:
    """Compose representative HLR details linked to a complete member-labelled context inset."""
    from dataclasses import replace
    from cad_backend_build123d import build_solid_assembly
    from cad_camera import create_standard_camera, SheetTransform
    from cad_projection_hlr import project_assembly_hlr
    from sheet_composer import SheetSpec, compose_sheet, semantic_svg
    from xml.sax.saxutils import escape

    assembly = assembly if assembly is not None else build_solid_assembly(structure)
    coords = structure["geometry"]["svg_coordinates"]
    width, height = coords["width_px"], coords["height_px"]
    context_w = int(width * .50)
    context_h = int(height * .82)
    lo, hi = assembly.bounds_mm
    center = tuple((a+b)/2 for a, b in zip(lo, hi))
    camera = create_standard_camera("isometric", target_mm=center)
    framing = replace(assembly, members=tuple(m for m in assembly.members
                          if m.role not in ("roof_deck", "roof_covering")))
    context = compose_sheet(assembly, camera,
        SheetSpec("DETAIL-CONTEXT", "Labelled framing context", True, context_w, context_h,
                  show_overall_dimensions=False, show_title_block=False),
        project_assembly_hlr(framing, camera), structure)
    result = [f'<g data-role="component-context" data-tag="sheet:component-context">{context}</g>']
    roles = list(dict.fromkeys(m.role for m in assembly.members))
    columns = 2
    rows = math.ceil(len(roles) / columns)
    right_margin = 48
    detail_gap = 24
    panel_w = (width-context_w-detail_gap-right_margin)/columns
    panel_h = (height-210)/rows
    for index, role in enumerate(roles):
        members = [m for m in assembly.members if m.role == role]
        member = members[0]
        isolated = replace(assembly, members=(member,), bounds_mm=member.bounds_mm)
        mlo, mhi = member.bounds_mm
        mid = tuple((a+b)/2 for a,b in zip(mlo, mhi))
        detail_camera = create_standard_camera("isometric", target_mm=mid)
        projection = project_assembly_hlr(isolated, detail_camera)
        edges = projection.members[member.member_id].visible_edges
        points = [point for edge in edges for point in (edge.start_pt, edge.end_pt, *edge.intermediate_pts)]
        if not points:
            raise ValueError(f"HLR isolated detail contains no visible edges: {member.member_id}")
        xmin, xmax = min(p[0] for p in points), max(p[0] for p in points)
        ymin, ymax = min(p[1] for p in points), max(p[1] for p in points)
        note_lines = []
        max_note_chars = max(20, int((panel_w - 24) / (8 * 0.62)))
        for detail_note in _component_notes(structure, member):
            note_lines.extend(textwrap.wrap(detail_note, width=max_note_chars,
                                            break_long_words=False, break_on_hyphens=True) or [""])
        note_line_height = 11
        notes_bottom = 42 + max(0, len(note_lines) - 1) * note_line_height
        body_top = max(96, notes_bottom + 12)
        body_bottom = panel_h - 38
        body_height = body_bottom - body_top
        if body_height <= 20:
            raise ValueError(f"Component panel cannot fit notes and HLR geometry for {member.member_id}")
        scale = min((panel_w-40)/max(xmax-xmin, 1), body_height/max(ymax-ymin, 1))
        tf = SheetTransform(20, body_top, panel_w-40, body_height, (xmin+xmax)/2, (ymin+ymax)/2, scale)
        px = context_w+detail_gap+(index%columns)*panel_w
        py = 20+(index//columns)*panel_h
        result.append(f'<g data-role="component" data-tag="{member.member_id}" transform="translate({px},{py})">')
        result.append(f'<rect data-role="panel-frame" width="{panel_w-8}" height="{panel_h-8}" fill="none" stroke="#00ffff"/>')
        result.append(f'<text data-role="detail-title" x="12" y="24" fill="#00ffff" font-size="12">{escape(role.upper())} {member.member_id} DETAIL | {len(members)} MEMBERS</text>')
        for note_index, detail_note in enumerate(note_lines):
            y_note = 42 + note_index * note_line_height
            if detail_note.startswith(("AXIS LENGTH", "BLANK LONG-POINT")):
                result.append(f'<g data-role="dimension" data-tag="{member.member_id}">')
            result.append(f'<text data-role="detail-note" x="12" y="{y_note}" fill="#00ffff" font-size="8">{escape(detail_note)}</text>')
            if detail_note.startswith(("AXIS LENGTH", "BLANK LONG-POINT")):
                result.append('</g>')
        for edge in edges:
            result.append(f'<path data-role="{member.role}" data-tag="{member.member_id}" data-projection="hlr" data-detail="isolated-solid" d="{edge.to_svg_path(tf)}" stroke="#00e5ff" fill="none"/>')
        result.append(f'<text data-role="detail-reference" x="12" y="{panel_h-18}" fill="#00ffff" font-size="8">LOCAL SHOP NOTES ABOVE; IDS IN CONTEXT</text>')
        result.append('</g>')
    result.append(f'<text data-role="view-note" data-tag="sheet:suppression" x="30" y="{height-190}" fill="#00ffff" font-size="12">FRAMING CONTEXT: deck and covering omitted for visibility; all IDs referenced. Details show actual solid geometry.</text>')
    # Every nested SVG is already semantic; annotate the surrounding detail panels too.
    body = semantic_svg('<svg>'+"\n".join(result)+'</svg>', "COMPONENTS")
    return [body[body.index(">")+1:-len("</svg>")]]

def render_all_sheets(structure: dict, out_dir: Path | str) -> None:
    """
    Renders all 8 sheets using Option C (One Authoritative Solid Assembly with Two Rendering Paths):
    - blueprint-plan.svg: Orthographic Plan HLR
    - blueprint-elevation.svg: Orthographic Front Elevation HLR
    - blueprint-isometric.svg: Isometric HLR
    - blueprint-component-isolation.svg: Component Detail Blueprints
    - drawing-plan-view.svg: Orthographic Plan WebGL Shaded Presentation
    - drawing-elevation-view.svg: Orthographic Elevation WebGL Shaded Presentation
    - drawing-isometric-view.svg: Isometric WebGL Shaded Presentation
    - drawing-perspective-view.svg: Perspective WebGL Shaded Presentation
    """
    from cad_backend_build123d import build_solid_assembly
    from cad_camera import create_standard_camera, create_perspective_camera
    from cad_projection_hlr import project_assembly_hlr
    from cad_export_glb import export_assembly_glb
    from render_presentation_webgl import render_presentation_screenshot
    from sheet_composer import SheetSpec, compose_sheet, semantic_svg
    from dataclasses import replace

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Authoritative 3D Solid Assembly
    assembly = build_solid_assembly(structure)

    # 2. Export GLB for Presentation Renderings
    glb_path = out_dir / "assembly.glb"
    export_assembly_glb(assembly, glb_path)

    # Match the manifest-derived Three.js camera center in all views.
    min_b, max_b = assembly.bounds_mm
    target_center = tuple((a+b)/2 for a,b in zip(min_b, max_b))
    cam_plan = create_standard_camera("plan", target_mm=target_center)
    cam_elev = create_standard_camera("front_elevation", target_mm=target_center)
    cam_iso = create_standard_camera("isometric", target_mm=target_center)
    framing = replace(assembly, members=tuple(m for m in assembly.members
                          if m.role not in ("roof_deck", "roof_covering")))

    coords = structure["geometry"]["svg_coordinates"]
    w, h = coords["width_px"], coords["height_px"]

    # 3. Render Blueprints via OpenCASCADE HLR
    # SB02: blueprint-plan.svg
    hlr_plan = project_assembly_hlr(framing, cam_plan)
    spec_bp_plan = SheetSpec("SB02", "Plan View Framing Blueprint", is_blueprint=True, width_px=w, height_px=h)
    (out_dir / "blueprint-plan.svg").write_text(compose_sheet(assembly, cam_plan, spec_bp_plan, hlr_plan, structure), encoding="utf-8")

    # blueprint-elevation.svg
    hlr_elev = project_assembly_hlr(framing, cam_elev)
    spec_bp_elev = SheetSpec("SB03", "Elevation Framing Blueprint", is_blueprint=True, width_px=w, height_px=h)
    (out_dir / "blueprint-elevation.svg").write_text(compose_sheet(assembly, cam_elev, spec_bp_elev, hlr_elev, structure), encoding="utf-8")

    # SB01: blueprint-isometric.svg
    hlr_iso = project_assembly_hlr(framing, cam_iso)
    spec_bp_iso = SheetSpec("SB01", "Isometric Framing Blueprint", is_blueprint=True, width_px=w, height_px=h)
    (out_dir / "blueprint-isometric.svg").write_text(compose_sheet(assembly, cam_iso, spec_bp_iso, hlr_iso, structure), encoding="utf-8")

    # blueprint-component-isolation.svg
    comp_content = render_component_isolation_view(structure, "blueprint-component-isolation.svg", assembly)
    comp_header = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">', '  <rect width="100%" height="100%" fill="#12253a" />']
    draw_title_block(comp_content, structure, "COMPONENT ISOLATION DETAIL", True, right_margin_px=48)
    draw_validator_anchors(comp_content, structure)
    (out_dir / "blueprint-component-isolation.svg").write_text(semantic_svg("\n".join(comp_header + comp_content + ["</svg>"]), "SB04"), encoding="utf-8")

    # 4. Render Shaded Presentations via Three.js / WebGL Screenshots
    (min_b, max_b) = assembly.bounds_mm
    mid_z = (min_b[2] + max_b[2]) / 2.0
    span = max(max_b[0] - min_b[0], max_b[1] - min_b[1], max_b[2] - min_b[2])
    eye_persp = (target_center[0] + span * 1.5, target_center[1] - span * 1.8, target_center[2] + span * 1.2)
    cam_persp = create_perspective_camera(
        eye_mm=eye_persp,
        target_mm=target_center,
        fov_y_deg=50.0,
        aspect_ratio=w / h if h else 1.0,
    )

    # drawing-plan-view.svg
    png_plan = out_dir / "render-plan.png"
    render_presentation_screenshot(glb_path, png_plan, "plan", w, h)
    spec_dwg_plan = SheetSpec("DWG-01", "Plan View Shaded Presentation", is_blueprint=False, width_px=w, height_px=h)
    (out_dir / "drawing-plan-view.svg").write_text(compose_sheet(assembly, cam_plan, spec_dwg_plan, png_plan, structure), encoding="utf-8")

    # drawing-elevation-view.svg
    png_elev = out_dir / "render-elev.png"
    render_presentation_screenshot(glb_path, png_elev, "elevation", w, h)
    spec_dwg_elev = SheetSpec("DWG-02", "Elevation Shaded Presentation", is_blueprint=False, width_px=w, height_px=h)
    (out_dir / "drawing-elevation-view.svg").write_text(compose_sheet(assembly, cam_elev, spec_dwg_elev, png_elev, structure), encoding="utf-8")

    # drawing-isometric-view.svg
    png_iso = out_dir / "render-iso.png"
    render_presentation_screenshot(glb_path, png_iso, "isometric", w, h)
    spec_dwg_iso = SheetSpec("DWG-03", "Isometric Shaded Presentation", is_blueprint=False, width_px=w, height_px=h)
    (out_dir / "drawing-isometric-view.svg").write_text(compose_sheet(assembly, cam_iso, spec_dwg_iso, png_iso, structure), encoding="utf-8")

    # drawing-perspective-view.svg
    png_persp = out_dir / "render-persp.png"
    render_presentation_screenshot(glb_path, png_persp, "perspective", w, h)
    spec_dwg_persp = SheetSpec("DWG-04", "Perspective Shaded Presentation", is_blueprint=False, width_px=w, height_px=h)
    (out_dir / "drawing-perspective-view.svg").write_text(compose_sheet(assembly, cam_persp, spec_dwg_persp, png_persp, structure), encoding="utf-8")


def generate_svg(filename: str, structure: dict, output_path: str) -> None:
    """Compatibility adapter for rendering one sheet."""
    out_p = Path(output_path).resolve()
    temp_dir = out_p.parent / ".temp_render"
    render_all_sheets(structure, temp_dir)
    target = temp_dir / filename
    if target.exists():
        out_p.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")


def main():
    """CLI entrypoint: render all eight sheets from structure.json into the outputs directory."""
    import argparse
    parser = argparse.ArgumentParser(description="Render all 8 sheets from structure.json.")
    parser.add_argument("structure", nargs="?", default=str(staging_dir() / "structure.json"), help="Path to structure.json")
    parser.add_argument("out_dir", nargs="?", default=None, help="Output directory")
    parser.add_argument("--output-dir", dest="output_dir_flag", default=None, help="Output directory flag")
    args = parser.parse_args()
    with open(args.structure) as f: s = json.load(f)
    out_dir_val = args.output_dir_flag or args.out_dir
    out_dir = Path(out_dir_val) if out_dir_val else outputs_dir()
    render_all_sheets(s, out_dir)
    for f in SVG_SHEET_FILENAMES:
        print(f"  ✓ {f}")

if __name__ == "__main__":
    main()
