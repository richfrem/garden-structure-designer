"""Roof envelope exchange preserves panel identities and registered CAD layers.

Dependencies: ExchangeWriter primitives, centralized layers and millimetre units.
Run: python3 -m pytest tests/test_roof_panel_exchange.py
Tests: deck/covering layer mapping in full 3D and planar exchange.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from exchange_writer import build_draw_entities


@pytest.mark.parametrize("role,layer", [("roof_deck", "ROOF_DECKING"), ("roof_covering", "ROOF_COVERING")])
@pytest.mark.parametrize("sheet", ["SB01", "SB02"])
def test_roof_panels_preserve_identity_and_role_layer(role: str, layer: str, sheet: str) -> None:
    """Ancillary roof solids remain traceable on each required exchange sheet."""
    member = {"id": "Deck1" if role == "roof_deck" else "Roof1", "role": role,
              "p0": [0, 0, 10], "p1": [1, 0, 10],
              "vertices": [[0, 0, 10], [1, 0, 10], [0, 1, 9],
                           [0, 0, 10.1], [1, 0, 10.1], [0, 1, 9.1]]}
    model = {"geometry": {"joints": {"units": "feet", "resolved_model": {"members": [member]}}}}
    entities = build_draw_entities(model, sheet)
    assert len(entities) == 1
    assert entities[0].member_id == member["id"]
    assert entities[0].layer == layer
    if sheet == "SB02":
        assert all(p[2] == 0 for p in entities[0].points)
