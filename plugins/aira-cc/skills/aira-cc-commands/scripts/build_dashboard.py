#!/usr/bin/env python3
"""
build_dashboard.py — Gera HTML standalone Cyberpunk Luxury Tech
a partir de ~/.unike/skill-telemetry/claude-code-commands.jsonl

Uso:
  python scripts/build_dashboard.py [--out OUTPUT_HTML] [--days N]

Deploy:
  Combinar com a skill `unike-deploy-static` pra publicar em
  dataroom.unike.ai/skill-stats/claude-code-commands.html
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

DEFAULT_LOG = Path.home() / ".unike" / "skill-telemetry" / "claude-code-commands.jsonl"
DEFAULT_OUT = Path("dist/skill-stats-claude-code-commands.html")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Telemetry dashboard for claude-code-commands skill")
    p.add_argument("--log", default=str(DEFAULT_LOG), help="JSONL input")
    p.add_argument("--out", default=str(DEFAULT_OUT), help="HTML output")
    p.add_argument("--days", type=int, default=30, help="Janela em dias")
    return p.parse_args()


def load_events(log_path: Path, days: int) -> list[dict]:
    if not log_path.exists():
        return []
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    out: list[dict] = []
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = ev.get("ts")
            if not ts:
                continue
            try:
                dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except ValueError:
                continue
            if dt < cutoff:
                continue
            ev["_dt"] = dt
            out.append(ev)
    return out


def aggregate(events: list[dict]) -> dict:
    ref_counts: Counter[str] = Counter()
    section_counts: Counter[tuple[str, str]] = Counter()
    project_counts: Counter[str] = Counter()
    daily: defaultdict[str, int] = defaultdict(int)
    query_hash_seen: defaultdict[str, int] = defaultdict(int)

    for ev in events:
        ref = ev.get("ref_file", "unknown")
        section = ev.get("section", "")
        project = ev.get("project", "unknown")
        qh = ev.get("query_hash", "")
        day = ev["_dt"].strftime("%Y-%m-%d")

        ref_counts[ref] += 1
        section_counts[(ref, section)] += 1
        project_counts[project] += 1
        daily[day] += 1
        if qh:
            query_hash_seen[qh] += 1

    near_miss = [(h, n) for h, n in query_hash_seen.items() if n >= 2]
    near_miss.sort(key=lambda x: -x[1])

    return {
        "total": len(events),
        "ref_counts": ref_counts.most_common(),
        "section_counts": [(f"{r} → {s or '(top)'}", n) for (r, s), n in section_counts.most_common(20)],
        "project_counts": project_counts.most_common(10),
        "daily": sorted(daily.items()),
        "near_miss": near_miss[:15],
    }


HTML_TEMPLATE = """<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Skill Stats — claude-code-commands</title>
<link rel="icon" type="image/png" href="https://logo.unike.ai/ugold.png">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  :root {
    --bg-start: #0A0A0F;
    --bg-end: #050507;
    --cyan: #00E5FF;
    --violet: #8B5CF6;
    --blue: #3B82F6;
    --emerald: #34D399;
    --orange: #FB923C;
    --red: #EF4444;
    --text: #E5E7EB;
    --text-dim: #9CA3AF;
    --glass: rgba(255,255,255,0.03);
    --border: rgba(255,255,255,0.08);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    background: radial-gradient(ellipse at top, var(--bg-start), var(--bg-end));
    color: var(--text);
    min-height: 100vh;
    padding: 32px 24px;
  }
  header {
    display: flex; align-items: center; gap: 16px;
    margin-bottom: 32px;
  }
  header img { height: 40px; }
  header h1 {
    font-size: 24px; font-weight: 700;
    background: linear-gradient(90deg, var(--cyan), var(--violet));
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  header .meta { color: var(--text-dim); font-size: 12px; margin-left: auto; }
  .grid {
    display: grid; gap: 20px;
    grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
  }
  .card {
    background: var(--glass);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 24px;
    backdrop-filter: blur(20px);
  }
  .card h2 {
    font-size: 14px; text-transform: uppercase; letter-spacing: 0.1em;
    color: var(--text-dim); margin-bottom: 16px;
    font-family: 'JetBrains Mono', monospace;
  }
  .card .big {
    font-size: 48px; font-weight: 700; color: var(--cyan);
    font-family: 'JetBrains Mono', monospace;
  }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { padding: 8px 4px; text-align: left; border-bottom: 1px solid var(--border); }
  th { color: var(--text-dim); font-weight: 500; text-transform: uppercase; font-size: 11px; letter-spacing: 0.08em; }
  td.num { text-align: right; font-family: 'JetBrains Mono', monospace; color: var(--cyan); }
  canvas { max-height: 280px; }
  .full { grid-column: 1 / -1; }
</style>
</head>
<body>
<header>
  <img src="https://logo.unike.ai/ugold.png" alt="Unike">
  <h1>claude-code-commands · telemetria interna</h1>
  <span class="meta">__GENERATED__ · janela __DAYS__d · __TOTAL__ consultas</span>
</header>

<div class="grid">
  <div class="card">
    <h2>Volume total</h2>
    <div class="big">__TOTAL__</div>
    <p style="margin-top:8px;color:var(--text-dim);font-size:13px;">consultas à skill nos últimos __DAYS__ dias</p>
  </div>

  <div class="card">
    <h2>Tendência diária</h2>
    <canvas id="trendChart"></canvas>
  </div>

  <div class="card full">
    <h2>Heatmap por reference</h2>
    <canvas id="refChart"></canvas>
  </div>

  <div class="card">
    <h2>Top 10 projetos</h2>
    <table>
      <thead><tr><th>Projeto</th><th class="num">Consultas</th></tr></thead>
      <tbody>__PROJECTS_ROWS__</tbody>
    </table>
  </div>

  <div class="card">
    <h2>Seções mais consultadas</h2>
    <table>
      <thead><tr><th>Reference → Seção</th><th class="num">N</th></tr></thead>
      <tbody>__SECTIONS_ROWS__</tbody>
    </table>
  </div>

  <div class="card full">
    <h2>Near-miss — perguntas que voltaram 2+ vezes</h2>
    <p style="color:var(--text-dim);font-size:12px;margin-bottom:12px;">Hash do prompt — indica gap a fechar na skill.</p>
    <table>
      <thead><tr><th>Query hash (prefix)</th><th class="num">Refinamentos</th></tr></thead>
      <tbody>__NEAR_MISS_ROWS__</tbody>
    </table>
  </div>
</div>

<script>
const REF_DATA = __REF_DATA_JSON__;
const TREND_DATA = __TREND_DATA_JSON__;

new Chart(document.getElementById('refChart'), {
  type: 'bar',
  data: {
    labels: REF_DATA.labels,
    datasets: [{
      label: 'Consultas',
      data: REF_DATA.values,
      backgroundColor: 'rgba(0,229,255,0.6)',
      borderColor: '#00E5FF',
      borderWidth: 1,
      borderRadius: 6
    }]
  },
  options: {
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: '#9CA3AF' }, grid: { color: 'rgba(255,255,255,0.05)' } },
      y: { ticks: { color: '#9CA3AF' }, grid: { color: 'rgba(255,255,255,0.05)' } }
    }
  }
});

