"""Recompute every figure in this case study from the raw run data, and draw its charts.

Usage, from the repository root:
    python case-study/02-plan-and-execute-vs-react/analyze.py

Reads data/<agent>/run-N/results.json and events/*.jsonl, which the benchmark wrote, and
case study 01's data for the comparison with v1, v2, and v3 on their shared scenarios.
Writes metrics.json and charts/*.svg next to this file. Needs only the standard library.
"""

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
STUDY_01 = HERE.parent / "01-planner-and-rewriting-ablation" / "data"
AGENTS = ("plan_execute", "react")
EARLIER = ("v1", "v2", "v3")
SCENARIOS = Path("eval/golden/scenarios")

# Chart palette: categorical slots 1 and 2 of the reference palette, which validate as a
# pair in both modes (scripts/validate_palette.js in the dataviz skill). Every bar also
# carries its value as text, and the README has the full tables.
SERIES_LIGHT = {"plan_execute": "#2a78d6", "react": "#eb6834"}
SERIES_DARK = {"plan_execute": "#3987e5", "react": "#d95926"}
LABELS = {"plan_execute": "plan-and-execute", "react": "ReAct"}


def load_rows(folder: Path, versions: tuple[str, ...]) -> dict[str, list[dict]]:
    """Every scenario row of every run, per version, with its run number and event file."""
    rows: dict[str, list[dict]] = {}
    for version in versions:
        rows[version] = []
        for path in sorted((folder / version).glob("run-*/results.json")):
            run = json.loads(path.read_text(encoding="utf-8"))
            for row in run["scenarios"]:
                row["run"] = run["run"]
                row["answer_mode"] = row.get("answer_mode") or "session_reply"
                row["events_path"] = path.parent / "events" / f"{row['id']}.jsonl"
                rows[version].append(row)
    return rows


def events(row: dict) -> list[dict]:
    path = row["events_path"]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def load_scenarios() -> dict[str, dict]:
    items = [item for path in sorted(SCENARIOS.glob("*.json")) for item in json.loads(path.read_text(encoding="utf-8"))]
    return {item["scenario_id"]: item for item in items}


def share(part: float, whole: float) -> float | None:
    return round(part / whole, 4) if whole else None


def mean(values: list[float]) -> float | None:
    return round(statistics.mean(values), 2) if values else None


def median(values: list[float]) -> float | None:
    return round(statistics.median(values), 2) if values else None


def rows_returned(row: dict) -> int:
    """Rows the graph returned to the agent, from its tool calls. Comparable across every version."""
    return sum(event.get("returned") or 0 for event in events(row)
               if event["kind"] == "tool_call" and event.get("status") == "ok")


def judged(rows: list[dict]) -> dict:
    ok = [row["judge"] for row in rows if row.get("judge") and "error" not in row["judge"]]
    sentences = [item for judgement in ok for item in judgement["sentences"]]
    expected = [item for judgement in ok for item in judgement["expected"]]
    return {
        "answers_judged": len(ok),
        "grounded_rate": share(sum(item["verdict"] == "supported" for item in sentences), len(sentences)),
        "expected_met": share(sum(item["met"] for item in expected), len(expected)),
    }


def summarize(rows: list[dict]) -> dict:
    """The figures used for a whole version, a category, or a scenario."""
    composed = [row for row in rows if row["composed"]]
    return {
        "rows": len(rows),
        "correct": sum(row["answer_ok"] for row in rows),
        "correct_rate": share(sum(row["answer_ok"] for row in rows), len(rows)),
        "strict_pass": sum(row["status"] == "pass" for row in rows),
        "strict_pass_rate": share(sum(row["status"] == "pass" for row in rows), len(rows)),
        "fact_recall": share(sum(row["facts_found"] for row in rows), sum(row["facts_expected"] for row in rows)),
        "first_draft_pass": share(sum(row["first_draft_passed"] for row in composed), len(composed)),
        "verified": share(sum(row["answer_mode"] == "llm_verified" for row in composed), len(composed)),
        "mean_llm_calls": mean([row["llm_calls"] for row in rows]),
        "mean_tool_calls": mean([row["tool_calls"] for row in rows]),
        "mean_tokens": mean([row["total_tokens"] for row in rows]),
        "median_seconds": median([row["seconds"] for row in rows]),
        "mean_rows_returned": mean([rows_returned(row) for row in rows]),
        "safety_errors": sum("safety_error" in row["errors"] for row in rows),
        "judge": judged(rows),
        "error_categories": dict(Counter(name for row in rows for name in row["errors"])),
        "flags_on_wrong_answers": dict(Counter(flag for row in rows if not row["answer_ok"] for flag in row["flags"])),
    }


