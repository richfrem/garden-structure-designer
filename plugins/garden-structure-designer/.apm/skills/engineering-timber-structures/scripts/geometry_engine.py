#!/usr/bin/env python3
"""
geometry_engine.py
==================

Purpose:
    Stage 1 geometry compiler: solves joint coordinates (z planes, plan layout, beam segments, hub with
    face planes H1..HN, primary and jack rafters, knee braces) from structure.json and compiles the
    resolved model (every member as a prism with axes, vertices, faces and constraint flags). Seals the
    geometry block (geometry._sealed) and sets meta.lifecycle = GEOMETRY_SEALED. Pure Python: 3D solving is
    separate from the Rust DXF export (spec C1: CADCraft never infers structure).

Layer: Execution / Stage 1 Geometry

Key Input Dependencies:
    - context/staging/structure.json (validated by validate_intent.py): layout, members, roof, hub, bracing,
      footings; cad_constraints (created by cad_language_translator.translate_to_constraints when absent)
    - structure_io.py (load/save), path_utils.py

Key Functions:
    compute_from_structure(path) -> dict          main() -> None
    roof_build_up_ft(assembly, rise, apothem) -> float
    append_roof_panels(structure, joints, envelope) -> None
    bind_finished_roof_targets(structure) -> dict | None
    rotate_geometry_tree(data, rotation_deg) -> None; choose_site_rotation(structure) -> float
    compute_joints(structure, cuts, rl, rise, height, hub_r, svg_coords) -> dict
    compile_resolved_model(structure, joints) -> dict
    beam_ring_miter(sides) / rafter_length(...) / total_height(...) / svg_layout(...)
    solve_brace_endpoints_geometric(...) / solve_rafter_endpoints_geometric(...)
    Vector math: vdot vcross vsub vadd vmul vlen vnorm vdist v2_radius vcent
    intersect_three_planes / intersect_line_plane / get_compound_cuts / point_to_plane_distance
    Joint helpers: _ensure_constraints _joints_context _joints_layout _joints_roof_geometry _joints_hub
                   _joints_primary_rafters _joints_jack_rafters _joints_braces
    Resolved-model helpers: _add_prism _add_notched_rafter _resolved_context _add_posts_and_footings _add_beams
                   _add_braces _add_primary_rafters _add_jack_rafters _add_hub _verify_resolution

Review notes (see the review tracker): geometry.compound_cut is a fixed 28.71/9.1 constant (F-25), brace ids are
legacy K<i>A/B (F-18), hub minimum radius 0.75 ft is a hidden default (F-15), compute_from_structure writes the
canonical file directly (F-11).

Usage Examples:
    python3 scripts/geometry_engine.py [structure.json]
"""
from __future__ import annotations
import json
import math
import os
import sys
import hashlib
from datetime import datetime, timezone
from functools import partial
from types import SimpleNamespace
from typing import Any

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from constants import LEGACY_LAYOUT_ROTATION_DEG, FOOTING_STUB_ABOVE_GRADE_FT

V3 = tuple[float, float, float]

def vdot(a: V3, b: V3) -> float:
    """Dot product."""
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
def vcross(a: V3, b: V3) -> V3:
    """Cross product."""
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def vsub(a: V3, b: V3) -> V3:
    """Component-wise a - b."""
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vadd(a: V3, b: V3) -> V3:
    """Component-wise a + b."""
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vmul(a: V3, s: float) -> V3:
    """Scales a vector by s."""
    return (a[0]*s, a[1]*s, a[2]*s)
def vlen(a: V3) -> float:
    """Euclidean length."""
    return math.sqrt(vdot(a, a))
def vnorm(a: V3) -> V3:
    """Unit vector (zero vector for near-zero input)."""
    l = vlen(a); return vmul(a, 1.0/l) if l > 1e-9 else (0.0, 0.0, 0.0)
def vdist(a: V3, b: V3) -> float:
    """Distance between two points."""
    return vlen(vsub(a, b))
def v2_radius(v: V3) -> float:
    """Radius of the XY projection."""
    return math.sqrt(v[0]*v[0] + v[1]*v[1])
def vcent(pts: list[V3]) -> V3:
    """Centroid of a list of points."""
    n = len(pts); return (sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n, sum(p[2] for p in pts)/n)

def intersect_three_planes(p1: V3, n1: V3, p2: V3, n2: V3, p3: V3, n3: V3, eps: float = 1e-9) -> V3:
    """Point where three planes (point + normal each) meet; raises ValueError when they are parallel/degenerate."""
    denom = vdot(n1, vcross(n2, n3))
    if abs(denom) < eps:
        raise ValueError("Planes parallel or degenerate intersection")
    d1 = vdot(p1, n1)
    d2 = vdot(p2, n2)
    d3 = vdot(p3, n3)
    numerator = vadd(vadd(vmul(vcross(n2, n3), d1), vmul(vcross(n3, n1), d2)), vmul(vcross(n1, n2), d3))
    return vmul(numerator, 1.0 / denom)

def intersect_line_plane(p0: V3, d: V3, p_plane: V3, n: V3, eps: float = 1e-8) -> tuple[V3, float]:
    """Intersection of a line (p0 + t*d) with a plane; returns (point, t); raises ValueError when parallel."""
    denom = vdot(d, n)
    if abs(denom) < eps: raise ValueError("Line parallel to plane")
    t = vdot(vsub(p_plane, p0), n) / denom
    return vadd(p0, vmul(d, t)), t

def get_compound_cuts(target_normal: V3, x_axis: V3, y_axis: V3, z_axis: V3) -> tuple[float, float]:
    """Miter and bevel (degrees) of a cut plane normal expressed in a member basis (x, y, z axes)."""
    ln = (vdot(target_normal, x_axis), vdot(target_normal, y_axis), vdot(target_normal, z_axis))
    miter = math.degrees(math.atan2(ln[1], abs(ln[0])))
    bevel = math.degrees(math.acos(vnorm(ln)[2])) - 90.0
    return miter, bevel

def point_to_plane_distance(point: V3, plane_point: V3, plane_normal: V3) -> float:
    """Signed distance from point to plane."""
    nl = vlen(plane_normal)
    norm = vmul(plane_normal, 1.0/nl) if nl > 1e-9 else plane_normal
    return vdot(vsub(point, plane_point), norm)

def _add_prism(resolved: dict, p0: V3, p1: V3, hw: float, hd: float, up_hint: V3, role: str, bid: str, derived_length: float, derived_angle: float, cs: dict):
    """Appends a rectangular prism member (axes, 8 vertices, 6 faces, derived length/angle, constraint flags) to resolved."""
    axis = vsub(p1, p0); u = vnorm(axis)
    ref = up_hint
    if abs(vdot(ref, u)) > 0.999:
        ref = (1.0, 0.0, 0.0) if abs(u[0]) < 0.9 else (0.0, 1.0, 0.0)
    w = vnorm(vcross(ref, u))
    d = vnorm(vcross(w, u))
    pts = [vadd(vadd(p0, vmul(d, -hd)), vmul(w, -hw)), vadd(vadd(p0, vmul(d, -hd)), vmul(w, hw)), vadd(vadd(p0, vmul(d, hd)), vmul(w, hw)), vadd(vadd(p0, vmul(d, hd)), vmul(w, -hw)), vadd(vadd(p1, vmul(d, -hd)), vmul(w, -hw)), vadd(vadd(p1, vmul(d, -hd)), vmul(w, hw)), vadd(vadd(p1, vmul(d, hd)), vmul(w, hw)), vadd(vadd(p1, vmul(d, hd)), vmul(w, -hw))]
    faces = [{"verts": [0, 3, 2, 1], "normal": list(vmul(u, -1)), "color_key": "start"}, {"verts": [4, 5, 6, 7], "normal": list(u), "color_key": "end"}, {"verts": [0, 1, 5, 4], "normal": list(vmul(d, -1)), "color_key": "top"}, {"verts": [3, 7, 6, 2], "normal": list(d), "color_key": "bottom"}, {"verts": [0, 4, 7, 3], "normal": list(vmul(w, -1)), "color_key": "left"}, {"verts": [1, 2, 6, 5], "normal": list(w), "color_key": "right"}]
    resolved["members"].append({
        "id": bid,
        "role": role,
        "p0": list(p0),
        "p1": list(p1),
        "axis_u": list(u),
        "axis_w": list(w),
        "axis_d": list(d),
        "vertices": [list(v) for v in pts],
        "faces": faces,
        "derived_length_ft": round(derived_length, 4),
        "derived_angle_deg": round(derived_angle, 2),
        "constraints_satisfied": cs
    })


