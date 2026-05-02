"""CLI for soc2-readiness-tracker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from soc2_tracker.model import ControlInventory
from soc2_tracker.render import render_markdown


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

    return p


def main(argv: list[str] | None = None) -> int:
    return build_parser().parse_args(argv).func(
        build_parser().parse_args(argv)
    )


# Cleaner main without double-parsing:
def main(argv: list[str] | None = None) -> int:  # noqa: F811
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