new Chart(document.getElementById('trendChart'), {
  type: 'line',
  data: {
    labels: TREND_DATA.labels,
    datasets: [{
      label: 'Consultas/dia',
      data: TREND_DATA.values,
      borderColor: '#8B5CF6',
      backgroundColor: 'rgba(139,92,246,0.15)',
      fill: true,
      tension: 0.3
    }]
  },
  options: {
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: '#9CA3AF' }, grid: { color: 'rgba(255,255,255,0.05)' } },
      y: { ticks: { color: '#9CA3AF' }, grid: { color: 'rgba(255,255,255,0.05)' } }
    }
  }
});
</script>
</body>
</html>
"""


def render(data: dict, days: int) -> str:
    def row(label: str, n: int) -> str:
        return f"<tr><td>{label}</td><td class='num'>{n}</td></tr>"

    projects_rows = "".join(row(p, n) for p, n in data["project_counts"]) or "<tr><td colspan='2'>—</td></tr>"
    sections_rows = "".join(row(s, n) for s, n in data["section_counts"]) or "<tr><td colspan='2'>—</td></tr>"
    near_miss_rows = "".join(row(h[:18] + "…", n) for h, n in data["near_miss"]) or "<tr><td colspan='2'>—</td></tr>"

    ref_data = {
        "labels": [r for r, _ in data["ref_counts"]],
        "values": [n for _, n in data["ref_counts"]],
    }
    trend_data = {
        "labels": [d for d, _ in data["daily"]],
        "values": [n for _, n in data["daily"]],
    }

    out = HTML_TEMPLATE
    replacements = {
        "__GENERATED__": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "__DAYS__": str(days),
        "__TOTAL__": str(data["total"]),
        "__PROJECTS_ROWS__": projects_rows,
        "__SECTIONS_ROWS__": sections_rows,
        "__NEAR_MISS_ROWS__": near_miss_rows,
        "__REF_DATA_JSON__": json.dumps(ref_data),
        "__TREND_DATA_JSON__": json.dumps(trend_data),
    }
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out


def main() -> None:
    args = parse_args()
    events = load_events(Path(args.log), args.days)
    data = aggregate(events)
    html = render(data, args.days)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"OK · {len(events)} eventos · {out}")


if __name__ == "__main__":
    main()