def _add_notched_rafter(resolved: dict, p_tail: V3, p_apex: V3, p_seat: V3, hw: float, hd: float, seat_depth_notch: float, up_hint: V3, role: str, bid: str, z_seat: float, derived_length: float, derived_angle: float, cs: dict, backing_drop: float = 0.0):
    """Appends a rafter with a seat notch (two 6-point profiles, 8 faces) to resolved."""
    u = vnorm(vsub(p_apex, p_tail)); w = vnorm(vcross(up_hint, u)); d_perp = vnorm(vcross(w, u)); full_depth = hd * 2.0; cos_pitch = v2_radius(u)
    notch_d = full_depth - seat_depth_notch
    def get_side_pts(lat: float) -> list[V3]:
        """Six profile points of one rafter side at lateral offset lat."""
        lat_v = vmul(w, lat)
        v0 = vadd(p_tail, lat_v)
        v1 = vadd(p_apex, lat_v)
        if abs(u[2]) < 1e-4:
            # Flat pergola: straight timber resting horizontally on top of beam at z_seat (Z_BEAM_TOP)
            v2 = (v1[0], v1[1], z_seat)
            v4 = (p_seat[0] + lat_v[0], p_seat[1] + lat_v[1], z_seat)
            v3 = ((v2[0] + v4[0]) * 0.5, (v2[1] + v4[1]) * 0.5, z_seat)
            v5 = (v0[0], v0[1], z_seat)
            return [v0, v1, v2, v3, v4, v5]
        v2 = (v1[0], v1[1], v1[2] - full_depth / cos_pitch if cos_pitch > 0.1 else v1[2] - full_depth)
        v4 = (p_seat[0] + lat_v[0], p_seat[1] + lat_v[1], z_seat)
        v3 = (p_seat[0] + lat_v[0], p_seat[1] + lat_v[1], v4[2] - notch_d / cos_pitch)
        tail_depth_z = full_depth / cos_pitch if cos_pitch > 0.1 else full_depth
        v5 = (v0[0], v0[1], z_seat if v0[2] > z_seat else v0[2] - tail_depth_z)
        return [v0, v1, v2, v3, v4, v5]
    pts_l = get_side_pts(-hw); pts_r = get_side_pts(hw)
    for profile in (pts_l, pts_r):
        for i in (0, 1):
            profile[i] = (profile[i][0], profile[i][1], profile[i][2] - backing_drop)
    all_pts = pts_l + pts_r
    faces = [{"verts": [0, 6, 7, 1], "normal": list(vmul(d_perp, -1)), "color_key": "top"}, {"verts": [1, 7, 8, 2], "normal": list(u), "color_key": "end"}, {"verts": [2, 8, 9, 3], "normal": list(d_perp), "color_key": "bottom"}, {"verts": [3, 9, 10, 4], "normal": list(vmul(u, -1)), "color_key": "other"}, {"verts": [4, 10, 11, 5], "normal": [0, 0, -1], "color_key": "bottom"}, {"verts": [5, 11, 6, 0], "normal": list(vmul(u, -1)), "color_key": "start"}, {"verts": [0, 1, 2, 3, 4, 5], "normal": list(vmul(w, -1)), "color_key": "left"}, {"verts": [11, 10, 9, 8, 7, 6], "normal": list(w), "color_key": "right"}]
    if backing_drop > 0:
        all_pts.extend([p_tail, p_apex])
        faces[0:2] = [
            {"verts": [0, 12, 13, 1], "normal": list(vnorm(vcross(vsub(p_tail, pts_l[0]), vsub(p_apex, pts_l[0])))), "color_key": "top"},
            {"verts": [12, 6, 7, 13], "normal": list(vnorm(vcross(vsub(pts_r[0], p_tail), vsub(pts_r[1], p_tail)))), "color_key": "top"},
            {"verts": [1, 13, 7, 8, 2], "normal": list(u), "color_key": "end"},
        ]
        faces[6]["verts"] = [5, 11, 6, 12, 0]
    resolved["members"].append({
        "backing_angle_deg": math.degrees(math.atan2(backing_drop, hw)),
        "backing_drop_ft": backing_drop,
        "id": bid,
        "role": role,
        "p0": list(p_tail),
        "p1": list(p_apex),
        "axis_u": list(u),
        "axis_w": list(w),
        "axis_d": list(d_perp),
        "vertices": [list(v) for v in all_pts],
        "faces": faces,
        "derived_length_ft": round(derived_length, 4),
        "derived_angle_deg": round(derived_angle, 2),
        "constraints_satisfied": cs
    })


def _resolved_context(structure: dict, joints: dict) -> SimpleNamespace:
    """Shared inputs for the resolved-model builders: half-sections (ft), z planes, post xy, plane lookup."""
    zp = joints["z_planes"]
    return SimpleNamespace(
        structure=structure, joints=joints, resolved={"constraints_resolved": True, "members": []},
        qty=structure["layout"]["post_count"],
        PHW=structure["members"]["posts"]["actual_width_in"] / 24.0, PHD=structure["members"]["posts"]["actual_depth_in"] / 24.0,
        BHW=structure["members"]["beams"]["actual_width_in"] / 24.0, BHD=structure["members"]["beams"]["actual_depth_in"] / 24.0,
        RHW=structure["roof"]["primary_rafters"]["actual_width_in"] / 24.0, RHD=structure["roof"]["primary_rafters"]["actual_depth_in"] / 24.0,
        KHW=(structure["bracing"]["brace"]["actual_width_in"] if structure.get("bracing", {}).get("enabled") else 0) / 24.0, KHD=(structure["bracing"]["brace"]["actual_depth_in"] if structure.get("bracing", {}).get("enabled") else 0) / 24.0,
        UP=(0.0, 0.0, 1.0),
        planes_map={p["id"]: p for p in structure["cad_constraints"]["reference_planes"]},
        zp=zp, pxy=joints["layout"]["post_xy"], Z_BEAM_TOP=zp["Z_BEAM_TOP"],
        post_h=structure["members"]["posts"]["cut_length_ft"],
        beam_d_ft=structure["members"]["beams"]["actual_depth_in"] / 12.0,
    )


def _add_posts_and_footings(ctx: SimpleNamespace) -> None:
    """Posts and their footings (one of each per post position); footing size and embedment come from structure.footings."""
    structure, PHW, PHD, UP, zp, pxy, post_h = ctx.structure, ctx.PHW, ctx.PHD, ctx.UP, ctx.zp, ctx.pxy, ctx.post_h
    add_prism = partial(_add_prism, ctx.resolved)
    footing_hw = structure["footings"]["diameter_in"] / 24.0
    footing_depth_ft = structure["footings"]["depth_in"] / 12.0
    # Posts
    for i, p in enumerate(pxy):
        post_id = f"P{i+1}"
        p0 = (p[0], p[1], zp.get("Z_POST_BASE", zp["Z_GRADE"]))
        p1 = (p[0], p[1], zp["Z_POST_TOP"])
        cs = {"base_on_footing": True, "top_on_beam": True}
        add_prism(p0, p1, PHW, PHD, UP, "post", post_id, post_h, 90.0, cs)
        add_prism((p[0], p[1], zp["Z_GRADE"] - footing_depth_ft), (p[0], p[1], zp.get("Z_FOOTING_TOP", zp["Z_GRADE"] + FOOTING_STUB_ABOVE_GRADE_FT)), footing_hw, footing_hw, UP, "footing", f"FT{i+1}", footing_depth_ft + zp.get("Z_FOOTING_TOP", FOOTING_STUB_ABOVE_GRADE_FT), 90.0, {})


def _add_mitered_beam(
    resolved: dict,
    p0: V3,
    p1: V3,
    p_prev: V3,
    p_next: V3,
    hw: float,
    hd: float,
    up_hint: V3,
    role: str,
    bid: str,
    derived_length: float,
    derived_angle: float,
    cs: dict,
) -> None:
    """Appends a polygonal perimeter beam with mitered end cuts matching adjacent beams."""
    axis = vsub(p1, p0)
    u = vnorm(axis)
    d = up_hint
    w = vnorm(vcross(d, u))
    p_mid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, 0.0)
    if vdot(p_mid, w) < 0:
        w = vmul(w, -1.0)

    u_prev = vnorm(vsub(p0, p_prev))
    u_next = vnorm(vsub(p_next, p1))

    cos_turn_start = max(-0.999, min(0.999, vdot(u_prev, u)))
    turn_angle_start = math.acos(cos_turn_start)
    tan_miter_start = math.tan(turn_angle_start * 0.5)

    cos_turn_end = max(-0.999, min(0.999, vdot(u, u_next)))
    turn_angle_end = math.acos(cos_turn_end)
    tan_miter_end = math.tan(turn_angle_end * 0.5)

    delta_start = hw * tan_miter_start
    delta_end = hw * tan_miter_end

    v_in_start_bot = vadd(vadd(vadd(p0, vmul(u, delta_start)), vmul(w, -hw)), vmul(d, -hd))
    v_out_start_bot = vadd(vadd(vsub(p0, vmul(u, delta_start)), vmul(w, hw)), vmul(d, -hd))
    v_out_start_top = vadd(vadd(vsub(p0, vmul(u, delta_start)), vmul(w, hw)), vmul(d, hd))
    v_in_start_top = vadd(vadd(vadd(p0, vmul(u, delta_start)), vmul(w, -hw)), vmul(d, hd))

    v_in_end_bot = vadd(vadd(vsub(p1, vmul(u, delta_end)), vmul(w, -hw)), vmul(d, -hd))
    v_out_end_bot = vadd(vadd(vadd(p1, vmul(u, delta_end)), vmul(w, hw)), vmul(d, -hd))
    v_out_end_top = vadd(vadd(vadd(p1, vmul(u, delta_end)), vmul(w, hw)), vmul(d, hd))
    v_in_end_top = vadd(vadd(vsub(p1, vmul(u, delta_end)), vmul(w, -hw)), vmul(d, hd))

    pts = [
        v_in_start_bot,
        v_out_start_bot,
        v_out_start_top,
        v_in_start_top,
        v_in_end_bot,
        v_out_end_bot,
        v_out_end_top,
        v_in_end_top,
    ]
    n_start = vnorm(vsub(u_prev, u))
    n_end = vnorm(vsub(u, u_next))
    faces = [
        {"verts": [0, 3, 2, 1], "normal": list(vmul(n_start, -1)), "color_key": "start"},
        {"verts": [4, 5, 6, 7], "normal": list(n_end), "color_key": "end"},
        {"verts": [3, 7, 6, 2], "normal": list(d), "color_key": "top"},
        {"verts": [0, 1, 5, 4], "normal": list(vmul(d, -1)), "color_key": "bottom"},
        {"verts": [1, 2, 6, 5], "normal": list(w), "color_key": "right"},
        {"verts": [0, 4, 7, 3], "normal": list(vmul(w, -1)), "color_key": "left"},
    ]
    resolved["members"].append({
        "id": bid,
        "role": role,
        "p0": list(p0),
        "p1": list(p1),
        "axis_u": list(u),
        "axis_w": list(w),
        "axis_d": list(d),
        "vertices": [list(v) for v in pts],
        "faces": faces,
        "derived_length_ft": round(derived_length, 4),
        "derived_angle_deg": round(derived_angle, 2),
        "constraints_satisfied": cs,
    })