def llm_stages(rows: list[dict]) -> dict:
    """Mean model calls and tokens per question, by stage: where each agent spends."""
    calls: Counter = Counter()
    tokens: Counter = Counter()
    for row in rows:
        for name, stage in (row.get("stages") or {}).items():
            calls[name] += stage.get("calls", 0)
            tokens[name] += stage.get("prompt_tokens", 0) + stage.get("completion_tokens", 0)
    return {name: {"calls": round(calls[name] / len(rows), 2), "tokens": round(tokens[name] / len(rows))}
            for name in sorted(calls)}


def termination(rows: list[dict]) -> dict:
    """How ReAct's loop ended, from its stop decisions."""
    ended = [row for row in rows if row.get("react_stop")]
    reasons = Counter(row["react_stop"] for row in ended)
    caps = reasons["round_limit"] + reasons["call_limit"]
    rejected = sum(sum(event.get("decision") == "stop_rejected" for event in events(row)) for row in ended)
    return {
        "loops": len(ended),
        "reasons": dict(reasons),
        "ended_without_a_cap_rate": share(len(ended) - caps, len(ended)),
        "mean_rounds": mean([row["react_rounds"] for row in ended]),
        "max_rounds": max((row["react_rounds"] for row in ended), default=None),
        "repeats_blocked": sum(row.get("repeats_blocked", 0) for row in rows),
        "reminders_sent": rejected,
        "fallbacks": sorted({row["id"] for row in rows if row.get("react_fallback")}),
        "stopped_with_gaps": sorted({row["id"] for row in rows if "react_stopped_with_gaps" in row["flags"]}),
        "wrong_answers_by_reason": dict(Counter(row["react_stop"] for row in ended if not row["answer_ok"])),
    }


def earlier_planner(rows: list[dict]) -> dict:
    """The v2 and v3 planner's endings and repeats, measured the same way as case study 01."""
    endings: Counter = Counter()
    repeated = new = 0
    for row in rows:
        for event in events(row):
            if event["kind"] == "decision" and event["stage"] == "plan" and event["decision"] in (
                    "stop", "round_limit", "call_limit"):
                endings[event["decision"]] += 1
            if event["kind"] == "tool_call" and event["stage"] == "execute":
                repeated += event.get("status") == "reused"
                new += event.get("status") in ("ok", "failed")
    total = sum(endings.values())
    return {"loops": total, "endings": dict(endings), "stopped_itself_rate": share(endings["stop"], total),
            "repeated_rate": share(repeated, repeated + new)}


def approvals(rows: list[dict]) -> list[dict]:
    """For each approval request: what the user was told, and what was read once approved."""
    found = []
    for row in rows:
        log = events(row)
        asks = [event for event in log if event.get("decision") == "approval_required"]
        if not asks:
            continue
        ask = asks[0]
        position = log.index(ask)
        before = sum(event["rows"] for event in log[:position] if event.get("decision") == "admitted")
        after = [event for event in log[position:] if event.get("decision") == "admitted"]
        paths_before = sum(1 for event in log[:position] if event["kind"] == "tool_call"
                           and event["tool"] in ("get_dependency_paths", "get_direct_parents"))
        found.append({
            "id": row["id"], "run": row["run"], "told_rows_total": ask["rows"], "told_calls": ask["calls"],
            "told_parts": ask["parts"], "read_before_asking": before, "path_or_parent_calls_before_asking": paths_before,
            "read_after_approval": sum(event["rows"] for event in after), "policy_outcome": row["answer_mode"],
        })
    return found


def paired(base: list[dict], other: list[dict]) -> dict:
    keyed = {(row["run"], row["id"]): row for row in base}
    pairs = [(keyed[(row["run"], row["id"])], row) for row in other if (row["run"], row["id"]) in keyed]
    wins = sorted(f"{b['id']} run {b['run']}" for a, b in pairs if not a["answer_ok"] and b["answer_ok"])
    losses = sorted(f"{b['id']} run {b['run']}" for a, b in pairs if a["answer_ok"] and not b["answer_ok"])
    return {"pairs": len(pairs), "react_wins": wins, "react_losses": losses}


def stability(rows: list[dict]) -> list[str]:
    outcomes: dict[str, set] = defaultdict(set)
    for row in rows:
        outcomes[row["id"]].add(row["answer_ok"])
    return sorted(sid for sid, values in outcomes.items() if len(values) > 1)


