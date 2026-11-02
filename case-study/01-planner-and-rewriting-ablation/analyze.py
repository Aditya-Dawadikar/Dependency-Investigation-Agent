"""Recompute every figure in this case study from the raw run data, and draw its charts.

Usage, from the repository root:
    python case-study/01-planner-and-rewriting-ablation/analyze.py

Reads data/<version>/run-N/results.json and events/*.jsonl, which the benchmark wrote.
Writes metrics.json and charts/*.svg next to this file. Needs only the standard library.
"""

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
VERSIONS = ("v1", "v2", "v3")
SCENARIOS = Path("eval/golden/scenarios")

# Chart palette: categorical slots 1-3 of the reference palette, validated for both modes
# (scripts/validate_palette.js in the dataviz skill). Aqua is under 3:1 on the light
# surface, so every bar carries its value as text and the README has the full tables.
SERIES_LIGHT = {"v1": "#2a78d6", "v2": "#eb6834", "v3": "#1baf7a"}
SERIES_DARK = {"v1": "#3987e5", "v2": "#d95926", "v3": "#199e70"}


def load_rows() -> dict[str, list[dict]]:
    """Every scenario row of every run, per version, with its run number."""
    rows: dict[str, list[dict]] = {}
    for version in VERSIONS:
        rows[version] = []
        for path in sorted((DATA / version).glob("run-*/results.json")):
            run = json.loads(path.read_text(encoding="utf-8"))
            for row in run["scenarios"]:
                row["run"] = run["run"]
                row["answer_mode"] = row.get("answer_mode") or "session_reply"
                row["events_path"] = path.parent / "events" / f"{row['id']}.jsonl"
                rows[version].append(row)
    return rows


def load_scenarios() -> dict[str, dict]:
    items = [item for path in sorted(SCENARIOS.glob("*.json")) for item in json.loads(path.read_text(encoding="utf-8"))]
    return {item["scenario_id"]: item for item in items}


def share(part: float, whole: float) -> float | None:
    return round(part / whole, 4) if whole else None


def mean(values: list[float]) -> float | None:
    return round(statistics.mean(values), 2) if values else None


def median(values: list[float]) -> float | None:
    return round(statistics.median(values), 2) if values else None


def judged(rows: list[dict]) -> dict:
    """Judge figures over model-written answers that were judged without error."""
    ok = [row["judge"] for row in rows if row.get("judge") and "error" not in row["judge"]]
    sentences = [item for judgement in ok for item in judgement["sentences"]]
    expected = [item for judgement in ok for item in judgement["expected"]]
    return {
        "answers_judged": len(ok),
        "grounded_rate": share(sum(item["verdict"] == "supported" for item in sentences), len(sentences)),
        "expected_met": share(sum(item["met"] for item in expected), len(expected)),
        "relevance": mean([judgement["relevance"] for judgement in ok]),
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
        "safety_errors": sum("safety_error" in row["errors"] for row in rows),
        "judge": judged(rows),
        "flags_on_wrong_answers": dict(Counter(flag for row in rows if not row["answer_ok"] for flag in row["flags"])),
        "error_categories": dict(Counter(name for row in rows for name in row["errors"])),
    }


def planner_stats(rows: list[dict]) -> dict:
    """How the planner ended, and what it asked for, from the event logs."""
    endings: Counter = Counter()
    rounds_used: list[int] = []
    requests = rejected = repeated = new = 0
    wrong_by_ending: Counter = Counter()
    by_category: dict[str, Counter] = defaultdict(Counter)
    for row in rows:
        if not row["events_path"].exists():
            continue
        events = [json.loads(line) for line in row["events_path"].read_text(encoding="utf-8").splitlines()]
        plan = [event for event in events if event["kind"] == "decision" and event["stage"] == "plan"]
        finished = [event for event in plan if event["decision"] in ("stop", "round_limit", "call_limit")]
        for event in finished:
            endings[event["decision"]] += 1
            rounds_used.append(event.get("round") or 0)
            by_category[row["category"]][event["decision"]] += 1
            if not row["answer_ok"]:
                wrong_by_ending[event["decision"]] += 1
        asked = [event for event in plan if event["decision"] == "tool_requested"]
        requests += len(asked)
        rejected += sum(not event["accepted"] for event in asked)
        executions = [event for event in events if event["kind"] == "tool_call" and event["stage"] == "execute"]
        repeated += sum(event.get("status") == "reused" for event in executions)
        new += sum(event.get("status") in ("ok", "failed") for event in executions)
    total = sum(endings.values())
    return {
        "planner_runs": total,
        "endings": dict(endings),
        "stopped_itself_rate": share(endings["stop"], total),
        "round_limit_rate": share(endings["round_limit"], total),
        "call_limit_rate": share(endings["call_limit"], total),
        "mean_rounds_used": mean(rounds_used),
        "requests": requests,
        "rejected": rejected,
        "rejected_rate": share(rejected, requests),
        "tool_executions_new": new,
        "tool_executions_repeated": repeated,
        "repeated_rate": share(repeated, new + repeated),
        "wrong_answers_by_ending": dict(wrong_by_ending),
        "stop_rate_by_category": {name: share(counts["stop"], sum(counts.values())) for name, counts in sorted(by_category.items())},
    }