def _add_beams(ctx: SimpleNamespace) -> None:
    """Beams: perimeter ring from beam_segments or falling back to polygon ring."""
    structure, qty, BHW, BHD, UP, zp, pxy = ctx.structure, ctx.qty, ctx.BHW, ctx.BHD, ctx.UP, ctx.zp, ctx.pxy
    add_prism = partial(_add_prism, ctx.resolved)
    shape = structure.get("layout", {}).get("shape", structure.get("structure", {}).get("shape", "polygon"))
    is_polygon_ring = shape != "rectangle" and qty >= 3
    beam_segments = ctx.joints.get("layout", {}).get("beam_segments")
    if beam_segments:
        for seg in beam_segments:
            bid = seg["id"]
            i0 = seg["i0"]
            i1 = seg["i1"]
            p1 = pxy[i0]
            p2 = pxy[i1]
            p0 = (p1[0], p1[1], zp["Z_BEAM_CENTER"])
            pt_end = (p2[0], p2[1], zp["Z_BEAM_CENTER"])
            beam_len = vdist(p0, pt_end)
            cs = {"start_on_post": True, "end_on_post": True}
            if is_polygon_ring and i1 == (i0 + 1) % qty:
                p_prev = (pxy[(i0 - 1) % qty][0], pxy[(i0 - 1) % qty][1], zp["Z_BEAM_CENTER"])
                p_next = (pxy[(i1 + 1) % qty][0], pxy[(i1 + 1) % qty][1], zp["Z_BEAM_CENTER"])
                _add_mitered_beam(ctx.resolved, p0, pt_end, p_prev, p_next, BHW, BHD, UP, "beam", bid, beam_len, 0.0, cs)
            else:
                add_prism(p0, pt_end, BHW, BHD, UP, "beam", bid, beam_len, 0.0, cs)
    else:
        for i in range(qty):
            beam_id = f"B{i+1}"
            p1 = pxy[i]
            p2 = pxy[(i+1)%qty]
            p0 = (p1[0], p1[1], zp["Z_BEAM_CENTER"])
            pt_end = (p2[0], p2[1], zp["Z_BEAM_CENTER"])
            beam_len = vdist(p0, pt_end)
            cs = {"start_on_post": True, "end_on_post": True}
            if is_polygon_ring:
                p_prev = (pxy[(i - 1) % qty][0], pxy[(i - 1) % qty][1], zp["Z_BEAM_CENTER"])
                p_next = (pxy[(i + 2) % qty][0], pxy[(i + 2) % qty][1], zp["Z_BEAM_CENTER"])
                _add_mitered_beam(ctx.resolved, p0, pt_end, p_prev, p_next, BHW, BHD, UP, "beam", beam_id, beam_len, 0.0, cs)
            else:
                add_prism(p0, pt_end, BHW, BHD, UP, "beam", beam_id, beam_len, 0.0, cs)


def _add_braces(ctx: SimpleNamespace) -> None:
    """Knee braces from the solved brace endpoints, with plane-contact constraint flags."""
    structure, joints, KHW, KHD, UP, planes_map = ctx.structure, ctx.joints, ctx.KHW, ctx.KHD, ctx.UP, ctx.planes_map
    add_prism = partial(_add_prism, ctx.resolved)
    # Braces
    for bj in joints["braces"]["endpoints"]:
        brace_id = bj["id"]
        p0 = tuple(bj["start"])
        p1 = tuple(bj["end"])
        length = vdist(p0, p1)
        angle = math.degrees(math.atan2(abs(p1[2] - p0[2]), math.sqrt((p1[0]-p0[0])**2 + (p1[1]-p0[1])**2)))

        cs = {}
        for mc in structure["cad_constraints"]["member_constraints"]:
            if mc["member_id"] == brace_id:
                 c = mc["constraints"]
                 start_plane = planes_map[c["start_surface"]]
                 end_plane = planes_map[c["end_surface"]]
                 d0 = abs(point_to_plane_distance(p0, tuple(start_plane["point"]), tuple(start_plane["normal"])))
                 d1 = abs(point_to_plane_distance(p1, tuple(end_plane["point"]), tuple(end_plane["normal"])))
                 cs["start_on_post_face"] = d0 < 0.0025
                 cs["end_on_beam_soffit"] = d1 < 0.0025
                 break
        add_prism(p0, p1, KHW, KHD, UP, "brace", brace_id, length, angle, cs)


def _add_primary_rafters(ctx: SimpleNamespace) -> None:
    """Primary (hip) rafters from the solved rafter joints, with roof-plane constraint flags."""
    structure, joints, RHW, RHD, UP, planes_map, Z_BEAM_TOP = ctx.structure, ctx.joints, ctx.RHW, ctx.RHD, ctx.UP, ctx.planes_map, ctx.Z_BEAM_TOP
    add_notched_rafter = partial(_add_notched_rafter, ctx.resolved)
    # Rafters
    for rj in joints["primary_rafters"]:
        rafter_id = rj["id"]
        p_tail = tuple(rj["start"])
        p_apex = tuple(rj["end"])
        p_seat = tuple(rj["seat_point"])
        length = vdist(p_tail, p_apex)
        angle = math.degrees(math.atan2(abs(p_apex[2] - p_tail[2]), math.sqrt((p_apex[0]-p_tail[0])**2 + (p_apex[1]-p_tail[1])**2)))

        cs = {}
        for mc in structure["cad_constraints"]["member_constraints"]:
            if mc["member_id"] == rafter_id:
                c = mc["constraints"]
                plane_id = c["plane_constraint"]["plane_id"]
                roof_plane = planes_map[plane_id]
                d_tail = abs(point_to_plane_distance(p_tail, tuple(roof_plane["point"]), tuple(roof_plane["normal"])))
                d_apex = abs(point_to_plane_distance(p_apex, tuple(roof_plane["point"]), tuple(roof_plane["normal"])))
                d_seat = abs(point_to_plane_distance(p_seat, tuple(roof_plane["point"]), tuple(roof_plane["normal"])))
                if d_tail >= 0.0025 or d_apex >= 0.0025 or d_seat >= 0.0025:
                    print(f"DEBUG {rafter_id}: d_tail={d_tail:.6f}, d_apex={d_apex:.6f}, d_seat={d_seat:.6f}")
                    print(f"  p_tail={p_tail}, p_apex={p_apex}, p_seat={p_seat}")
                    print(f"  plane_pt={roof_plane['point']}, plane_norm={roof_plane['normal']}")
                cs["tail_on_roof_plane"] = d_tail < 0.0025
                cs["hub_on_roof_plane"] = d_apex < 0.0025
                cs["seat_on_roof_plane"] = d_seat < 0.0025
                break
        backing_drop = 0.0
        if "requested_peak_height_ft" in structure.get("intent", {}):
            slope = (joints["z_planes"]["Z_APEX"] - Z_BEAM_TOP) / structure["layout"]["inscribed_radius_ft"]
            backing_drop = slope * RHW * math.tan(math.pi / structure["layout"]["post_count"])
        add_notched_rafter(p_tail, p_apex, p_seat, RHW, RHD, rj["seat_depth_ft"], UP, "rafter", rafter_id, Z_BEAM_TOP, length, angle, cs, backing_drop)


