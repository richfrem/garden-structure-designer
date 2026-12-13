"""Builder docs derive from structure.json + outputs/fabrication/cut-list.json (no legacy SB01 cut list, no silent defaults)."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).parent.parent / "scripts"))
from builder_docs_compiler import (  # type: ignore[import]  # noqa: E402
    BuilderDocsInputError,
    generate_assembly_guide,
    generate_budget_estimate,
    generate_builder_docs,
    generate_lumber_purchase_list,
)


def _structure(sides: int = 6, braces: bool = True) -> dict:
    return {
        "meta": {"revision_id":"rev","revision_hash":"hash","source_hash":"src"},
        "intent": {"jurisdiction": "BC_Vancouver_Island"},
        "structure": {"type": "pergola", "sides": sides},
        "layout": {"shape": "hexagon" if sides == 6 else "polygon", "post_count": sides},
        "members": {
            "posts": {"nominal_size": "6x6", "actual_width_in": 5.5, "actual_depth_in": 5.5, "cut_length_ft": 8.0},
            "beams": {"nominal_size": "6x12", "actual_width_in": 5.5, "actual_depth_in": 11.25, "cut_length_ft": 10.0},
        },
        "roof": {"primary_rafters": {"nominal_size": "4x6", "actual_width_in": 3.5, "actual_depth_in": 5.5}},
        "hub": {"type": "hexagonal_prism"},
        "footings": {"diameter_in": 12, "depth_in": 24, "concrete_grade": "20MPa"},
        "bracing": {
            "enabled": braces,
            "brace": {"nominal_size": "4x4", "actual_width_in": 3.5, "actual_depth_in": 3.5, "count_per_post": 2},
        },
        "geometry": {
            "compound_cut": {"miter_deg": 28.71, "bevel_deg": 9.10},
            "beam_ring": {"beam_miter_deg": 30.0},
        },
    }


def _cut_list(sides: int = 6, braces: bool = True) -> dict:
    def member(mid, role, cut, order):
        return {"id": mid, "role": role, "stock": {"cut_length_ft": cut, "order_length_ft": order}}

    members = [member(f"P{i}", "post", 8.0, 10) for i in range(1, sides + 1)]
    members += [member(f"B{i}", "beam", 10.0, 12) for i in range(1, sides + 1)]
    members += [member(f"R{i}", "rafter_primary", 8.5, 10) for i in range(1, sides + 1)]
    if braces:
        members += [member(f"Brace{i}{s}", "brace", 2.2, 8) for i in range(1, sides + 1) for s in "ab"]
    return {"schema": "garden-structure-designer/fabrication-cut-list/1.0", "members": members,
            "revision_id":"rev","revision_hash":"hash","source_hash":"src"}


@pytest.fixture
def workspace(tmp_path):
    staging, outputs = tmp_path / "context" / "staging", tmp_path / "outputs"
    (outputs / "fabrication").mkdir(parents=True)
    staging.mkdir(parents=True)
    (staging / "structure.json").write_text(json.dumps(_structure()))
    (outputs / "fabrication" / "cut-list.json").write_text(json.dumps(_cut_list()))
    return tmp_path


def _run(root: Path) -> dict:
    return generate_builder_docs(staging_dir=root / "context" / "staging", outputs_dir=root / "outputs")


def _edit_structure(root: Path, mutate) -> None:
    path = root / "context" / "staging" / "structure.json"
    data = json.loads(path.read_text())
    mutate(data)
    path.write_text(json.dumps(data))


def test_missing_cut_list_fails(workspace):
    (workspace / "outputs" / "fabrication" / "cut-list.json").unlink()
    result = _run(workspace)
    assert result["status"] == "FAIL"
    assert "cut-list.json missing" in result["reason"]


def test_generate_builder_docs_success(workspace):
    result = _run(workspace)
    assert result["status"] == "COMPLETE"
    outputs = workspace / "outputs"
    guide = (outputs / "assembly-guide.md").read_text(encoding="utf-8")
    assert "Phase 4.3 — Tripod-First Hub and Rafter Hoisting" in guide
    assert "28.71°" in guide
    assert "three alternating" in guide
    assert (outputs / "budget-estimate.md").exists() and (outputs / "lumber-purchase-list.md").exists()


def test_board_feet_derived_from_section_and_cut_list(workspace):
    _run(workspace)
    text = (workspace / "outputs" / "lumber-purchase-list.md").read_text(encoding="utf-8")
    # 6 posts: (5.5*5.5/12)*8.0 = 20.17 BF each -> 121.00 BF
    assert "| Posts | 6x6 | 6 | 8.00' | 10.0' | 121.00 |" in text
    assert "| Knee Braces | 4x4 | 12 |" in text
    assert "Total Board Feet" in text


@pytest.mark.parametrize(
    "mutate,needle",
    [
        (lambda d: d["geometry"].pop("compound_cut"), "geometry.compound_cut"),
        (lambda d: d["geometry"]["beam_ring"].pop("beam_miter_deg"), "geometry.beam_ring.beam_miter_deg"),
        (lambda d: d["intent"].pop("jurisdiction"), "intent.jurisdiction"),
        (lambda d: d["structure"].pop("sides"), "structure.sides"),
        (lambda d: d["members"]["posts"].pop("nominal_size"), "members.posts.nominal_size"),
        (lambda d: d["roof"]["primary_rafters"].pop("actual_depth_in"), "roof.primary_rafters.actual_depth_in"),
    ],
)
def test_missing_structural_inputs_fail_closed(workspace, mutate, needle):
    """No silent structural defaults (AGENTS data-driven rule)."""
    _edit_structure(workspace, mutate)
    result = _run(workspace)
    assert result["status"] == "FAIL"
    assert needle in result["reason"]


def test_enabled_bracing_without_brace_members_fails(tmp_path):
    staging, outputs = tmp_path / "context" / "staging", tmp_path / "outputs"
    (outputs / "fabrication").mkdir(parents=True)
    staging.mkdir(parents=True)
    (staging / "structure.json").write_text(json.dumps(_structure(braces=True)))
    (outputs / "fabrication" / "cut-list.json").write_text(json.dumps(_cut_list(braces=False)))
    result = generate_builder_docs(staging_dir=staging, outputs_dir=outputs)
    assert result["status"] == "FAIL" and "brace" in result["reason"]


def test_assembly_guide_rafter_count_follows_sides():
    guide = generate_assembly_guide(_structure(sides=9), _cut_list(sides=9))
    assert "all 9 rafters" in guide and "six" not in guide.lower()


def test_assembly_guide_tripod_only_when_sides_divisible_by_three():
    guide = generate_assembly_guide(_structure(sides=8), _cut_list(sides=8))
    assert "Tripod-First" not in guide
    assert "Phase 4.3 — Balanced Hub and Rafter Hoisting" in guide


def test_budget_discloses_rate_assumptions():
    text = generate_budget_estimate(_structure(), _cut_list())
    assert "LABOR EXCLUSION" in text and "Default Rate Basis" in text


def test_lumber_list_hardware_counts_follow_cut_list():
    text = generate_lumber_purchase_list(_structure(sides=8), _cut_list(sides=8))
    assert "(Qty: 8)" in text


def test_lumber_list_uses_schema_jurisdiction_and_declared_footing_size():
    text = generate_lumber_purchase_list(_structure(), _cut_list())
    assert "BC_Vancouver_Island" in text
    assert '12" diameter' in text
    assert '18" diameter' not in text


def test_hub_and_roof_faces_appear_in_procurement_and_metal_guide():
    """Hub blank and roof assemblies cannot disappear from material schedules."""
    structure = _structure()
    structure['roof']['covering'] = 'metal'
    structure['roof']['assembly'] = {'deck_waste_allowance_pct':15,'covering_waste_allowance_pct':15}
    cut_list = _cut_list()
    cut_list['members'].append({'id':'HUB','role':'hub','stock':{'cut_length_ft':.8,'order_length_ft':2,
                                                            'blank_width_in':18,'blank_depth_in':20.8}})
    cut_list['members'].append({'id':'Deck1','role':'roof_deck','roof_face':{'area_sqft':15,
          'normal_thickness_in':2, 'board_rows':[{'row_id':'Deck1-BOARD-1','offset_from_eave_ft':0,
          'coverage_width_in':6,'blank_length_ft':6,'upper_edge_length_ft':5.4,'order_length_ft':6}]}})
    cut_list['members'].append({'id':'Roof1','role':'roof_covering','roof_face':{'area_sqft':15}})
    text = generate_lumber_purchase_list(structure,cut_list)
    assert 'HUB' in text and '20.8' in text
    assert 'Deck1-BOARD-1' in text and 'site-assembled' in text
    assert '17.25' in text
    assert 'metal' in generate_assembly_guide(structure,cut_list).lower()


def test_budget_has_no_unsourced_fixed_allowances():
    """Absent supplier rates must request quotations rather than invent dollar totals."""
    text = generate_budget_estimate(_structure(),_cut_list())
    assert 'Quote required' in text
    assert '$450.00' not in text and '$350.00' not in text and '$600.00' not in text


def test_builder_docs_reject_stale_cut_list(workspace):
    """Builder-facing artifacts must bind the cut list to the current revision."""
    _edit_structure(workspace,lambda s:s.update(meta={'revision_id':'current','revision_hash':'new','source_hash':'src'}))
    result = _run(workspace)
    assert result['status'] == 'FAIL'
    assert 'revision' in result['reason'].lower()


def test_guide_respects_site_posts_and_backing_instructions():
    """Site instructions preserve the user's 4-bed/2-patio plan and actual backing angle."""
    structure = _structure()
    structure['intent']['site'] = {'planned_posts_off_paving':4,'planned_posts_through_main_patio':2,
                                 'circle_outer_diameter_in':98,'left_fence_to_nearest_paving_in':43,
                                 'top_fence_to_nearest_paving_in':43}
    cut_list = _cut_list()
    next(m for m in cut_list['members'] if m['id'] == 'R1')['backing'] = {'angle_deg':17.5,'drop_in':.6}
    guide = generate_assembly_guide(structure,cut_list)
    assert '4 posts' in guide and '2 posts' in guide
    assert 'reinstate' in guide.lower() and '98' in guide and '43' in guide
    assert '17.50' in guide and 'back' in guide.lower()
    assert 'pending engineered' in guide.lower()


