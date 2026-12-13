from pathlib import Path
import sys
import pytest
from PIL import Image

sys.path.append(str(Path(__file__).parent.parent / "scripts"))
from visual_svg_smoke_test import sheet_kind, hub_sheet_key, project_iso, detect_brace_float, detect_beam_gap
import visual_svg_smoke_test as smoke

def test_sheet_kind():
    assert sheet_kind("outputs/blueprint-plan.svg") == "blueprint"
    assert sheet_kind("outputs/drawing-plan-view.svg") == "drawing"

def test_hub_sheet_key():
    assert hub_sheet_key("drawing-isometric-view.svg") == "drawing-isometric"
    assert hub_sheet_key("blueprint-isometric.svg") == "blueprint-isometric"
    assert hub_sheet_key("drawing-perspective-view.svg") == "drawing-perspective"

def test_project_iso():
    x, y = project_iso(0.0, 0.0, 10.0, scale=10.0, cx=500.0, cy=500.0)
    assert x == 500.0
    assert y == 400.0

def test_detect_brace_float():
    struct_valid = {
        "bracing": {"enabled": True},
        "geometry": {
            "joints": {
                "braces": {
                    "endpoints": [{"id": "K1A", "start": [0.0, 0.0, 5.0], "end": [2.0, 0.0, 7.0]}]
                }
            }
        }
    }
    assert detect_brace_float(struct_valid) is None

    struct_float = {
        "bracing": {"enabled": True},
        "geometry": {
            "joints": {
                "braces": {
                    "endpoints": [{"id": "K1A", "start": [0.0, 0.0, 5.0], "end": [0.0, 0.0, 5.0]}]
                }
            }
        }
    }
    res = detect_brace_float(struct_float)
    assert res is not None
    assert res["code"] == "BRACE_FLOAT"

def test_detect_beam_gap():
    struct = {
        "layout": {"inscribed_radius_ft": 5.0, "post_count": 6},
        "geometry": {"spans": {"beam_span_ft": 5.0}}
    }
    assert detect_beam_gap(struct) is None


def test_ensure_png_replaces_wrong_aspect_raster_using_playwright_first(tmp_path, monkeypatch):
    """Smoke renders must match the SVG viewport, even when a fresh Quick Look raster has wrong dimensions."""
    svg = tmp_path / "sheet.svg"
    png = tmp_path / "sheet.png"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200"/>')
    Image.new("RGB", (1600, 1600), "white").save(png)
    png.touch()
    calls = []

    monkeypatch.setattr(smoke.sys, "platform", "darwin")
    monkeypatch.setattr(smoke, "_sync_playwright", object())

    def render_playwright(_sheet, destination, width, height):
        calls.append("playwright")
        Image.new("RGB", (width, height), "white").save(destination)

    def render_qlmanage(*_args):
        calls.append("qlmanage")
        raise AssertionError("Quick Look must not run when Playwright is available")

    monkeypatch.setattr(smoke, "_rasterize_with_playwright", render_playwright)
    monkeypatch.setattr(smoke, "_rasterize_with_qlmanage", render_qlmanage)
    report = {"warnings": [], "failures": []}

    assert smoke._ensure_png(svg, png, str(tmp_path), 1600, 1200, report)
    with Image.open(png) as rendered:
        assert rendered.size == (1600, 1200)
    assert calls == ["playwright"]


def test_sheet_markdown_has_no_trailing_whitespace():
    """Generated smoke reports preserve line breaks without whitespace-only diff noise."""
    lines = smoke._sheet_markdown({
        "sheet": "Sheet", "status": "PASS", "svg": "sheet.svg", "png": "sheet.png",
        "metrics": {}, "failures": [], "warnings": [],
    })

    assert all(line == line.rstrip() for line in lines)
    assert any("<br>" in line for line in lines)


def test_orthogonal_plan_view_counts_axis_aligned_rafters():
    """Axis-aligned parallel rafters in orthogonal plan view must not trigger diagonal COUNT_MISMATCH_RAFTERS."""
    import numpy as np
    import cv2

    img = np.full((600, 800, 3), 255, dtype=np.uint8)
    # Draw horizontal beams (top and bottom) and 7 vertical parallel rafters
    cv2.rectangle(img, (120, 140), (680, 155), (90, 70, 50), -1)
    cv2.rectangle(img, (120, 445), (680, 460), (90, 70, 50), -1)
    for x in np.linspace(140, 660, 7, dtype=int):
        cv2.rectangle(img, (int(x) - 5, 110), (int(x) + 5, 490), (80, 60, 40), -1)

    structure = {
        "meta": {"topology_family": "OrthogonalGridTopology"},
        "layout": {"shape": "rectangle", "post_count": 6},
        "roof": {"primary_rafters": {"count": 7}},
        "hub": {"type": "none"},
        "bracing": {"enabled": False},
    }
    failures = smoke.full_visual_validation(img, structure, sheet_key="drawing-plan-view")
    assert "COUNT_MISMATCH_RAFTERS" not in failures, f"Unexpected failures: {failures}"