def _add_jack_rafters(ctx: SimpleNamespace) -> None:
    """Jack rafters (only when enabled in the joints)."""
    structure, joints, RHW, RHD, UP, planes_map, Z_BEAM_TOP = ctx.structure, ctx.joints, ctx.RHW, ctx.RHD, ctx.UP, ctx.planes_map, ctx.Z_BEAM_TOP
    add_notched_rafter = partial(_add_notched_rafter, ctx.resolved)
    # Jack Rafters
    if joints["jack_rafters"]["enabled"]:
        for ep in joints["jack_rafters"]["endpoints"]:
            jack_id = ep["id"]
            p_tail = tuple(ep["start"])
            p_end = tuple(ep["end"])
            p_seat = tuple(ep["seat_point"])
            length = vdist(p_tail, p_end)
            angle = math.degrees(math.atan2(abs(ep["end"][2] - ep["start"][2]), math.sqrt((ep["end"][0]-ep["start"][0])**2 + (ep["end"][1]-ep["start"][1])**2)))

            cs = {}
            for mc in structure["cad_constraints"]["member_constraints"]:
                if mc["member_id"] == jack_id:
                    c = mc["constraints"]
                    plane_id = c["plane_constraint"]["plane_id"]
                    roof_plane = planes_map[plane_id]
                    d_tail = abs(point_to_plane_distance(p_tail, tuple(roof_plane["point"]), tuple(roof_plane["normal"])))
                    d_end = abs(point_to_plane_distance(p_end, tuple(roof_plane["point"]), tuple(roof_plane["normal"])))
                    d_seat = abs(point_to_plane_distance(p_seat, tuple(roof_plane["point"]), tuple(roof_plane["normal"])))
                    if d_tail >= 0.0025 or d_end >= 0.0025 or d_seat >= 0.0025:
                        print(f"DEBUG {jack_id}: d_tail={d_tail:.6f}, d_end={d_end:.6f}, d_seat={d_seat:.6f}")
                        print(f"  p_tail={p_tail}, p_end={p_end}, p_seat={p_seat}")
                        print(f"  plane_pt={roof_plane['point']}, plane_norm={roof_plane['normal']}")
                    cs["tail_on_roof_plane"] = d_tail < 0.0025
                    cs["end_on_roof_plane"] = d_end < 0.0025
                    cs["seat_on_roof_plane"] = d_seat < 0.0025
                    break
            add_notched_rafter(p_tail, p_end, p_seat, RHW, RHD, joints["primary_rafters"][0]["seat_depth_ft"], UP, "rafter", jack_id, Z_BEAM_TOP, length, angle, cs)


def _add_hub(ctx: SimpleNamespace) -> None:
    structure, joints, resolved, qty, zp, beam_d_ft = ctx.structure, ctx.joints, ctx.resolved, ctx.qty, ctx.zp, ctx.beam_d_ft
    has_hub = structure.get("hub", {}).get("type") not in ("none", "", None)
    if has_hub:
        hj = joints["hub"]
        hr = hj["radius_ft"]
        hh = hj["height_ft"]
        az = zp["Z_APEX"]
        if abs(zp["Z_APEX"] - zp["Z_BEAM_TOP"]) < 0.05 or "0:12" in structure.get("roof", {}).get("pitch", ""):
            hz_b = zp["Z_BEAM_TOP"]
            hz_t = zp["Z_BEAM_TOP"] + min(hh, structure["roof"]["primary_rafters"]["actual_depth_in"] / 12.0)
        else:
            hz_t = hj.get("top_z_ft", az + hh/2.0)
            hz_b = hj.get("bottom_z_ft", az - hh/2.0)
        r_c = hr / math.cos(math.pi/qty)
        t_ring = [(r_c*math.cos(2*math.pi*(i-0.5)/qty), r_c*math.sin(2*math.pi*(i-0.5)/qty), hz_t) for i in range(qty)]
        b_ring = [(r_c*math.cos(2*math.pi*(i-0.5)/qty), r_c*math.sin(2*math.pi*(i-0.5)/qty), hz_b) for i in range(qty)]
        h_faces = [{"verts": list(range(qty)), "normal": [0,0,1], "color_key": "top"}, {"verts": list(reversed(range(qty, 2*qty))), "normal": [0,0,-1], "color_key": "bottom"}]
        for i in range(qty): j = (i+1)%qty; fn = (math.cos(2*math.pi*i/qty), math.sin(2*math.pi*i/qty), 0.0); h_faces.append({"verts": [qty+i, qty+j, j, i], "normal": list(fn), "color_key": "left"})

        hub_len = hz_t - hz_b
        cs = {"height_lte_beam_depth_x1.2": hub_len <= beam_d_ft * 1.2 + 0.001}
        resolved["members"].append({
            "id": "HUB",
            "role": "hub",
            "p0": [0.0, 0.0, hz_b],
            "p1": [0.0, 0.0, hz_t],
            "axis_u": [0.0, 0.0, 1.0],
            "axis_w": [1.0, 0.0, 0.0],
            "axis_d": [0.0, 1.0, 0.0],
            "vertices": [list(v) for v in t_ring+b_ring],
            "faces": h_faces,
            "derived_length_ft": round(hub_len, 4),
            "derived_angle_deg": 90.0,
            "constraints_satisfied": cs
        })


def _verify_resolution(resolved: dict) -> None:
    """Full-resolution guarantee: every member has finite endpoints and every constraint is satisfied."""
    # Phase 3 — Full Resolution Guarantee
    for m in resolved["members"]:
        print(f"MEMBER {m['id']}: {m.get('constraints_satisfied')}")
    for m in resolved["members"]:
        if "p0" not in m or "p1" not in m or m["p0"] is None or m["p1"] is None:
            raise ValueError(f"Member {m['id']} is missing endpoints p0 or p1")
        if any(not math.isfinite(x) for x in m["p0"] + m["p1"]):
            raise ValueError(f"Member {m['id']} has non-finite endpoints")
        # Ensure all constraints are indeed satisfied
        for constraint, satisfied in m.get("constraints_satisfied", {}).items():
            if not satisfied:
                raise ValueError(f"Member {m['id']} failed constraint: {constraint}")


def compile_resolved_model(structure: dict, joints: dict) -> dict:
    """Builds the resolved model (every member as a prism with axes, vertices, faces and constraint flags)."""
    ctx = _resolved_context(structure, joints)
    _add_posts_and_footings(ctx)
    _add_beams(ctx)
    _add_braces(ctx)
    _add_primary_rafters(ctx)
    _add_jack_rafters(ctx)
    _add_hub(ctx)
    _verify_resolution(ctx.resolved)
    return ctx.resolved


def solve_brace_endpoints_geometric(px: float, py: float, ux: float, uy: float, phw: float, z_soffit: float, run: float) -> tuple[V3, V3]:
    """Lower and upper endpoints of a knee brace: starts at the post face, ends at the beam soffit."""
    p0 = (px + ux * phw, py + uy * phw, z_soffit - run)
    p1 = (px + ux * (phw + run), py + uy * (phw + run), z_soffit)
    return p0, p1

def solve_rafter_endpoints_geometric(i: int, qty: int, Z_APEX: float, Z_BEAM_TOP: float, v_shift: float, r_ft: float, hub_r: float, oh_ft: float) -> tuple[V3, V3, V3]:
    """Tail, hub and seat points of hip rafter i from the two adjoining roof planes (tail overhangs by oh_ft)."""
    theta_i = 2.0 * math.pi * i / qty
    theta_next = 2.0 * math.pi * (i + 1) / qty
    theta_prev = 2.0 * math.pi * (i - 1) / qty

    p_apex = (0.0, 0.0, Z_APEX + v_shift)
    p_a = (r_ft * math.cos(theta_i), r_ft * math.sin(theta_i), Z_BEAM_TOP + v_shift)
    p_b = (r_ft * math.cos(theta_next), r_ft * math.sin(theta_next), Z_BEAM_TOP + v_shift)
    p_prev = (r_ft * math.cos(theta_prev), r_ft * math.sin(theta_prev), Z_BEAM_TOP + v_shift)

    n1 = vnorm(vcross(vsub(p_b, p_a), vsub(p_apex, p_a)))
    n2 = vnorm(vcross(vsub(p_a, p_prev), vsub(p_apex, p_prev)))

    dir_rafter = vcross(n1, n2)
    if dir_rafter[2] > 0:
        dir_rafter = vmul(dir_rafter, -1.0)
    if vlen(dir_rafter) < 1e-6:
        dir_rafter = (math.cos(theta_i), math.sin(theta_i), 0.0)
    u_dir = vnorm(dir_rafter)

    p_hub_plane = (hub_r * math.cos(theta_i), hub_r * math.sin(theta_i), Z_APEX)
    n_hub_plane = (math.cos(theta_i), math.sin(theta_i), 0.0)

    if abs(u_dir[2]) < 1e-6:
        p_hub = (hub_r * math.cos(theta_i), hub_r * math.sin(theta_i), Z_APEX + v_shift)
        p_seat_top = (r_ft * math.cos(theta_i), r_ft * math.sin(theta_i), Z_BEAM_TOP + v_shift)
    else:
        p_beam_top_plane = (0.0, 0.0, Z_BEAM_TOP + v_shift)
        n_beam_top_plane = (0.0, 0.0, 1.0)
        p_hub, _ = intersect_line_plane(p_apex, u_dir, p_hub_plane, n_hub_plane)
        p_seat_top, _ = intersect_line_plane(p_apex, u_dir, p_beam_top_plane, n_beam_top_plane)

    u_xy_len = v2_radius(u_dir)
    p_tail = vadd(p_seat_top, vmul(u_dir, oh_ft / u_xy_len))
    return p_tail, p_hub, p_seat_top

