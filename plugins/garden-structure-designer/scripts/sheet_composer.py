#!/usr/bin/env python3
"""
sheet_composer.py
=================

Purpose:
    Unified sheet composer assembling both vector blueprint sheets (OpenCASCADE HLR)
    and shaded presentation sheets (Three.js WebGL renders). Overlays semantic midpoint
    labels, dimension leaders, title block, and validator anchors.

Key Input Dependencies:
    SolidAssembly, CameraSpec, HLRProjectionResult or actual WebGL canvas PNG,
    structure.json metadata, geometry SVG coordinates, and constants lineweights.
Key Functions:
    SheetSpec; _draw_title_block; _draw_validator_anchors; _draw_dimensions;
    semantic_svg (annotate); _place_label; compose_sheet.
Usage:
    compose_sheet(assembly, camera, sheet_spec, hlr_result_or_png, structure)
Layer: Presentation / Sheet Composition
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from cad_camera import CameraSpec, SheetTransform, project_anchor, project_world, to_sheet
from cad_projection_hlr import HLRProjectionResult, deduplicate_coincident_edges
from cad_render_contracts import SolidAssembly
from constants import (
    LW_TITLE_BORDER,
    LW_TITLE_RULE,
    LW_LEADER,
    LW_DIMENSION,
    LW_MEMBER_DRAWING,
    LW_MEMBER_BLUEPRINT,
)


@dataclass(frozen=True)
class SheetSpec:
    sheet_id: str
    dwg_name: str
    is_blueprint: bool = False
    width_px: int = 1600
    height_px: int = 1200
    show_overall_dimensions: bool = True
    show_title_block: bool = True


def _draw_title_block(
    dwg_name: str,
    structure: dict,
    width_px: int,
    height_px: int,
    is_blueprint: bool,
) -> str:
    title_w = 340
    title_h = 140
    x = width_px - title_w - 20
    y = height_px - title_h - 20

    meta = structure.get("meta", {})
    sh = meta.get("source_hash", "UNSTAMPED")[:8]
    rev = meta.get("revision_id", "UNSTAMPED")[:8]
    st = structure.get("structure", {}).get("type", "STRUCTURE").upper()
    jur = structure.get("intent", {}).get("jurisdiction", "BC")

    border = "#00ffff" if is_blueprint else "#2b2d42"
    bg = "#12253a" if is_blueprint else "#ffffff"
    tc = "#00ffff" if is_blueprint else "#1d3557"

    return f"""
    <g data-role="title-block" transform="translate({x}, {y})">
        <rect width="{title_w}" height="{title_h}" fill="{bg}" stroke="{border}" stroke-width="{LW_TITLE_BORDER}" />
        <line x1="0" y1="40" x2="{title_w}" y2="40" stroke="{border}" stroke-width="{LW_TITLE_RULE}" />
        <text x="15" y="28" font-family="monospace" font-size="18" font-weight="bold" fill="{tc}">{dwg_name.upper()}</text>
        <text x="15" y="60" font-family="monospace" font-size="11" fill="{tc}">STRUCTURE: {st}</text>
        <text x="15" y="80" font-family="monospace" font-size="11" fill="{tc}">JURISDICTION: {jur}</text>
        <text x="15" y="100" font-family="monospace" font-size="11" fill="{tc}">SOURCE HASH: {sh}</text>
        <text x="15" y="120" font-family="monospace" font-size="11" fill="{tc}">REVISION: {rev} | SCALE: AUTO</text>
    </g>
    """


def _draw_validator_anchors(structure: dict) -> str:
    geo = structure.get("geometry", {})
    pitch = structure.get("roof", {}).get("pitch", "2/12")
    cuts = geo.get("compound_cut", {})
    miter = str(round(cuts.get("miter_deg", 0.0), 2))
    bevel = str(round(cuts.get("bevel_deg", 0.0), 2))
    svg_coords = geo.get("svg_coordinates", {})
    return f"""
    <!-- VALIDATOR_ANCHORS: {pitch} {miter}° {bevel}° -->
    <!-- SAW_SETTINGS: {{"miter_deg": {miter}, "bevel_deg": {bevel}}} -->
    <!-- COORDINATE MAP: {json.dumps(svg_coords)} -->
    <g style="visibility:hidden; display:none;"><text>{pitch}</text><text>{miter}</text><text>{bevel}</text></g>
    """


def _draw_dimensions(
    assembly: SolidAssembly,
    camera: CameraSpec,
    sheet_tf: SheetTransform,
    is_blueprint: bool,
    suppress_z: bool = False,
) -> List[str]:
    """Draws overall X/Y/Z extent dimensions from assembly bounds, projected via the shared camera."""
    (lo, hi) = assembly.bounds_mm
    color = "#00e5ff" if is_blueprint else "#3d5a80"
    parts: List[str] = []
    for axis, name in enumerate(("X", "Y", "Z")):
        if axis == 2 and suppress_z:
            continue
        end = list(lo)
        end[axis] = hi[axis]
        p0 = project_world(lo, camera)
        p1 = project_world(tuple(end), camera)
        (x0, y0) = to_sheet((p0[0], p0[1]), sheet_tf)
        (x1, y1) = to_sheet((p1[0], p1[1]), sheet_tf)
        if math.hypot(x1 - x0, y1 - y0) < 20.0:
            continue  # axis is edge-on in this view
        extent_mm = hi[axis] - lo[axis]
        if axis == 2:
            below_grade_ft = max(0.0, -lo[2] / 304.8)
            suffix = f"; {below_grade_ft:.2f} FT BELOW GRADE" if below_grade_ft > 0 else "; FROM GRADE"
            label = f"WORLD Z ENVELOPE: {extent_mm / 304.8:.2f} FT{suffix}"
        else:
            label = f"{name}: {extent_mm:.0f} MM ({extent_mm / 304.8:.2f} FT)"
        parts.append(
            f'  <g data-role="dimension" data-tag="sheet:dim-{name}">'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="{LW_DIMENSION}" />'
            f'<text x="{(x0 + x1) / 2:.1f}" y="{(y0 + y1) / 2 - 8:.1f}" text-anchor="middle" '
            f'font-family="monospace" font-size="13" font-weight="bold" fill="{color}">{label}</text></g>'
        )
    return parts


def _draw_finished_roof_plan_dimension(structure: dict, camera: CameraSpec,
                                       sheet_tf: SheetTransform, color: str) -> list[str]:
    """Dimension the widest opposing finished roof corners using the solved roof envelope."""
    ring = structure.get("geometry", {}).get("roof_envelope", {}).get("finished_outer_ring", [])
    if len(ring) < 2:
        return []
    points_ft = [tuple(float(v) for v in point[:3]) for point in ring]
    pair = max(((a, b) for i, a in enumerate(points_ft) for b in points_ft[i + 1:]),
               key=lambda ab: math.hypot(ab[0][0] - ab[1][0], ab[0][1] - ab[1][1]))
    a_ft, b_ft = pair
    widest_ft = math.hypot(a_ft[0] - b_ft[0], a_ft[1] - b_ft[1])
    a_world = tuple(v * 304.8 for v in a_ft)
    b_world = tuple(v * 304.8 for v in b_ft)
    a_px = to_sheet(project_world(a_world, camera)[:2], sheet_tf)
    b_px = to_sheet(project_world(b_world, camera)[:2], sheet_tf)
    dx, dy = b_px[0] - a_px[0], b_px[1] - a_px[1]
    screen_length = math.hypot(dx, dy)
    if screen_length < 1e-6:
        return []
    # Place the parallel dimension beyond the roof polygon, not on top of its framing.
    offset = max(28.0, screen_length / 2 + 12.0)
    nx, ny = -dy / screen_length, dx / screen_length
    if ny > 0 or (abs(ny) < 1e-6 and nx > 0):
        nx, ny = -nx, -ny
    da = (a_px[0] + nx * offset, a_px[1] + ny * offset)
    db = (b_px[0] + nx * offset, b_px[1] + ny * offset)
    inches = round(widest_ft * 12)
    feet = int(widest_ft)
    rem_inches = widest_ft * 12 - feet * 12
    label = f"FINISHED ROOF WIDEST POINT: {inches} IN ({feet}'-{rem_inches:.0f}\")"
    return [
        f'<g data-role="dimension" data-tag="sheet:dim-roof-widest">'
        f'<line x1="{a_px[0]:.1f}" y1="{a_px[1]:.1f}" x2="{da[0]:.1f}" y2="{da[1]:.1f}" stroke="{color}" stroke-width="{LW_DIMENSION}"/> '
        f'<line x1="{b_px[0]:.1f}" y1="{b_px[1]:.1f}" x2="{db[0]:.1f}" y2="{db[1]:.1f}" stroke="{color}" stroke-width="{LW_DIMENSION}"/> '
        f'<line x1="{da[0]:.1f}" y1="{da[1]:.1f}" x2="{db[0]:.1f}" y2="{db[1]:.1f}" stroke="{color}" stroke-width="{LW_DIMENSION}"/> '
        f'<text x="36" y="108" text-anchor="start" '
        f'font-family="monospace" font-size="13" font-weight="bold" fill="{color}">{label}</text></g>'
    ]


def _draw_beam_miter_note(structure: dict, height_px: int, color: str) -> list[str]:
    """Show the solved beam ring end-miter setting as a visible plan fabrication note."""
    angle = structure.get("geometry", {}).get("beam_ring", {}).get("beam_miter_deg")
    if angle is None:
        return []
    return [f'<g data-role="cut-note" data-tag="sheet:beam-miter">'
            f'<text x="24" y="{height_px-38}" fill="{color}" font-family="monospace" '
            f'font-size="12" font-weight="bold">BEAM END MITER: {float(angle):.0f} DEG EACH END</text></g>']


def _feet_inches(value_ft: float) -> str:
    """Format a length to the nearest eighth inch for readable shop callouts."""
    eighths = round(value_ft * 12 * 8)
    whole_inches, remainder = divmod(eighths, 8)
    feet, inches = divmod(whole_inches, 12)
    fraction = {1: "1/8", 2: "1/4", 3: "3/8", 4: "1/2", 5: "5/8", 6: "3/4", 7: "7/8"}.get(remainder, "")
    inch_text = f"{inches}{(' ' + fraction) if fraction else ''}\""
    return f"{feet}'-{inch_text}"


def _resolved_members(structure: dict) -> list[dict]:
    """Return sealed resolved member records, or an empty list for a pre-solver fixture."""
    return structure.get("geometry", {}).get("joints", {}).get("resolved_model", {}).get("members", [])


def _model_roof_face_pitch(structure: dict) -> tuple[float, float] | None:
    """Return rise:12 ratio and angle from upward roof-panel face normals in the solved model."""
    normals = []
    for member in _resolved_members(structure):
        if member.get("role") not in ("roof_deck", "roof_covering"):
            continue
        for face in member.get("faces", []):
            if face.get("color_key") != "top":
                continue
            nx, ny, nz = (float(v) for v in face["normal"])
            if nz > 1e-8:
                normals.append((math.hypot(nx, ny) / nz, math.degrees(math.atan2(math.hypot(nx, ny), nz))))
    if not normals:
        return None
    # Equivalent panels should agree; reject inconsistent solved roof planes rather than pick one.
    if max(x[0] for x in normals) - min(x[0] for x in normals) > 1e-4:
        raise ValueError("Solved roof panels have inconsistent face pitch normals")
    return normals[0]


def _roof_cut_notes(structure: dict) -> list[str]:
    """Create named, rounded roof pitch and saw-setting notes while preserving raw anchors elsewhere."""
    pitch = str(structure.get("roof", {}).get("pitch", ""))
    match = __import__("re").search(r"([0-9]+(?:\.[0-9]+)?)\s*[:/]\s*12", pitch)
    notes = []
    if match:
        radial = float(match.group(1))
        notes.append(f"RADIAL HIP PITCH {radial:.1f}:12 (DESIGN INPUT)")
    face = _model_roof_face_pitch(structure)
    if face is not None:
        ratio, angle = face
        notes.append(f"ROOF FACE PITCH {ratio * 12:.1f}:12 / {angle:.1f} DEG (FROM SOLVED PANEL NORMAL)")
    geo = structure.get("geometry", {})
    cuts = geo.get("compound_cut", {})
    if cuts:
        notes.append(f"HIP SEAT BEVEL {float(cuts.get('bevel_deg', 0.0)):.1f} DEG; HIP MITER {float(cuts.get('miter_deg', 0.0)):.1f} DEG")
    beam_miter = geo.get("beam_ring", {}).get("beam_miter_deg")
    if beam_miter is not None:
        notes.append(f"BEAM END MITER {float(beam_miter):.1f} DEG (EACH END; VERIFY FIT)")
    return notes


def _draw_elevation_dimensions(
    assembly: SolidAssembly, camera: CameraSpec, sheet_tf: SheetTransform,
    structure: dict, color: str,
) -> list[str]:
    """Add a projected grade datum and distinct above-grade post, bearing, and finished-peak heights."""
    from cad_camera import project_world, to_sheet
    geo = structure.get("geometry", {})
    joints = geo.get("joints", {})
    z = joints.get("z_planes", {})
    total = geo.get("total_height", {})
    resolved_top = float(total.get("resolved_max_height_ft", total.get("total_height_ft", 0.0)))
    if resolved_top <= 0:
        resolved_top = assembly.bounds_mm[1][2] / 304.8
    bearing = float(z.get("Z_BEAM_TOP", structure.get("members", {}).get("posts", {}).get("cut_length_ft", 0.0)))
    post_blank = float(structure.get("members", {}).get("posts", {}).get("cut_length_ft", 0.0))
    if not bearing or not post_blank:
        return []

    (lo, hi) = assembly.bounds_mm
    cx_world = (lo[0] + hi[0]) / 2
    cy_world = (lo[1] + hi[1]) / 2
    grade_pts = [to_sheet(project_world((lo[0] - 200, cy_world, 0.0), camera)[:2], sheet_tf),
                 to_sheet(project_world((hi[0] + 200, cy_world, 0.0), camera)[:2], sheet_tf)]
    gp0, gp1 = grade_pts
    parts = [f'<g data-role="datum" data-tag="sheet:datum-grade"><line x1="{gp0[0]:.1f}" y1="{gp0[1]:.1f}" x2="{gp1[0]:.1f}" y2="{gp1[1]:.1f}" stroke="{color}" stroke-width="2"/><text x="36" y="{gp0[1]-10:.1f}" fill="{color}" font-family="monospace" font-size="13" font-weight="bold">FINISHED GRADE ±0\'-0\" DATUM</text></g>']
    base = to_sheet(project_world((cx_world, cy_world, 0.0), camera)[:2], sheet_tf)
    projected_corners = [to_sheet(project_world((x, y, height), camera)[:2], sheet_tf)
                         for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
                         for height in (lo[2], hi[2])]
    left_edge = min(point[0] for point in projected_corners)
    levels = [(post_blank, "POST BLANK", "sheet:dim-post-blank"),
              (bearing, "BEAM BEARING", "sheet:dim-beam-bearing"),
              (resolved_top, "FINISHED PEAK", "sheet:dim-finished-peak")]
    # Place height strings at separate offsets to keep the grade-to-peak dimensions legible.
    for index, (height_ft, label, tag) in enumerate(levels):
        top = to_sheet(project_world((cx_world, cy_world, height_ft * 304.8), camera)[:2], sheet_tf)
        xdim = left_edge - 28 - index * 36
        parts.append(
            f'<g data-role="dimension" data-tag="{tag}"><line x1="{xdim:.1f}" y1="{base[1]:.1f}" x2="{xdim:.1f}" y2="{top[1]:.1f}" stroke="{color}" stroke-width="{LW_DIMENSION}"/>'
            f'<line x1="{xdim-5:.1f}" y1="{base[1]:.1f}" x2="{xdim+5:.1f}" y2="{base[1]:.1f}" stroke="{color}"/><line x1="{xdim-5:.1f}" y1="{top[1]:.1f}" x2="{xdim+5:.1f}" y2="{top[1]:.1f}" stroke="{color}"/>'
            f'<text x="{xdim-9:.1f}" y="{(base[1]+top[1])/2:.1f}" transform="rotate(-90 {xdim-9:.1f} {(base[1]+top[1])/2:.1f})" text-anchor="middle" fill="{color}" font-family="monospace" font-size="12" font-weight="bold">{label} {_feet_inches(height_ft)}</text></g>'
        )
    return parts


# Complete semantic metadata on every element while retaining real member identities.
def semantic_svg(svg: str, sheet_id: str) -> str:
    """Assign annotation identities and inherited member references to every SVG element."""
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root = ET.fromstring(svg, parser=parser)
    def annotate(element: ET.Element, inherited: str) -> None:
        """Walk annotation children without manufacturing geometry member identities."""
        if not isinstance(element.tag, str):
            return
        name = element.tag.split("}")[-1]
        element.set("data-role", element.get("data-role", f"annotation-{name}"))
        tag = element.get("data-tag", inherited)
        element.set("data-tag", tag)
        for child in element:
            annotate(child, tag)
    annotate(root, f"sheet:{sheet_id}")
    serialized = ET.tostring(root, encoding="unicode")
    return "\n".join(line.rstrip() for line in serialized.splitlines())


# Place labels in expanding rings, reserving measured text rectangles and title area.
def _place_label(x: float, y: float, width: float, placed: list,
                 sheet_width: int, sheet_height: int) -> tuple[float, float]:
    """Find the nearest readable label position without overlapping prior labels."""
    for radius in range(0, max(sheet_width, sheet_height), 18):
        angles = (0,) if radius == 0 else range(0, 360, 15)
        for angle in angles:
            px = x + radius * math.cos(math.radians(angle))
            py = y + radius * math.sin(math.radians(angle))
            if not (width/2+16 <= px <= sheet_width-width/2-16 and 24 <= py <= sheet_height-24):
                continue
            if px+width/2 > sheet_width-380 and py+9 > sheet_height-180:
                continue
            if all(abs(px-ox) >= (width+ow)/2+4 or abs(py-oy) >= 18
                   for ox, oy, ow in placed):
                placed.append((px, py, width))
                return px, py
    raise ValueError("Sheet cannot fit non-overlapping member labels; increase sheet dimensions")


def compose_sheet(
    assembly: SolidAssembly,
    camera: CameraSpec,
    sheet_spec: SheetSpec,
    background: Union[HLRProjectionResult, Path],
    structure: dict,
) -> str:
    """
    Composes a complete semantic SVG sheet:
    1. Background (vector paths from HLR or embedded PNG from WebGL)
    2. Midpoint labels near member anchors
    3. Title block and metadata anchors
    """
    w = sheet_spec.width_px
    h = sheet_spec.height_px
    bg_color = "#0a192f" if sheet_spec.is_blueprint else "#ffffff"

    # Compute bounding viewport scale
    (min_b, max_b) = assembly.bounds_mm
    dx = max_b[0] - min_b[0]
    dy = max_b[1] - min_b[1]
    dz = max_b[2] - min_b[2]
    span = max(dx, dy, dz)

    # Reserve margins (leave 360px for title block on right/bottom)
    view_w = w - 100
    view_h = h - 100
    scale = min(view_w, view_h) / (span * 1.5)

    sheet_tf = SheetTransform(
        viewport_x=50.0,
        viewport_y=50.0,
        viewport_w=float(view_w),
        viewport_h=float(view_h),
        center_x=0.0,
        center_y=0.0,
        scale=scale,
    )

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'  <rect width="100%" height="100%" fill="{bg_color}" />',
    ]

    # --- Background ---
    if isinstance(background, Path):
        # Raster presentation PNG
        png_bytes = background.read_bytes()
        b64_data = base64.b64encode(png_bytes).decode("ascii")
        svg_parts.append(
            f'  <image x="0" y="0" width="{w}" height="{h}" href="data:image/png;base64,{b64_data}" data-role="presentation-canvas" />'
        )
    elif isinstance(background, HLRProjectionResult):
        # Vector HLR
        stroke_color = "#00e5ff" if sheet_spec.is_blueprint else "#2b2d42"
        stroke_w = LW_MEMBER_BLUEPRINT if sheet_spec.is_blueprint else LW_MEMBER_DRAWING

        # Gather all visible edges and deduplicate coincident ones
        all_vis_edges = []
        for m_res in background.members.values():
            all_vis_edges.extend(m_res.visible_edges)

        deduped = deduplicate_coincident_edges(all_vis_edges, tol_mm=0.05)

        for edge in deduped:
            path_d = edge.to_svg_path(sheet_tf)
            svg_parts.append(
                f'  <path data-projection="hlr" data-role="{edge.role}" data-id="{edge.member_id}" data-tag="{edge.member_id}" data-visibility="visible" '
                f'd="{path_d}" stroke="{stroke_color}" stroke-width="{stroke_w}" fill="none" stroke-linecap="round" stroke-linejoin="round" />'
            )

    if isinstance(background, Path):
        # The Three.js canvas uses the full viewport for perspective NDC projection.
        # Orthographic projection keeps the same pixels/mm as the viewer frustum.
        sheet_tf = SheetTransform(0, 0, float(w), float(h), 0, 0, scale)
    elevation_sheet = "elevation" in sheet_spec.dwg_name.lower()
    if sheet_spec.show_overall_dimensions and not elevation_sheet:
        svg_parts.extend(_draw_dimensions(assembly, camera, sheet_tf, sheet_spec.is_blueprint))
    plan_sheet = "plan" in sheet_spec.dwg_name.lower()
    if plan_sheet:
        dimension_color = "#00e5ff" if sheet_spec.is_blueprint else "#3d5a80"
        svg_parts.extend(_draw_finished_roof_plan_dimension(structure, camera, sheet_tf, dimension_color))
        svg_parts.extend(_draw_beam_miter_note(structure, h, dimension_color))
    if elevation_sheet:
        elevation_color = "#00e5ff" if sheet_spec.is_blueprint else "#3d5a80"
        svg_parts.extend(_draw_elevation_dimensions(assembly, camera, sheet_tf, structure, elevation_color))
        note_color = "#00e5ff" if sheet_spec.is_blueprint else "#1d3557"
        for index, note in enumerate(_roof_cut_notes(structure)):
            y = h - 205 + index * 18
            svg_parts.append(f'<text data-role="cut-note" data-tag="sheet:roof-cuts" x="24" y="{y}" fill="{note_color}" font-family="monospace" font-size="11" font-weight="bold">{note}</text>')

    # --- Midpoint Labels ---
    label_color = "#00ffff" if sheet_spec.is_blueprint else "#1d3557"
    omitted = []
    if isinstance(background, HLRProjectionResult):
        omitted = [m.member_id for m in assembly.members if m.member_id not in background.members]
    if omitted:
        omitted_text = "FRAMING OMITTED (IDS RETAINED): " + ", ".join(omitted)
        import textwrap
        for index, line in enumerate(textwrap.wrap(omitted_text, 86)):
            svg_parts.append(f'<text data-role="suppression-note" data-tag="sheet:omissions" x="36" y="{38+index*14}" '
                             f'font-size="10" fill="{label_color}">{line}</text>')
    placed_labels: list[tuple[float, float, float]] = []
    for member in assembly.members:
        if not member.anchors:
            continue
        mid_anchor = member.anchors[0]
        # Project 3D anchor to 2D sheet coordinates
        sheet_pt = project_anchor(mid_anchor, camera, sheet_tf)

        label_pt = _place_label(sheet_pt[0], sheet_pt[1], len(member.member_id)*7.2,
                                placed_labels, w, h)
        # Keep the leader origin at the authoritative midpoint even after displacement.
        svg_parts.append(
            f'  <g data-role="{member.role}" data-id="{member.member_id}" data-tag="{member.member_id}" data-label="{member.member_id}" data-member-role="{member.role}">'
            f'    <line data-role="label-leader" data-tag="{member.member_id}" x1="{sheet_pt[0]:.1f}" y1="{sheet_pt[1]:.1f}" '
            f'x2="{label_pt[0]:.1f}" y2="{label_pt[1]:.1f}" stroke="{label_color}" stroke-width="{LW_LEADER}" />'
            f'    <text data-role="label" x="{label_pt[0]:.1f}" y="{label_pt[1]:.1f}" font-family="monospace" font-size="12" '
            f'font-weight="bold" fill="{label_color}" text-anchor="middle" dominant-baseline="central">{member.member_id}</text>'
            f'  </g>'
        )

    # --- Title Block ---
    if sheet_spec.show_title_block:
        svg_parts.append(_draw_title_block(sheet_spec.dwg_name, structure, w, h, sheet_spec.is_blueprint))

    # --- Validator Anchors ---
    svg_parts.append(_draw_validator_anchors(structure))

    svg_parts.append('</svg>')
    return semantic_svg("\n".join(svg_parts), sheet_spec.sheet_id)
