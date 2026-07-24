# Roadmap

## Now

- [x] YAML control inventory schema
- [x] Markdown report renderer (executive summary, top gaps, status by category, action items)
- [x] CLI: `report` and `lint`
- [x] Example controls + rendered report
- [x] **Mapping export**: side-by-side mapping table SOC 2 ↔ ISO 27001 ↔ NIST CSF for orgs covering more than one framework.
- [x] **Evidence freshness check** (`soc2-tracker stale`): flags implemented/partial controls whose `last_review` is older than a threshold (or missing), with a non-zero exit code so it can gate CI.

## Next

- [ ] **Auto-evidence collector**: pull last-commit dates from linked GitHub repos, last-review dates from linked Notion pages, cert expiry from cloud-provider APIs.
- [ ] **HTML output** in addition to Markdown — for clients who prefer a printable PDF.
- [ ] **Drift detector**: compare today's report against a prior snapshot; surface controls that *regressed* in status (implemented → partial, partial → missing). Complements `stale`, which catches evidence age but not status changes.

## Later

- [ ] Web dashboard (Vite + React) with live filtering and chart of readiness over time.
- [ ] Pre-built control packs: HIPAA technical safeguards, ISO 27001 Annex A, NIST CSF subcategories.
