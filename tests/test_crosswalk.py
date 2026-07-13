"""Tests for the SOC 2 ↔ ISO 27001 ↔ NIST CSF crosswalk."""

from __future__ import annotations

import re

import pytest

from soc2_tracker.crosswalk import (
    VALID_FRAMEWORKS,
    CrosswalkRow,
    filter_by_ids,
    render_crosswalk_markdown,
    rows,
)


# Regex sanity checks for the mapping data. These catch typos like "PR.AA_01"
# or "A.05.15" — hand-curated tables drift, so we lock the format.
ISO_PATTERN = re.compile(r"^A\.\d+\.\d+$")
NIST_PATTERN = re.compile(r"^(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}-\d{2}$")


def test_rows_is_non_empty_and_ordered_by_soc2_family():
    all_rows = rows()
    assert len(all_rows) >= 30, "crosswalk should cover >=30 SOC 2 criteria"
    # First row must be a CC1.x — canonical SOC 2 ordering starts there.
    assert all_rows[0].soc2_id.startswith("CC1"), all_rows[0].soc2_id


def test_soc2_ids_are_unique():
    ids = [r.soc2_id for r in rows()]
    assert len(ids) == len(set(ids)), "duplicate SOC 2 id in crosswalk"


def test_iso_references_match_annex_a_format():
    for r in rows():
        for ref in r.iso27001:
            assert ISO_PATTERN.match(ref), f"{r.soc2_id}: bad ISO ref {ref!r}"


def test_nist_references_match_csf_2_format():
    for r in rows():
        for ref in r.nist_csf:
            assert NIST_PATTERN.match(ref), f"{r.soc2_id}: bad NIST ref {ref!r}"


def test_no_row_is_completely_empty():
    # If a row exists it should map to *something* — otherwise it's noise.
    # Some rows may legitimately map to only one framework, and that's OK.
    for r in rows():
        assert r.has_mapping(), f"{r.soc2_id} maps to neither ISO nor NIST"


def test_core_cc6_1_mapping_is_correct():
    # Sanity anchor: CC6.1 logical access controls should map to A.5.15,
    # A.8.2, A.8.3, A.8.5 and NIST PR.AA-01. If someone accidentally rewrites
    # the mapping data this catches the regression.
    [cc61] = [r for r in rows() if r.soc2_id == "CC6.1"]
    assert "A.5.15" in cc61.iso27001
    assert "A.8.5" in cc61.iso27001
    assert "PR.AA-01" in cc61.nist_csf


def test_cc6_6_encryption_maps_to_a_8_24():
    # A.8.24 (Use of cryptography) is the only ISO Annex A control that
    # directly covers encryption.
    [cc66] = [r for r in rows() if r.soc2_id == "CC6.6"]
    assert cc66.iso27001 == ("A.8.24",)


def test_cc7_3_incident_evaluation_maps_to_a_5_25():
    [cc73] = [r for r in rows() if r.soc2_id == "CC7.3"]
    assert "A.5.25" in cc73.iso27001


def test_filter_by_ids_preserves_canonical_order():
    subset = filter_by_ids(["CC7.2", "CC1.1", "CC6.1"])
    ids = [r.soc2_id for r in subset]
    # Canonical order is CC1, CC6, CC7 — not the input order.
    assert ids == ["CC1.1", "CC6.1", "CC7.2"], ids


def test_filter_by_ids_ignores_unknowns():
    subset = filter_by_ids(["CC6.1", "NOT-A-REAL-ID"])
    ids = [r.soc2_id for r in subset]
    assert ids == ["CC6.1"]


def test_render_default_all_frameworks_includes_all_columns():
    md = render_crosswalk_markdown()
    assert "# SOC 2 ↔ ISO 27001 ↔ NIST CSF crosswalk" in md
    assert "ISO 27001:2022 Annex A" in md
    assert "NIST CSF 2.0" in md
    # Every mapped row must appear.
    for r in rows():
        assert r.soc2_id in md


def _table_header(md: str) -> str:
    # The first line beginning with "| SOC 2" is the table header.
    for line in md.splitlines():
        if line.startswith("| SOC 2"):
            return line
    raise AssertionError("no table header found in rendered markdown")


def test_render_iso27001_only_omits_nist_column():
    md = render_crosswalk_markdown(framework="iso27001")
    header = _table_header(md)
    assert "ISO 27001" in header
    assert "NIST CSF" not in header


def test_render_nistcsf_only_omits_iso_column():
    md = render_crosswalk_markdown(framework="nistcsf")
    header = _table_header(md)
    assert "NIST CSF" in header
    assert "ISO 27001" not in header


def test_render_filtered_to_inventory_ids():
    md = render_crosswalk_markdown(inventory_ids=["CC6.1", "CC6.6"])
    assert "CC6.1" in md
    assert "CC6.6" in md
    # A control we didn't ask for must not appear.
    assert "CC1.1" not in md
    assert "Filtered to 2 control" in md


def test_render_rejects_unknown_framework():
    with pytest.raises(ValueError):
        render_crosswalk_markdown(framework="pci-dss")


def test_render_table_has_valid_markdown_pipe_structure():
    md = render_crosswalk_markdown()
    body_lines = [ln for ln in md.splitlines() if ln.startswith("|")]
    # Header + separator + one row per crosswalk entry.
    assert len(body_lines) == 2 + len(rows())
    # Every row must have exactly 4 pipe-separators (5 columns) for framework=all.
    for line in body_lines:
        assert line.count("|") == 5, f"malformed row: {line}"


def test_valid_frameworks_are_the_three_declared():
    assert VALID_FRAMEWORKS == {"iso27001", "nistcsf", "all"}


def test_crosswalkrow_has_mapping_semantics():
    empty = CrosswalkRow("X1.1", "empty", (), ())
    assert not empty.has_mapping()
    iso_only = CrosswalkRow("X1.2", "iso only", ("A.5.1",), ())
    assert iso_only.has_mapping()
    nist_only = CrosswalkRow("X1.3", "nist only", (), ("PR.PS-01",))
    assert nist_only.has_mapping()
