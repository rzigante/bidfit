from __future__ import annotations

from bidfit.scoring import Opportunity, score_opportunities, score_opportunity


def test_score_opportunity_marks_strong_fit_as_pursue():
    opportunity = Opportunity(
        name="Privacy automation rollout",
        client="Acme Bank",
        budget_usd=180000,
        due_date="2026-06-20",
        strategic_fit=5,
        urgency=4,
        win_probability=4,
        delivery_effort=2,
        risk=2,
    )

    scored = score_opportunity(opportunity)

    assert scored.score >= 75
    assert scored.tier == "pursue"
    assert "Strong strategic fit" in scored.drivers


def test_score_opportunities_sorts_descending():
    weak = Opportunity("Small generic staff aug", "Client B", 20000, "", 2, 2, 2, 4, 4)
    strong = Opportunity("Data privacy platform", "Client A", 140000, "", 5, 4, 4, 2, 2)

    scored = score_opportunities([weak, strong])

    assert scored[0].opportunity.name == "Data privacy platform"
    assert scored[-1].tier in {"qualify", "pass"}
