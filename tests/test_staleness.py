"""Tests for the evidence-freshness ("staleness") report."""

from __future__ import annotations

from datetime import date

import pytest

from soc2_tracker.model import ControlInventory
from soc2_tracker.staleness import (
    DEFAULT_MAX_AGE_DAYS,
    REASON_INVALID_REVIEW_DATE,
    REASON_NO_REVIEW_DATE,
    REASON_STALE,
    StaleEntry,
    render_staleness_markdown,
    stale_controls,
)


TODAY = date(2026, 7, 24)


def _inv(*controls: dict) -> ControlInventory:
    return ControlInventory.from_dict({"controls": list(controls)})


def test_default_max_age_is_180_days():
    # Anchor the auditor-relevant constant. Silent changes to this default
    # would alter what freshness posture we recommend, so lock it here.
    assert DEFAULT_MAX_AGE_DAYS == 180


def test_returns_empty_when_all_controls_fresh():
    inv = _inv(
        {"id": "CC1.1", "status": "implemented", "last_review": "2026-06-01"},
        {"id": "CC6.1", "status": "partial", "last_review": "2026-05-15"},
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    assert entries == []


def test_flags_controls_older_than_threshold():
    inv = _inv(
        {"id": "CC1.1", "status": "implemented", "last_review": "2025-01-01"},
        {"id": "CC6.1", "status": "implemented", "last_review": "2026-06-01"},
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    assert len(entries) == 1
    e = entries[0]
    assert e.control.id == "CC1.1"
    assert e.reason == REASON_STALE
    assert e.is_stale()
    # 2026-07-24 minus 2025-01-01 = 574 days.
    assert e.days_since_review == 569
    assert e.last_review_raw == "2025-01-01"


def test_boundary_exactly_threshold_is_not_stale():
    # 180 days ago -> exactly on the boundary, must not be flagged.
    exact = date(2026, 1, 25).isoformat()  # 2026-07-24 - 2026-01-25 = 180 days
    inv = _inv({"id": "CC1.1", "status": "implemented", "last_review": exact})
    assert stale_controls(inv, max_age_days=180, today=TODAY) == []
    # One day older, however, must be.
    older = date(2026, 1, 24).isoformat()  # 181 days
    inv2 = _inv({"id": "CC1.1", "status": "implemented", "last_review": older})
    entries = stale_controls(inv2, max_age_days=180, today=TODAY)
    assert len(entries) == 1
    assert entries[0].days_since_review == 181


def test_ignores_planned_missing_and_not_applicable_statuses():
    # Planned/missing/N/A controls are not stale — they're gaps.
    inv = _inv(
        {"id": "CC1.1", "status": "planned", "last_review": "2020-01-01"},
        {"id": "CC1.2", "status": "missing", "last_review": "2020-01-01"},
        {"id": "CC1.3", "status": "not_applicable", "last_review": "2020-01-01"},
    )
    assert stale_controls(inv, max_age_days=180, today=TODAY) == []


def test_implemented_control_missing_last_review_is_flagged():
    inv = _inv(
        {"id": "CC1.1", "status": "implemented"},  # no last_review at all
        {"id": "CC1.2", "status": "partial", "last_review": ""},  # empty string
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    assert len(entries) == 2
    assert {e.reason for e in entries} == {REASON_NO_REVIEW_DATE}
    assert all(e.days_since_review is None for e in entries)
    assert all(e.last_review_raw == "" for e in entries)


def test_invalid_review_date_is_flagged_with_verbatim_value():
    inv = _inv(
        {"id": "CC1.1", "status": "implemented", "last_review": "not-a-date"},
        {"id": "CC1.2", "status": "implemented", "last_review": "2026-13-40"},
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    reasons = [e.reason for e in entries]
    assert reasons == [REASON_INVALID_REVIEW_DATE, REASON_INVALID_REVIEW_DATE]
    raws = sorted(e.last_review_raw for e in entries)
    assert raws == ["2026-13-40", "not-a-date"]


def test_sort_order_stale_first_then_no_date_then_invalid():
    inv = _inv(
        {"id": "CC1.1", "status": "implemented", "last_review": "invalid"},
        {"id": "CC1.2", "status": "implemented"},
        {"id": "CC1.3", "status": "implemented", "last_review": "2024-01-01"},
        {"id": "CC1.4", "status": "implemented", "last_review": "2025-01-01"},
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    reasons = [e.reason for e in entries]
    assert reasons == [
        REASON_STALE,           # CC1.3 (~935 days)
        REASON_STALE,           # CC1.4 (~569 days)
        REASON_NO_REVIEW_DATE,  # CC1.2
        REASON_INVALID_REVIEW_DATE,  # CC1.1
    ]
    # Within stale, oldest first.
    assert entries[0].control.id == "CC1.3"
    assert entries[1].control.id == "CC1.4"


def test_custom_max_age_days_honored():
    inv = _inv(
        {"id": "CC1.1", "status": "implemented", "last_review": "2026-05-01"},
    )
    # 2026-05-01 -> 2026-07-24 = 84 days. Fresh at 180, stale at 60.
    assert stale_controls(inv, max_age_days=180, today=TODAY) == []
    entries = stale_controls(inv, max_age_days=60, today=TODAY)
    assert len(entries) == 1
    assert entries[0].days_since_review == 84


def test_yaml_date_object_is_supported():
    # yaml.safe_load turns unquoted YYYY-MM-DD into a datetime.date object.
    inv = _inv(
        {"id": "CC1.1", "status": "implemented", "last_review": date(2025, 1, 1)},
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    assert len(entries) == 1
    assert entries[0].days_since_review == 569
    assert entries[0].last_review_raw == "2025-01-01"


def test_negative_max_age_days_raises():
    inv = _inv({"id": "CC1.1", "status": "implemented", "last_review": "2026-01-01"})
    with pytest.raises(ValueError):
        stale_controls(inv, max_age_days=-1, today=TODAY)


def test_render_all_clear_when_no_entries():
    md = render_staleness_markdown([], max_age_days=180, today=TODAY)
    assert "SOC 2 Evidence Freshness Report" in md
    assert "As of 2026-07-24" in md
    assert "threshold: 180 days" in md
    # A hiring manager reading the report gets a clear pass signal.
    assert "within the last 180 days" in md
    # No table when nothing to flag.
    assert "| ID |" not in md


def test_render_includes_flagged_table_with_all_reason_kinds():
    inv = _inv(
        {
            "id": "CC1.1",
            "title": "Ethics policy",
            "status": "implemented",
            "owner": "CEO",
            "last_review": "2024-01-01",
        },
        {
            "id": "CC1.2",
            "title": "Board oversight",
            "status": "implemented",
            # no last_review
        },
        {
            "id": "CC1.3",
            "title": "Reporting lines",
            "status": "implemented",
            "last_review": "not-a-date",
        },
    )
    entries = stale_controls(inv, max_age_days=180, today=TODAY)
    md = render_staleness_markdown(entries, max_age_days=180, today=TODAY)

    # Header + summary + table + fix section.
    assert "**3 control(s)** flagged." in md
    assert "| ID | Title | Owner | Last review | Days ago | Reason |" in md
    # Each row present.
    assert "| CC1.1 | Ethics policy | CEO | 2024-01-01 |" in md
    assert "| CC1.2 | Board oversight | _unassigned_ | — |" in md
    assert "| CC1.3 | Reporting lines | _unassigned_ | not-a-date |" in md
    # Reason phrasing.
    assert "| stale |" in md
    assert "| no review date |" in md
    assert "invalid date `not-a-date`" in md
    # Guidance for humans reading the report.
    assert "## Fixing this" in md


def test_stale_entry_is_immutable():
    # Freezing the dataclass makes downstream code safer — you can't
    # accidentally mutate a reported entry after the fact (e.g. while
    # rendering).
    from dataclasses import FrozenInstanceError

    from soc2_tracker.model import Control

    e = StaleEntry(
        Control(id="CC1.1", status="implemented"),
        REASON_STALE,
        200,
        "2025-01-01",
    )
    with pytest.raises(FrozenInstanceError):
        e.days_since_review = 42  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        e.reason = REASON_NO_REVIEW_DATE  # type: ignore[misc]
