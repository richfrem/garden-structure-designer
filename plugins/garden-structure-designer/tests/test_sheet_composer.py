"""Tests for sheet_composer.py: vector and raster backgrounds with midpoint labeling and dimensions."""

from __future__ import annotations

import json
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from cad_backend_build123d import build_solid_assembly  # type: ignore[import]  # noqa: E402
from cad_camera import create_standard_camera, SheetTransform  # type: ignore[import]  # noqa: E402
from cad_projection_hlr import project_assembly_hlr  # type: ignore[import]  # noqa: E402
import sheet_composer as sc  # type: ignore[import]  # noqa: E402

FIXTURE_PATH = (
    Path(__file__).resolve().parent
    / "fixtures"
    / "rendering"
    / "hex_10ft_yellow_cedar.structure.json"
)


def test_compose_sheet_vector():
    """Verify compose_sheet generates valid SVG with HLR vector background, title block, and labels."""
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        structure_data = json.load(f)

    assembly = build_solid_assembly(structure_data)
    camera = create_standard_camera("isometric", target_mm=(0.0, 0.0, 1500.0))
    hlr_result = project_assembly_hlr(assembly, camera)

    sheet_spec = sc.SheetSpec(
        sheet_id="SB01",
        dwg_name="Isometric Framing Blueprint",
        is_blueprint=True,
        width_px=1600,
        height_px=1200,
    )

    svg_content = sc.compose_sheet(
        assembly=assembly,
        camera=camera,
        sheet_spec=sheet_spec,
        background=hlr_result,
        structure=structure_data,
    )

    assert "<svg" in svg_content
    assert "</svg>" in svg_content
    assert 'data-role="title-block"' in svg_content
    assert 'data-tag="HUB"' in svg_content
    assert 'data-tag="P1"' in svg_content
    # Check validator anchors
    assert "VALIDATOR_ANCHORS" in svg_content


def test_compose_sheet_raster(tmp_path: Path):
    """Verify compose_sheet overlays annotations on an embedded WebGL raster PNG background."""
    with open(FIXTURE_PATH, "r", encoding="utf-8") as f:
        structure_data = json.load(f)

    assembly = build_solid_assembly(structure_data)
    camera = create_standard_camera("isometric", target_mm=(0.0, 0.0, 1500.0))

    # Fake a small valid 1x1 PNG or write a dummy file
    dummy_png = tmp_path / "bg.png"
    import base64
    # 1x1 white PNG base64
    png_bytes = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGNiAAAABgADNjd8qAAAAABJRU5ErkJggg==")
    dummy_png.write_bytes(png_bytes)

    sheet_spec = sc.SheetSpec(
        sheet_id="DWG-03",
        dwg_name="Isometric Shaded Presentation",
        is_blueprint=False,
        width_px=1600,
        height_px=1200,
    )

    svg_content = sc.compose_sheet(
        assembly=assembly,
        camera=camera,
        sheet_spec=sheet_spec,
        background=dummy_png,
        structure=structure_data,
    )

    assert "<svg" in svg_content
    assert "<image" in svg_content
    assert 'data-role="presentation-canvas"' in svg_content
    assert 'data-tag="P1"' in svg_content

@pytest.fixture(scope="module")
def real_assembly():
    """Build the existing real solid fixture once for semantic sheet regression checks."""
    structure = json.loads(FIXTURE_PATH.read_text())
    return structure, build_solid_assembly(structure)


def test_every_svg_element_has_semantic_identity(real_assembly):
    """Anonymous labels, title rules and backgrounds violate the SVG contract."""
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    camera = create_standard_camera("plan")
    svg = sc.compose_sheet(assembly, camera, sc.SheetSpec("T", "Test", True),
                           project_assembly_hlr(assembly, camera), structure)
    anonymous = [e.tag for e in ET.fromstring(svg).iter()
                 if not e.get("data-role") or not e.get("data-tag")]
    assert anonymous == []


def test_coincident_member_labels_are_separated_with_leaders(real_assembly):
    """Plan projection must resolve vertical stacks of members at the same anchor."""
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    camera = create_standard_camera("plan")
    root = ET.fromstring(sc.compose_sheet(assembly, camera, sc.SheetSpec("T", "Test", True),
                        project_assembly_hlr(assembly, camera), structure))
    labels = [list(e)[-1] for e in root.iter() if e.get("data-label")]
    assert len(labels) == len(assembly.members)
    boxes = [(float(e.get("x")), float(e.get("y")), len(e.text or "") * 7.2) for e in labels]
    for index, (x, y, width) in enumerate(boxes):
        for ox, oy, ow in boxes[:index]:
            assert abs(x-ox) >= (width+ow)/2+4 or abs(y-oy) >= 18
    assert any(e.get("data-role") == "label-leader" for e in root.iter())


