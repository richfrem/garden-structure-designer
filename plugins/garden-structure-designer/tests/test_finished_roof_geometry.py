"""Finished-roof constraint regressions; input fixture is accepted conversational intent.

Dependencies: geometry_engine, canonical INTENT fixture, pytest.
Run: python3 -m pytest tests/test_finished_roof_geometry.py
Functions: gazebo_intent, test_finished_roof_constraints, test_missing_roof_build_up_fails,
    test_compound_cut_tracks_solved_rafter, test_hip_edges_do_not_penetrate_deck,
    test_post_cut_matches_solid_length, test_normal_roof_layers_and_backed_hips,
    test_post_and_pier_standoff.
"""
import copy
import json
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from geometry_engine import compute_from_structure


# Load intent, never a previously generated geometry model.
@pytest.fixture
def gazebo_intent():
    """Return full dimension intent with explicitly specified roof build-up."""
    data = json.loads((Path(__file__).parent / "fixtures/finished-roof-intent.json").read_text())
    data.pop("geometry", None)
    data.pop("cad_constraints", None)
    data["roof"]["assembly"] = {"vertical_build_up_in": 1.5}
    data["footings"].update({"top_above_paving_in": 3.0, "post_standoff_in": 1.0})
    return data


# Final outside envelope must bind inputs, not a rounded cached height.
@pytest.mark.parametrize("peak", [11.5, 12.0])
def test_finished_roof_constraints(tmp_path, gazebo_intent, peak):
    """Solve requested bearing/peak/diameter with actual frame inside the roof."""
    data = copy.deepcopy(gazebo_intent)
    data["intent"]["requested_peak_height_ft"] = peak
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(data))
    solved = compute_from_structure(str(path))
    geo = solved["geometry"]
    envelope = geo["roof_envelope"]
    assert geo["joints"]["z_planes"]["Z_BEAM_TOP"] == pytest.approx(8.5)
    assert geo["total_height"]["total_height_ft"] == pytest.approx(peak, abs=1e-6)
    assert envelope["finished_peak_z_ft"] == pytest.approx(peak, abs=1e-6)
    ring = envelope["finished_outer_ring"]
    assert max(math.dist(a[:2], b[:2]) for a in ring for b in ring) == pytest.approx(10, abs=1e-6)
    members = geo["joints"]["resolved_model"]["members"]
    assert max(v[2] for m in members for v in m["vertices"]) <= peak
    for m in members:
        if m["role"] in ("post", "beam"):
            assert solved["members"][m["role"] + "s"]["actual_width_in"] == 8
        if m["role"] == "rafter":
            for v in m["vertices"]:
                for face in envelope["boundary_planes"]:
                    assert sum((v[i] - face["point"][i]) * face["normal"][i] for i in range(2)) <= 1e-5
    assert geo["total_height"]["timber_max_height_ft"] == pytest.approx(max(v[2] for m in members for v in m["vertices"]), abs=1e-6)
    assert min(math.hypot(*xy) for xy in geo["joints"]["layout"]["post_xy"]) * 12 > 49


# Missing build-up cannot silently become a zero-thickness finished roof.
def test_missing_roof_build_up_fails(tmp_path, gazebo_intent):
    """Target-aware construction geometry rejects unspecified roof build-up."""
    gazebo_intent["roof"].pop("assembly")
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    with pytest.raises(ValueError, match="build.up"):
        compute_from_structure(str(path))


# A height revision changes hip pitch and its vertical hub cut bevel.
def test_compound_cut_tracks_solved_rafter(tmp_path, gazebo_intent):
    """Hub cut angles come from the solved member axes and radial hub face."""
    from geometry_engine import get_compound_cuts
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    rafter = next(m for m in solved["geometry"]["joints"]["resolved_model"]["members"] if m["id"] == "R1")
    expected = get_compound_cuts(tuple(solved["geometry"]["joints"]["hub"]["face_planes"]["planes"][0]["normal"]), tuple(rafter["axis_u"]), tuple(rafter["axis_w"]), tuple(rafter["axis_d"]))
    cut = solved["geometry"]["compound_cut"]
    assert cut["miter_deg"] == pytest.approx(expected[0], abs=1e-6)
    assert cut["bevel_deg"] == pytest.approx(expected[1], abs=1e-6)


