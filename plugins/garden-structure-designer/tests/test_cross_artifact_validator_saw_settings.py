"""Regression coverage for numeric SAW_SETTINGS metadata comparisons."""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from cross_artifact_validator import check_saw_settings


def test_zero_miter_metadata_accepts_integer_and_float_renderings() -> None:
    svg = '<!-- SAW_SETTINGS: {"miter_deg": 0.0, "bevel_deg": 27.98} -->'

    assert check_saw_settings("sheet.svg", svg, "0", "27.98") == []


def test_saw_settings_still_rejects_real_numeric_mismatch() -> None:
    svg = '<!-- SAW_SETTINGS: {"miter_deg": 1.0, "bevel_deg": 27.98} -->'

    assert check_saw_settings("sheet.svg", svg, "0", "27.98") == [
        "sheet.svg: SAW_SETTINGS miter mismatch."
    ]