def test_presentation_anchor_uses_full_canvas_and_manifest_center(real_assembly, tmp_path):
    """Raster labels must follow the actual viewer camera rather than blueprint targets."""
    from cad_camera import create_perspective_camera, project_perspective
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    lo, hi = assembly.bounds_mm
    center = tuple((a+b)/2 for a,b in zip(lo, hi))
    span = max(b-a for a,b in zip(lo, hi))
    camera = create_perspective_camera(tuple(center[i]+span*v for i,v in enumerate((1.5,-1.8,1.2))),
                                       center, 50, 1600/1200)
    png = tmp_path / "canvas.png"
    png.write_bytes(b"test")
    root = ET.fromstring(sc.compose_sheet(assembly, camera, sc.SheetSpec("T", "Test"), png, structure))
    member = assembly.members[0]
    label = next(e for e in root.iter() if e.get("data-label") == member.member_id)
    leader = next(e for e in label if e.get("data-role") == "label-leader")
    nx, ny, _ = project_perspective(member.anchors[0].world_mm, camera)
    assert float(leader.get("x1")) == pytest.approx(800+nx*800, abs=.1)
    assert float(leader.get("y1")) == pytest.approx(600-ny*600, abs=.1)


def test_unprojected_member_is_explicitly_referenced(real_assembly):
    """Framing omissions retain identity and explain why their solids are not drawn."""
    from dataclasses import replace
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    omitted = assembly.members[-1]
    framing = replace(assembly, members=assembly.members[:-1])
    camera = create_standard_camera("plan")
    root = ET.fromstring(sc.compose_sheet(assembly, camera, sc.SheetSpec("T", "Framing", True),
                         project_assembly_hlr(framing, camera), structure))
    note = next(e for e in root.iter() if e.get('data-role') == 'suppression-note')
    assert omitted.member_id in ''.join(note.itertext())
    assert 'omitted' in ''.join(note.itertext()).lower()
    assert any(e.get('data-label') == omitted.member_id for e in root.iter())


def test_elevation_dimensions_use_grade_and_distinct_finished_levels(real_assembly):
    """Elevation callouts distinguish grade, post blank, bearing, and finished peak."""
    structure, assembly = real_assembly
    camera = create_standard_camera("front_elevation")
    svg = sc.compose_sheet(assembly, camera, sc.SheetSpec("SB02", "Blueprint Elevation", True),
                           project_assembly_hlr(assembly, camera), structure)
    assert 'data-tag="sheet:datum-grade"' in svg
    assert "FINISHED PEAK" in svg
    assert "BEAM BEARING" in svg
    assert "POST BLANK" in svg
    assert "9'-0\"" in svg
    assert "10'-0\"" in svg


def test_pitch_and_saw_notes_are_named_and_face_pitch_comes_from_model_normals(real_assembly):
    """Visible roof notes round the two pitch meanings and label member-specific cuts."""
    structure, assembly = real_assembly
    structure = json.loads(json.dumps(structure))
    structure["roof"]["pitch"] = "6.37492939065:12"
    structure["geometry"]["compound_cut"] = {"miter_deg": 0.0, "bevel_deg": 27.9792}
    structure["geometry"]["beam_ring"] = {"beam_miter_deg": 30.0}
    model = structure["geometry"]["joints"]["resolved_model"]["members"]
    model.append({"id": "Deck1", "role": "roof_deck", "faces": [
        {"normal": [0.26144355, 0.45283352, 0.85240194], "color_key": "top"}
    ]})
    camera = create_standard_camera("front_elevation")
    svg = sc.compose_sheet(assembly, camera, sc.SheetSpec("SB02", "Blueprint Elevation", True),
                           project_assembly_hlr(assembly, camera), structure)
    assert "RADIAL HIP PITCH" in svg
    assert "ROOF FACE PITCH" in svg
    assert "7.4:12" in svg
    assert "HIP SEAT BEVEL" in svg
    assert "BEAM END MITER" in svg


