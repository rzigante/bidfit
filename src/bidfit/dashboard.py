from __future__ import annotations

import html
import json
from pathlib import Path

from .scoring import ScoredOpportunity


def write_dashboard(scored: list[ScoredOpportunity], output: str | Path, title: str = "Bidfit") -> Path:
    output_path = Path(output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(build_dashboard(scored, title=title), encoding="utf-8")
    return output_path


def build_dashboard(scored: list[ScoredOpportunity], title: str = "Bidfit") -> str:
    payload = json.dumps([item.to_dict() for item in scored], ensure_ascii=False)
    pursue_count = sum(1 for item in scored if item.tier == "pursue")
    total_budget = sum(item.opportunity.budget_usd for item in scored)
    escaped_title = html.escape(title)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escaped_title}</title>
  <style>
    :root {{
      --ink: #11181c;
      --muted: #617078;
      --paper: #f5f6f1;
      --panel: #ffffff;
      --line: #d8ded4;
      --green: #24745a;
      --blue: #316f9f;
      --red: #b2473b;
      --yellow: #e8c547;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--paper);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    header {{
      background: #fff;
      border-bottom: 1px solid var(--line);
    }}
    .wrap {{
      width: min(1160px, calc(100vw - 32px));
      margin: 0 auto;
    }}
    .hero {{
      padding: 32px 0 24px;
      min-height: 250px;
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(300px, 0.8fr);
      gap: 22px;
      align-items: end;
    }}
    h1 {{
      margin: 0;
      font-size: clamp(2.5rem, 5vw, 5.2rem);
      line-height: 0.95;
      letter-spacing: 0;
    }}
    .lead {{
      color: var(--muted);
      line-height: 1.55;
      margin: 12px 0 0;
      max-width: 65ch;
    }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
    }}
    .stat {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--paper);
      padding: 14px;
    }}
    .stat strong {{
      display: block;
      font-size: 1.45rem;
      line-height: 1;
    }}
    .stat span {{
      color: var(--muted);
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0;
    }}
    .controls {{
      display: grid;
      grid-template-columns: minmax(220px, 1fr) minmax(140px, 190px);
      gap: 10px;
      padding: 18px 0;
    }}
    input, select {{
      min-height: 42px;
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      padding: 10px 12px;
      font: inherit;
      color: var(--ink);
    }}
    main {{
      padding: 24px 0 42px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 14px;
    }}
    article {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 18px;
      min-height: 300px;
      display: grid;
      gap: 12px;
      align-content: start;
    }}
    h2 {{
      margin: 0;
      font-size: 1.08rem;
      line-height: 1.3;
      letter-spacing: 0;
    }}
    .meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      color: var(--muted);
      font-size: 0.84rem;
    }}
    .score {{
      height: 12px;
      border-radius: 999px;
      background: #e7e9e2;
      overflow: hidden;
    }}
    .bar {{
      height: 100%;
      background: var(--blue);
    }}
    .tier {{
      width: max-content;
      border-radius: 999px;
      padding: 4px 9px;
      font-size: 0.78rem;
      background: #e5edf5;
      color: #214b6d;
    }}
    .tier.pursue {{
      background: #dcefe7;
      color: var(--green);
    }}
    .tier.pass {{
      background: #f4dfdc;
      color: var(--red);
    }}
    ul {{
      margin: 0;
      padding-left: 18px;
      color: #2f3b40;
      line-height: 1.45;
    }}
    .notes {{
      color: var(--muted);
      line-height: 1.45;
      border-top: 1px solid var(--line);
      padding-top: 10px;
    }}
    .empty {{
      border: 1px dashed var(--line);
      border-radius: 8px;
      padding: 22px;
      background: #fff;
      color: var(--muted);
    }}
    @media (max-width: 780px) {{
      .hero, .controls {{
        grid-template-columns: 1fr;
      }}
      .stats {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }}
      .stat {{
        padding: 10px;
      }}
      .stat strong {{
        font-size: 1.15rem;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <section class="hero">
        <div>
          <h1>{escaped_title}</h1>
          <p class="lead">A transparent scorecard for deciding which RFPs, tenders, and sales opportunities deserve pursuit time.</p>
        </div>
        <div class="stats">
          <div class="stat"><strong>{len(scored)}</strong><span>Opportunities</span></div>
          <div class="stat"><strong>{pursue_count}</strong><span>Pursue</span></div>
          <div class="stat"><strong>${total_budget:,.0f}</strong><span>Pipeline</span></div>
        </div>
      </section>
      <section class="controls">
        <input id="query" type="search" placeholder="Search opportunities, clients, notes" autocomplete="off">
        <select id="tier">
          <option value="">All tiers</option>
          <option value="pursue">Pursue</option>
          <option value="qualify">Qualify</option>
          <option value="pass">Pass</option>
        </select>
      </section>
    </div>
  </header>
  <main class="wrap">
    <section id="cards" class="grid" aria-live="polite"></section>
  </main>
  <script>
    const items = {payload};
    const cards = document.querySelector("#cards");
    const query = document.querySelector("#query");
    const tier = document.querySelector("#tier");

    function escapeHtml(value) {{
      return String(value ?? "").replace(/[&<>"']/g, (char) => ({{
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
      }}[char]));
    }}

    function money(value) {{
      return new Intl.NumberFormat("en-US", {{ style: "currency", currency: "USD", maximumFractionDigits: 0 }}).format(value || 0);
    }}

    function matches(item) {{
      const q = query.value.trim().toLowerCase();
      const selectedTier = tier.value;
      const opp = item.opportunity;
      const haystack = [opp.name, opp.client, opp.notes, item.tier, (item.drivers || []).join(" ")].join(" ").toLowerCase();
      return (!q || haystack.includes(q)) && (!selectedTier || item.tier === selectedTier);
    }}

    function render() {{
      const visible = items.filter(matches);
      if (!visible.length) {{
        cards.innerHTML = '<div class="empty">No matching opportunities.</div>';
        return;
      }}
      cards.innerHTML = visible.map((item, index) => {{
        const opp = item.opportunity;
        const drivers = (item.drivers || []).map((driver) => `<li>${{escapeHtml(driver)}}</li>`).join("");
        return `<article>
          <div class="meta">
            <span>#${{index + 1}}</span>
            <span>${{escapeHtml(opp.client)}}</span>
            <span>${{money(opp.budget_usd)}}</span>
            <span>${{escapeHtml(opp.due_date || "No due date")}}</span>
          </div>
          <h2>${{escapeHtml(opp.name)}}</h2>
          <span class="tier ${{escapeHtml(item.tier)}}">${{escapeHtml(item.tier)}}</span>
          <div class="score" aria-label="Score ${{item.score}} of 100"><div class="bar" style="width:${{item.score}}%"></div></div>
          <strong>${{item.score}} / 100</strong>
          <ul>${{drivers}}</ul>
          <div class="notes">${{escapeHtml(opp.notes || "No notes")}}</div>
        </article>`;
      }}).join("");
    }}

    query.addEventListener("input", render);
    tier.addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""
