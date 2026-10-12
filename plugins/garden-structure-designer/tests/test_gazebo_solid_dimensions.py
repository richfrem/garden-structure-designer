"""Verify that CAD solids preserve declared hub and concrete-pier dimensions.

Dependencies: build123d, the CAD backend, and centralized unit conversion.
Run: python3 -m pytest tests/test_gazebo_solid_dimensions.py
Tests: declared hub height, explicit hub bounds, and Sonotube cylinder volume.
"""
from __future__ import annotations

import math
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
pytest.importorskip("build123d")
from cad_backend_build123d import build_hub_solid, build_member_solid, build_solid_assembly
from constants import MM_PER_FOOT


def test_hub_height_is_not_doubled_by_symmetric_extrusion() -> None:
    """The declared height is the full prism height, not a half-height."""
    hub = build_hub_solid({"radius_ft": 0.75, "height_ft": 0.5}, 10, 6, MM_PER_FOOT)
    assert hub.bounding_box().size.Z == pytest.approx(0.5 * MM_PER_FOOT)


def test_explicit_hub_vertical_bounds_override_apex_centering() -> None:
    """A crown below the roof must remain at the solved vertical coordinates."""
    spec = {"radius_ft": 0.75, "height_ft": 0.5, "bottom_z_ft": 9.75, "top_z_ft": 10.25}
    hub = build_hub_solid(spec, 11.5, 6, MM_PER_FOOT)
    bounds = hub.bounding_box()
    assert bounds.min.Z == pytest.approx(9.75 * MM_PER_FOOT)
    assert bounds.max.Z == pytest.approx(10.25 * MM_PER_FOOT)


def test_sonotube_solid_uses_footing_diameter_and_is_circular() -> None:
    """Footings must not inherit the timber cross section or become square blocks."""
    member = {"id": "FT1", "role": "footing", "p0": [1, 2, -3],
              "p1": [1, 2, 0.25], "axis_u": [0, 0, 1], "axis_d": [1, 0, 0]}
    structure = {"footings": {"type": "sonotube", "diameter_in": 16, "depth_in": 36},
                 "members": {"posts": {"actual_width_in": 8, "actual_depth_in": 8}}}
    solid = build_member_solid(member, structure, MM_PER_FOOT)
    radius_mm = (16 / 24) * MM_PER_FOOT
    expected_volume = math.pi * radius_mm ** 2 * 3.25 * MM_PER_FOOT
    assert solid.volume == pytest.approx(expected_volume, rel=1e-6)
    assert solid.bounding_box().size.X == pytest.approx(2 * radius_mm)


def test_hub_uses_resolved_rotated_polygon() -> None:
    """A turned layout must not silently rebuild an unrotated crown block."""
    source = Path(__file__).parent / "fixtures/rendering/hex_10ft_yellow_cedar.structure.json"
    structure = json.loads(source.read_text())
    hub = next(m for m in structure["geometry"]["joints"]["resolved_model"]["members"] if m["id"] == "HUB")
    theta = math.pi / 6
    for v in hub["vertices"]:
        v[0], v[1] = v[0] * math.cos(theta) - v[1] * math.sin(theta), v[0] * math.sin(theta) + v[1] * math.cos(theta)
    for face in hub["faces"]:
        v = face["normal"]
        v[0], v[1] = v[0] * math.cos(theta) - v[1] * math.sin(theta), v[0] * math.sin(theta) + v[1] * math.cos(theta)
    structure["geometry"]["joints"]["resolved_model"]["members"] = [hub]
    solid = build_solid_assembly(structure).members[0]
    assert solid.bounds_mm[1][0] == pytest.approx(max(v[0] for v in hub["vertices"]) * MM_PER_FOOT, abs=0.01)
    assert solid.bounds_mm[1][1] == pytest.approx(max(v[1] for v in hub["vertices"]) * MM_PER_FOOT, abs=0.01)