def test_plan_shows_finished_roof_widest_point_and_beam_miter(real_assembly):
    """Plan fabrication annotations dimension the finished roof envelope and name beam end miters."""
    structure, assembly = real_assembly
    structure = json.loads(json.dumps(structure))
    structure["geometry"]["roof_envelope"] = {"finished_outer_ring": [
        [4.330127, 2.5, 8.84], [0, 5, 8.84], [-4.330127, 2.5, 8.84],
        [-4.330127, -2.5, 8.84], [0, -5, 8.84], [4.330127, -2.5, 8.84],
    ]}
    structure["geometry"]["beam_ring"] = {"beam_miter_deg": 30.0}
    camera = create_standard_camera("plan")
    svg = sc.compose_sheet(assembly, camera, sc.SheetSpec("SB02", "Plan View Framing Blueprint", True),
                           project_assembly_hlr(assembly, camera), structure)
    assert 'data-tag="sheet:dim-roof-widest"' in svg
    assert "FINISHED ROOF WIDEST POINT: 120 IN (10'-0\")" in svg
    assert 'data-tag="sheet:beam-miter"' in svg
    assert "BEAM END MITER: 30 DEG EACH END" in svg


def test_component_callouts_report_local_axis_and_connection_context(real_assembly):
    """Component panels use member axis length and profile, never world AABB as stock size."""
    from render_drawings import render_component_isolation_view
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    raw = "\n".join(render_component_isolation_view(structure, "blueprint-component-isolation.svg", assembly))
    root = ET.fromstring(f"<svg>{raw}</svg>")
    text = " ".join(t.text or "" for t in root.iter() if t.tag.endswith("text"))
    assert "AXIS LENGTH" in text
    assert "PROFILE" in text
    assert "RAISED SHOE" in text
    assert "12 IN DIA" in text
    assert "WORLD BOUNDS" not in text


def test_component_notes_wrap_above_the_hlr_body_and_footer(real_assembly):
    """Each local note fits its panel, and isolated HLR geometry starts below the note zone."""
    from render_drawings import render_component_isolation_view
    import re
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    raw = "\n".join(render_component_isolation_view(structure, "blueprint-component-isolation.svg", assembly))
    root = ET.fromstring(f"<svg>{raw}</svg>")
    panels = [e for e in root.iter() if e.get("data-role") == "component"]
    assert not [e for e in root.iter() if e.get("data-role") == "title-block"]
    assert panels
    for panel in panels:
        frame = next(e for e in panel if e.get("data-role") == "panel-frame")
        panel_width = float(frame.get("width"))
        notes = [e for e in panel if e.get("data-role") == "detail-note"]
        paths = [e for e in panel if e.get("data-projection") == "hlr"]
        assert notes and paths
        max_note_y = max(float(note.get("y")) for note in notes)
        max_text_width = max(len(note.text or "") * 8 * 0.62 for note in notes)
        assert 12 + max_text_width <= panel_width
        path_ys = [float(value) for path in paths for value in re.findall(r"[-+]?(?:\d*\.\d+|\d+)", path.get("d", ""))]
        assert path_ys and min(path_ys[1::2]) >= max_note_y + 8
        footer = next(e for e in panel if e.get("data-role") == "detail-reference")
        assert float(footer.get("y")) > max(path_ys[1::2])


def test_component_isolation_panels_and_title_block_respect_right_sheet_margin(real_assembly):
    """The second detail column and title block retain a visible inset from the sheet edge."""
    from render_drawings import draw_title_block, render_component_isolation_view
    import re
    import xml.etree.ElementTree as ET
    structure, assembly = real_assembly
    width = structure["geometry"]["svg_coordinates"]["width_px"]
    raw = "\n".join(render_component_isolation_view(
        structure, "blueprint-component-isolation.svg", assembly))
    root = ET.fromstring(f"<svg>{raw}</svg>")
    panels = [e for e in root.iter() if e.get("data-role") == "component"]
    right_edges = []
    for panel in panels:
        frame = next(e for e in panel if e.get("data-role") == "panel-frame")
        x = float(panel.get("transform", "").split("translate(", 1)[1].split(",", 1)[0])
        right_edges.append(x + float(frame.get("width")))
    assert right_edges and max(right_edges) <= width - 48

    title = []
    draw_title_block(title, structure, "COMPONENT ISOLATION DETAIL", True, right_margin_px=48)
    title_root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{"".join(title)}</svg>')
    group = next(e for e in title_root.iter() if e.get("data-role") == "title-block")
    title_x = float(group.get("transform", "").split("translate(", 1)[1].split(",", 1)[0])
    title_width = float(next(e for e in group if e.tag.endswith("rect")).get("width"))
    assert title_x + title_width <= width - 48