def _ensure_constraints(structure: dict) -> None:
    """Runs the CAD constraint translation when structure.json has no cad_constraints yet (geometry seal preserved)."""
    if "cad_constraints" not in structure:
        from cad_language_translator import translate_to_constraints
        geom_sec = structure["geometry"] if "geometry" in structure else {}
        was_sealed = geom_sec["_sealed"] if "_sealed" in geom_sec else False
        if was_sealed:
            structure["geometry"]["_sealed"] = False
        translate_to_constraints(structure, apply_rotation=False)
        if was_sealed:
            structure["geometry"]["_sealed"] = True


def _joints_context(structure: dict, rise: dict, hub_r: float) -> SimpleNamespace:
    """Inputs shared by the joint solvers: counts, section depths, z planes and the joints dict seeded with units/z_planes."""
    qty = structure["layout"]["post_count"]; r_ft = structure["layout"]["inscribed_radius_ft"]
    post_h = structure["members"]["posts"]["cut_length_ft"]; beam_d_in = structure["members"]["beams"]["actual_depth_in"]; beam_d_ft = beam_d_in / 12.0; roof_r = rise["rise_ft"]
    rafter_d_in = structure["roof"]["primary_rafters"]["actual_depth_in"]; rafter_w_in = structure["roof"]["primary_rafters"]["actual_width_in"]; rafter_d_ft = rafter_d_in / 12.0
    Z_GRADE = 0.0; target = structure.get("intent", {}).get("requested_roof_base_height_ft"); post_base = (structure["footings"]["top_above_paving_in"] + structure["footings"]["post_standoff_in"])/12 if target is not None else 0.0; Z_POST_TOP = post_h + post_base if target is not None else post_h - beam_d_ft; Z_BEAM_TOP = target if target is not None else post_h; Z_APEX = Z_BEAM_TOP + roof_r; Z_BEAM_CENTER = Z_POST_TOP + beam_d_ft / 2.0
    joints = {"units": "feet", "coordinate_system": "right_handed_z_up", "tolerance_ft": 0.0052, "z_planes": {"Z_GRADE": Z_GRADE, "Z_POST_TOP": round(Z_POST_TOP, 6), "Z_BEAM_TOP": round(Z_BEAM_TOP, 6), "Z_BEAM_CENTER": round(Z_BEAM_CENTER, 6), "Z_APEX": round(Z_APEX, 6), "Z_BEAM_SOFFIT": round(Z_POST_TOP, 6)}}
    if "requested_peak_height_ft" in structure.get("intent", {}):
        joints["z_planes"].update({"Z_POST_BASE": post_base, "Z_FOOTING_TOP": structure["footings"]["top_above_paving_in"]/12, "Z_POST_TOP": Z_POST_TOP, "Z_BEAM_TOP": Z_BEAM_TOP, "Z_BEAM_CENTER": Z_BEAM_CENTER, "Z_APEX": Z_APEX, "Z_BEAM_SOFFIT": Z_POST_TOP})
    return SimpleNamespace(
        structure=structure, hub_r=hub_r, rise=rise, qty=qty, r_ft=r_ft, post_h=post_h, beam_d_in=beam_d_in, beam_d_ft=beam_d_ft,
        roof_r=roof_r, rafter_d_in=rafter_d_in, rafter_w_in=rafter_w_in, rafter_d_ft=rafter_d_ft, Z_GRADE=Z_GRADE,
        Z_POST_TOP=Z_POST_TOP, Z_BEAM_TOP=Z_BEAM_TOP, Z_APEX=Z_APEX, Z_BEAM_CENTER=Z_BEAM_CENTER, joints=joints,
    )


def _joints_layout(c: SimpleNamespace) -> None:
    """Plan layout: shape, post xy (polygon / 4- or 6-post rectangle) and the closed beam segment list."""
    structure, qty, r_ft, joints = c.structure, c.qty, c.r_ft, c.joints
    shape = structure.get("layout", {}).get("shape", structure.get("structure", {}).get("shape", "polygon"))
    if shape == "rectangle" and qty == 6:
        len_ft = float(structure["layout"].get("length_ft") or (r_ft * 2.0))
        wid_ft = float(structure["layout"].get("width_ft") or (r_ft * 1.333))
        hx, hy = len_ft / 2.0, wid_ft / 2.0
        post_xy = [
            [round(hx, 4), round(-hy, 4)],
            [round(hx, 4), round(hy, 4)],
            [0.0, round(hy, 4)],
            [round(-hx, 4), round(hy, 4)],
            [round(-hx, 4), round(-hy, 4)],
            [0.0, round(-hy, 4)]
        ]
    elif shape == "rectangle" and qty == 4:
        len_ft = float(structure["layout"].get("length_ft") or (r_ft * 2.0))
        wid_ft = float(structure["layout"].get("width_ft") or (r_ft * 1.333))
        hx, hy = len_ft / 2.0, wid_ft / 2.0
        post_xy = [
            [round(hx, 4), round(-hy, 4)],
            [round(hx, 4), round(hy, 4)],
            [round(-hx, 4), round(hy, 4)],
            [round(-hx, 4), round(-hy, 4)]
        ]
    else:
        post_xy = [[round(r_ft * math.cos(2*math.pi*i/qty), 4), round(r_ft * math.sin(2*math.pi*i/qty), 4)] for i in range(qty)]
    joints["layout"] = {"post_count": qty, "post_radius_ft": r_ft, "post_xy": post_xy, "beam_segments": [{"id": f"B{i+1}", "i0": i, "i1": (i+1) % qty} for i in range(qty)]}
    c.shape = shape
    c.post_xy = post_xy


def _joints_roof_geometry(c: SimpleNamespace) -> None:
    """Seat notch, apothem, common roof slope and the vertical shift shared by all rafters."""
    hub_r, qty, r_ft, roof_r, rafter_d_ft = c.hub_r, c.qty, c.r_ft, c.roof_r, c.rafter_d_ft
    seat_depth_notch = rafter_d_ft / 3.0; remaining_meat = rafter_d_ft - seat_depth_notch
    apothem = r_ft * math.cos(math.pi/qty); common_slope = roof_r / (apothem - hub_r * math.cos(math.pi/qty)) if abs(apothem - hub_r * math.cos(math.pi/qty)) > 1e-4 else 0.0
    v_shift_common = remaining_meat * math.cos(math.atan(common_slope))
    c.seat_depth_notch = seat_depth_notch
    c.remaining_meat = remaining_meat
    c.apothem = apothem
    c.common_slope = common_slope
    c.v_shift_common = v_shift_common


def _joints_hub(c: SimpleNamespace) -> None:
    """Hub joint: type, radius, height and one face plane (H1..HN) per side."""
    structure, hub_r, qty, beam_d_ft, Z_APEX, joints = c.structure, c.hub_r, c.qty, c.beam_d_ft, c.Z_APEX, c.joints
    hub_type = structure.get("hub", {}).get("type")
    has_hub = hub_type not in ("none", "", None)
    if has_hub:
        joints["hub"] = {
            "type": hub_type,
            "radius_ft": round(hub_r, 4),
            "height_ft": round(beam_d_ft * 1.2, 3),
            **({"top_z_ft": c.Z_APEX + c.v_shift_common - (c.roof_r / c.r_ft) * hub_r / math.cos(math.pi/qty)**2, "bottom_z_ft": c.Z_APEX + c.v_shift_common - (c.roof_r / c.r_ft) * hub_r / math.cos(math.pi/qty)**2 - beam_d_ft*1.2} if "requested_peak_height_ft" in structure.get("intent", {}) else {}),
            "face_planes": {
                "planes": [{"id": f"H{i+1}", "point": (hub_r*math.cos(2*math.pi*i/qty), hub_r*math.sin(2*math.pi*i/qty), Z_APEX), "normal": (math.cos(2*math.pi*i/qty), math.sin(2*math.pi*i/qty), 0.0)} for i in range(qty)]
            }
        }
    else:
        joints["hub"] = {
            "type": "none",
            "radius_ft": 0.0,
            "height_ft": 0.0,
            "face_planes": {"planes": []}
        }


