"""Markdown readiness-report renderer."""

from __future__ import annotations

from datetime import datetime, timezone

from soc2_tracker.model import ControlInventory


_STATUS_EMOJI = {
    "implemented": "✅",
    "partial": "🟡",
    "planned": "🔵",
    "not_applicable": "—",
    "missing": "❌",
}


def render_markdown(inv: ControlInventory) -> str:
    counts = inv.by_status()
    pct = inv.readiness_percent()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    lines: list[str] = []
    lines.append("# SOC 2 Readiness Report")
    lines.append("")
    lines.append(f"_Generated {now}_")
    lines.append("")
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(f"- **Readiness**: **{pct}%** (weighted by control impact)")
    lines.append(f"- **Implemented**: {counts['implemented']}")
    lines.append(f"- **Partial**: {counts['partial']}")
    lines.append(f"- **Planned**: {counts['planned']}")
    lines.append(f"- **Missing**: {counts['missing']}")
    lines.append(f"- **Not applicable**: {counts['not_applicable']}")
    lines.append("")

    gaps = inv.top_gaps(5)
    if gaps:
        lines.append("## Highest-impact gaps")
        lines.append("")
        lines.append("| ID | Title | Status | Owner |")
        lines.append("|---|---|---|---|")
        for c in gaps:
            lines.append(
                f"| {c.id} | {c.title} | "
                f"{_STATUS_EMOJI[c.status]} {c.status} | {c.owner or '_unassigned_'} |"
            )
        lines.append("")

    lines.append("## Status by category")
    lines.append("")
    by_cat = inv.by_category()
    for category, controls in sorted(by_cat.items()):
        impl = sum(1 for c in controls if c.status == "implemented")
        total = sum(1 for c in controls if c.status != "not_applicable")
        rate = f"{impl}/{total}" if total else f"{impl}/—"
        lines.append(f"### {category} ({rate} implemented)")
        lines.append("")
        lines.append("| ID | Title | Status | Owner | Evidence |")
        lines.append("|---|---|---|---|---|")
        for c in controls:
            ev = c.evidence or "—"
            lines.append(
                f"| {c.id} | {c.title} | "
                f"{_STATUS_EMOJI[c.status]} {c.status} | "
                f"{c.owner or '_unassigned_'} | {ev} |"
            )
        lines.append("")

    # Action items
    actions = [c for c in inv.controls if c.status in ("missing", "partial", "planned")]
    if actions:
        lines.append("## Action items")
        lines.append("")
        for c in actions:
            owner = c.owner or "_unassigned_"
            lines.append(f"- [ ] **{c.id}** ({c.status}) — {c.title}. Owner: {owner}.")
            if c.notes:
                lines.append(f"  - {c.notes}")
        lines.append("")

    return "\n".join(lines)