# Flat hip tops must remain beneath the six sloping deck facets.
def test_hip_edges_do_not_penetrate_deck(tmp_path, gazebo_intent):
    """All timber vertices fit beneath their adjoining deck underside facets."""
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    envelope = solved["geometry"]["roof_envelope"]
    ring = envelope["deck_bottom_outer_ring"]
    apex = (0, 0, envelope["deck_bottom_peak_z_ft"])
    from geometry_engine import vcross, vsub, vnorm, point_to_plane_distance
    planes = []
    for i, a in enumerate(ring):
        normal = vnorm(vcross(vsub(ring[(i+1)%len(ring)], a), vsub(apex, a)))
        planes.append((a, normal))
    for member in solved["geometry"]["joints"]["resolved_model"]["members"]:
        if member["role"] in ("rafter", "hub"):
            for vertex in member["vertices"]:
                assert all(point_to_plane_distance(vertex, tuple(point), normal) <= 1e-7 for point, normal in planes)


# A purchasing dimension must describe the actual solid timber, not bearing height.
def test_post_cut_matches_solid_length(tmp_path, gazebo_intent):
    """All full-dimension posts terminate at beam soffit with truthful cut length."""
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    for post in solved["geometry"]["joints"]["resolved_model"]["members"]:
        if post["role"] == "post":
            actual = math.dist(post["p0"], post["p1"])
            assert solved["members"]["posts"]["cut_length_ft"] == pytest.approx(actual)
            assert post["derived_length_ft"] == pytest.approx(actual, abs=1e-4)


# Normal-thickness layers must be closed, traceable panels over backed hips.
def test_normal_roof_layers_and_backed_hips(tmp_path, gazebo_intent):
    """Deck and covering thickness match supplied normal offsets, within targets."""
    gazebo_intent["roof"]["assembly"] = {"deck_thickness_in": 2, "covering_thickness_in": .75, "ventilation_layer_thickness_in": .25, "underlayment_thickness_in": .03125, "build_up_direction": "roof_normal"}
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    members = solved["geometry"]["joints"]["resolved_model"]["members"]
    panels = [m for m in members if m["role"] in ("roof_deck", "roof_covering")]
    assert len(panels) == 12
    assert {m["id"] for m in panels} == {f"{prefix}{i}" for prefix in ("Deck", "Roof") for i in range(1, 7)}
    for panel in panels:
        base, top = panel["vertices"][:3], panel["vertices"][3:]
        from geometry_engine import vnorm, vcross, vsub, vdot
        normal = vnorm(vcross(vsub(base[1], base[0]), vsub(base[2], base[0])))
        expected = 2/12 if panel["role"] == "roof_deck" else (0.75+0.25+0.03125)/12
        assert abs(vdot(vsub(top[0], base[0]), normal)) == pytest.approx(expected, abs=1e-8)
        edges = {}
        for face in panel["faces"]:
            ids = face["verts"]
            for a, b in zip(ids, ids[1:] + ids[:1]):
                edge = tuple(sorted((a, b)))
                edges[edge] = edges.get(edge, 0) + 1
        assert set(edges.values()) == {2}
    assert max(v[2] for m in members for v in m["vertices"]) == pytest.approx(11.5, abs=1e-8)
    for rafter in [m for m in members if m["role"] == "rafter"]:
        assert rafter["backing_angle_deg"] > 0
        assert len(rafter["vertices"]) == 14
        edges = {}
        for face in rafter["faces"]:
            ids = face["verts"]
            for a, b in zip(ids, ids[1:] + ids[:1]):
                edge = tuple(sorted((a, b)))
                edges[edge] = edges.get(edge, 0) + 1
        assert set(edges.values()) == {2}


# Above-grade piers and elevated shoes must not overlap timber.
def test_post_and_pier_standoff(tmp_path, gazebo_intent):
    """Pier ends at +3in, post starts +4in, bearing remains at 8ft6in."""
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    joints = solved["geometry"]["joints"]
    assert joints["z_planes"]["Z_FOOTING_TOP"] == pytest.approx(.25)
    assert joints["z_planes"]["Z_POST_BASE"] == pytest.approx(1/3)
    assert joints["z_planes"]["Z_BEAM_TOP"] == pytest.approx(8.5)
    members = {m["id"]: m for m in joints["resolved_model"]["members"]}
    for i in range(1, 7):
        assert members[f"FT{i}"]["p1"][2] == pytest.approx(.25)
        assert members[f"P{i}"]["p0"][2] == pytest.approx(1/3)
        assert min(v[2] for v in members[f"P{i}"]["vertices"]) - max(v[2] for v in members[f"FT{i}"]["vertices"]) == pytest.approx(1/12)


