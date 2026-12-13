"""Tests for deterministic geometry-locked photorealistic prompt draft generation."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from test_geometry_engine import STRUCTURE_SEED  # type: ignore[import]
from render_prompt_builder import build_prompt_draft, write_prompt_draft  # type: ignore[import]
from strict_access import MissingInputError  # type: ignore[import]


def _sealed_hex_gazebo() -> dict:
    s = copy.deepcopy(STRUCTURE_SEED)
    s["meta"]["topology_family"] = "RadialHubTopology"
    s["meta"]["project_name"] = "10ft-yellow-cedar-hex-gazebo"
    s["meta"]["lifecycle"] = "GEOMETRY_SEALED"
    s["materials"] = {"primary": "Yellow Cedar", "secondary": "Yellow Cedar"}
    s["structure"] = {"type": "gazebo", "shape": "hexagon", "sides": 6}
    s["layout"].update({"shape": "regular_polygon", "post_count": 6, "inscribed_radius_ft": 4.5833, "post_spacing_ft": 4.5833})
    s["roof"]["covering"] = "cedar_shingles"
    s["roof"]["pitch"] = "6.37:12"
    s["hub"]["type"] = "hexagonal_prism"
    s["geometry"]["_sealed"] = True
    return s


def _sealed_rect_pergola() -> dict:
    s = copy.deepcopy(STRUCTURE_SEED)
    s["meta"]["topology_family"] = "OrthogonalGridTopology"
    s["meta"]["project_name"] = "16x10-douglas-fir-pergola"
    s["meta"]["lifecycle"] = "GEOMETRY_SEALED"
    s["materials"] = {"primary": "Douglas Fir", "secondary": "Douglas Fir"}
    s["structure"] = {"type": "pergola", "shape": "rectangle", "sides": 4}
    s["layout"].update({"shape": "rectangle", "length_ft": 16.0, "width_ft": 10.0, "post_count": 6, "grid": {"rows": 2, "cols": 3}})
    s["roof"]["type"] = "flat_open_trellis"
    s["roof"]["pitch"] = "0:12"
    s["roof"]["covering"] = "none"
    s["roof"]["primary_rafters"]["count"] = 7
    s["roof"]["primary_rafters"]["overhang_ft"] = 1.0
    s["hub"] = {"type": "none", "radius_ft": 0.0, "radius_min_ft": 0.0}
    s["geometry"]["_sealed"] = True
    return s


def test_hex_gazebo_prompt_locks_geometry_and_roof_covering():
    draft = build_prompt_draft(_sealed_hex_gazebo())
    assert "TOTAL POSTS = 6" in draft
    assert "Yellow Cedar" in draft
    assert "hexagonal_prism" in draft
    assert "cedar_shingles" in draft
    assert "TOTAL KNEE BRACES = 12" in draft
    assert "SECONDARY RAFTERS = NONE" in draft
    assert "NOT an octagon" in draft
    assert "Visual concept only — construction geometry is governed by validated JSON/SVG artifacts." in draft
    assert "SCENE / CAMERA / LIGHTING REFINEMENT SLOTS" in draft


def test_rect_pergola_prompt_locks_open_trellis_grid_and_no_hub():
    draft = build_prompt_draft(_sealed_rect_pergola())
    assert "OrthogonalGridTopology" in draft
    assert "16.0 ft x 10.0 ft" in draft
    assert "2 rows x 3 cols" in draft
    assert "PRIMARY RAFTERS = 7" in draft
    assert "NO central hub" in draft
    assert "OPEN TRELLIS — NO ROOFING PANELS" in draft
    assert "Douglas Fir" in draft


def test_unsealed_structure_fails_closed():
    s = _sealed_hex_gazebo()
    s["geometry"]["_sealed"] = False
    with pytest.raises(ValueError, match="unsealed"):
        build_prompt_draft(s)


def test_missing_species_fails_closed():
    s = _sealed_hex_gazebo()
    del s["materials"]["primary"]
    with pytest.raises(MissingInputError, match="materials.primary"):
        build_prompt_draft(s)


def test_write_prompt_draft_creates_file(tmp_path):
    s_path = tmp_path / "structure.json"
    out_path = tmp_path / "render-prompt.draft.txt"
    s_path.write_text(json.dumps(_sealed_rect_pergola()), encoding="utf-8")
    written = write_prompt_draft(s_path, out_path)
    assert written == out_path and out_path.is_file()
    assert "16.0 ft x 10.0 ft" in out_path.read_text(encoding="utf-8")