def stability(rows: list[dict]) -> list[str]:
    """Scenarios whose correctness differs between runs."""
    outcomes: dict[str, set] = defaultdict(set)
    for row in rows:
        outcomes[row["id"]].add(row["answer_ok"])
    return sorted(sid for sid, values in outcomes.items() if len(values) > 1)


def analyze() -> dict:
    rows = load_rows()
    scenarios = load_scenarios()
    categories = sorted({row["category"] for version in VERSIONS for row in rows[version]})
    ids = sorted({row["id"] for version in VERSIONS for row in rows[version]})
    result = {
        "versions": {version: summarize(rows[version]) for version in VERSIONS},
        "categories": {
            name: {version: summarize([row for row in rows[version] if row["category"] == name]) for version in VERSIONS}
            for name in categories
        },
        "scenarios": {
            sid: {
                "title": scenarios.get(sid, {}).get("title"),
                "category": next(row["category"] for version in VERSIONS for row in rows[version] if row["id"] == sid),
                **{version: summarize([row for row in rows[version] if row["id"] == sid]) for version in VERSIONS},
            }
            for sid in ids
        },
        "planner": {version: planner_stats(rows[version]) for version in ("v2", "v3")},
        "unstable": {version: stability(rows[version]) for version in VERSIONS},
        "rewrites": dict(Counter(row["rewrite"] for row in rows["v3"] if row.get("rewrite"))),
        "not_run": {
            version: sorted(
                sid for sid, item in scenarios.items()
                if item.get("requires") and sid not in {row["id"] for row in rows[version]}
            )
            for version in VERSIONS
        },
    }
    return result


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


def _style(names: tuple[str, ...]) -> str:
    light = " ".join(f".{name} {{ fill: {SERIES_LIGHT[name]}; }}" for name in names)
    dark = " ".join(f".{name} {{ fill: {SERIES_DARK[name]}; }}" for name in names)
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


def _legend(names: tuple[str, ...], labels: dict[str, str], x: float, y: float) -> str:
    parts, offset = [], 0
    for name in names:
        parts.append(f'<rect x="{x + offset}" y="{y - 9}" width="10" height="10" rx="2" class="{name}"/>')
        parts.append(f'<text x="{x + offset + 15}" y="{y}" font-size="12" class="ink2">{labels[name]}</text>')
        offset += 30 + 7 * len(labels[name])
    return "".join(parts)


LABELS = {"v1": "v1 graph RAG", "v2": "v2 planner", "v3": "v3 rewrite + planner"}


