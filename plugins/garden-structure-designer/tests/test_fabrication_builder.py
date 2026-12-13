"""fabrication_builder: pure translator of the resolved model into cut-list.json, fail-closed and revision-bound."""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import fabrication_builder as fb  # type: ignore[import]  # noqa: E402
from strict_access import MissingInputError  # type: ignore[import]  # noqa: E402


def _member(mid, role, p0, p1):
    """Create a complete rectangular solid fixture with explicit member axes."""
    delta = [b-a for a,b in zip(p0,p1)]
    length = math.sqrt(sum(v*v for v in delta))
    u = [v/length for v in delta]
    w = [-u[1],u[0],0] if abs(u[2]) < .99 else [1,0,0]
    wn = math.sqrt(sum(v*v for v in w))
    w = [v/wn for v in w]
    d = [u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
    vertices = [[p[i]+a*w[i]*.25+b*d[i]*.25 for i in range(3)]
                for p in (p0,p1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return {"id":mid,"role":role,"p0":p0,"p1":p1,"axis_u":u,"axis_w":w,"axis_d":d,
            "vertices":vertices,"faces":[{"normal":[-v for v in u]}, {"normal":u}]}


STRUCTURE = {
    "meta": {"source_hash": "src", "revision_id": "rev-1", "revision_hash": "hash-1"},
    "geometry": {
        "compound_cut": {"miter_deg": 28.71, "bevel_deg": 9.1},
        "beam_ring": {"beam_miter_deg": 30.0},
        "joints": {"resolved_model": {"constraints_resolved": True, "members": [
            _member("P1", "post", [0, 0, 0], [0, 0, 8]),
            _member("B1", "beam", [0, 0, 8], [6, 0, 8]),
            _member("R1", "rafter", [6, 0, 8], [0, 0, 10]),
            _member("Brace1a", "brace", [0, 0, 6], [1, 0, 8]),
        ]}},
    },
}


def test_cut_list_is_revision_bound_and_role_mapped():
    out = fb.build_cut_list(STRUCTURE)
    assert out["revision_id"] == "rev-1" and out["revision_hash"] == "hash-1"
    assert out["source_hash"] == "src"
    roles = {m["id"]: m["role"] for m in out["members"]}
    assert roles == {"P1": "post", "B1": "beam", "R1": "rafter_primary", "Brace1a": "brace"}


def test_angles_come_from_structure_not_defaults():
    out = fb.build_cut_list(STRUCTURE)
    rafter = next(m for m in out["members"] if m["id"] == "R1")
    assert rafter["cuts"][1]["angles"] == {"miter_deg": 28.71, "bevel_deg": 9.1}
    beam = next(m for m in out["members"] if m["id"] == "B1")
    assert beam["cuts"][0]["angles"]["miter_deg"] == 30.0


@pytest.mark.parametrize(
    "mutate,needle",
    [
        (lambda s: s["geometry"].pop("compound_cut"), "geometry.compound_cut"),
        (lambda s: s["geometry"]["beam_ring"].pop("beam_miter_deg"), "geometry.beam_ring.beam_miter_deg"),
        (lambda s: s["meta"].pop("revision_id"), "meta.revision_id"),
        (lambda s: s["meta"].pop("source_hash"), "meta.source_hash"),
    ],
)
def test_missing_inputs_fail_closed(mutate, needle):
    structure = copy.deepcopy(STRUCTURE)
    mutate(structure)
    with pytest.raises(MissingInputError, match=needle.replace(".", r"\.")):
        fb.build_cut_list(structure)


def test_unresolved_model_is_reported_not_silent(tmp_path, monkeypatch, capsys):
    structure = copy.deepcopy(STRUCTURE)
    structure["geometry"]["joints"]["resolved_model"]["constraints_resolved"] = False
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(structure))
    monkeypatch.setattr(sys, "argv", ["fabrication_builder.py", str(path)])
    monkeypatch.setattr(fb, "outputs_dir", lambda: tmp_path / "outputs")
    with pytest.raises(SystemExit) as exit_info:
        fb.main()
    assert exit_info.value.code == 1
    assert "resolved" in capsys.readouterr().err


def test_main_writes_cut_list(tmp_path, monkeypatch):
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(STRUCTURE))
    monkeypatch.setattr(sys, "argv", ["fabrication_builder.py", str(path)])
    monkeypatch.setattr(fb, "outputs_dir", lambda: tmp_path / "outputs")
    fb.main()
    written = json.loads((tmp_path / "outputs" / "fabrication" / "cut-list.json").read_text())
    assert written["revision_id"] == "rev-1"


def test_stock_uses_long_point_vertices_not_axis_length():
    """A mitered blank must contain both extended ends, not merely its centre axis."""
    structure = copy.deepcopy(STRUCTURE)
    beam = structure['geometry']['joints']['resolved_model']['members'][1]
    beam['vertices'] = [[-0.4, -0.3, 7.7], [0.4, 0.3, 7.7],
                        [5.6, -0.3, 7.7], [6.4, 0.3, 7.7],
                        [-0.4, -0.3, 8.3], [0.4, 0.3, 8.3],
                        [5.6, -0.3, 8.3], [6.4, 0.3, 8.3]]
    out = fb.build_cut_list(structure)
    stock = next(m['stock'] for m in out['members'] if m['id'] == 'B1')
    assert stock['cut_length_ft'] == pytest.approx(6.8)
    assert stock['axis_length_ft'] == pytest.approx(6)
    assert stock['blank_width_in'] == pytest.approx(7.2)


def test_roof_faces_have_area_board_rows_and_are_not_timber_orders():
    """Assembly envelope triangles translate into site-cut boards and covering area."""
    structure = copy.deepcopy(STRUCTURE)
    structure['roof'] = {'assembly': {'deck_board_width_in': 6}}
    face = _member('Deck1', 'roof_deck', [0,0,0], [0,4,3])
    face['vertices'] = [[-3,0,0], [3,0,0], [0,4,3], [-3,0,.2],[3,0,.2],[0,4,3.2]]
    face['faces'] = [{'verts':[2,1,0], 'normal':[0,.6,-.8]},
                     {'verts':[3,4,5], 'normal':[0,-.6,.8]}]
    face['normal_thickness_ft'] = .16
    structure['geometry']['joints']['resolved_model']['members'].append(face)
    result = fb.build_cut_list(structure)
    deck = next(m for m in result['members'] if m['id'] == 'Deck1')
    assert deck['stock']['procurement_type'] == 'site_assembled_deck_boards'
    assert deck['roof_face']['area_sqft'] == pytest.approx(15)
    rows = deck['roof_face']['board_rows']
    assert len(rows) == 10
    assert rows[0]['blank_length_ft'] == pytest.approx(6)
    assert rows[-1]['blank_length_ft'] == pytest.approx(.6)
    assert rows[0]['coverage_width_in'] == 6


def test_brace_joint_cuts_do_not_claim_unsolved_zero_angles():
    """Brace connection housings need engineering; a zero-angle default is misleading."""
    result = fb.build_cut_list(STRUCTURE)
    brace = next(m for m in result['members'] if m['id'] == 'Brace1a')
    assert brace['cuts'][0]['angles'] is None
    assert brace['cuts'][0]['type'] == 'joint_template_required'