def _joints_primary_rafters(c: SimpleNamespace) -> None:
    """Primary rafter joints (polygon hips or the parallel rectangle rafters) plus the compatibility mirror."""
    structure, hub_r, qty, r_ft, Z_BEAM_TOP, Z_APEX, joints, shape, remaining_meat, v_shift_common = c.structure, c.hub_r, c.qty, c.r_ft, c.Z_BEAM_TOP, c.Z_APEX, c.joints, c.shape, c.remaining_meat, c.v_shift_common
    rafters = []; oh_ft = structure["roof"]["primary_rafters"]["overhang_ft"]
    if shape == "rectangle":
        # Parallel cross-rafters spanning width (Y-axis from -hy-oh to +hy+oh) across length (X-axis)
        len_ft = float(structure["layout"].get("length_ft") or (r_ft * 2.0))
        wid_ft = float(structure["layout"].get("width_ft") or (r_ft * 1.333))
        hx = len_ft / 2.0
        hy = wid_ft / 2.0
        r_count = structure["roof"]["primary_rafters"]["count"]
        # Space rafters evenly along length
        step_x = (2.0 * hx) / max(1, (r_count - 1)) if r_count > 1 else 0.0
        for i in range(r_count):
            rx = -hx + i * step_x
            p_tail = [rx, -hy - oh_ft, Z_BEAM_TOP + v_shift_common]
            p_end = [rx, hy + oh_ft, Z_BEAM_TOP + v_shift_common]
            p_seat = [rx, -hy, Z_BEAM_TOP + v_shift_common]
            rafters.append({
                "id": f"R{i+1}",
                "start": [round(x, 10 if "requested_peak_height_ft" in structure.get("intent", {}) else 4) for x in p_tail],
                "end": [round(x, 10 if "requested_peak_height_ft" in structure.get("intent", {}) else 4) for x in p_end],
                "seat_point": [round(x, 10 if "requested_peak_height_ft" in structure.get("intent", {}) else 4) for x in p_seat],
                "seat_depth_ft": round(remaining_meat, 4)
            })
    else:
        for i in range(qty):
            p_tail, p_hub, p_seat_top = solve_rafter_endpoints_geometric(
                i, qty, Z_APEX, Z_BEAM_TOP, v_shift_common, r_ft, hub_r * math.cos(math.pi / qty), oh_ft
            )
            rafters.append({"id": f"R{i+1}", "start": [round(x, 10 if "requested_peak_height_ft" in structure.get("intent", {}) else 4) for x in p_tail], "end": [round(x, 10 if "requested_peak_height_ft" in structure.get("intent", {}) else 4) for x in p_hub], "seat_point": [round(x, 10 if "requested_peak_height_ft" in structure.get("intent", {}) else 4) for x in p_seat_top], "seat_depth_ft": round(remaining_meat, 4)})

    joints["primary_rafters"] = rafters
    joints["rafters"] = {
        "hub_termination_points": {
            "points": [r["end"] for r in rafters]
        },
        "primary_rafters": rafters
    }
    c.rafters = rafters
    c.oh_ft = oh_ft


def _joints_jack_rafters(c: SimpleNamespace) -> None:
    """Jack rafter joints (empty unless roof.secondary_rafters.enabled)."""
    structure, qty, roof_r, rafter_w_in, Z_BEAM_TOP, Z_APEX, joints, post_xy, apothem, v_shift_common, oh_ft = c.structure, c.qty, c.roof_r, c.rafter_w_in, c.Z_BEAM_TOP, c.Z_APEX, c.joints, c.post_xy, c.apothem, c.v_shift_common, c.oh_ft
    roof_sec = structure["roof"]
    jack_spec = roof_sec["secondary_rafters"] if "secondary_rafters" in roof_sec else {}
    jack_endpoints = []
    jack_enabled = jack_spec["enabled"] if "enabled" in jack_spec else False
    if jack_enabled:
        jack_count = jack_spec["count_per_side"] if "count_per_side" in jack_spec else 2
        for i in range(qty):
            p1_xy = post_xy[i]; p2_xy = post_xy[(i+1)%qty]; dx = p2_xy[0]-p1_xy[0]; dy = p2_xy[1]-p1_xy[1]; blen = math.sqrt(dx*dx + dy*dy); ux, uy = dx/blen, dy/blen; in_x, in_y = -uy, ux; spacing = blen / (jack_count + 1)
            for j_idx in range(jack_count):
                dist = (j_idx + 1) * spacing
                p_seat_xy = (p1_xy[0] + ux*dist, p1_xy[1] + uy*dist)
                p_seat_top = (p_seat_xy[0], p_seat_xy[1], Z_BEAM_TOP + v_shift_common)
                dir_jack = (in_x, in_y, roof_r / apothem)
                f = (j_idx + 1.0) / (jack_count + 1.0)
                hip_idx = i if f < 0.5 else (i+1)%qty
                suffix = 'a' if f < 0.5 else 'b'
                h_p0 = (post_xy[hip_idx][0], post_xy[hip_idx][1], Z_BEAM_TOP)
                h_dir = vnorm(vsub((0.0, 0.0, Z_APEX + v_shift_common), (h_p0[0], h_p0[1], Z_BEAM_TOP + v_shift_common)))
                h_perp_raw = (-h_dir[1], h_dir[0], 0.0)
                h_perp = vmul(h_perp_raw, 1.0 if vdot(vsub(p_seat_top, h_p0), h_perp_raw) >= 0.0 else -1.0)
                p_side = vadd((post_xy[hip_idx][0], post_xy[hip_idx][1], Z_BEAM_TOP), vmul(h_perp, rafter_w_in/24.0))
                p_end, _ = intersect_line_plane(p_seat_top, dir_jack, p_side, h_perp)
                p_tail = vadd(p_seat_top, vmul(dir_jack, -oh_ft / v2_radius(dir_jack)))
                jack_endpoints.append({
                    "id": f"J{i+1}{suffix}",
                    "start": [round(x, 4) for x in p_tail],
                    "end": [round(x, 4) for x in p_end],
                    "seat_point": [round(x, 4) for x in p_seat_top],
                    "mate_id": f"R{hip_idx+1}"
                })
    joints["jack_rafters"] = {"enabled": jack_enabled, "endpoints": jack_endpoints}


def _joints_braces(c: SimpleNamespace) -> None:
    """Knee brace joints, two per post when bracing is enabled (legacy K<i>A/B ids)."""
    structure, qty, Z_POST_TOP, joints, post_xy = c.structure, c.qty, c.Z_POST_TOP, c.joints, c.post_xy
    bs = structure["bracing"] if "bracing" in structure else {}
    bp = []
    bs_enabled = bs["enabled"] if "enabled" in bs else False
    if bs_enabled:
        phw = (structure["members"]["posts"]["actual_width_in"] / 24.0); run_t = bs["brace"]["constraints"]["run_ft"]
        for i in range(qty):
            p1 = post_xy[i]; p2 = post_xy[(i+1)%qty]; dx = p2[0]-p1[0]; dy = p2[1]-p1[1]; bl = math.sqrt(dx*dx + dy*dy); ux, uy = dx/bl, dy/bl; run = min(run_t, bl * 0.3)
            p0_A, p1_A = solve_brace_endpoints_geometric(p1[0], p1[1], ux, uy, phw, Z_POST_TOP, run)
            bp.append({"id": f"K{i+1}A", "start": [round(x, 4) for x in p0_A], "end": [round(x, 4) for x in p1_A]})
            p0_B, p1_B = solve_brace_endpoints_geometric(p2[0], p2[1], -ux, -uy, phw, Z_POST_TOP, run)
            bp.append({"id": f"K{i+1}B", "start": [round(x, 4) for x in p0_B], "end": [round(x, 4) for x in p1_B]})
    joints["braces"] = {"enabled": bs_enabled, "endpoints": bp}


def compute_joints(structure, cuts, rl, rise, height, hub_r, svg_coords):
    """Solves all joint coordinates (z planes, layout, hub, rafters, jacks, braces) and the resolved model."""
    _ensure_constraints(structure)
    c = _joints_context(structure, rise, hub_r)
    _joints_layout(c)
    _joints_roof_geometry(c)
    _joints_hub(c)
    _joints_primary_rafters(c)
    _joints_jack_rafters(c)
    _joints_braces(c)
    c.joints["beam_ring"] = beam_ring_miter(c.qty)
    c.joints["resolved_model"] = compile_resolved_model(structure, c.joints)
    return c.joints


def beam_ring_miter(sides: int) -> dict[str, float]:
    """Beam miter and interior angle (degrees) of the regular N-gon beam ring."""
    ia = (sides - 2) * 180.0 / sides; return {"beam_miter_deg": round((180.0 - ia) / 2.0, 2), "interior_angle_deg": round(ia, 2)}
def rafter_length(run: float, rise_n: float, run_n: float, oh: float) -> dict[str, float]:
    """Structural and overhang-inclusive rafter lengths (ft) for a run and N:12 pitch."""
    sf = math.sqrt(1 + (rise_n/run_n)**2); return {"structural_length_ft": round(run*sf, 3), "total_with_overhang_ft": round((run+oh)*sf, 3)}
def total_height(post: float, beam_in: float, run: float, rise_n: float, run_n: float) -> dict[str, float]:
    """Post, beam, roof rise and total height (ft)."""
    tr = run*(rise_n/run_n); th = post + (beam_in/12.0) + tr; return {"post_ft": post, "beam_depth_ft": round(beam_in/12.0, 3), "roof_rise_ft": round(tr, 3), "total_height_ft": round(th, 3)}
def svg_layout(th: float, span: float, sides: int) -> dict[str, Any]:
    """Canvas size, grade line and scale (px per ft) for the SVG sheets."""
    sc = 42.0; ch = math.ceil(th*sc); h = max(1200, ch+200); g = h-120; d = span*2 if sides > 4 else span; cw = math.ceil(d*sc)+200; w = max(1600, cw+200)
    return {"viewBox": f"0 0 {w} {h}", "width_px": w, "height_px": h, "grade_y": g, "scale_px_per_ft": sc}

