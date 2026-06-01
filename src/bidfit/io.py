from __future__ import annotations

import csv
from pathlib import Path

from .scoring import Opportunity

REQUIRED_COLUMNS = {
    "name",
    "client",
    "budget_usd",
    "due_date",
    "strategic_fit",
    "urgency",
    "win_probability",
    "delivery_effort",
    "risk",
}


def read_opportunities(path: str | Path) -> list[Opportunity]:
    csv_path = Path(path).expanduser().resolve()
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        return [row_to_opportunity(row) for row in reader]


def row_to_opportunity(row: dict[str, str]) -> Opportunity:
    return Opportunity(
        name=row.get("name", "").strip(),
        client=row.get("client", "").strip(),
        budget_usd=parse_float(row.get("budget_usd", "0")),
        due_date=row.get("due_date", "").strip(),
        strategic_fit=parse_int(row.get("strategic_fit", "1")),
        urgency=parse_int(row.get("urgency", "1")),
        win_probability=parse_int(row.get("win_probability", "1")),
        delivery_effort=parse_int(row.get("delivery_effort", "1")),
        risk=parse_int(row.get("risk", "1")),
        notes=row.get("notes", "").strip(),
    )


def parse_int(value: str) -> int:
    try:
        return int(float(value))
    except ValueError:
        return 1


def parse_float(value: str) -> float:
    try:
        return float(value)
    except ValueError:
        return 0.0