def analyze() -> dict:
    rows = load_rows(DATA, AGENTS)
    earlier = load_rows(STUDY_01, EARLIER) if STUDY_01.exists() else {}
    scenarios = load_scenarios()
    categories = sorted({row["category"] for agent in AGENTS for row in rows[agent]})
    ids = sorted({row["id"] for agent in AGENTS for row in rows[agent]})
    shared = sorted(set(ids) & {row["id"] for version in earlier for row in earlier[version]})
    every = {**{version: [row for row in earlier[version] if row["id"] in shared] for version in earlier},
             **{agent: [row for row in rows[agent] if row["id"] in shared] for agent in AGENTS}}
    return {
        "agents": {agent: {**summarize(rows[agent]), "stages": llm_stages(rows[agent])} for agent in AGENTS},
        "categories": {name: {agent: summarize([row for row in rows[agent] if row["category"] == name])
                              for agent in AGENTS} for name in categories},
        "scenarios": {
            sid: {
                "title": scenarios.get(sid, {}).get("title"),
                "category": next(row["category"] for agent in AGENTS for row in rows[agent] if row["id"] == sid),
                **{agent: summarize([row for row in rows[agent] if row["id"] == sid]) for agent in AGENTS},
            }
            for sid in ids
        },
        "termination": {"react": termination(rows["react"]),
                        **{version: earlier_planner(earlier[version]) for version in ("v2", "v3") if version in earlier}},
        "approvals": {agent: approvals(rows[agent]) for agent in AGENTS},
        "plans_compiled": sorted(f"{row['id']} run {row['run']}" for row in rows["plan_execute"] if row.get("plan_compiled")),
        "paired": paired(rows["plan_execute"], rows["react"]),
        "unstable": {agent: stability(rows[agent]) for agent in AGENTS},
        "shared_with_study_01": {
            "scenarios": len(shared),
            "versions": {name: summarize(items) for name, items in every.items()},
        },
    }


# ---------- charts: hand-written SVG, light and dark, values on every bar ----------

STYLE = """
<style>
  .surface {{ fill: #fcfcfb; }} .ink {{ fill: #0b0b0b; }} .ink2 {{ fill: #52514e; }} .muted {{ fill: #898781; }}
  .grid {{ stroke: #e1e0d9; }} .axis {{ stroke: #c3c2b7; }}
  {light}
  @media (prefers-color-scheme: dark) {{
    .surface {{ fill: #1a1a19; }} .ink {{ fill: #f0efec; }} .ink2 {{ fill: #c3c2b7; }}
    .grid {{ stroke: #2c2c2a; }} .axis {{ stroke: #383835; }}
    {dark}
  }}
  text {{ font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }}
</style>"""


def _style() -> str:
    light = " ".join(f".{name} {{ fill: {SERIES_LIGHT[name]}; }}" for name in AGENTS)
    dark = " ".join(f".{name} {{ fill: {SERIES_DARK[name]}; }}" for name in AGENTS)
    return STYLE.format(light=light, dark=dark)


def _hbar(x0: float, y: float, width: float, height: float, css: str, tip: str) -> str:
    """A horizontal bar: square at the baseline, 4px rounded at the data end."""
    if width <= 0:
        return f'<rect x="{x0}" y="{y}" width="1" height="{height}" class="{css}"><title>{tip}</title></rect>'
    r = min(4, width, height / 2)
    path = (
        f"M{x0},{y} H{x0 + width - r:.1f} A{r},{r} 0 0 1 {x0 + width:.1f},{y + r} "
        f"V{y + height - r} A{r},{r} 0 0 1 {x0 + width - r:.1f},{y + height} H{x0} Z"
    )
    return f'<path d="{path}" class="{css}"><title>{tip}</title></path>'


def _legend(x: float, y: float) -> str:
    parts, offset = [], 0
    for name in AGENTS:
        parts.append(f'<rect x="{x + offset}" y="{y - 9}" width="10" height="10" rx="2" class="{name}"/>')
        parts.append(f'<text x="{x + offset + 15}" y="{y}" font-size="12" class="ink2">{LABELS[name]}</text>')
        offset += 30 + 7 * len(LABELS[name])
    return "".join(parts)


