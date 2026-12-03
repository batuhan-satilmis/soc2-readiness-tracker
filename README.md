# soc2-readiness-tracker

[![CI](https://github.com/batuhan-satilmis/soc2-readiness-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/batuhan-satilmis/soc2-readiness-tracker/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![SOC 2](https://img.shields.io/badge/SOC%202-Trust%20Services%20Criteria-blue.svg)](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2)

> A lightweight, file-based SOC 2 readiness tracker for SMBs that want to know **exactly where they stand** before committing to a compliance automation platform. Markdown + YAML control inventory; a small Python tool that produces an executive-friendly readiness report.

```
$ soc2-tracker report --controls controls.yaml --out readiness.md
SOC 2 readiness summary
  Implemented: 18/45 (40%)
  Partial:     12
  Planned:      9
  Missing:      6

Highest-impact missing controls:
  CC6.1   Logical access controls
  CC7.2   Anomaly detection / monitoring
  CC8.1   Change-management process

Report written to readiness.md
```

---

## Why this exists

Small companies that get asked for a SOC 2 report tend to hit the same wall:

1. Someone asks "what does SOC 2 cost?"
2. A compliance automation platform (Vanta, Drata, Secureframe) is a significant annual commitment.
3. Nobody knows whether the company is 20% ready or 80% ready.
4. So nobody knows whether the platform fee is worth it yet.

A small, opinionated tracker fills that gap. It's not an audit replacement; it's a **gap analysis** that produces a report you can hand to leadership.

This tool **doesn't replace a SOC 2 platform** for organizations that need continuous monitoring and an auditor relationship — those platforms earn their fee. It does cover the gap between "we have nothing" and "we know what we need to fix first."

---

## Install

```bash
pip install -e .
```

Requires Python 3.11+.

## Quickstart

```bash
# 1. Copy the starter control inventory
cp examples/controls.example.yaml controls.yaml

# 2. Edit your status / evidence pointers per control
vim controls.yaml

# 3. Generate the readiness report
soc2-tracker report --controls controls.yaml --out readiness.md

# 4. (Optional) Export a SOC 2 ↔ ISO 27001 ↔ NIST CSF crosswalk
soc2-tracker crosswalk --controls controls.yaml --out crosswalk.md

# 5. (Optional) Flag stale evidence — implemented controls whose last_review is
#    older than the freshness threshold (default 180 days). Exits non-zero when
#    any control is flagged, so it can gate a CI check.
soc2-tracker stale --controls controls.yaml --out staleness.md
```

## Schema (controls.yaml)

```yaml
controls:
  - id: CC1.1
    category: Control Environment
    title: Demonstrates commitment to integrity and ethical values
    status: implemented        # implemented | partial | planned | not_applicable | missing
    owner: CEO
    evidence: docs/code-of-conduct.md
    last_review: 2026-04-15
    notes: "Code of Conduct signed by all employees during onboarding."

  - id: CC6.1
    category: Logical & Physical Access
    title: Logical access controls
    status: partial
    owner: VP Eng
    evidence: docs/iam-controls.md
    last_review: 2026-03-01
    notes: "RBAC implemented in app. Need to add Just-In-Time elevation for admins."

  - id: CC6.6
    category: Logical & Physical Access
    title: Encryption of data at rest and in transit
    status: implemented
    owner: VP Eng
    evidence: https://github.com/batuhan-satilmis/forsman-crm-showcase/blob/main/SECURITY.md#data-protection
```

## What gets reported

The Markdown report includes:

- **Executive summary**: counts by status, overall readiness percentage, weighted by control impact.
- **Top gaps**: missing or partial controls in the highest-impact categories (CC6 logical access, CC7 monitoring, CC8 change management).
- **Per-category status table**: Trust Services Criteria categories with implementation rate.
- **Action items**: every missing/partial control as a specific TODO with owner.
- **Evidence index**: every implemented control with a pointer to the documentation.

Sample output: [`examples/readiness.example.md`](./examples/readiness.example.md).

---

## Cross-framework mapping (crosswalk)

Many orgs pursuing SOC 2 also need to speak ISO 27001 or NIST CSF to a
different stakeholder (an EU customer for ISO, a US federal contract for
CSF). The `crosswalk` subcommand renders a side-by-side mapping table so a
control implemented once can be claimed against all three frameworks where
the mapping holds.

```bash
# Full mapping across all 3 frameworks (47 SOC 2 criteria)
soc2-tracker crosswalk --out crosswalk.md

# Just the criteria present in your inventory
soc2-tracker crosswalk --controls controls.yaml --out crosswalk.md

# Only one framework column (drops NIST CSF)
soc2-tracker crosswalk --framework iso27001 --out crosswalk.md
```

The mapping is hand-curated from AICPA TSP Section 100, ISO/IEC 27001:2022
Annex A, and NIST CSF 2.0. Where a SOC 2 criterion has no clean equivalent
(e.g. CC3.3 fraud considerations don't map directly to any ISO Annex A
control), the cell is left blank rather than stretched. Sample output:
[`examples/crosswalk.example.md`](./examples/crosswalk.example.md).

---

## Evidence freshness (`stale`)

SOC 2 Type II is an *observation window* — an implemented control with a
`last_review` from 500 days ago is an audit finding, not a control. The
`stale` subcommand flags every implemented or partial control whose
`last_review` is older than a configurable threshold (default 180 days),
plus any implemented/partial control with **no** review date at all.

```bash
# Fails (exit 1) if any implemented/partial control is stale.
soc2-tracker stale --controls controls.yaml

# Tighter cadence — quarterly access-review posture.
soc2-tracker stale --controls controls.yaml --max-age-days 90

# Write the report to a file for the readiness pack.
soc2-tracker stale --controls controls.yaml --out staleness.md
```

Rationale for excluding `planned`, `missing`, and `not_applicable` controls
from the freshness check: those represent gaps or scoping decisions, not
stale evidence, and are already covered by the readiness report's top-gaps
section. Status `not_applicable` in particular must be an explicit choice —
you cannot use it to silence a stale finding.

The non-zero exit code makes `stale` drop-in for a CI check: run it on
every merge to `main` and the pipeline turns red the moment a control
review lapses. Sample output:
[`examples/staleness.example.md`](./examples/staleness.example.md).

---

## What's covered

The control catalog ships with all five **Trust Services Criteria categories**:

| Category | Code | Coverage |
|---|---|---|
| Common Criteria — Control Environment | CC1.x | Full |
| Common Criteria — Communication | CC2.x | Full |
| Common Criteria — Risk Assessment | CC3.x | Full |
| Common Criteria — Monitoring | CC4.x | Full |
| Common Criteria — Control Activities | CC5.x | Full |
| Common Criteria — Logical Access | CC6.x | Full |
| Common Criteria — System Operations | CC7.x | Full |
| Common Criteria — Change Management | CC8.x | Full |
| Common Criteria — Risk Mitigation | CC9.x | Full |
| Availability | A1.x | Optional category |
| Confidentiality | C1.x | Optional category |
| Processing Integrity | PI1.x | Optional category |
| Privacy | P1–P8 | Optional category |

Most SOC 2 reports cover **Common Criteria + Availability + Confidentiality**. Privacy is opt-in and overlaps GDPR / CCPA scope.

---

## Status

This repo is in early development. The control catalog and Markdown rendering are working; the auto-evidence-collector module (pull last-commit dates from linked GitHub repos, etc.) is on the roadmap.

See [ROADMAP.md](./ROADMAP.md).

---

## Companion repos

- 🛡️ [forsman-crm-showcase](https://github.com/batuhan-satilmis/forsman-crm-showcase) — A worked example of security controls in a multi-tenant SaaS that is in closed beta.
- 🔍 [security-audit-toolkit](https://github.com/batuhan-satilmis/security-audit-toolkit) — Generates evidence for CC6.x logical-access controls.
- 🚨 [incident-response-playbook](https://github.com/batuhan-satilmis/incident-response-playbook) — Maps to CC7.3 incident-response controls.

## License

MIT