def test_elevation_suppresses_buried_world_z_and_keeps_above_grade_peak(real_assembly):
    """Elevation shows the finished above-grade peak, not underground-inclusive assembly Z bounds."""
    structure, assembly = real_assembly
    camera = create_standard_camera("front_elevation")
    svg = sc.compose_sheet(assembly, camera, sc.SheetSpec("SB03", "Elevation Framing Blueprint", True),
                           project_assembly_hlr(assembly, camera), structure)
    assert 'data-tag="sheet:dim-Z"' not in svg
    assert 'data-tag="sheet:dim-X"' not in svg
    assert 'data-tag="sheet:dim-Y"' not in svg
    assert "FINISHED PEAK" in svg
    import xml.etree.ElementTree as ET
    from cad_camera import project_world, to_sheet
    root = ET.fromstring(svg)
    lo, hi = assembly.bounds_mm
    sheet_tf = sc.SheetTransform(50, 50, 1500, 1100, 0, 0, min(1500, 1100) / (max(hi[i] - lo[i] for i in range(3)) * 1.5))
    projected = [to_sheet(project_world((x, y, z), camera)[:2], sheet_tf)
                 for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    left_edge = min(point[0] for point in projected)
    height_dims = [g for g in root.iter() if g.get("data-role") == "dimension"
                   and (g.get("data-tag") or "").startswith("sheet:dim-")]
    assert height_dims
    assert all(float(next(e for e in g if e.tag.endswith("line")).get("x1")) < left_edge
               for g in height_dims)
    camera = create_standard_camera("isometric")
    assert "WORLD Z ENVELOPE" in sc.compose_sheet(
        assembly, camera, sc.SheetSpec("SB01", "Isometric Framing Blueprint", True),
        project_assembly_hlr(assembly, camera), structure)


def test_framing_context_omits_crossing_overall_dimensions_and_keeps_omission_text_inset(real_assembly):
    """The component context inset prioritizes readable member IDs over dimensions crossing solids."""
    import xml.etree.ElementTree as ET
    from dataclasses import replace
    structure, assembly = real_assembly
    framing = replace(assembly, members=assembly.members[:-1])
    camera = create_standard_camera("isometric")
    spec = sc.SheetSpec("DETAIL-CONTEXT", "Labelled framing context", True, 848, 983,
                        show_overall_dimensions=False)
    svg = sc.compose_sheet(assembly, camera, spec, project_assembly_hlr(framing, camera), structure)
    root = ET.fromstring(svg)
    assert not any(e.get("data-role") == "dimension" for e in root.iter())
    omission = [e for e in root.iter() if e.get("data-role") == "suppression-note"]
    assert omission
    assert all(float(e.get("x")) >= 32 and float(e.get("y")) >= 38 for e in omission)
    assert all(len(e.text or "") <= 86 for e in omission)


def test_component_blank_length_comes_from_solved_vertex_projection():
    """A mitered stock blank includes long points beyond the member axis length."""
    from types import SimpleNamespace
    from render_drawings import _component_notes
    structure = {
        "members": {"beams": {"nominal_size": "8x8 full-dimension", "actual_width_in": 8, "actual_depth_in": 8}},
        "geometry": {"beam_ring": {"beam_miter_deg": 30}, "joints": {"resolved_model": {"members": [{
            "id": "B1", "role": "beam", "p0": [0, 0, 0], "p1": [4, 0, 0],
            "derived_length_ft": 4, "axis_u": [1, 0, 0],
            "vertices": [[0, 0, 0], [4.5, 0, 0], [0, 1, 0], [4.5, 1, 0]],
        }]}}},
        "materials": {"primary": "Yellow Cedar"},
    }
    notes = _component_notes(structure, SimpleNamespace(role="beam", member_id="B1"))
    assert "AXIS LENGTH 4'-0\"" in notes
    assert "BLANK LONG-POINT 4'-6\" (SOLVED VERTICES)" in notes


def test_semantic_svg_has_no_trailing_whitespace():
    """Generated semantic drawings should pass the repository's whitespace gate."""
    svg = sc.semantic_svg(
        '<svg xmlns="http://www.w3.org/2000/svg">\n    <g>\n        <line />   \n    </g>\n</svg>',
        "SB01",
    )

    assert all(line == line.rstrip() for line in svg.splitlines())
