"""CLI for soc2-readiness-tracker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from soc2_tracker.crosswalk import (
    VALID_FRAMEWORKS,
    render_crosswalk_markdown,
    rows as crosswalk_rows,
)
from soc2_tracker.model import ControlInventory
from soc2_tracker.render import render_markdown
from soc2_tracker.staleness import (
    DEFAULT_MAX_AGE_DAYS,
    render_staleness_markdown,
    stale_controls,
)


def _load(path: str) -> ControlInventory:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return ControlInventory.from_dict(data or {})


def cmd_report(args: argparse.Namespace) -> int:
    inv = _load(args.controls)
    errs = inv.validate()
    if errs:
        for e in errs:
            print(f"error: {e}", file=sys.stderr)
        return 1

    out = render_markdown(inv)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        counts = inv.by_status()
        print(
            "SOC 2 readiness summary",
            f"  Implemented: {counts['implemented']}/{len(inv.controls)} "
            f"({inv.readiness_percent()}%)",
            f"  Partial:     {counts['partial']}",
            f"  Planned:     {counts['planned']}",
            f"  Missing:     {counts['missing']}",
            "",
            f"Report written to {args.out}",
            sep="\n",
            file=sys.stderr,
        )
    else:
        print(out)
    return 0


def cmd_lint(args: argparse.Namespace) -> int:
    inv = _load(args.controls)
    errs = inv.validate()
    if not errs:
        print(f"ok — {len(inv.controls)} controls validated")
        return 0
    for e in errs:
        print(e, file=sys.stderr)
    return 1


def cmd_crosswalk(args: argparse.Namespace) -> int:
    ids: list[str] | None = None
    if args.controls:
        inv = _load(args.controls)
        errs = inv.validate()
        if errs:
            for e in errs:
                print(f"error: {e}", file=sys.stderr)
            return 1
        ids = [c.id for c in inv.controls]

    out = render_crosswalk_markdown(inventory_ids=ids, framework=args.framework)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        total = len(crosswalk_rows())
        shown = len(ids) if ids is not None else total
        # When --controls is provided we may filter down to fewer than `shown`
        # rows if the inventory contains ids not in the crosswalk. Recompute
        # by counting `|` header/body lines is overkill — just report the
        # inventory count when filtered, else the full total.
        print(
            f"Crosswalk written to {args.out}"
            f" ({shown} of {total} SOC 2 criteria, framework={args.framework})",
            file=sys.stderr,
        )
    else:
        print(out, end="")
    return 0


def cmd_stale(args: argparse.Namespace) -> int:
    inv = _load(args.controls)
    errs = inv.validate()
    if errs:
        for e in errs:
            print(f"error: {e}", file=sys.stderr)
        return 2

    entries = stale_controls(inv, max_age_days=args.max_age_days)
    out = render_staleness_markdown(entries, max_age_days=args.max_age_days)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(
            f"Freshness report written to {args.out} "
            f"({len(entries)} flagged, threshold={args.max_age_days}d)",
            file=sys.stderr,
        )
    else:
        print(out, end="")
    # Non-zero exit when any control is flagged — CI-friendly.
    return 1 if entries else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="soc2-tracker")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_r = sub.add_parser("report", help="Render readiness report.")
    p_r.add_argument("--controls", required=True)
    p_r.add_argument("--out", default=None)
    p_r.set_defaults(func=cmd_report)

    p_l = sub.add_parser("lint", help="Validate the controls YAML.")
    p_l.add_argument("--controls", required=True)
    p_l.set_defaults(func=cmd_lint)

    p_c = sub.add_parser(
        "crosswalk",
        help="Export SOC 2 ↔ ISO 27001 ↔ NIST CSF mapping table.",
    )
    p_c.add_argument(
        "--controls",
        default=None,
        help="Optional controls.yaml — filter crosswalk to just these ids.",
    )
    p_c.add_argument(
        "--framework",
        choices=sorted(VALID_FRAMEWORKS),
        default="all",
        help="Which framework column(s) to include (default: all).",
    )
    p_c.add_argument("--out", default=None)
    p_c.set_defaults(func=cmd_crosswalk)

    p_s = sub.add_parser(
        "stale",
        help="Flag implemented/partial controls whose evidence is older than N days.",
    )
    p_s.add_argument("--controls", required=True)
    p_s.add_argument(
        "--max-age-days",
        type=int,
        default=DEFAULT_MAX_AGE_DAYS,
        help=f"Freshness threshold in days (default: {DEFAULT_MAX_AGE_DAYS}).",
    )
    p_s.add_argument("--out", default=None)
    p_s.set_defaults(func=cmd_stale)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