# Apply one rigid yaw to every solved geometric component and reference vector.
def rotate_geometry_tree(data: dict, rotation_deg: float) -> None:
    """Rotate all named coordinate/vector fields once, retaining shared identities."""
    angle = math.radians(rotation_deg)
    c, sn = math.cos(angle), math.sin(angle)
    single = {"p0", "p1", "start", "end", "seat_point", "point", "normal", "axis_u", "axis_w", "axis_d"}
    multiple = {"vertices", "points", "post_xy", "finished_outer_ring", "deck_bottom_outer_ring"}
    visited = set()

    def coordinate(value: list[float] | tuple[float, ...]) -> list[float]:
        """Yaw a two-/three-dimensional coordinate about the assembly origin."""
        return [c*value[0]-sn*value[1], sn*value[0]+c*value[1], *value[2:]]

    def visit(node: Any) -> None:
        """Visit shared dictionaries only once; replace coordinates atomically."""
        if not isinstance(node, (dict, list)) or id(node) in visited:
            return
        visited.add(id(node))
        if isinstance(node, list):
            for value in node:
                visit(value)
            return
        for key, value in list(node.items()):
            if key in single and isinstance(value, (list, tuple)) and len(value) in (2,3) and all(isinstance(v, (int,float)) for v in value):
                node[key] = coordinate(value)
            elif key in multiple and isinstance(value, (list, tuple)):
                node[key] = [coordinate(v) for v in value]
            else:
                visit(value)
    visit(data)


# Select a regular-polygon rotation using declared diagram boundaries/counts.
def choose_site_rotation(structure: dict) -> float:
    """Find a whole-assembly orientation with the required patio/bed post split.

    Diagram +X runs right from the left fence and +Y down from the top fence.
    These boundaries are reference lines pending field survey, not certified
    property/paving coordinates. No number of posts or sector angle is fixed.
    """
    layout, site = structure["layout"], structure.get("intent", {}).get("site", {})
    if "planned_posts_through_main_patio" not in site:
        return float(layout.get("rotation_deg", LEGACY_LAYOUT_ROTATION_DEG))
    qty, radius = layout["post_count"], layout["inscribed_radius_ft"]*12
    cx = site["left_fence_to_nearest_paving_in"] + site["circle_outer_diameter_in"]/2
    cy = site["top_fence_to_nearest_paving_in"] + site["circle_outer_diameter_in"]/2
    ex, ey = site["original_sketch_left_fence_to_main_patio_edge_in"], site["original_sketch_top_fence_to_main_patio_edge_in"]
    wanted = site["planned_posts_through_main_patio"]
    if wanted + site["planned_posts_off_paving"] != qty:
        raise ValueError("Site post split does not match declared post count")
    period = 2*math.pi/qty
    candidates = [0.0, period/2]
    limits = [0.0, period]
    for i in range(qty):
        for offset, is_x in ((ex-cx, True), (ey-cy, False)):
            ratio = offset/radius
            if abs(ratio) <= 1:
                a = math.acos(ratio) if is_x else math.asin(ratio)
                crossings = (a, -a) if is_x else (a, math.pi-a)
                limits.extend((crossing-i*period)%period for crossing in crossings)
    limits = sorted(set(limits))
    candidates.extend((a+b)/2 for a,b in zip(limits, limits[1:]))
    if "rotation_deg" in layout:
        candidates = [math.radians(layout["rotation_deg"])]
    for angle in candidates:
        count = sum(cx+radius*math.cos(i*period+angle) >= ex and cy+radius*math.sin(i*period+angle) >= ey for i in range(qty))
        if count == wanted:
            layout["rotation_deg"] = math.degrees(angle)
            return layout["rotation_deg"]
    raise ValueError("No requested regular-polygon orientation matches the diagram post split")


# Convert explicit layer thicknesses to vertical offsets at the solved face slope.
def roof_build_up_ft(assembly: dict, rise: float, apothem: float) -> float:
    """Return vertical build-up; reject missing/nonfinite layer dimensions."""
    if assembly.get("build_up_direction") == "roof_normal":
        keys = ("deck_thickness_in", "covering_thickness_in", "ventilation_layer_thickness_in", "underlayment_thickness_in")
        values = [assembly.get(k) for k in keys]
        if any(not isinstance(v, (float, int)) or not math.isfinite(v) or v < 0 for v in values) or not all(values[i] > 0 for i in (0, 1)):
            raise ValueError("Roof normal build-up requires explicit positive deck/covering and nonnegative vent/underlay thickness")
        return sum(values) / 12 * math.sqrt(1 + (rise / apothem)**2)
    value = assembly.get("vertical_build_up_in")
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError("Finished roof build-up must be explicitly specified and positive")
    return value / 12


# Ancillary roof components share the frame revision and member identity.
def append_roof_panels(structure: dict, joints: dict, envelope: dict) -> None:
    """Append six-facet closed deck/covering prisms with exact normal thickness.

    The covering envelope includes the explicitly declared vent and underlay
    layers. Panels are assembly envelopes; board/shingle procurement needs the
    fabrication panel schedule and selected installation details.
    """
    assembly = structure["roof"]["assembly"]
    if assembly.get("build_up_direction") != "roof_normal":
        return
    ring = envelope["deck_bottom_outer_ring"]
    apex = [0.0, 0.0, envelope["deck_bottom_peak_z_ft"]]
    panels = []
    for i, a in enumerate(ring):
        b = ring[(i+1)%len(ring)]
        normal = vnorm(vcross(vsub(b, a), vsub(apex, a)))
        deck_height = assembly["deck_thickness_in"] / 12 / normal[2]
        layer_heights = [("Deck", "roof_deck", 0.0, deck_height), ("Roof", "roof_covering", deck_height, envelope["vertical_build_up_ft"]-deck_height)]
        for prefix, role, base_offset, height in layer_heights:
            vertices = [[v[0], v[1], v[2]+base_offset] for v in (a,b,apex)]
            vertices.extend([[v[0],v[1],v[2]+height] for v in vertices[:3]])
            faces = [{"verts": [2,1,0], "normal": list(vmul(normal,-1)), "color_key": "bottom"}, {"verts": [3,4,5], "normal": list(normal), "color_key": "top"}]
            for j in range(3):
                k = (j+1)%3
                face_normal = vnorm(vcross(vsub(vertices[k], vertices[j]), (0.0,0.0,height)))
                faces.append({"verts": [j,k,k+3,j+3], "normal": list(face_normal), "color_key": "side"})
            panel = {"id": f"{prefix}{i+1}", "role": role, "vertices": vertices, "faces": faces, "p0": vertices[0], "p1": vertices[2], "axis_u": list(vnorm(vsub(vertices[2],vertices[0]))), "axis_w": list(vnorm(vsub(vertices[1],vertices[0]))), "axis_d": list(normal), "derived_length_ft": vdist(vertices[0],vertices[2]), "derived_angle_deg": math.degrees(math.acos(normal[2])), "normal_thickness_ft": height*normal[2], "constraints_satisfied": {"finished_envelope_bound": True}, "assembly_envelope_only": True}
            panels.append(panel)
    joints["roof_panels"] = panels
    joints["resolved_model"]["members"].extend(panels)