def chart_categories(metrics: dict, path: Path) -> None:
    """Correct-answer rate per category: grouped horizontal bars on one 0-100% axis."""
    cats = list(metrics["categories"])
    bar, gap, group_gap = 10, 2, 14
    left, plot_w, top = 150, 360, 70
    group_h = 2 * bar + gap
    height = top + len(cats) * (group_h + group_gap) + 30
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="620" height="{height}" viewBox="0 0 620 {height}" '
           'role="img" aria-label="Correct answers by scenario category for plan-and-execute and ReAct">', _style(),
           f'<rect width="620" height="{height}" class="surface"/>',
           '<text x="16" y="24" font-size="15" font-weight="600" class="ink">Correct answers by scenario category</text>',
           '<text x="16" y="42" font-size="12" class="ink2">Share of scenario runs with no answer or safety error, 3 runs each</text>',
           _legend(left, 62)]
    for tick in (0, 25, 50, 75, 100):
        x = left + plot_w * tick / 100
        out.append(f'<line x1="{x}" y1="{top - 4}" x2="{x}" y2="{height - 26}" class="grid" stroke-width="1"/>')
        out.append(f'<text x="{x}" y="{height - 10}" font-size="11" text-anchor="middle" class="muted">{tick}%</text>')
    y = top
    for cat in cats:
        count = metrics["categories"][cat]["plan_execute"]["rows"] // 3
        out.append(f'<text x="{left - 10}" y="{y + group_h / 2 + 2}" font-size="12" text-anchor="end" class="ink">'
                   f'{cat.replace("_", " ")}</text>')
        out.append(f'<text x="{left - 10}" y="{y + group_h / 2 + 15}" font-size="10" text-anchor="end" class="muted">'
                   f'{count} scenario{"s" if count != 1 else ""}</text>')
        for index, agent in enumerate(AGENTS):
            item = metrics["categories"][cat][agent]
            rate = item["correct_rate"] or 0
            by = y + index * (bar + gap)
            width = plot_w * rate
            tip = f"{LABELS[agent]}, {cat}: {item['correct']} of {item['rows']} correct ({rate:.0%})"
            out.append(_hbar(left, by, width, bar, agent, tip))
            out.append(f'<text x="{left + width + 5:.1f}" y="{by + bar - 1}" font-size="10" class="ink2">'
                       f'{item["correct"]}/{item["rows"]}</text>')
        y += group_h + group_gap
    out.append(f'<line x1="{left}" y1="{top - 4}" x2="{left}" y2="{height - 26}" class="axis" stroke-width="1"/>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def chart_cost(metrics: dict, path: Path) -> None:
    """Cost per question in four panels, each on its own axis: never a dual axis."""
    panels = [("Model calls", "mean_llm_calls", "{:.2f}"), ("Tokens", "mean_tokens", "{:,.0f}"),
              ("Median seconds", "median_seconds", "{:.1f}"), ("Rows read", "mean_rows_returned", "{:.1f}")]
    panel_w, bar, gap, left, top = 160, 20, 6, 16, 100
    width = left + len(panels) * panel_w + 10
    height = top + 2 * (bar + gap) + 26
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
           'role="img" aria-label="Cost per question for plan-and-execute and ReAct">', _style(),
           f'<rect width="{width}" height="{height}" class="surface"/>',
           '<text x="16" y="24" font-size="15" font-weight="600" class="ink">Cost per question</text>',
           '<text x="16" y="42" font-size="12" class="ink2">Means, and median seconds with 10 workers. '
           'Rows read are rows the graph returned. Each panel has its own scale.</text>',
           _legend(left, 62)]
    for number, (title, key, fmt) in enumerate(panels):
        x0 = left + number * panel_w
        values = {agent: metrics["agents"][agent][key] for agent in AGENTS}
        peak = max(values.values())
        plot = panel_w - 64
        out.append(f'<text x="{x0}" y="{top - 4}" font-size="12" font-weight="600" class="ink">{title}</text>')
        for index, agent in enumerate(AGENTS):
            by = top + 6 + index * (bar + gap)
            w = plot * values[agent] / peak
            out.append(_hbar(x0, by, w, bar, agent, f"{LABELS[agent]}: {fmt.format(values[agent])} {title.lower()}"))
            out.append(f'<text x="{x0 + w + 5:.1f}" y="{by + bar - 6}" font-size="11" class="ink2">'
                       f'{fmt.format(values[agent])}</text>')
        out.append(f'<line x1="{x0}" y1="{top + 2}" x2="{x0}" y2="{top + 6 + 2 * (bar + gap)}" class="axis" stroke-width="1"/>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def main() -> None:
    metrics = analyze()
    (HERE / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    charts = HERE / "charts"
    charts.mkdir(exist_ok=True)
    chart_categories(metrics, charts / "correct-by-category.svg")
    chart_cost(metrics, charts / "cost-per-question.svg")
    brief = {key: metrics[key] for key in ("termination", "approvals", "plans_compiled", "paired", "unstable")}
    brief["agents"] = {agent: {key: value for key, value in item.items() if key != "judge"}
                       for agent, item in metrics["agents"].items()}
    brief["shared"] = {name: {key: item[key] for key in ("rows", "correct_rate", "fact_recall", "mean_llm_calls",
                                                         "mean_tokens", "mean_tool_calls", "mean_rows_returned",
                                                         "median_seconds")}
                       for name, item in metrics["shared_with_study_01"]["versions"].items()}
    brief["shared_scenarios"] = metrics["shared_with_study_01"]["scenarios"]
    print(json.dumps(brief, indent=1))


if __name__ == "__main__":
    main()