# Missing member dimensions must fail rather than becoming conventional stock.
@pytest.mark.parametrize("field", ["actual_width_in", "actual_depth_in"])
def test_missing_brace_dimension_fails(tmp_path, gazebo_intent, field):
    """A requested brace cannot silently become 3.5in wide/deep."""
    gazebo_intent["bracing"]["brace"].pop(field)
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    with pytest.raises(KeyError, match=field):
        compute_from_structure(str(path))


# Constraints consume the same declared run as the geometric brace solver.
def test_missing_brace_run_fails(gazebo_intent):
    """Translator cannot substitute its legacy 1.5ft run for missing intent."""
    from cad_language_translator import translate_to_constraints
    gazebo_intent["bracing"]["brace"]["constraints"].pop("run_ft")
    with pytest.raises(KeyError, match="run_ft"):
        translate_to_constraints(gazebo_intent)


# Optional secondary rafters still need an explicit enabled count.
def test_missing_secondary_count_fails(gazebo_intent):
    """Enabled secondary framing cannot silently receive two members."""
    from cad_language_translator import translate_to_constraints
    gazebo_intent["roof"]["secondary_rafters"] = {"enabled": True}
    with pytest.raises(KeyError, match="count_per_side"):
        translate_to_constraints(gazebo_intent)


# Confirmed patio edges and post-count intent determine a whole-assembly rotation.
def test_two_patio_four_bed_posts(tmp_path, gazebo_intent):
    """Site-derived rotation seats exactly two posts through the main patio."""
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    site = solved["intent"]["site"]
    centre = [(site["left_fence_to_nearest_paving_in"] + site["circle_outer_diameter_in"]/2), (site["top_fence_to_nearest_paving_in"] + site["circle_outer_diameter_in"]/2)]
    patio = sum(x*12+centre[0] >= site["original_sketch_left_fence_to_main_patio_edge_in"] and y*12+centre[1] >= site["original_sketch_top_fence_to_main_patio_edge_in"] for x,y in solved["geometry"]["joints"]["layout"]["post_xy"])
    assert patio == site["planned_posts_through_main_patio"] == 2
    assert len(solved["geometry"]["joints"]["layout"]["post_xy"])-patio == site["planned_posts_off_paving"] == 4
    assert solved["geometry"]["site_placement"]["boundary_status"] == "DIAGRAM_REFERENCE_PENDING_FIELD_SURVEY"


# Decimal slopes are finite nonnegative geometric ratios, not integer choices.
@pytest.mark.parametrize("pitch,valid", [("6.37492939065:12", True), ("0:12", True), ("8:12", True), ("NaN:12", False), ("inf:12", False), ("-1:12", False), ("1:0", False), ("9"*1000+":12", False)])
def test_decimal_pitch_intake(gazebo_intent, pitch, valid):
    """Intake accepts finite decimal rise and preserves invalid-slope rejection."""
    from validate_intent import validate_intent
    gazebo_intent["roof"]["pitch"] = pitch
    errors = [e for e in validate_intent(gazebo_intent) if "roof.pitch" in e]
    assert not errors if valid else errors


