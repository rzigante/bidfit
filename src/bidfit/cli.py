from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .dashboard import write_dashboard
from .exporters import to_json, to_markdown
from .io import read_opportunities
from .scoring import score_opportunities


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bidfit",
        description="Score RFP and sales opportunities from a CSV file.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    score = subparsers.add_parser("score", help="Score a CSV and print or write an output file.")
    score.add_argument("csv_path")
    score.add_argument("--format", choices=("markdown", "json"), default="markdown")
    score.add_argument("--output", "-o")

    dashboard = subparsers.add_parser("dashboard", help="Generate a static dashboard.")
    dashboard.add_argument("csv_path")
    dashboard.add_argument("--output", "-o", default="site/index.html")
    dashboard.add_argument("--title", default="Bidfit")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        opportunities = read_opportunities(args.csv_path)
        scored = score_opportunities(opportunities)
        if args.command == "score":
            output = to_json(scored) if args.format == "json" else to_markdown(scored)
            write_or_print(output, args.output)
            return 0
        if args.command == "dashboard":
            output_path = write_dashboard(scored, args.output, title=args.title)
            print(f"Wrote {output_path}")
            return 0
    except (OSError, ValueError) as exc:
        print(f"bidfit: {exc}", file=sys.stderr)
        return 1

    parser.error(f"Unknown command: {args.command}")
    return 2


def write_or_print(output: str, output_path: str | None) -> None:
    if not output_path:
        print(output, end="")
        return
    path = Path(output_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(output, encoding="utf-8")
    print(f"Wrote {path}")
