from __future__ import annotations

import json

from .scoring import ScoredOpportunity


def to_json(scored: list[ScoredOpportunity]) -> str:
    return json.dumps([item.to_dict() for item in scored], indent=2, sort_keys=True)


def to_markdown(scored: list[ScoredOpportunity]) -> str:
    lines = [
        "# Bidfit Opportunity Scorecard",
        "",
        f"Opportunities: {len(scored)}",
        "",
        "| Rank | Opportunity | Client | Score | Tier | Budget | Due |",
        "| ---: | --- | --- | ---: | --- | ---: | --- |",
    ]
    for rank, item in enumerate(scored, start=1):
        opportunity = item.opportunity
        lines.append(
            f"| {rank} | {opportunity.name} | {opportunity.client} | {item.score} | {item.tier} | ${opportunity.budget_usd:,.0f} | {opportunity.due_date or '-'} |"
        )

    lines.extend(["", "## Decision Notes", ""])
    for item in scored:
        opportunity = item.opportunity
        lines.extend(
            [
                f"### {opportunity.name}",
                "",
                f"Decision: **{item.tier}** at **{item.score}/100**.",
                "",
                "Drivers:",
            ]
        )
        for driver in item.drivers:
            lines.append(f"- {driver}")
        if opportunity.notes:
            lines.extend(["", f"Notes: {opportunity.notes}"])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