# Rotation must move the roof and reference planes together with all frame members.
def test_whole_assembly_rotation_covariance(tmp_path, gazebo_intent):
    """All solved identities/coordinates rotate rigidly, preserving dimensions."""
    base = copy.deepcopy(gazebo_intent)
    base["roof"]["assembly"] = {"deck_thickness_in": 2, "covering_thickness_in": .75, "ventilation_layer_thickness_in": .25, "underlayment_thickness_in": .03125, "build_up_direction": "roof_normal"}
    base["intent"]["site"].pop("planned_posts_through_main_patio")
    base["layout"]["rotation_deg"] = 0
    rotated = copy.deepcopy(base)
    rotated["layout"]["rotation_deg"] = 30
    results = []
    for index, data in enumerate((base, rotated)):
        path = tmp_path / f"rotation{index}.json"
        path.write_text(json.dumps(data))
        results.append(compute_from_structure(str(path)))
    angle = math.radians(30)
    def yaw(v):
        return [math.cos(angle)*v[0]-math.sin(angle)*v[1], math.sin(angle)*v[0]+math.cos(angle)*v[1], *v[2:]]
    members = [{m["id"]:m for m in result["geometry"]["joints"]["resolved_model"]["members"]} for result in results]
    assert members[0].keys() == members[1].keys()
    for member_id, before in members[0].items():
        after = members[1][member_id]
        for a, b in zip(before["vertices"], after["vertices"]):
            assert b == pytest.approx(yaw(a), abs=1e-8)
        for axis in ("axis_u", "axis_w", "axis_d"):
            assert after[axis] == pytest.approx(yaw(before[axis]), abs=1e-8)
    for a, b in zip(results[0]["cad_constraints"]["reference_planes"], results[1]["cad_constraints"]["reference_planes"]):
        assert b["point"] == pytest.approx(yaw(a["point"]), abs=1e-8)
        assert b["normal"] == pytest.approx(yaw(a["normal"]), abs=1e-8)
    assert results[1]["geometry"]["total_height"]["resolved_max_height_ft"] == pytest.approx(11.5)
    assert results[1]["geometry"]["roof_envelope"]["maximum_diameter_in"] == 120


# All staging mirrors must accept the slope emitted by the geometry solver.
@pytest.mark.parametrize("filename,properties", [("structure.schema.json", ("roof",)), ("geometry-calculations.schema.json", ()), ("structural-model.schema.json", ("roofStructure",))])
def test_decimal_pitch_schema(filename, properties):
    """Validate decimal/integer slopes and reject invalid denominator/symbols."""
    from jsonschema import Draft7Validator
    from path_utils import find_schema
    schema = json.loads(find_schema(filename).read_text())
    for name in properties:
        schema = schema["properties"][name]
    validator = Draft7Validator(schema["properties"]["pitch"])
    for pitch in ("6.37492939065:12", "0:12", "8:12"):
        assert not list(validator.iter_errors(pitch))
    for pitch in ("NaN:12", "inf:12", "-1:12", "1:0"):
        assert list(validator.iter_errors(pitch))


# A raised post base is a real datum distinct from concrete footing top.
def test_raised_post_base_strict_schema(tmp_path, gazebo_intent):
    """Full target-generated geometry validates with raised standoff planes."""
    from jsonschema import Draft7Validator
    from path_utils import find_schema
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    schema = json.loads(find_schema("structure.schema.json").read_text())
    planes = solved["cad_constraints"]["reference_planes"]
    post_bases = [plane for plane in planes if plane["type"] == "post_base"]
    assert len(post_bases) == solved["layout"]["post_count"]
    assert all(plane["point"][2] == pytest.approx(1/3) for plane in post_bases)
    errors = list(Draft7Validator(schema).iter_errors(solved))
    assert not errors, [error.message for error in errors]


# The standalone staging schema must agree with the canonical nested schema.
def test_raised_post_base_constraint_schema(tmp_path, gazebo_intent):
    """Raised datums remain valid when CAD constraints are exported as a mirror."""
    from jsonschema import Draft7Validator
    from path_utils import find_schema
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    schema = json.loads(find_schema("cad-constraints.schema.json").read_text())
    errors = list(Draft7Validator(schema).iter_errors(solved["cad_constraints"]))
    assert not errors, [error.message for error in errors]


# Running Stage 1 translator before geometry_engine must not fail constraint planes under rotation.
def test_pretranslated_rotated_constraints_recompute_cleanly(tmp_path, gazebo_intent):
    """Pre-translating constraints with apply_rotation=True must not break compute_from_structure."""
    from cad_language_translator import translate_to_constraints
    translate_to_constraints(gazebo_intent, apply_rotation=True)
    path = tmp_path / "structure.json"
    path.write_text(json.dumps(gazebo_intent))
    solved = compute_from_structure(str(path))
    assert solved["geometry"]["_sealed"] is True
    assert solved["meta"]["lifecycle"] == "GEOMETRY_SEALED"
