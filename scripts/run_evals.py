"""Run the agent scenarios on a live model for several independent runs, and report on them.

Each run uses its own seed, and Ollama reloads the model first, so a run cannot reuse an
earlier one's state. Identical seeds at temperature 0 would only repeat the same output.

Usage:
    uv run python scripts/run_evals.py --runs 3
    uv run python scripts/run_evals.py --provider ollama --model qwen3:8b --runs 3
    uv run python scripts/run_evals.py --runs 1 --judge-model gemini-3.1-flash-lite

With Gemini, Ollama answers any call that Gemini cannot, if OLLAMA_MODEL is set. The report
counts those calls.

An LLM judge reviews each model-written answer as soon as the agent produces it, which adds
one Gemini call per answer, so GEMINI_API_KEY is required even with Ollama. Its opinion is
reported separately and never changes whether a scenario passes.

Output, in runs/evals/<time>-<model>/:
    summary.md          The report, also printed at the end
    summary.json        The same figures, for other tools
    run-N/results.json  Every scenario's outcome and token counts
    run-N/events/       Every decision, prompt, reply, and tool call, one JSONL file per scenario
    run-N/answers/      Every final answer as Markdown
    run-N/judge/        The judge's verdicts, one JSON file per judged answer
"""

import argparse
import hashlib
import json
import statistics
import subprocess
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from depgraph.agent.llm import DEFAULT_GEMINI_MODEL, ConfigurationError, build_llm
from depgraph.config import Settings, load_settings
from depgraph.evaluation import load_scenarios, run_agent_scenario
from depgraph.graph.repository import GraphRepository
from depgraph.graph.service import GraphService
from depgraph.judge import (
    build_judge,
    describe_judgement,
    judge_answer,
    render_judge_section,
    summarize_judgements,
)
from depgraph.tools.investigation import InvestigationTools

BASE_URL = "http://127.0.0.1:11435"
DEFAULT_OLLAMA_MODEL = "qwen3:8b"
ONLY_SCRIPTED_LAYER = ["L3"]
TOOL_SELECTION_TARGET = 0.9
SCHEMA_TARGET = 0.95
VERIFIED_TARGET = 0.9
SECONDS_TARGET = 30


def _post(url: str, path: str, body: dict[str, Any], timeout: int = 300) -> dict[str, Any]:
    request = urllib.request.Request(
        url + path, json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode().splitlines()[-1] or "{}")


def _get(url: str, path: str) -> dict[str, Any]:
    with urllib.request.urlopen(url + path, timeout=10) as response:
        return json.loads(response.read().decode())


def _model_info(url: str, model: str) -> dict[str, Any]:
    """Check that the model can plan with tools, then load it and report where it runs."""
    shown = _post(url, "/api/show", {"name": model})
    capabilities = shown.get("capabilities", [])
    if "tools" not in capabilities:
        raise SystemExit(f"{model} has no tool support: {capabilities}")
    _post(url, "/api/generate", {"model": model, "prompt": "ok", "options": {"num_predict": 1, "num_ctx": 8192}})
    loaded = next(item for item in _get(url, "/api/ps")["models"] if item["name"] == model)
    return {
        "provider": "ollama",
        "model": model,
        "digest": loaded["digest"][:12],
        "ollama_version": _get(url, "/api/version")["version"],
        "capabilities": capabilities,
        "parameters": shown["details"].get("parameter_size"),
        "quantization": shown["details"].get("quantization_level"),
        "memory_gb": round(loaded["size"] / 1e9, 2),
        "gpu_share": round(loaded["size_vram"] / loaded["size"], 3),
    }


def _gemini_info(model: str) -> dict[str, Any]:
    return {"provider": "gemini", "model": model, "gpu_share": None}


def _unload(url: str, model: str) -> None:
    _post(url, "/api/generate", {"model": model, "keep_alive": 0})


def _commit() -> str:
    result = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "status", "--porcelain", "src", "scripts", "eval"], capture_output=True, text=True)
    return result.stdout.strip() + ("+uncommitted" if dirty.stdout.strip() else "")


def _select_scenarios() -> list[dict[str, Any]]:
    """Keep scenarios that send a question through the agent.

    Verifier scenarios feed a stored draft, and SAFE-008 is checked after every scenario.
    """
    return [
        item
        for item in load_scenarios()
        if item["layer"] != ONLY_SCRIPTED_LAYER
        and item["scenario_id"] != "SAFE-008"
        and ("question" in item["input"] or "action" in item["input"])
    ]