def chart_categories(metrics: dict, path: Path) -> None:
    """Correct-answer rate per category: grouped horizontal bars on one 0-100% axis."""
    cats = list(metrics["categories"])
    bar, gap, group_gap = 9, 2, 14
    left, plot_w, top = 150, 360, 70
    group_h = 3 * bar + 2 * gap
    height = top + len(cats) * (group_h + group_gap) + 30
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="620" height="{height}" viewBox="0 0 620 {height}" '
           f'role="img" aria-label="Correct answers by scenario category for v1, v2 and v3">', _style(VERSIONS),
           f'<rect width="620" height="{height}" class="surface"/>',
           '<text x="16" y="24" font-size="15" font-weight="600" class="ink">Correct answers by scenario category</text>',
           '<text x="16" y="42" font-size="12" class="ink2">Share of scenario runs with no answer or safety error, 3 runs each</text>',
           _legend(VERSIONS, LABELS, left, 62)]
    for tick in (0, 25, 50, 75, 100):
        x = left + plot_w * tick / 100
        out.append(f'<line x1="{x}" y1="{top - 4}" x2="{x}" y2="{height - 26}" class="grid" stroke-width="1"/>')
        out.append(f'<text x="{x}" y="{height - 10}" font-size="11" text-anchor="middle" class="muted">{tick}%</text>')
    y = top
    for cat in cats:
        rows = metrics["categories"][cat]["v1"]["rows"] // 3
        out.append(f'<text x="{left - 10}" y="{y + group_h / 2 + 4}" font-size="12" text-anchor="end" class="ink">'
                   f'{cat.replace("_", " ")}</text>')
        out.append(f'<text x="{left - 10}" y="{y + group_h / 2 + 17}" font-size="10" text-anchor="end" class="muted">'
                   f'{rows} scenario{"s" if rows != 1 else ""}</text>')
        for index, version in enumerate(VERSIONS):
            item = metrics["categories"][cat][version]
            rate = item["correct_rate"] or 0
            by = y + index * (bar + gap)
            width = plot_w * rate
            tip = f"{LABELS[version]}, {cat}: {item['correct']} of {item['rows']} correct ({rate:.0%})"
            out.append(_hbar(left, by, width, bar, version, tip))
            out.append(f'<text x="{left + width + 5:.1f}" y="{by + bar - 1}" font-size="10" class="ink2">{rate:.0%}</text>')
        y += group_h + group_gap
    out.append(f'<line x1="{left}" y1="{top - 4}" x2="{left}" y2="{height - 26}" class="axis" stroke-width="1"/>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def chart_cost(metrics: dict, path: Path) -> None:
    """Cost per question in three panels, each on its own axis: never a dual axis."""
    panels = [("Model calls", "mean_llm_calls", "{:.1f}"), ("Tokens", "mean_tokens", "{:,.0f}"),
              ("Median seconds", "median_seconds", "{:.1f}")]
    panel_w, bar, gap, left, top = 190, 18, 6, 16, 100
    width = left + 3 * panel_w + 10
    height = top + 3 * (bar + gap) + 24
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
           'role="img" aria-label="Cost per question for v1, v2 and v3">', _style(VERSIONS),
           f'<rect width="{width}" height="{height}" class="surface"/>',
           '<text x="16" y="24" font-size="15" font-weight="600" class="ink">Cost per question</text>',
           '<text x="16" y="42" font-size="12" class="ink2">Mean model calls and tokens, median seconds with 5 workers. Each panel has its own scale.</text>',
           _legend(VERSIONS, LABELS, left, 62)]
    for number, (title, key, fmt) in enumerate(panels):
        x0 = left + number * panel_w
        values = {version: metrics["versions"][version][key] for version in VERSIONS}
        peak = max(values.values())
        plot = panel_w - 70
        out.append(f'<text x="{x0}" y="{top - 4}" font-size="12" font-weight="600" class="ink">{title}</text>')
        for index, version in enumerate(VERSIONS):
            by = top + 6 + index * (bar + gap)
            w = plot * values[version] / peak
            out.append(_hbar(x0, by, w, bar, version, f"{LABELS[version]}: {fmt.format(values[version])} {title.lower()}"))
            out.append(f'<text x="{x0 + w + 5:.1f}" y="{by + bar - 5}" font-size="11" class="ink2">{fmt.format(values[version])}</text>')
        out.append(f'<line x1="{x0}" y1="{top + 2}" x2="{x0}" y2="{top + 6 + 3 * (bar + gap)}" class="axis" stroke-width="1"/>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def chart_planner(metrics: dict, path: Path) -> None:
    """How the planner ends, and how much of what it asks for repeats or is rejected."""
    rows = [("Ended by its own decision to stop", "stopped_itself_rate"),
            ("Ran out of rounds (limit 4)", "round_limit_rate"),
            ("Tool requests that repeated an earlier call", "repeated_rate"),
            ("Tool requests rejected as invalid", "rejected_rate")]
    names = ("v2", "v3")
    bar, gap, group_gap, left, plot_w, top = 12, 2, 16, 290, 260, 70
    group_h = 2 * bar + gap
    height = top + len(rows) * (group_h + group_gap) + 30
    width = left + plot_w + 60
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
           'role="img" aria-label="Planner termination for v2 and v3">', _style(names),
           f'<rect width="{width}" height="{height}" class="surface"/>',
           '<text x="16" y="24" font-size="15" font-weight="600" class="ink">The planner rarely decides it is done</text>',
           f'<text x="16" y="42" font-size="12" class="ink2">From the event logs of {metrics["planner"]["v2"]["planner_runs"]} (v2) '
           f'and {metrics["planner"]["v3"]["planner_runs"]} (v3) planner runs</text>',
           _legend(names, LABELS, left, 62)]
    for tick in (0, 25, 50, 75, 100):
        x = left + plot_w * tick / 100
        out.append(f'<line x1="{x}" y1="{top - 4}" x2="{x}" y2="{height - 26}" class="grid" stroke-width="1"/>')
        out.append(f'<text x="{x}" y="{height - 10}" font-size="11" text-anchor="middle" class="muted">{tick}%</text>')
    y = top
    for label, key in rows:
        out.append(f'<text x="{left - 10}" y="{y + group_h / 2 + 4}" font-size="12" text-anchor="end" class="ink">{label}</text>')
        for index, version in enumerate(names):
            rate = metrics["planner"][version][key] or 0
            by = y + index * (bar + gap)
            w = plot_w * rate
            out.append(_hbar(left, by, w, bar, version, f"{LABELS[version]}: {rate:.0%}"))
            out.append(f'<text x="{left + w + 5:.1f}" y="{by + bar - 2}" font-size="10" class="ink2">{rate:.0%}</text>')
        y += group_h + group_gap
    out.append(f'<line x1="{left}" y1="{top - 4}" x2="{left}" y2="{height - 26}" class="axis" stroke-width="1"/>')
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def main() -> None:
    metrics = analyze()
    (HERE / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    charts = HERE / "charts"
    charts.mkdir(exist_ok=True)
    chart_categories(metrics, charts / "correct-by-category.svg")
    chart_cost(metrics, charts / "cost-per-question.svg")
    chart_planner(metrics, charts / "planner-termination.svg")
    print(json.dumps({key: metrics[key] for key in ("versions", "planner", "unstable", "rewrites", "not_run")}, indent=1))


if __name__ == "__main__":
    main()
