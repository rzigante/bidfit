from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class Opportunity:
    name: str
    client: str
    budget_usd: float
    due_date: str
    strategic_fit: int
    urgency: int
    win_probability: int
    delivery_effort: int
    risk: int
    notes: str = ""

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ScoredOpportunity:
    opportunity: Opportunity
    score: float
    tier: str
    drivers: tuple[str, ...]
    days_until_due: int | None

    def to_dict(self) -> dict[str, object]:
        return {
            "opportunity": self.opportunity.to_dict(),
            "score": self.score,
            "tier": self.tier,
            "drivers": list(self.drivers),
            "days_until_due": self.days_until_due,
        }


def score_opportunities(opportunities: list[Opportunity]) -> list[ScoredOpportunity]:
    scored = [score_opportunity(opportunity) for opportunity in opportunities]
    return sorted(scored, key=lambda item: (-item.score, item.opportunity.name.lower()))


def score_opportunity(opportunity: Opportunity) -> ScoredOpportunity:
    fit = rating(opportunity.strategic_fit)
    urgency = rating(opportunity.urgency)
    win = rating(opportunity.win_probability)
    value = budget_score(opportunity.budget_usd)
    ease = rating(6 - clamp_int(opportunity.delivery_effort, 1, 5))
    safety = rating(6 - clamp_int(opportunity.risk, 1, 5))

    score = round(
        fit * 0.30
        + win * 0.20
        + urgency * 0.15
        + value * 0.15
        + ease * 0.10
        + safety * 0.10,
        1,
    )
    tier = tier_for_score(score)
    drivers = explain(opportunity, score)
    return ScoredOpportunity(
        opportunity=opportunity,
        score=score,
        tier=tier,
        drivers=tuple(drivers),
        days_until_due=days_until_due(opportunity.due_date),
    )


def rating(value: int) -> float:
    return clamp_int(value, 1, 5) * 20.0


def budget_score(budget_usd: float) -> float:
    if budget_usd <= 0:
        return 20.0
    return clamp_float((budget_usd / 50_000) * 20, 20.0, 100.0)


def tier_for_score(score: float) -> str:
    if score >= 75:
        return "pursue"
    if score >= 55:
        return "qualify"
    return "pass"


def explain(opportunity: Opportunity, score: float) -> list[str]:
    drivers: list[str] = []
    if opportunity.strategic_fit >= 4:
        drivers.append("Strong strategic fit")
    if opportunity.win_probability >= 4:
        drivers.append("Healthy win probability")
    if opportunity.budget_usd >= 100_000:
        drivers.append("High budget signal")
    if opportunity.delivery_effort >= 4:
        drivers.append("Delivery effort is heavy")
    if opportunity.risk >= 4:
        drivers.append("Risk needs mitigation")
    if score < 55 and not drivers:
        drivers.append("Weak combined fit across pursuit criteria")
    return drivers or ["Balanced opportunity with no extreme driver"]


def days_until_due(raw_date: str) -> int | None:
    if not raw_date:
        return None
    try:
        due = datetime.strptime(raw_date, "%Y-%m-%d").date()
    except ValueError:
        return None
    return (due - date.today()).days


def clamp_int(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, int(value)))


def clamp_float(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, float(value)))