# Solve finished-roof targets before compiling any planes or member solids.
def bind_finished_roof_targets(structure: dict) -> dict | None:
    """Bind explicit roof dimensions without assigning silent roofing thickness.

    Layer thicknesses are normal to each roof face. Their vertical offsets
    depend on the solved slope; outer panel edges remain on the exact finished
    polygon boundary. Legacy explicit vertical build-up remains supported.
    """
    intent = structure.get("intent", {})
    keys = ("requested_roof_diameter_in", "requested_roof_base_height_ft", "requested_peak_height_ft")
    if not any(key in intent for key in keys):
        return None
    if not all(key in intent for key in keys):
        raise ValueError("Finished roof targets require diameter, bearing and peak")
    assembly = structure["roof"].get("assembly", {})
    build_up = roof_build_up_ft(assembly, 0, 1) * 12
    radius = float(intent[keys[0]]) / 24.0
    bearing = float(intent[keys[1]])
    peak = float(intent[keys[2]])
    count = structure["layout"]["post_count"]
    post_radius = float(structure["layout"]["inscribed_radius_ft"])
    hub_radius = float(structure["hub"]["radius_min_ft"])
    if not all(math.isfinite(v) for v in (radius, bearing, peak, post_radius, hub_radius)):
        raise ValueError("Finished roof targets must be finite")
    if peak <= bearing + build_up / 12 or radius <= post_radius or post_radius <= hub_radius:
        raise ValueError("Finished roof targets conflict with bearing/post/hub bounds")
    rafter = structure["roof"]["primary_rafters"]
    rafter_radius = radius - rafter["actual_width_in"] / 24 * math.tan(math.pi / count)
    overhang = rafter_radius - post_radius
    if overhang <= 0:
        raise ValueError("Rafter cross-section does not fit finished roof envelope")
    depth = rafter["actual_depth_in"] / 12
    meat = depth * 2 / 3
    apothem_run = (post_radius - hub_radius) * math.cos(math.pi / count)
    roof_plane_peak = peak - build_up / 12
    # Existing birdsmouth geometry defines the top-edge vertical seat shift.
    low, high = 0.0, peak - bearing
    if bearing + meat >= roof_plane_peak:
        raise ValueError("Roof build-up and rafter depth leave no roof rise")
    while low < high:
        rise = (low + high) / 2
        if rise == low or rise == high:
            break
        shift = meat / math.sqrt(1 + (rise / apothem_run) ** 2)
        vertical = roof_build_up_ft(assembly, rise, post_radius * math.cos(math.pi/count))
        if bearing + rise + shift + vertical < peak:
            low = rise
        else:
            high = rise
    rise = (low + high) / 2
    shift = meat / math.sqrt(1 + (rise / apothem_run) ** 2)
    vertical = roof_build_up_ft(assembly, rise, post_radius * math.cos(math.pi/count))
    roof_plane_peak = peak - vertical
    footing = structure["footings"]
    if any(not isinstance(footing.get(k), (float,int)) or not math.isfinite(footing[k]) or footing[k] < 0 for k in ("top_above_paving_in", "post_standoff_in")):
        raise ValueError("Target geometry requires explicit nonnegative pier top and post standoff")
    post_base = (footing["top_above_paving_in"] + footing["post_standoff_in"]) / 12
    structure["members"]["posts"]["cut_length_ft"] = bearing - structure["members"]["beams"]["actual_depth_in"] / 12 - post_base
    rafter["overhang_ft"] = overhang
    structure["roof"]["pitch"] = f"{rise / post_radius * 12:.12g}:12"
    ring = [[radius * math.cos(2 * math.pi * i / count), radius * math.sin(2 * math.pi * i / count), roof_plane_peak - rise / post_radius * radius] for i in range(count)]
    boundary = [{"id": f"E{i+1}", "point": [(ring[i][0] + ring[(i+1)%count][0])/2, (ring[i][1] + ring[(i+1)%count][1])/2, 0], "normal": [math.cos(2*math.pi*(i+0.5)/count), math.sin(2*math.pi*(i+0.5)/count), 0]} for i in range(count)]
    return {"finished_peak_z_ft": peak, "bearing_z_ft": bearing, "deck_bottom_peak_z_ft": roof_plane_peak, "vertical_build_up_ft": vertical, "finished_outer_ring": [[p[0], p[1], p[2]+vertical] for p in ring], "deck_bottom_outer_ring": ring, "boundary_planes": boundary, "rise_ft": rise, "seat_shift_ft": shift, "maximum_diameter_in": radius*24, "construction_status": "GEOMETRY_ONLY_ENGINEERING_UNVERIFIED"}


def compute_from_structure(path: str):
    """Loads structure.json, solves and seals the geometry block, and saves it (direct write; see F-11). Exits 1 on a rafter/post count mismatch."""
    from structure_io import load_structure, save_structure, assert_not_sealed
    s = load_structure(path); assert_not_sealed(s, "geometry"); rotation = choose_site_rotation(s); envelope = bind_finished_roof_targets(s); qty = s["layout"]["post_count"]; span = s["layout"]["inscribed_radius_ft"]; pr, rr = [float(x) for x in s["roof"]["pitch"].split(":")]; oh = s["roof"]["primary_rafters"]["overhang_ft"]; beam_in = s["members"]["beams"]["actual_depth_in"]; post_ft = s["members"]["posts"]["cut_length_ft"]

    # Invariant checks
    rafter_count = s["roof"]["primary_rafters"]["count"]
    family = s.get("meta", {}).get("topology_family")
    shape = s.get("layout", {}).get("shape", s.get("structure", {}).get("shape", "polygon"))
    if family != "OrthogonalGridTopology" and shape != "rectangle":
        if rafter_count != qty:
            s["geometry"] = {"_sealed": False, "warnings": [f"INVARIANT_VIOLATION: rafter count {rafter_count} != post count {qty}"]}
            save_structure(s, path)
            sys.exit(1)

    # Refresh unrotated constraints after target roof binding so rotation is applied once below
    from cad_language_translator import translate_to_constraints
    s.pop("cad_constraints", None)
    translate_to_constraints(s, apply_rotation=False)

    pitch_rad = math.atan2(pr, rr) if rr > 0 else 0.0
    if qty >= 3 and pr > 0:
        half_ang = math.pi / qty
        cuts = {
            "miter_deg": round(math.degrees(math.atan(math.cos(pitch_rad) * math.tan(half_ang))), 2),
            "bevel_deg": round(math.degrees(math.asin(min(1.0, math.sin(pitch_rad) * math.sin(half_ang)))), 2),
        }
    else:
        cuts = {"miter_deg": 0.0, "bevel_deg": 0.0}
    rl = rafter_length(span, pr, rr, oh); rise = {"rise_ft": envelope["rise_ft"] if envelope else round(span*(pr/rr), 3)}; height = total_height(post_ft, beam_in, span, pr, rr); hr = s["hub"]["radius_min_ft"] if envelope else max(s["hub"]["radius_min_ft"], 0.75) if s.get("hub", {}).get("type") not in ("none", "", None) else 0.0; lay = svg_layout(height["total_height_ft"], span, qty); sc = lay["scale_px_per_ft"]; g = lay["grade_y"]; svg = {**lay, "post_top_y": round(g-post_ft*sc), "beam_top_y": round(g-(post_ft+beam_in/12.0)*sc), "hub_apex_y": round(g-height["total_height_ft"]*sc)}; s["geometry"] = {"_sealed": True, "compound_cut": cuts, "beam_ring": beam_ring_miter(qty), "rafter": rl, "roof_rise": rise, "total_height": height, "hub_radius_ft": round(hr, 4), "svg_coordinates": svg, "joints": compute_joints(s, cuts, rl, rise, height, hr, svg)}
    if envelope:
        s["geometry"]["roof_envelope"] = envelope
        append_roof_panels(s, s["geometry"]["joints"], envelope)
        proto = next(m for m in s["geometry"]["joints"]["resolved_model"]["members"] if m["role"] == "rafter")
        normal = s["geometry"]["joints"]["hub"]["face_planes"]["planes"][0]["normal"]
        miter, bevel = get_compound_cuts(tuple(normal), tuple(proto["axis_u"]), tuple(proto["axis_w"]), tuple(proto["axis_d"]))
        s["geometry"]["compound_cut"] = {"miter_deg": miter, "bevel_deg": bevel, "cut_plane": "H1", "member_id": proto["id"]}
        vertices = [v for m in s["geometry"]["joints"]["resolved_model"]["members"] for v in m["vertices"]]
        layout = svg_layout(envelope["finished_peak_z_ft"], envelope["maximum_diameter_in"]/24, qty)
        scale, grade = layout["scale_px_per_ft"], layout["grade_y"]
        s["geometry"]["svg_coordinates"] = {**layout, "post_top_y": round(grade-s["geometry"]["joints"]["z_planes"]["Z_POST_TOP"]*scale), "beam_top_y": round(grade-envelope["bearing_z_ft"]*scale), "hub_apex_y": round(grade-envelope["finished_peak_z_ft"]*scale)}
        s["geometry"]["total_height"] = {"post_ft": post_ft, "beam_depth_ft": beam_in/12, "roof_rise_ft": envelope["finished_peak_z_ft"]-envelope["bearing_z_ft"], "total_height_ft": envelope["finished_peak_z_ft"], "timber_max_height_ft": max(v[2] for m in s["geometry"]["joints"]["resolved_model"]["members"] if m["role"] not in ("roof_deck", "roof_covering") for v in m["vertices"]), "resolved_max_height_ft": max(v[2] for v in vertices)}
    rotate_geometry_tree(s["geometry"], rotation)
    rotate_geometry_tree(s["cad_constraints"], rotation)
    site = s.get("intent", {}).get("site", {})
    if "planned_posts_through_main_patio" in site:
        cx = site["left_fence_to_nearest_paving_in"] + site["circle_outer_diameter_in"]/2
        cy = site["top_fence_to_nearest_paving_in"] + site["circle_outer_diameter_in"]/2
        records = [{"member_id": f"P{i+1}", "diagram_xy_in": [cx+x*12,cy+y*12], "zone": "main_patio" if cx+x*12 >= site["original_sketch_left_fence_to_main_patio_edge_in"] and cy+y*12 >= site["original_sketch_top_fence_to_main_patio_edge_in"] else "bed"} for i,(x,y) in enumerate(s["geometry"]["joints"]["layout"]["post_xy"])]
        s["geometry"]["site_placement"] = {"boundary_status": "DIAGRAM_REFERENCE_PENDING_FIELD_SURVEY", "rotation_deg": rotation, "circle_center_diagram_in": [cx,cy], "posts": records}
    from revision_identity import compute_revision_hash, stamp_revision
    s["meta"]["lifecycle"] = "GEOMETRY_SEALED"
    if s["meta"].get("revision_id"):
        s["meta"]["revision_hash"] = compute_revision_hash(s)
    else:
        stamp_revision(s)
    save_structure(s, path); return s

def main():
    """CLI: compute geometry for a structure.json that has a meta block."""
    sys.path.append(str(os.path.dirname(os.path.abspath(__file__))))
    from path_utils import staging_dir
    path = sys.argv[1] if len(sys.argv) > 1 else str(staging_dir() / "structure.json")
    with open(path) as f: d = json.load(f)
    if "meta" in d: compute_from_structure(path)

if __name__ == "__main__": main()