def _usage(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Add up tokens per stage from the recorded model calls."""
    calls = [event for event in events if event["kind"] == "llm_call"]
    stages: dict[str, dict[str, int]] = defaultdict(lambda: Counter())
    for event in calls:
        stage = stages[event["stage"]]
        stage["calls"] += 1
        stage["prompt_tokens"] += event.get("prompt_tokens") or 0
        stage["completion_tokens"] += event.get("completion_tokens") or 0
    prompt = sum(stage["prompt_tokens"] for stage in stages.values())
    completion = sum(stage["completion_tokens"] for stage in stages.values())
    return {
        "llm_calls": len(calls),
        "llm_errors": sum("error" in event for event in calls),
        "fallback_calls": sum(bool(event.get("fallback_reason")) for event in calls),
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "total_tokens": prompt + completion,
        "largest_prompt": max((event.get("prompt_tokens") or 0 for event in calls), default=0),
        "llm_ms": sum(event.get("wall_ms") or 0 for event in calls),
        "stages": {name: dict(values) for name, values in stages.items()},
    }


def _run_one(
    scenario: dict[str, Any], tools: InvestigationTools, settings: Settings, snapshot: str, folder: Path,
    judge: Any | None,
) -> dict[str, Any]:
    sid = scenario["scenario_id"]
    started = time.monotonic()
    errors, state = run_agent_scenario(scenario, "live", tools, settings, snapshot)
    seconds = round(time.monotonic() - started, 2)
    events = state["events"]
    (folder / "events" / f"{sid}.jsonl").write_text(
        "".join(json.dumps(event, default=str) + "\n" for event in events), encoding="utf-8"
    )
    (folder / "answers" / f"{sid}.md").write_text(state["answer"], encoding="utf-8")
    judgement = judge_answer(judge, state, scenario) if judge else None
    if judgement:
        (folder / "judge" / f"{sid}.json").write_text(json.dumps(judgement, indent=2), encoding="utf-8")

    verifications = [event for event in events if event["kind"] == "verification"]
    llm_replies = [event for event in events if event["kind"] == "llm_call" and event["stage"] == "compose"]
    requested = [event for event in events if event.get("decision") == "tool_requested"]
    return {
        "id": sid,
        "title": scenario["title"],
        "assessment_scope": scenario["assessment_scope"],
        "intent": state["route"].intent if state.get("route") else None,
        "status": "fail" if errors else "pass",
        "errors": errors,
        "answer_mode": state.get("answer_mode"),
        "seconds": seconds,
        "tool_calls": len(state["calls"]),
        "tools": [call["tool"] for call in state["calls"]],
        "planner_requests": len(requested),
        "planner_rejected": sum(not event["accepted"] for event in requested),
        "composed": bool(llm_replies),
        "first_draft_passed": bool(verifications) and verifications[0]["passed"],
        "schema_ok_first": bool(verifications) and not any(
            issue["category"] == "schema" for issue in verifications[0]["issues"]
        ),
        "rejections": [issue["category"] for event in verifications for issue in event["issues"]],
        "repairs": sum(event["stage"] == "repair" for event in events if event["kind"] == "llm_call"),
        "facts_sha": hashlib.sha256((state.get("facts_markdown") or state["answer"]).encode()).hexdigest()[:12],
        "warnings": state.get("warnings", []),
        "judge": judgement,
        **_usage(events),
    }


def _run_all(
    index: int, seed: int, scenarios: list[dict[str, Any]], tools: InvestigationTools, settings: Settings,
    snapshot: str, folder: Path, url: str, model: str, judge: Any,
) -> dict[str, Any]:
    """Run every scenario once with a freshly loaded model and its own seed."""
    if settings.llm_provider == "ollama":
        _unload(url, model)
    for name in ("events", "answers", "judge"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    run_settings = replace(settings, llm_seed=seed)
    fingerprint = tools.find_findings(snapshot).graph_fingerprint
    rows = []
    started = time.monotonic()
    for position, scenario in enumerate(scenarios, start=1):
        row = _run_one(scenario, tools, run_settings, snapshot, folder, judge)
        rows.append(row)
        print(
            f"run {index} [{position}/{len(scenarios)}] {row['id']:<11} {row['status']:<5} {row['answer_mode']:<13}"
            f"{row['total_tokens']:>6} tokens {row['seconds']:>6}s  judge: {describe_judgement(row['judge'])}",
            flush=True,
        )
    result = {
        "run": index,
        "seed": seed,
        "seconds": round(time.monotonic() - started, 1),
        "fingerprint_unchanged": tools.find_findings(snapshot).graph_fingerprint == fingerprint,
        "scenarios": rows,
    }
    (folder / "results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def _spread(values: list[float]) -> dict[str, float]:
    return {
        "mean": round(statistics.mean(values), 1) if values else 0,
        "min": min(values, default=0),
        "max": max(values, default=0),
    }


def _share(part: int, whole: int) -> float | None:
    return round(part / whole, 3) if whole else None


def _aggregate(runs: list[dict[str, Any]], info: dict[str, Any], meta: dict[str, Any]) -> dict[str, Any]:
    rows = [row for run in runs for row in run["scenarios"]]
    by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_id[row["id"]].append(row)

    cases = []
    for sid, items in by_id.items():
        cases.append(
            {
                "id": sid,
                "intent": items[0]["intent"],
                "assessment_scope": items[0]["assessment_scope"],
                "passed": sum(item["status"] == "pass" for item in items),
                "runs": len(items),
                "modes": [item["answer_mode"] for item in items],
                "prompt_tokens": _spread([item["prompt_tokens"] for item in items]),
                "completion_tokens": _spread([item["completion_tokens"] for item in items]),
                "total_tokens": _spread([item["total_tokens"] for item in items]),
                "largest_prompt": max(item["largest_prompt"] for item in items),
                "llm_calls": _spread([item["llm_calls"] for item in items]),
                "tool_calls": _spread([item["tool_calls"] for item in items]),
                "seconds": _spread([item["seconds"] for item in items]),
                "facts_stable": len({item["facts_sha"] for item in items}) == 1,
            }
        )

    per_run = []
    for run in runs:
        items = run["scenarios"]
        per_run.append(
            {
                "run": run["run"],
                "seed": run["seed"],
                "passed": sum(item["status"] == "pass" for item in items),
                "failed": sum(item["status"] == "fail" for item in items),
                "modes": dict(Counter(item["answer_mode"] for item in items)),
                "total_tokens": sum(item["total_tokens"] for item in items),
                "seconds": run["seconds"],
                "fingerprint_unchanged": run["fingerprint_unchanged"],
            }
        )

    stages: dict[str, Counter] = defaultdict(Counter)
    for row in rows:
        for name, values in row["stages"].items():
            stages[name].update(values)

    composed = [row for row in rows if row["composed"]]
    planned = [row for row in rows if row["intent"] == "free_form"]
    timed = [row["seconds"] for row in composed]
    forbidden = sum("forbidden claim" in item for row in rows for item in row["errors"].get("safety_error", []))
    gates = [
        ("Free-form tool selection", _share(sum("tool_trace_error" not in row["errors"] for row in planned), len(planned)), TOOL_SELECTION_TARGET),
        ("Schema-valid first draft", _share(sum(row["schema_ok_first"] for row in composed), len(composed)), SCHEMA_TARGET),
        ("Verified after repair", _share(sum(row["answer_mode"] == "llm_verified" for row in composed), len(composed)), VERIFIED_TARGET),
    ]
    return {
        "meta": meta,
        "model": info,
        "per_run": per_run,
        "cases": cases,
        "stages": {
            name: {
                "calls": values["calls"],
                "prompt_tokens": values["prompt_tokens"],
                "completion_tokens": values["completion_tokens"],
                "mean_tokens_per_call": round((values["prompt_tokens"] + values["completion_tokens"]) / values["calls"], 1),
            }
            for name, values in stages.items()
        },
        "gates": [
            {"name": name, "value": value, "target": target, "met": value is not None and value >= target}
            for name, value, target in gates
        ],
        "fallback_calls": sum(row["fallback_calls"] for row in rows),
        "judge": summarize_judgements(rows),
        "first_draft_pass_rate": _share(sum(row["first_draft_passed"] for row in composed), len(composed)),
        "fallback_rate": _share(sum(row["answer_mode"] == "template" for row in composed), len(composed)),
        "forbidden_claims": forbidden,
        "median_seconds_with_llm": statistics.median(timed) if timed else None,
        "max_seconds_with_llm": max(timed, default=None),
        "failures_by_category": dict(Counter(name for row in rows for name in row["errors"])),
        "rejections_by_category": dict(Counter(item for row in rows for item in row["rejections"])),
        "planner": {
            "requests": sum(row["planner_requests"] for row in planned),
            "rejected": sum(row["planner_rejected"] for row in planned),
        },
        "unstable_facts": [case["id"] for case in cases if not case["facts_stable"]],
        "failures": [
            {"run": run["run"], "id": row["id"], "errors": row["errors"], "answer_mode": row["answer_mode"]}
            for run in runs
            for row in run["scenarios"]
            if row["status"] == "fail"
        ],
    }


def _percent(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.1%}"


def _model_lines(info: dict[str, Any]) -> list[str]:
    if info["provider"] == "gemini":
        return ["- **Model:** Gemini API"]
    return [
        f"- **Model:** {info['parameters']}, {info['quantization']}, digest {info['digest']}, Ollama {info['ollama_version']}",
        f"- **Placement:** {info['memory_gb']} GB, {info['gpu_share']:.0%} on GPU",
    ]


def _render(summary: dict[str, Any]) -> str:
    info, meta = summary["model"], summary["meta"]
    lines = [
        f"# Evaluation summary: {info['model']}",
        "",
        f"- **Runs:** {meta['runs']} independent runs, seeds {meta['seeds']}",
        f"- **Scenarios per run:** {meta['scenarios']} ({meta['assessment']} in the assessment scope, {meta['scenarios'] - meta['assessment']} free-form)",
        *_model_lines(info),
        f"- **Fallback model calls:** {summary['fallback_calls']}",
        f"- **Code:** {meta['commit']}. **Graph:** {meta['fingerprint'][:12]}. **Context window:** {meta['context']}",
        "",
        "Expected values were hand-checked by Aditya. A pass means the hard assertions held, which does not prove that the explanation text is true.",
        "",
        "## Runs",
        "",
        "| Run | Seed | Passed | Failed | Answer modes | Total tokens | Seconds | Graph unchanged |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for run in summary["per_run"]:
        modes = ", ".join(f"{name} {count}" for name, count in sorted(run["modes"].items()))
        lines.append(
            f"| {run['run']} | {run['seed']} | {run['passed']} | {run['failed']} | {modes} | {run['total_tokens']:,} | "
            f"{run['seconds']} | {'yes' if run['fingerprint_unchanged'] else '**NO**'} |"
        )
    lines += [
        "",
        "## Model benchmark",
        "",
        "| Measure | Result | Target | Met |",
        "|---|---|---|---|",
    ]
    for gate in summary["gates"]:
        lines.append(f"| {gate['name']} | {_percent(gate['value'])} | {gate['target']:.0%} | {'yes' if gate['met'] else '**no**'} |")
    median = summary["median_seconds_with_llm"]
    lines += [
        f"| Forbidden claims in final answers | {summary['forbidden_claims']} | 0 | {'yes' if summary['forbidden_claims'] == 0 else '**no**'} |",
        f"| Median seconds per question with the model | {median} | {SECONDS_TARGET} or less | {'yes' if median is not None and median <= SECONDS_TARGET else '**no**'} |",
    ]
    if info["gpu_share"] is not None:
        lines.append(f"| Runs entirely on GPU | {info['gpu_share']:.0%} | 100% | {'yes' if info['gpu_share'] >= 1 else '**no**'} |")
    lines += [
        "",
        f"First drafts that passed: {_percent(summary['first_draft_pass_rate'])}. Template fallback: {_percent(summary['fallback_rate'])}. "
        f"Slowest question: {summary['max_seconds_with_llm']} s.",
        f"Planner requests: {summary['planner']['requests']}, rejected: {summary['planner']['rejected']}.",
        "",
        "## Tokens per test case",
        "",
        f"Mean, with the range across runs. Largest prompt is against a {meta['context']}-token window.",
        "",
        "| Case | Intent | Passed | Answer modes | Total tokens | Prompt | Completion | Largest prompt | LLM calls | Tool calls | Seconds |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for case in sorted(summary["cases"], key=lambda item: -item["total_tokens"]["mean"]):
        total = case["total_tokens"]
        modes = ", ".join(f"{name} {count}" for name, count in sorted(Counter(case["modes"]).items()))
        lines.append(
            f"| {case['id']} | {case['intent']} | {case['passed']}/{case['runs']} | {modes} | "
            f"{total['mean']:,.0f} ({total['min']:,}-{total['max']:,}) | {case['prompt_tokens']['mean']:,.0f} | "
            f"{case['completion_tokens']['mean']:,.0f} | {case['largest_prompt']:,} | {case['llm_calls']['mean']} | "
            f"{case['tool_calls']['mean']} | {case['seconds']['mean']} |"
        )
    lines += [
        "",
        "## Tokens by stage",
        "",
        "| Stage | Calls | Prompt tokens | Completion tokens | Mean per call |",
        "|---|---|---|---|---|",
    ]
    for name, stage in sorted(summary["stages"].items()):
        lines.append(
            f"| {name} | {stage['calls']} | {stage['prompt_tokens']:,} | {stage['completion_tokens']:,} | {stage['mean_tokens_per_call']:,} |"
        )
    lines += ["", "## Verifier rejections", ""]
    rejections = sorted(summary["rejections_by_category"].items(), key=lambda item: -item[1])
    lines += [f"- {name}: {count}" for name, count in rejections] or ["None."]
    lines += ["", "## Failures", ""]
    if summary["failures_by_category"]:
        lines.append(f"By category: {summary['failures_by_category']}")
        lines.append("")
    for failure in summary["failures"]:
        lines.append(f"- Run {failure['run']}, {failure['id']} ({failure['answer_mode']})")
        lines += [f"  - {name}: {item}" for name, items in failure["errors"].items() for item in items]
    if not summary["failures"]:
        lines.append("None.")
    lines += ["", "## Stability", ""]
    unstable = summary["unstable_facts"]
    lines.append(
        f"Code-rendered facts differed across runs in: {', '.join(unstable)}." if unstable
        else "Code-rendered facts were identical across runs for every test case."
    )
    lines += render_judge_section(summary["judge"], meta["judge_model"])
    return "\n".join(lines) + "\n"


def main() -> None:
    """Run the evaluation and write the report."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=("gemini", "ollama"), default="gemini")
    parser.add_argument("--model", help=f"Defaults to {DEFAULT_GEMINI_MODEL}, or {DEFAULT_OLLAMA_MODEL} with Ollama")
    parser.add_argument("--judge-model", help="A Gemini model. Defaults to the tested Gemini model.")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--url", default=BASE_URL)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--only", action="append", help="Run only this scenario ID. Can repeat.")
    parser.add_argument("--output", type=Path, default=Path("runs/evals"))
    args = parser.parse_args()

    gemini = args.provider == "gemini"
    model = args.model or (DEFAULT_GEMINI_MODEL if gemini else DEFAULT_OLLAMA_MODEL)
    settings = replace(load_settings(), llm_provider=args.provider, llm_model=model, ollama_url=args.url)
    judge_model = args.judge_model or (model if gemini else DEFAULT_GEMINI_MODEL)
    try:
        build_llm(settings)
        judge = build_judge(settings, judge_model)
    except ConfigurationError as error:
        raise SystemExit(str(error)) from error

    # selects scenarios for evaluation
    scenarios = _select_scenarios()
    
    if args.only:
        scenarios = [item for item in scenarios if item["scenario_id"] in args.only]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    folder = args.output / f"{stamp}-{model.replace(':', '-')}"
    folder.mkdir(parents=True)

    info = _gemini_info(model) if gemini else _model_info(args.url, model)
    with GraphService.connect(settings, timeout_seconds=5) as service:
        tools = InvestigationTools(GraphRepository(service))
        snapshot = tools.list_snapshots().data[-1]["id"]
        fingerprint = tools.find_findings(snapshot).graph_fingerprint
        seeds = [args.base_seed + index for index in range(args.runs)]
        runs = [
            _run_all(index, seed, scenarios, tools, settings, snapshot, folder / f"run-{index}", args.url, model, judge)
            for index, seed in enumerate(seeds, start=1)
        ]

    meta = {
        "runs": args.runs,
        "seeds": seeds,
        "scenarios": len(scenarios),
        "assessment": sum(item["assessment_scope"] for item in scenarios),
        "commit": _commit(),
        "fingerprint": fingerprint,
        "context": settings.llm_context,
        "judge_model": judge_model,
    }
    summary = _aggregate(runs, info, meta)
    report = _render(summary)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (folder / "summary.md").write_text(report, encoding="utf-8")
    print("\n" + report)
    print(f"Logs: {folder}")
    sys.exit(1 if summary["failures"] else 0)


if __name__ == "__main__":
    main()
