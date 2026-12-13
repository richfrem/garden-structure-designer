"""C4 Stage 7: validate the exact DXF bytes being packaged; never regenerate drawings after approval."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

import ezdxf
import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from test_compile_package import _minimal_structure, mock_package_env  # type: ignore[import]  # noqa: E402,F401
import compile_package as compile_package_module  # type: ignore[import]  # noqa: E402
from compile_package import compile_package  # type: ignore[import]  # noqa: E402
from constants import SHEET_FILENAMES  # type: ignore[import]  # noqa: E402
from export_cad import export_sheets  # type: ignore[import]  # noqa: E402
from revision_identity import compute_revision_hash  # type: ignore[import]  # noqa: E402
from ezdxf_adapter import EzdxfAdapter  # type: ignore[import]  # noqa: E402


@pytest.fixture(autouse=True)
def _no_pdf_toolchain(monkeypatch):
    """PDF conversion shells out to npx (network); Stage 7 DXF behavior is independent of it."""
    monkeypatch.setattr(compile_package_module, "convert_md_to_pdf", lambda *a, **k: (False, "stubbed"))


def _run(env):
    return compile_package(
        staging_dir=env / "context" / "staging", outputs_dir=env / "outputs", md_filename="pergola_plan.md"
    )


def _stage4_export(env):
    """Simulate Stage 4: the CAD sheets exist before Stage 7 runs."""
    export_sheets(_minimal_structure(), env / "outputs" / "cad", EzdxfAdapter())


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_stage7_does_not_regenerate_missing_dxfs(mock_package_env):
    shutil.rmtree(mock_package_env / "outputs" / "cad")
    result = _run(mock_package_env)
    assert result["status"] == "FAIL"
    assert "MISSING_DXF" in result["reason"]
    assert not (mock_package_env / "outputs" / "cad").exists() or not any(
        (mock_package_env / "outputs" / "cad").iterdir()
    )


def test_stage7_keeps_approved_dxf_bytes(mock_package_env):
    _stage4_export(mock_package_env)
    cad = mock_package_env / "outputs" / "cad"
    before = {name: _digest(cad / name) for name in SHEET_FILENAMES.values()}
    result = _run(mock_package_env)
    assert result["status"] in ("COMPLETE", "FALLBACK")
    assert {name: _digest(cad / name) for name in SHEET_FILENAMES.values()} == before


def test_stage7_rejects_tampered_dxf_with_parsed_validator(mock_package_env):
    _stage4_export(mock_package_env)
    path = mock_package_env / "outputs" / "cad" / SHEET_FILENAMES["SB01"]
    doc = ezdxf.readfile(path)
    entity = next(e for e in doc.modelspace() if e.has_xdata("GSD"))
    entity.vertices[0].dxf.location = entity.vertices[0].dxf.location + (5.0, 0, 0)
    doc.saveas(path)
    result = _run(mock_package_env)
    assert result["status"] == "FAIL"
    assert "bounds differ" in result["reason"]


def test_manifest_has_no_invented_schema_defaults(mock_package_env):
    """meta.schema_version / topology_family absent in the structure must not be fabricated."""
    _stage4_export(mock_package_env)
    _run(mock_package_env)
    manifest = json.loads((mock_package_env / "outputs" / "package-manifest.json").read_text())
    assert manifest["schema_version"] is None
    assert manifest["topology_family"] is None


def _approval(root, **overrides):
    structure = json.loads((root / "context" / "staging" / "structure.json").read_text())
    meta = structure["meta"]
    report = {"may_claim_success": True, "summary": "Approved", "revision_id": meta["revision_id"],
              "revision_hash": compute_revision_hash(structure), "hash_algorithm": "gsd-json-v1"}
    report.update(overrides)
    (root / "context" / "staging" / "drawing-red-team-report.json").write_text(json.dumps(report))


def test_approval_bound_to_current_revision_passes(mock_package_env):
    _stage4_export(mock_package_env)
    _approval(mock_package_env)
    assert _run(mock_package_env)["status"] in ("COMPLETE", "FALLBACK")


@pytest.mark.parametrize("overrides", [
    {"revision_id": "another-revision"},
    {"revision_hash": "0" * 64},
    {"hash_algorithm": "md5"},
])
def test_approval_for_another_revision_blocks_packaging(mock_package_env, overrides):
    _stage4_export(mock_package_env)
    _approval(mock_package_env, **overrides)
    result = _run(mock_package_env)
    assert result["status"] == "BLOCKED" and "not bound to the current revision" in result["reason"]


def test_approval_without_revision_binding_blocks_packaging(mock_package_env):
    _stage4_export(mock_package_env)
    (mock_package_env / "context" / "staging" / "drawing-red-team-report.json").write_text(
        json.dumps({"may_claim_success": True, "summary": "legacy report"})
    )
    assert _run(mock_package_env)["status"] == "BLOCKED"


def test_missing_markdown_asset_fails_packaging(mock_package_env):
    _stage4_export(mock_package_env)
    _approval(mock_package_env)
    plan = mock_package_env / "outputs" / "pergola_plan.md"
    plan.write_text(plan.read_text() + "\n![Gone](missing-sheet.svg)\n")
    result = _run(mock_package_env)
    assert result["status"] == "FAIL" and "missing-sheet.svg" in result["reason"]


def test_default_package_places_hero_render_on_dedicated_front_cover(mock_package_env):
    """When auto-composing design-package.md, the hero concept render sits on a dedicated Page 1 cover before drawings."""
    _stage4_export(mock_package_env)
    _approval(mock_package_env)
    o_dir = mock_package_env / "outputs"
    (o_dir / "pergola_plan.md").unlink()
    (o_dir / "assembly-guide.md").write_text("# Assembly Guide\nStep 1.\n", encoding="utf-8")
    img_dir = o_dir / "high-resolution-image"
    img_dir.mkdir(parents=True, exist_ok=True)
    # Valid tiny 1x1 PNG header bytes
    png_stub = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc```\x00\x00\x00\x04\x00\x01\xf6\x178U\x00\x00\x00\x00IEND\xaeB`\x82"
    (img_dir / "hero_render_1.png").write_bytes(png_stub)
    (img_dir / "joinery_render_2.png").write_bytes(png_stub)
    # Provide stub SVGs required by _compose_default_package_markdown
    for svg_name in (
        "drawing-plan-view.svg", "drawing-elevation-view.svg", "drawing-isometric-view.svg", "drawing-perspective-view.svg",
        "blueprint-plan.svg", "blueprint-elevation.svg", "blueprint-isometric.svg", "blueprint-component-isolation.svg",
    ):
        (o_dir / svg_name).write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")

    result = _run(mock_package_env)
    assert result["status"] in ("COMPLETE", "FALLBACK")
    md_text = (o_dir / "design-package.md").read_text(encoding="utf-8")
    assert '<div style="page-break-after: always;"></div>' in md_text
    cover, body = md_text.split('<div style="page-break-after: always;"></div>', 1)
    assert "hero_render_1.png" in cover
    assert "Visual concept only — construction geometry is governed by validated JSON/SVG artifacts." in cover
    assert "drawing-plan-view.svg" not in cover
    assert "joinery_render_2.png" in body
    assert "drawing-plan-view.svg" in body
