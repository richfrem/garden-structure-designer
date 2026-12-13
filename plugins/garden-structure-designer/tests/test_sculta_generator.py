"""Unit and integration tests for sculta_generator.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from geometry_engine import compute_from_structure  # type: ignore[import]
from sculta_generator import generate_sculta_script, run_sculta

_SEED = {
    "meta": {
        "schema_version": "2.0",
        "lifecycle": "ENGINEERED",
        "source_hash": "abc123",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
    },
    "intent": {"jurisdiction": "BC_SAANICH"},
    "materials": {"primary": "Cedar"},
    "structure": {"type": "pergola", "shape": "hexagon", "sides": 6},
    "layout": {"post_count": 6, "inscribed_radius_ft": 4.875, "post_spacing_ft": 4.875},
    "members": {
        "posts": {
            "nominal_size": "6x6",
            "actual_width_in": 5.5,
            "actual_depth_in": 5.5,
            "cut_length_ft": 8.42,
        },
        "beams": {
            "nominal_size": "6x12",
            "actual_width_in": 6.0,
            "actual_depth_in": 12.0,
            "cut_length_ft": 5.0,
        },
    },
    "roof": {
        "type": "hip",
        "pitch": "5:12",
        "pitch_defaulted": False,
        "primary_rafters": {
            "count": 6,
            "nominal_size": "4x6",
            "actual_width_in": 3.5,
            "actual_depth_in": 5.5,
            "overhang_ft": 1.5,
        },
        "secondary_rafters": {
            "enabled": False,
            "count_per_side": 0,
            "actual_width_in": 3.5,
            "actual_depth_in": 5.5,
        },
    },
    "hub": {
        "type": "polygonal",
        "radius_ft": "auto",
        "radius_min_ft": 0.6,
        "height_ratio_to_rafter": 2.5,
        "clearance_ft": 0.5,
        "face_alignment": "mid_angle",
    },
    "bracing": {
        "enabled": True,
        "layout": "paired_per_post",
        "brace": {
            "nominal_size": "4x4",
            "actual_width_in": 3.5,
            "actual_depth_in": 3.5,
            "count_per_post": 2,
            "constraints": {
                "start_surface": "post_face",
                "end_surface": "beam_soffit",
                "run_ft": 1.5,
            },
        },
    },
    "footings": {
        "type": "sonotube",
        "diameter_in": 12,
        "depth_in": 24,
        "concrete_grade": "20MPa",
    },
    "joinery": {
        "beam_seat_style": "exposed_tenon",
        "rafter_tail": "decorative_scallop",
        "rafter_seat_style": "birds_mouth",
    },
    "invariants": {
        "rafter_count_equals_post_count": True,
        "no_rafter_inside_hub_radius": True,
        "no_zero_length_members": True,
        "member_counts_match_sections": True,
    },
    "presentation": {"view_mode": "presentation", "palette": "cedar_warm"},
    "code": {"_sealed": False},
    "geometry": {"_comment": "DERIVED", "_sealed": False},
    "cad": {
        "_sealed": False,
        "units": "feet",
        "coordinate_system": "right_handed_z_up",
        "precision": 0.001,
    },
}


def _make_solved_structure(tmp_path: Path) -> Path:
    p = tmp_path / "structure.json"
    p.write_text(json.dumps(_SEED), encoding="utf-8")
    compute_from_structure(str(p))
    return p


def test_generate_sculta_script_emits_all_resolved_roles(tmp_path: Path) -> None:
    p = _make_solved_structure(tmp_path)
    data = json.loads(p.read_text(encoding="utf-8"))
    script = generate_sculta_script(data)
    assert 'units("ft")' in script
    for prefix in ("P1 =", "FT1 =", "B1 =", "K1A =", "R1 =", "HUB ="):
        assert prefix in script
    for role in ("post", "footing", "beam", "brace", "rafter", "hub"):
        assert f'group("{role}")' in script


def test_run_sculta_end_to_end_watertight(tmp_path: Path) -> None:
    p = _make_solved_structure(tmp_path)
    out_dir = tmp_path / "sculta-out"
    obs = run_sculta(p, out_dir, export_step=False)
    assert obs["ok"] is True
    assert len(obs["parts"]) == 37
    assert (out_dir / "assembly.glb").stat().st_size > 0
    assert (out_dir / "blueprint.svg").stat().st_size > 0
    assert (out_dir / "preview.png").stat().st_size > 0
