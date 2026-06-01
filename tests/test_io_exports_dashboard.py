from __future__ import annotations

from pathlib import Path

from bidfit.dashboard import build_dashboard
from bidfit.exporters import to_json, to_markdown
from bidfit.io import read_opportunities
from bidfit.scoring import score_opportunities


def write_csv(path: Path) -> None:
    path.write_text(
        "\n".join(
            [
                "name,client,budget_usd,due_date,strategic_fit,urgency,win_probability,delivery_effort,risk,notes",
                "Privacy rollout,Acme,120000,2026-06-20,5,4,4,2,2,Good fit",
                "Tiny audit,Beta,10000,2026-07-01,2,2,2,4,4,Low value",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def test_read_opportunities_and_export(tmp_path: Path):
    csv_path = tmp_path / "opps.csv"
    write_csv(csv_path)

    scored = score_opportunities(read_opportunities(csv_path))
    markdown = to_markdown(scored)
    json_output = to_json(scored)

    assert scored[0].opportunity.name == "Privacy rollout"
    assert "# Bidfit Opportunity Scorecard" in markdown
    assert '"tier": "pursue"' in json_output


def test_dashboard_contains_controls(tmp_path: Path):
    csv_path = tmp_path / "opps.csv"
    write_csv(csv_path)
    html = build_dashboard(score_opportunities(read_opportunities(csv_path)), title="Pipeline")

    assert "<title>Pipeline</title>" in html
    assert "Search opportunities, clients, notes" in html
    assert "Privacy rollout" in html
