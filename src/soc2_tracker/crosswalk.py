"""SOC 2 ↔ ISO 27001:2022 Annex A ↔ NIST CSF 2.0 crosswalk.

This module ships a static mapping between the three most-common frameworks
an SMB gets asked to speak. It is *not* an authoritative auditor-grade mapping
(no such thing exists — auditors have opinions), but it is a defensible
starting point drawn from AICPA guidance and the NIST/ISO published crosswalks.

The goal is to answer, in one page: "we did the work for SOC 2 CC6.1 — what do
we also get to check off for ISO 27001 and NIST CSF?"

Data is intentionally hand-curated (not scraped) so a reviewer can see which
mappings we assert vs. which we intentionally leave blank. Where a SOC 2
criterion has no clean cross-framework equivalent, the value is an empty tuple
rather than a stretched match.

References:
- AICPA TSP Section 100 (2017, revised 2022)
- ISO/IEC 27001:2022 Annex A (93 controls; A.5 Organizational, A.6 People,
  A.7 Physical, A.8 Technological)
- NIST CSF 2.0 (Feb 2024): functions GV, ID, PR, DE, RS, RC
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class CrosswalkRow:
    soc2_id: str
    soc2_title: str
    iso27001: tuple[str, ...]
    nist_csf: tuple[str, ...]

    def has_mapping(self) -> bool:
        return bool(self.iso27001) or bool(self.nist_csf)


# Ordered list — rendering keeps SOC 2 order (CC1 → CC9, then A/C/PI/P).
# ISO refs use "A.<clause>.<control>"; NIST refs use "<FUNCTION>.<CATEGORY>-<ID>".
_ROWS: tuple[CrosswalkRow, ...] = (
    # --- CC1 Control Environment ---
    CrosswalkRow(
        "CC1.1",
        "Demonstrates commitment to integrity and ethical values",
        ("A.5.1", "A.6.2", "A.6.4"),
        ("GV.OC-01", "GV.OC-02"),
    ),
    CrosswalkRow(
        "CC1.2",
        "Board independence and oversight",
        ("A.5.2", "A.5.4"),
        ("GV.RR-01", "GV.RR-02"),
    ),
    CrosswalkRow(
        "CC1.3",
        "Establishes structures, reporting lines, authorities, responsibilities",
        ("A.5.2", "A.5.3"),
        ("GV.RR-02",),
    ),
    CrosswalkRow(
        "CC1.4",
        "Demonstrates commitment to competence",
        ("A.6.3",),
        ("PR.AT-01", "PR.AT-02"),
    ),
    CrosswalkRow(
        "CC1.5",
        "Enforces accountability",
        ("A.5.4", "A.6.4"),
        ("GV.RR-04",),
    ),
    # --- CC2 Communication and Information ---
    CrosswalkRow(
        "CC2.1",
        "Uses relevant, quality information (internal)",
        ("A.5.1", "A.5.4"),
        ("GV.OC-03", "GV.RR-01"),
    ),
    CrosswalkRow(
        "CC2.2",
        "Communicates internally",
        ("A.5.1", "A.6.3"),
        ("GV.RR-04", "PR.AT-01"),
    ),
    CrosswalkRow(
        "CC2.3",
        "Communicates externally",
        ("A.5.19", "A.5.20", "A.5.21"),
        ("GV.SC-01", "GV.SC-05"),
    ),
    # --- CC3 Risk Assessment ---
    CrosswalkRow(
        "CC3.1",
        "Specifies suitable objectives",
        ("A.5.1",),
        ("GV.OC-01",),
    ),
    CrosswalkRow(
        "CC3.2",
        "Identifies and analyzes risk",
        ("A.5.7",),  # threat intelligence; 27001 clause 6.1 sits outside Annex A
        ("ID.RA-01", "ID.RA-03", "ID.RA-04"),
    ),
    CrosswalkRow(
        "CC3.3",
        "Considers potential for fraud",
        (),  # ISO addresses via 6.1 risk assessment, no direct Annex A control
        ("ID.RA-03", "ID.RA-04"),
    ),
    CrosswalkRow(
        "CC3.4",
        "Identifies and assesses changes",
        ("A.8.32",),
        ("ID.IM-01", "ID.IM-03"),
    ),
    # --- CC4 Monitoring Activities ---
    CrosswalkRow(
        "CC4.1",
        "Selects, develops, and performs ongoing and separate evaluations",
        ("A.5.35", "A.5.36"),
        ("ID.IM-01", "DE.CM-01"),
    ),
    CrosswalkRow(
        "CC4.2",
        "Evaluates and communicates control deficiencies",
        ("A.5.6", "A.5.36"),
        ("ID.IM-02", "RS.CO-02"),
    ),
    # --- CC5 Control Activities ---
    CrosswalkRow(
        "CC5.1",
        "Selects and develops control activities",
        ("A.5.1",),
        ("PR.PS-01",),
    ),
    CrosswalkRow(
        "CC5.2",
        "Selects and develops general controls over technology",
        ("A.8.9", "A.8.32"),
        ("PR.PS-01", "PR.PS-06"),
    ),
    CrosswalkRow(
        "CC5.3",
        "Deploys through policies and procedures",
        ("A.5.1", "A.5.37"),
        ("GV.PO-01",),
    ),
    # --- CC6 Logical and Physical Access ---
    CrosswalkRow(
        "CC6.1",
        "Logical access controls",
        ("A.5.15", "A.8.2", "A.8.3", "A.8.5"),
        ("PR.AA-01", "PR.AA-03", "PR.AA-05"),
    ),
    CrosswalkRow(
        "CC6.2",
        "User access provisioning and deprovisioning",
        ("A.5.16", "A.5.18"),
        ("PR.AA-01", "PR.AA-05"),
    ),
    CrosswalkRow(
        "CC6.3",
        "Periodic access reviews",
        ("A.5.18",),
        ("PR.AA-05",),
    ),
    CrosswalkRow(
        "CC6.4",
        "Restricts physical access",
        ("A.7.1", "A.7.2", "A.7.3", "A.7.4"),
        ("PR.AA-06",),
    ),
    CrosswalkRow(
        "CC6.5",
        "Discontinues logical/physical protections on data disposal",
        ("A.7.14", "A.8.10"),
        ("PR.DS-11",),
    ),
    CrosswalkRow(
        "CC6.6",
        "Encryption of data at rest and in transit",
        ("A.8.24",),
        ("PR.DS-01", "PR.DS-02"),
    ),
    CrosswalkRow(
        "CC6.7",
        "Secure transmission, movement, and removal of information",
        ("A.5.14", "A.8.10", "A.8.20"),
        ("PR.DS-02", "PR.DS-11"),
    ),
    CrosswalkRow(
        "CC6.8",
        "Prevents unauthorized or malicious software",
        ("A.8.7", "A.8.19"),
        ("PR.PS-05", "DE.CM-09"),
    ),
    # --- CC7 System Operations ---
    CrosswalkRow(
        "CC7.1",
        "Detects and monitors introduction of new vulnerabilities",
        ("A.8.8", "A.8.9"),
        ("ID.RA-01", "PR.PS-01"),
    ),
    CrosswalkRow(
        "CC7.2",
        "Monitors system components for anomalies indicative of malicious acts",
        ("A.8.15", "A.8.16"),
        ("DE.CM-01", "DE.CM-06", "DE.AE-02"),
    ),
    CrosswalkRow(
        "CC7.3",
        "Evaluates security events to determine whether they represent incidents",
        ("A.5.25",),
        ("DE.AE-02", "DE.AE-03", "RS.AN-03"),
    ),
    CrosswalkRow(
        "CC7.4",
        "Responds to identified security incidents",
        ("A.5.24", "A.5.26"),
        ("RS.MA-01", "RS.MA-04", "RS.MI-01"),
    ),
    CrosswalkRow(
        "CC7.5",
        "Identifies, develops, and implements activities to recover",
        ("A.5.27", "A.5.29", "A.5.30"),
        ("RC.RP-01", "RC.RP-03", "RC.RP-05"),
    ),
    # --- CC8 Change Management ---
    CrosswalkRow(
        "CC8.1",
        "Authorizes, designs, develops, and implements changes",
        ("A.8.31", "A.8.32"),
        ("PR.PS-06", "ID.IM-01"),
    ),
    # --- CC9 Risk Mitigation ---
    CrosswalkRow(
        "CC9.1",
        "Identifies, selects, and develops risk-mitigation activities",
        ("A.5.29", "A.5.30", "A.5.7"),
        ("GV.RM-01", "GV.RM-02", "ID.RA-06"),
    ),
    CrosswalkRow(
        "CC9.2",
        "Assesses and manages risks associated with vendors and business partners",
        ("A.5.19", "A.5.20", "A.5.21", "A.5.22"),
        ("GV.SC-01", "GV.SC-05", "GV.SC-06", "GV.SC-07"),
    ),
    # --- A1 Availability ---
    CrosswalkRow(
        "A1.1",
        "Maintains, monitors, and evaluates current processing capacity",
        ("A.8.6",),
        ("ID.AM-08", "PR.IR-04"),
    ),
    CrosswalkRow(
        "A1.2",
        "Environmental protections, backup, and recovery",
        ("A.7.11", "A.7.12", "A.8.13", "A.8.14"),
        ("PR.DS-11", "PR.IR-03", "RC.RP-05"),
    ),
    CrosswalkRow(
        "A1.3",
        "Tests recovery plan procedures",
        ("A.5.30",),
        ("ID.IM-02", "RC.RP-05"),
    ),
    # --- C1 Confidentiality ---
    CrosswalkRow(
        "C1.1",
        "Identifies and maintains confidential information",
        ("A.5.12", "A.5.13"),
        ("GV.OC-03", "ID.AM-05"),
    ),
    CrosswalkRow(
        "C1.2",
        "Disposes of confidential information",
        ("A.7.14", "A.8.10"),
        ("PR.DS-11",),
    ),
    # --- PI1 Processing Integrity ---
    CrosswalkRow(
        "PI1.1",
        "Obtains or generates relevant, quality data about processing objectives",
        ("A.5.34",),
        ("GV.OC-03",),
    ),
    CrosswalkRow(
        "PI1.2",
        "Data input controls",
        ("A.8.4", "A.8.26"),
        ("PR.PS-01",),
    ),
    CrosswalkRow(
        "PI1.3",
        "System processing controls",
        ("A.8.26", "A.8.29"),
        ("PR.PS-01", "PR.PS-06"),
    ),
    CrosswalkRow(
        "PI1.4",
        "Data output controls",
        ("A.5.14", "A.8.26"),
        ("PR.DS-02",),
    ),
    CrosswalkRow(
        "PI1.5",
        "Data storage and completeness of processing",
        ("A.8.13", "A.8.29"),
        ("PR.DS-01", "PR.DS-11"),
    ),
    # --- Privacy — kept intentionally small; P1–P8 has extensive sub-criteria
    # that overlap GDPR/CCPA scoping decisions. We include only the top-level
    # mappings for the most-cited criteria.
    CrosswalkRow(
        "P1.1",
        "Notice and communication of privacy commitments",
        ("A.5.34",),
        ("GV.OC-02",),
    ),
    CrosswalkRow(
        "P4.1",
        "Collection of personal information limited to identified purposes",
        ("A.5.34", "A.5.12"),
        ("GV.OC-03", "ID.AM-05"),
    ),
    CrosswalkRow(
        "P6.1",
        "Disclosure of personal information limited to identified purposes",
        ("A.5.14", "A.5.34"),
        ("PR.DS-02",),
    ),
    CrosswalkRow(
        "P8.1",
        "Handling privacy inquiries, complaints, and disputes",
        ("A.5.34", "A.5.24"),
        ("RS.CO-02",),
    ),
)


def rows() -> tuple[CrosswalkRow, ...]:
    """Return all crosswalk rows in canonical (SOC 2) order."""
    return _ROWS


def filter_by_ids(ids: Iterable[str]) -> list[CrosswalkRow]:
    """Return the subset of rows whose SOC 2 id is in `ids` (preserves canonical order)."""
    wanted = set(ids)
    return [r for r in _ROWS if r.soc2_id in wanted]


VALID_FRAMEWORKS = {"iso27001", "nistcsf", "all"}


def render_crosswalk_markdown(
    inventory_ids: Iterable[str] | None = None,
    framework: str = "all",
) -> str:
    """Render the crosswalk as a Markdown document.

    Args:
        inventory_ids: If provided, restrict output to these SOC 2 ids. Useful
            when a user only cares about the controls in their inventory.
        framework: One of "iso27001", "nistcsf", or "all". Controls which
            columns appear.
    """
    if framework not in VALID_FRAMEWORKS:
        raise ValueError(
            f"framework must be one of {sorted(VALID_FRAMEWORKS)}, got {framework!r}"
        )

    selected = filter_by_ids(inventory_ids) if inventory_ids is not None else list(_ROWS)

    lines: list[str] = []
    lines.append("# SOC 2 ↔ ISO 27001 ↔ NIST CSF crosswalk")
    lines.append("")
    lines.append(
        "Side-by-side mapping between SOC 2 Trust Services Criteria, "
        "ISO/IEC 27001:2022 Annex A controls, and NIST CSF 2.0 subcategories."
    )
    lines.append("")
    lines.append(
        "> **Scope**: This is a starting-point mapping curated from AICPA and NIST "
        "guidance, not an auditor-grade attestation. Where a SOC 2 criterion has no "
        "clean cross-framework equivalent, the cell is left blank rather than stretched."
    )
    lines.append("")

    if inventory_ids is not None:
        lines.append(
            f"_Filtered to {len(selected)} control(s) present in your inventory._"
        )
        lines.append("")

    # Header
    header = ["SOC 2", "Title"]
    if framework in ("all", "iso27001"):
        header.append("ISO 27001:2022 Annex A")
    if framework in ("all", "nistcsf"):
        header.append("NIST CSF 2.0")
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "|".join("---" for _ in header) + "|")

    for row in selected:
        cells = [row.soc2_id, row.soc2_title]
        if framework in ("all", "iso27001"):
            cells.append(", ".join(row.iso27001) if row.iso27001 else "—")
        if framework in ("all", "nistcsf"):
            cells.append(", ".join(row.nist_csf) if row.nist_csf else "—")
        lines.append("| " + " | ".join(cells) + " |")

    lines.append("")
    lines.append("## Reading this table")
    lines.append("")
    lines.append(
        "- **ISO 27001** references are Annex A controls (e.g. `A.8.24` = "
        "Use of cryptography). Some SOC 2 criteria map primarily to the ISO "
        "management-clause requirements (e.g. clause 6.1 risk assessment) which "
        "live outside Annex A — those cells show only the closest Annex A control."
    )
    lines.append(
        "- **NIST CSF** references are 2.0 subcategories in `FUNCTION.CATEGORY-ID` "
        "form (e.g. `PR.AA-01` = Identities and credentials for authorized users, "
        "services, and hardware are managed by the organization)."
    )
    lines.append(
        "- A dash (`—`) means the closest equivalent is weaker than a defensible "
        "one-to-one match. Do not backfill it just to make the table complete."
    )

    return "\n".join(lines) + "\n"


__all__ = [
    "CrosswalkRow",
    "VALID_FRAMEWORKS",
    "filter_by_ids",
    "render_crosswalk_markdown",
    "rows",
]
