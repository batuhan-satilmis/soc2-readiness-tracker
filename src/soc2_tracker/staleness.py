"""Evidence-freshness ("staleness") check.

Auditors expect controls to be reviewed periodically — quarterly for access
reviews (CC6.3), semi-annually for most control activities, annually for
recovery testing (A1.3). A control marked ``implemented`` in the inventory
but with a ``last_review`` from 500 days ago is an audit finding, not a
control.

This module inspects the inventory's ``last_review`` field and flags every
implemented/partial control whose evidence is older than a configurable
threshold. It also flags implemented/partial controls with *no*
``last_review`` at all, because "we're doing it, but we've never recorded
when we reviewed it" fails a SOC 2 Type II observation window by default.

Controls in status ``planned``, ``missing``, or ``not_applicable`` are
intentionally excluded — they represent gaps or scoping decisions, not
stale evidence, and are covered separately by the top-gaps report.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterable

from soc2_tracker.model import Control, ControlInventory


# Controls to check for freshness.
_REVIEWABLE_STATUSES = frozenset({"implemented", "partial"})

# Default review cadence when no per-control override applies. 180 days is a
# common SMB posture: quarterly is defensible for access-review controls, but
# 180 days is the widest gap you can defend for the average implemented
# control before an auditor asks pointed questions during a Type II window.
DEFAULT_MAX_AGE_DAYS = 180

# Reasons a control can appear in the report.
REASON_STALE = "stale"
REASON_NO_REVIEW_DATE = "no_review_date"
REASON_INVALID_REVIEW_DATE = "invalid_review_date"

_REASON_SORT_ORDER = {
    REASON_STALE: 0,
    REASON_NO_REVIEW_DATE: 1,
    REASON_INVALID_REVIEW_DATE: 2,
}


@dataclass(frozen=True)
class StaleEntry:
    """One flagged control returned by :func:`stale_controls`."""

    control: Control
    reason: str  # REASON_STALE | REASON_NO_REVIEW_DATE | REASON_INVALID_REVIEW_DATE
    days_since_review: int | None  # None when reason != REASON_STALE
    last_review_raw: str  # verbatim value from the YAML (empty when unset)

    def is_stale(self) -> bool:
        return self.reason == REASON_STALE


def _parse_iso_date(value: str) -> date | None:
    """Parse an ISO ``YYYY-MM-DD`` date. Return None on any parse failure."""
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _last_review_as_date(control: Control) -> tuple[date | None, str]:
    """Coerce ``control.last_review`` into a ``date`` plus a display string.

    ``yaml.safe_load`` turns an unquoted ``YYYY-MM-DD`` value into a
    ``datetime.date`` object, and a quoted value into ``str``. Handle both.
    """
    raw = control.last_review
    if raw in ("", None):
        return None, ""
    # datetime must be checked before date — datetime is a subclass of date.
    if isinstance(raw, datetime):
        return raw.date(), raw.date().isoformat()
    if isinstance(raw, date):
        return raw, raw.isoformat()
    if isinstance(raw, str):
        return _parse_iso_date(raw), raw
    return None, str(raw)


def stale_controls(
    inv: ControlInventory,
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    today: date | None = None,
) -> list[StaleEntry]:
    """Return implemented/partial controls whose evidence is stale.

    Sort order: stale first (largest ``days_since_review`` wins, ties broken
    by control id), then no-review-date entries, then invalid-date entries.

    Args:
        inv: parsed control inventory.
        max_age_days: threshold beyond which a control is considered stale.
            Must be non-negative.
        today: injected reference date. Defaults to ``date.today()``.
            Explicit for deterministic tests.
    """
    if max_age_days < 0:
        raise ValueError(f"max_age_days must be >= 0, got {max_age_days}")

    ref = today or date.today()
    entries: list[StaleEntry] = []

    for c in inv.controls:
        if c.status not in _REVIEWABLE_STATUSES:
            continue
        parsed, raw = _last_review_as_date(c)
        if not raw:
            entries.append(StaleEntry(c, REASON_NO_REVIEW_DATE, None, ""))
            continue
        if parsed is None:
            entries.append(StaleEntry(c, REASON_INVALID_REVIEW_DATE, None, raw))
            continue
        age = (ref - parsed).days
        if age > max_age_days:
            entries.append(StaleEntry(c, REASON_STALE, age, raw))

    entries.sort(
        key=lambda e: (
            _REASON_SORT_ORDER[e.reason],
            -(e.days_since_review or 0),
            e.control.id,
        )
    )
    return entries


def render_staleness_markdown(
    entries: Iterable[StaleEntry],
    max_age_days: int = DEFAULT_MAX_AGE_DAYS,
    today: date | None = None,
) -> str:
    """Render the freshness report as Markdown."""
    ref = today or date.today()
    entries = list(entries)

    lines: list[str] = []
    lines.append("# SOC 2 Evidence Freshness Report")
    lines.append("")
    lines.append(f"_As of {ref.isoformat()} — threshold: {max_age_days} days_")
    lines.append("")

    if not entries:
        lines.append(
            f"All implemented / partial controls have a `last_review` "
            f"within the last {max_age_days} days."
        )
        lines.append("")
        return "\n".join(lines)

    lines.append(f"**{len(entries)} control(s)** flagged.")
    lines.append("")
    lines.append("| ID | Title | Owner | Last review | Days ago | Reason |")
    lines.append("|---|---|---|---|---|---|")
    for e in entries:
        c = e.control
        owner = c.owner or "_unassigned_"
        if e.reason == REASON_STALE:
            days_col = str(e.days_since_review)
            reason_col = "stale"
        elif e.reason == REASON_NO_REVIEW_DATE:
            days_col = "—"
            reason_col = "no review date"
        else:  # REASON_INVALID_REVIEW_DATE
            days_col = "—"
            reason_col = f"invalid date `{e.last_review_raw}`"
        last_col = e.last_review_raw or "—"
        lines.append(
            f"| {c.id} | {c.title} | {owner} | {last_col} | "
            f"{days_col} | {reason_col} |"
        )
    lines.append("")
    lines.append("## Fixing this")
    lines.append("")
    lines.append(
        "- For each row, re-review the control and update `last_review` "
        "to today's date in the YAML."
    )
    lines.append(
        "- If the control has drifted, change `status` to `partial` and add "
        "a `notes` line describing what changed."
    )
    lines.append(
        "- If a control is genuinely `not_applicable`, set the status "
        "explicitly — do not leave it stale to justify skipping the review."
    )
    lines.append("")
    return "\n".join(lines)


__all__ = [
    "DEFAULT_MAX_AGE_DAYS",
    "REASON_INVALID_REVIEW_DATE",
    "REASON_NO_REVIEW_DATE",
    "REASON_STALE",
    "StaleEntry",
    "render_staleness_markdown",
    "stale_controls",
]
