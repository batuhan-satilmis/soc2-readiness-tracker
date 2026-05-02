# SOC 2 Readiness Report

_Generated 2026-05-02_

## Executive Summary

- **Readiness**: **75%** (weighted by control impact)
- **Implemented**: 13
- **Partial**: 7
- **Planned**: 1
- **Missing**: 1
- **Not applicable**: 1

## Highest-impact gaps

| ID | Title | Status | Owner |
|---|---|---|---|
| CC6.2 | User access provisioning and deprovisioning | 🟡 partial | CTO |
| CC6.3 | Periodic access reviews | ❌ missing | CTO |
| CC6.8 | Prevent and detect unauthorized changes to system components | 🟡 partial | CTO |
| CC7.2 | Anomaly detection and monitoring | 🟡 partial | CTO |
| CC8.1 | Authorize, design, develop, configure, document, test, approve and implement changes | 🟡 partial | CTO |

## Status by category

### Availability (1/2 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| A1.1 | Capacity planning | 🔵 planned | CTO | — |
| A1.2 | System recoverability | ✅ implemented | CTO | docs/dr-procedures.md |

### Change Management (0/1 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC8.1 | Authorize, design, develop, configure, document, test, approve and implement changes | 🟡 partial | CTO | — |

### Communication (1/2 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC2.1 | Internal communication of objectives and responsibilities | 🟡 partial | CEO | docs/team-handbook.md |
| CC2.2 | External communication for service commitments | ✅ implemented | CEO | https://forsmantech.com/sla |

### Confidentiality (2/2 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| C1.1 | Identification and protection of confidential information | ✅ implemented | CTO | docs/data-classification.md |
| C1.2 | Disposal of confidential information | ✅ implemented | CTO | docs/data-disposal-policy.md |

### Control Environment (1/1 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC1.1 | Demonstrates commitment to integrity and ethical values | ✅ implemented | CEO | docs/code-of-conduct.md |
| CC1.2 | Board independence and oversight | — not_applicable | CEO | — |

### Logical & Physical Access (3/6 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC6.1 | Logical access controls | ✅ implemented | CTO | https://github.com/batuhan-satilmis/forsman-crm-showcase/blob/main/SECURITY.md |
| CC6.2 | User access provisioning and deprovisioning | 🟡 partial | CTO | — |
| CC6.3 | Periodic access reviews | ❌ missing | CTO | — |
| CC6.6 | Encryption of data at rest and in transit | ✅ implemented | CTO | https://github.com/batuhan-satilmis/forsman-crm-showcase/blob/main/SECURITY.md#data-protection |
| CC6.7 | Secure transmission and disposal of data | ✅ implemented | CTO | docs/data-disposal-policy.md |
| CC6.8 | Prevent and detect unauthorized changes to system components | 🟡 partial | CTO | — |

### Monitoring (0/1 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC4.1 | Selects and develops monitoring activities | 🟡 partial | CTO | — |

### Risk Assessment (1/1 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC3.1 | Identifies and analyzes risks to objectives | ✅ implemented | CTO | docs/risk-register.md |

### Risk Mitigation (1/2 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC9.1 | Identify, select, and develop risk mitigation activities | ✅ implemented | CEO | docs/risk-register.md |
| CC9.2 | Assess and manage risks from vendors / business partners | 🟡 partial | CEO | — |

### System Operations (3/4 implemented)

| ID | Title | Status | Owner | Evidence |
|---|---|---|---|---|
| CC7.1 | Detects malicious software and unauthorized changes | ✅ implemented | CTO | docs/edr-deployment.md |
| CC7.2 | Anomaly detection and monitoring | 🟡 partial | CTO | — |
| CC7.3 | Incident response process | ✅ implemented | CTO | https://github.com/batuhan-satilmis/incident-response-playbook |
| CC7.4 | Recovery from incidents | ✅ implemented | CTO | docs/dr-procedures.md |

## Action items

- [ ] **CC2.1** (partial) — Internal communication of objectives and responsibilities. Owner: CEO.
  - Handbook exists; quarterly all-hands not yet established.
- [ ] **CC4.1** (partial) — Selects and develops monitoring activities. Owner: CTO.
  - Application monitoring in place; need documented quarterly review cadence.
- [ ] **CC6.2** (partial) — User access provisioning and deprovisioning. Owner: CTO.
  - Provisioning automated. Deprovisioning checklist exists; need to add 24h SLA tracking.
- [ ] **CC6.3** (missing) — Periodic access reviews. Owner: CTO.
  - No formal access-review cadence yet. Plan to start quarterly in Q3.
- [ ] **CC6.8** (partial) — Prevent and detect unauthorized changes to system components. Owner: CTO.
  - EDR on workstations. Need centralized integrity monitoring on production.
- [ ] **CC7.2** (partial) — Anomaly detection and monitoring. Owner: CTO.
  - App-level alerting exists. Cloud-config drift alerting is on roadmap.
- [ ] **CC8.1** (partial) — Authorize, design, develop, configure, document, test, approve and implement changes. Owner: CTO.
  - Code review required for all PRs; production changes require additional sign-off. Need to formalize change-record retention.
- [ ] **CC9.2** (partial) — Assess and manage risks from vendors / business partners. Owner: CEO.
  - Vendor inventory exists. Need to add annual review cycle.
- [ ] **A1.1** (planned) — Capacity planning. Owner: CTO.
  - Quarterly capacity review planned starting Q3 2026.
