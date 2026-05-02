"""End-to-end tests."""

from __future__ import annotations

from pathlib import Path

import yaml

from soc2_tracker.model import Control, ControlInventory
from soc2_tracker.render import render_markdown


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "controls.example.yaml"


def _load_example() -> ControlInventory:
    data = yaml.safe_load(EXAMPLE.read_text())
    return ControlInventory.from_dict(data)


def test_example_loads_and_validates():
    inv = _load_example()
    assert len(inv.controls) > 10
    assert inv.validate() == []


def test_status_counts_sum_to_total_minus_na_excluded():
    inv = _load_example()
    counts = inv.by_status()
    assert sum(counts.values()) == len(inv.controls)


def test_readiness_percent_in_range():
    inv = _load_example()
    pct = inv.readiness_percent()
    assert 0 <= pct <= 100


def test_top_gaps_returns_missing_or_partial_only():
    inv = _load_example()
    for c in inv.top_gaps(10):
        assert c.status in ("missing", "partial")


def test_top_gaps_ordered_by_weight_desc():
    inv = _load_example()
    gaps = inv.top_gaps(10)
    weights = [g.weight for g in gaps]
    assert weights == sorted(weights, reverse=True)


def test_render_markdown_contains_executive_summary():
    inv = _load_example()
    md = render_markdown(inv)
    assert "SOC 2 Readiness Report" in md
    assert "Executive Summary" in md
    assert "Status by category" in md


def test_invalid_status_caught():
    bad = ControlInventory.from_dict({
        "controls": [{"id": "X1.1", "status": "WHATEVER"}]
    })
    errs = bad.validate()
    assert any("invalid status" in e for e in errs)


def test_duplicate_ids_caught():
    bad = ControlInventory.from_dict({
        "controls": [
            {"id": "CC1.1", "status": "implemented"},
            {"id": "CC1.1", "status": "missing", "notes": "dup"},
        ]
    })
    # Need to add a missing notes/owner to satisfy schema if needed; adjust as model evolves.
    errs = bad.validate()
    assert any("duplicate" in e for e in errs)


def test_weight_resolution():
    assert Control(id="CC6.1", status="missing").weight == 1.5
    assert Control(id="A1.1", status="missing").weight == 1.0
    assert Control(id="P3", status="missing").weight == 1.0
    assert Control(id="UNKNOWN", status="missing").weight == 1.0