def test_budget_rates_must_cite_source_and_follow_quantity():
    structure = _structure()
    structure['materials'] = {'procurement':{'waste_allowance_pct':10,'planning_prices':{'timber_cad_per_bf':
                              {'rate':5,'source_url':'https://example.com/timber','basis':'planning comparator'}}}}
    text = generate_budget_estimate(structure,_cut_list())
    assert 'https://example.com/timber' in text
    assert 'planning comparator' in text
    structure['materials']['procurement']['planning_prices']['timber_cad_per_bf'].pop('source_url')
    with pytest.raises(BuilderDocsInputError,match='source_url'):
        generate_budget_estimate(structure,_cut_list())


def test_guide_keeps_exact_sealed_angles_for_validator():
    """Displayed rounding must not lose the exact angles checked by the release gate."""
    from assembly_guide_validator import check_saw_settings
    structure = _structure()
    structure['geometry']['compound_cut'] = {'miter_deg':0.,'bevel_deg':27.97921145782884}
    guide = generate_assembly_guide(structure,_cut_list())
    errors = []
    check_saw_settings(structure['geometry'],guide,errors)
    assert errors == []


def test_budget_stock_quantity_includes_actual_order_lengths():
    """An 8ft cut ordered in a 10ft blank must budget the full purchase quantity."""
    from builder_docs_compiler import build_schedule_groups
    groups = build_schedule_groups(_structure(),_cut_list())
    posts = next(g for g in groups if g['role'] == 'post')
    assert posts['order_bf'] == pytest.approx(6*5.5*5.5/12*10)
