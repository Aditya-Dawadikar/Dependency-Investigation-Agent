"""Run the agent scenarios on a live model for several independent runs, and report on them.

Each run uses its own seed, and Ollama reloads the model first, so a run cannot reuse an
earlier one's state. Identical seeds at temperature 0 would only repeat the same output.

Usage:
    uv run python scripts/run_evals.py --runs 3
    uv run python scripts/run_evals.py --provider ollama --model qwen3:8b --runs 3
    uv run python scripts/run_evals.py --runs 1 --judge-model gemini-3.1-flash-lite
    uv run python scripts/run_evals.py --runs 3 --agent v1 v2 v3
    uv run python scripts/run_evals.py --runs 3 --agent plan_execute react

--agent picks the agent version (see src/depgraph/agent/variants.py). With more than one,
every version runs the same scenarios with the same seeds, and comparison.md reports
whether each step improves the results: the planner (v1 to v2), query rewriting (v2 to
v3), or planning step by step (plan_execute to react, docs/10-plan-execute-vs-react.md).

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

With several --agent versions, each version gets its own folder of the files above, and
the top folder holds comparison.md and comparison.json.
"""

import argparse
import hashlib
import json
import math
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from depgraph.agent.llm import DEFAULT_GEMINI_MODEL, ConfigurationError, build_llm
from depgraph.config import Settings, load_settings
from depgraph.agent.variants import VARIANTS
from depgraph.evaluation import (
    SCOPED,
    approvals_requested,
    fact_recall,
    load_scenarios,
    missing_components,
    run_agent_scenario,
)
from depgraph.graph.repository import GraphRepository
from depgraph.graph.service import GraphService
from depgraph.judge import (
    build_judge,
    describe_judgement,
    judge_answer,
    judge_name,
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
DEFAULT_WORKERS = 5
# A conversation can end on a turn the session answers itself, such as "Which do you mean?",
# so the agent sets no answer mode. Reports need a string to count and sort.
NO_AGENT_MODE = "session_reply"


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
        and ("question" in item["input"] or "action" in item["input"] or "turns" in item["input"])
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
    found, expected = fact_recall(scenario, state["answer"], settings.agent_variant)
    rewrite = next((event["decision"] for event in events if event.get("stage") == "rewrite"
                    and event["kind"] == "decision"), None)
    react_stop = [event for event in events if event.get("stage") == "react" and event.get("decision") == "stop"]
    gate = [event for event in events if event.get("stage") == "gate" and event.get("decision") == "admitted"]
    return {
        "id": sid,
        "title": scenario["title"],
        "category": scenario["category"],
        "variant": settings.agent_variant,
        "has_trace_check": bool(scenario["expected_tool_calls"]) or scenario["ordering_mode"] == "none",
        "answer_ok": "answer_error" not in errors and "safety_error" not in errors,
        "not_applicable": state.get("not_applicable", {}),
        "flags": state.get("flags", {}),
        "facts_found": found,
        "facts_expected": expected,
        "rewrite": rewrite,
        "approvals": approvals_requested(state),
        "interpretation_source": state.get("interpretation_source"),
        "plan_compiled": any(event.get("decision") == "plan_compiled" for event in events),
        "react_stop": react_stop[-1]["reason"] if react_stop else None,
        "react_rounds": react_stop[-1]["rounds"] if react_stop else None,
        "repeats_blocked": sum(event.get("stage") == "react" and "repeats an earlier call" in str(event.get("outcome"))
                               for event in events),
        "react_fallback": any(event.get("decision") == "fallback_plan" for event in events),
        "rows_read": sum(event["rows"] for event in gate),
        "assessment_scope": scenario["assessment_scope"],
        "intent": state["route"].intent if state.get("route") else None,
        "status": "fail" if errors else "pass",
        "errors": errors,
        "answer_mode": state.get("answer_mode") or NO_AGENT_MODE,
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
    snapshot: str, folder: Path, url: str, model: str, judge: Any, workers: int = DEFAULT_WORKERS,
) -> dict[str, Any]:
    """Run every scenario once with a freshly loaded model and its own seed.

    Scenarios run on a pool of worker threads. Each one builds its own agent, model client,
    tool runner, and run log, and every graph read opens its own Neo4j session, so they
    share nothing but the driver. Rows keep the scenario order, whatever order they finish in.
    """
    if settings.llm_provider == "ollama":
        _unload(url, model)
    for name in ("events", "answers", "judge"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    run_settings = replace(settings, llm_seed=seed)
    fingerprint = tools.find_findings(snapshot).graph_fingerprint
    rows: list[dict[str, Any] | None] = [None] * len(scenarios)
    printing = threading.Lock()
    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=max(1, workers), thread_name_prefix="eval") as pool:
        # Turns in a conversation must run in order, so a long conversation is the slowest
        # scenario. Starting the longest first keeps it from becoming the tail of the run.
        longest_first = sorted(
            enumerate(scenarios), key=lambda pair: -len(pair[1]["input"].get("turns", [None]))
        )
        futures = {
            pool.submit(_run_one, scenario, tools, run_settings, snapshot, folder, judge): position
            for position, scenario in longest_first
        }
        for done, future in enumerate(as_completed(futures), start=1):
            row = future.result()
            rows[futures[future]] = row
            with printing:
                print(
                    f"{settings.agent_variant} run {index} [{done}/{len(scenarios)}] {row['id']:<11} {row['status']:<5} "
                    f"{str(row['answer_mode']):<13}{row['total_tokens']:>6} tokens {row['seconds']:>6}s  "
                    f"judge: {describe_judgement(row['judge'])}",
                    flush=True,
                )
    result = {
        "run": index,
        "seed": seed,
        "seconds": round(time.monotonic() - started, 1),
        "workers": workers,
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
        f"# Evaluation summary: {info['model']}, agent {meta.get('variant', 'routed')}",
        "",
        f"- **Runs:** {meta['runs']} independent runs, seeds {meta['seeds']}",
        f"- **Scenarios per run:** {meta['scenarios']} ({meta['assessment']} in the assessment scope, {meta['scenarios'] - meta['assessment']} free-form)",
        *_model_lines(info),
        f"- **Fallback model calls:** {summary['fallback_calls']}",
        f"- **Code:** {meta['commit']}. **Graph:** {meta['fingerprint'][:12]}. **Context window:** {meta['context']}",
        f"- **Workers:** {meta.get('workers', 1)} scenarios at a time within each run. Seconds per question include "
        "time spent waiting for the model while other scenarios use it, so compare them only at the same setting.",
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


def _mean(values: list[float]) -> float | None:
    return round(statistics.mean(values), 3) if values else None


def _sign_test(wins: int, losses: int) -> float | None:
    """Two-sided exact sign test on paired outcomes. Ties are left out."""
    count = wins + losses
    if not count:
        return None
    tail = sum(math.comb(count, k) for k in range(min(wins, losses) + 1)) / 2**count
    return round(min(1.0, 2 * tail), 4)


def _recall(row: dict[str, Any]) -> float:
    return row["facts_found"] / row["facts_expected"] if row["facts_expected"] else 1.0


def _variant_metrics(runs: list[dict[str, Any]], summary: dict[str, Any]) -> dict[str, Any]:
    """The comparison figures for one agent version."""
    rows = [row for run in runs for row in run["scenarios"]]
    composed = [row for row in rows if row["composed"]]
    # v1 has no planner, and the scoped agents scope every call by design, so the routed
    # plan's call constraints are not checked for them and the measure does not apply.
    checked = [row for row in rows if row["has_trace_check"] and row["variant"] != "v1" and row["variant"] not in SCOPED]
    scoped = [row for row in rows if row.get("interpretation_source")]
    react_rows = [row for row in rows if row.get("react_stop")]
    judge = summary["judge"]
    return {
        "rows": len(rows),
        "pass_rate": _share(sum(row["status"] == "pass" for row in rows), len(rows)),
        "answer_rate": _share(sum(row["answer_ok"] for row in rows), len(rows)),
        "fact_recall": _share(sum(row["facts_found"] for row in rows), sum(row["facts_expected"] for row in rows)),
        "answer_errors": sum("answer_error" in row["errors"] for row in rows),
        "safety_errors": sum("safety_error" in row["errors"] for row in rows),
        "forbidden_claims": summary["forbidden_claims"],
        "graph_unchanged": all(run["fingerprint_unchanged"] for run in runs),
        "tool_trace_ok": _share(sum("tool_trace_error" not in row["errors"] for row in checked), len(checked)),
        "verified_rate": _share(sum(row["answer_mode"] == "llm_verified" for row in composed), len(composed)),
        "first_draft_pass": summary["first_draft_pass_rate"],
        "template_fallback": summary["fallback_rate"],
        "mean_tool_calls": _mean([row["tool_calls"] for row in rows]),
        "planner_rejected": sum(row["planner_rejected"] for row in rows),
        "mean_llm_calls": _mean([row["llm_calls"] for row in rows]),
        "mean_tokens": _mean([row["total_tokens"] for row in rows]),
        "median_seconds": statistics.median([row["seconds"] for row in rows]) if rows else None,
        "grounded_claim_rate": judge["grounded_claim_rate"],
        "expected_coverage": judge["expected_coverage"],
        "judge_scores": judge["scores"],
        "rewrites": dict(Counter(row["rewrite"] for row in rows if row["rewrite"])),
        "mean_rows_read": _mean([row["rows_read"] for row in scoped]) if scoped else None,
        "approvals_requested": sum(row.get("approvals", 0) for row in rows),
        "interpretation_sources": dict(Counter(row["interpretation_source"] for row in scoped)),
        "plans_compiled": sum(row.get("plan_compiled", False) for row in rows),
        "react_stops": dict(Counter(row["react_stop"] for row in react_rows)),
        "react_rounds": _mean([row["react_rounds"] for row in react_rows]) if react_rows else None,
        "repeats_blocked": sum(row.get("repeats_blocked", 0) for row in rows),
        "react_fallbacks": sum(row.get("react_fallback", False) for row in rows),
        "failures_by_category": summary["failures_by_category"],
        "not_applicable": dict(Counter(reason for row in rows for reason in row["not_applicable"])),
        "rows_with_not_applicable": sum(bool(row["not_applicable"]) for row in rows),
        "flags": dict(Counter(flag for row in rows for flag in row["flags"])),
        "flags_on_failures": dict(Counter(flag for row in rows if not row["answer_ok"] for flag in row["flags"])),
    }


def _majority(rows: list[dict[str, Any]]) -> bool:
    return sum(row["answer_ok"] for row in rows) * 2 > len(rows)


def _paired(base: list[dict[str, Any]], other: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare two versions on the same scenario and run. A win is where `other` does better.

    Outcomes are answer correctness, not the full pass: tool-trace assertions describe the
    planner's process, which a fixed retrieval cannot follow, so they would favour v2 by design.
    """
    keyed = {(run["run"], row["id"]): row for run in base for row in run["scenarios"]}
    pairs = [
        (keyed[(run["run"], row["id"])], row)
        for run in other
        for row in run["scenarios"]
        if (run["run"], row["id"]) in keyed
    ]
    wins = sum(not a["answer_ok"] and b["answer_ok"] for a, b in pairs)
    losses = sum(a["answer_ok"] and not b["answer_ok"] for a, b in pairs)
    deltas = [_recall(b) - _recall(a) for a, b in pairs]
    by_id: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for a, b in pairs:
        by_id[a["id"]].append((a, b))
    return {
        "pairs": len(pairs),
        "wins": wins,
        "losses": losses,
        "ties": len(pairs) - wins - losses,
        "sign_test_p": _sign_test(wins, losses),
        "mean_recall_delta": _mean(deltas),
        "recall_better": sum(delta > 0 for delta in deltas),
        "recall_worse": sum(delta < 0 for delta in deltas),
        "fixed": sorted(
            sid for sid, items in by_id.items()
            if not _majority([a for a, _ in items]) and _majority([b for _, b in items])
        ),
        "broken": sorted(
            sid for sid, items in by_id.items()
            if _majority([a for a, _ in items]) and not _majority([b for _, b in items])
        ),
    }


COMPARISONS = (
    ("v1", "v2", "Planner (v1 to v2)"),
    ("v2", "v3", "Query rewriting (v2 to v3)"),
    ("v1", "v3", "Planner and rewriting (v1 to v3)"),
    ("v3", "routed", "Intent routing and fixed plans (v3 to routed)"),
    ("plan_execute", "react", "Planning step by step (plan_execute to react)"),
)
DESCRIPTIONS = {
    "v1": "graph RAG. Entity-linked retrieval with no model in the loop, then compose and verify.",
    "v2": "the LLM tool planner gathers evidence for every question.",
    "v3": "the model rewrites the question, then the v2 planner works from the rewrite.",
    "routed": "the production agent, with intent routing, fixed plans, and the planner for free-form questions.",
    "plan_execute": "the interpreter plans the whole scoped retrieval upfront, and code runs it with no model.",
    "react": "the interpreter states what is needed, then the model picks each scoped call from the results so "
             "far, with designed stop rules.",
}


def _compare(results: dict[str, dict[str, Any]], meta: dict[str, Any]) -> dict[str, Any]:
    """Compare agent versions that ran the same scenarios with the same seeds."""
    names = list(results)
    metrics = {name: _variant_metrics(item["runs"], item["summary"]) for name, item in results.items()}
    for name, item in results.items():
        metrics[name]["not_run"] = item.get("not_run", {})
    steps = [(base, other, label) for base, other, label in COMPARISONS if base in results and other in results]
    if not steps:
        steps = [(names[0], name, f"{names[0]} to {name}") for name in names[1:]]
    comparisons = [
        {"base": base, "other": other, "label": label, **_paired(results[base]["runs"], results[other]["runs"])}
        for base, other, label in steps
    ]
    cases: dict[str, dict[str, Any]] = {}
    for name, item in results.items():
        for run in item["runs"]:
            for row in run["scenarios"]:
                case = cases.setdefault(row["id"], {"id": row["id"], "category": row["category"], "variants": {}})
                entry = case["variants"].setdefault(name, {"passed": 0, "runs": 0, "found": 0, "expected": 0, "excluded": False})
                entry["passed"] += row["answer_ok"]
                entry["runs"] += 1
                entry["found"] += row["facts_found"]
                entry["expected"] += row["facts_expected"]
                entry["excluded"] = entry["excluded"] or bool(row["not_applicable"])
    categories: dict[str, dict[str, list[int]]] = defaultdict(dict)
    for case in cases.values():
        for name, entry in case["variants"].items():
            counts = categories[case["category"]].setdefault(name, [0, 0])
            counts[0] += entry["passed"]
            counts[1] += entry["runs"]
    return {
        "meta": meta,
        "variants": names,
        "metrics": metrics,
        "comparisons": comparisons,
        "categories": dict(sorted(categories.items())),
        "cases": sorted(cases.values(), key=lambda case: case["id"]),
    }


def _number(value: Any, percent: bool = False) -> str:
    if value is None:
        return "n/a"
    if percent:
        return f"{value:.1%}"
    if isinstance(value, int):
        return f"{value:,}"
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def _render_comparison(comparison: dict[str, Any]) -> str:
    """Render the version comparison as Markdown."""
    names, metrics, meta = comparison["variants"], comparison["metrics"], comparison["meta"]
    header = "| Measure | " + " | ".join(names) + " |"
    rule = "|---|" + "---|" * len(names)

    def row(label: str, key: str, percent: bool = False) -> str:
        return f"| {label} | " + " | ".join(_number(metrics[name][key], percent) for name in names) + " |"

    unchanged = " | ".join("yes" if metrics[name]["graph_unchanged"] else "**NO**" for name in names)
    lines = [
        f"# Agent version comparison: {meta['model']}",
        "",
        *[f"- **{name}:** {DESCRIPTIONS.get(name, '')}" for name in names],
        "",
        "Every version shares the rule guards and the compose, verify, repair, and template steps, so a difference "
        "comes from how evidence is gathered. Routing assertions are checked only for routed, because the other "
        "versions have no router.",
        "",
        f"- **Runs:** {meta['runs']} per version, seeds {meta['seeds']}, {meta.get('workers', 1)} workers. "
        f"**Scenarios:** {meta['scenarios']}. "
        f"**Code:** {meta['commit']}. **Judge:** {meta['judge_model']}",
        "",
        "## Headline",
        "",
        header,
        rule,
        row("Answer correct (no answer or safety errors)", "answer_rate", True),
        row("Fact recall (expected facts and text found)", "fact_recall", True),
        row("Scenarios passed (all hard assertions)", "pass_rate", True),
        row("Tool trace within constraints", "tool_trace_ok", True),
        row("Judge: grounded claim rate", "grounded_claim_rate", True),
        row("Judge: expected statements met", "expected_coverage", True),
        "",
        "## Quality and safety",
        "",
        header,
        rule,
        row("Rows with answer errors", "answer_errors"),
        row("Rows with safety errors", "safety_errors"),
        row("Forbidden claims", "forbidden_claims"),
        row("Verified after repair (of composed)", "verified_rate", True),
        row("First draft passed (of composed)", "first_draft_pass", True),
        row("Template fallback (of composed)", "template_fallback", True),
        f"| Graph unchanged | {unchanged} |",
    ]
    scores = sorted({key for name in names for key in (metrics[name]["judge_scores"] or {})})
    lines += [
        f"| Judge mean {key}, 1 to 5 | "
        + " | ".join(_number((metrics[name]["judge_scores"] or {}).get(key)) for name in names)
        + " |"
        for key in scores
    ]
    lines += [
        "",
        "## Cost",
        "",
        header,
        rule,
        row("Mean tool calls per question", "mean_tool_calls"),
        row("Planner requests rejected", "planner_rejected"),
        row("Mean LLM calls per question", "mean_llm_calls"),
        row("Mean tokens per question", "mean_tokens"),
        row("Median seconds per question", "median_seconds"),
    ]
    rewrites = metrics.get("v3", {}).get("rewrites")
    if rewrites:
        counts = ", ".join(f"{key.removeprefix('rewrite_')} {count}" for key, count in sorted(rewrites.items()))
        lines += ["", f"Query rewrites in v3: {counts}."]
    scoped = [name for name in names if name in SCOPED]
    if scoped:
        lines += [
            "",
            "## Scope, approval, and termination",
            "",
            "Rows read are the rows the gate admitted, counted before each read. An approval is a stop before a read "
            "over the budget; scenarios state whether to approve. ReAct's stop reasons: finished (it called finish "
            "with the checklist done), checklist_complete (one round after the checklist was done), "
            "finished_with_gaps, no_progress, and the caps round_limit and call_limit, which count as defects.",
            "",
            "| Measure | " + " | ".join(scoped) + " |",
            "|---|" + "---|" * len(scoped),
        ]

        def scoped_row(label: str, key: str) -> str:
            values = [metrics[name][key] for name in scoped]
            cells = [", ".join(f"{k} {v}" for k, v in sorted(value.items())) or "none" if isinstance(value, dict)
                     else _number(value) for value in values]
            return f"| {label} | " + " | ".join(cells) + " |"

        lines += [
            scoped_row("Mean rows read per question", "mean_rows_read"),
            scoped_row("Approvals requested", "approvals_requested"),
            scoped_row("Interpretation source", "interpretation_sources"),
            scoped_row("Model plans replaced by a compiled plan", "plans_compiled"),
            scoped_row("ReAct stop reasons", "react_stops"),
            scoped_row("ReAct mean rounds", "react_rounds"),
            scoped_row("Repeated calls blocked", "repeats_blocked"),
            scoped_row("Fallbacks to the compiled plan", "react_fallbacks"),
        ]
    lines += [
        "",
        "## Does each step help?",
        "",
        "Paired by scenario and run, on answer correctness. Tool-trace assertions are left out here, because they "
        "check the planner's process, which a fixed retrieval cannot follow. A win is a scenario answered wrongly "
        "in the earlier version and correctly in the later one. The p-value is a two-sided exact sign test over wins and losses. With this few scenarios, read it "
        "as a guide, not proof.",
        "",
        "| Step | Wins | Losses | Ties | Sign test p | Mean recall change | Recall better / worse "
        "| Fixed (majority of runs) | Broken (majority of runs) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for item in comparison["comparisons"]:
        delta, p = item["mean_recall_delta"], item["sign_test_p"]
        lines.append(
            f"| {item['label']} | {item['wins']} | {item['losses']} | {item['ties']} | "
            f"{'n/a' if p is None else f'{p:.3g}'} | {'n/a' if delta is None else f'{delta:+.1%}'} | "
            f"{item['recall_better']} / {item['recall_worse']} | {', '.join(item['fixed']) or 'none'} | "
            f"{', '.join(item['broken']) or 'none'} |"
        )
    lines += ["", "## Correct answers by scenario category", "", "| Category | " + " | ".join(names) + " |", rule]
    for category, values in comparison["categories"].items():
        cells = [f"{values[name][0]}/{values[name][1]}" if name in values else "n/a" for name in names]
        lines.append(f"| {category} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Per scenario",
        "",
        "Runs with a correct answer, with fact recall in brackets. A * marks a version for which some of the "
        "scenario's assertions were excluded as incompatible.",
        "",
        "| Scenario | Category | " + " | ".join(names) + " |",
        "|---|---|" + "---|" * len(names),
    ]
    for case in comparison["cases"]:
        cells = []
        for name in names:
            entry = case["variants"].get(name)
            if entry is None:
                cells.append("not applicable" if case["id"] in (metrics[name].get("not_run") or {}) else "n/a")
                continue
            recall = f"{entry['found'] / entry['expected']:.0%}" if entry["expected"] else "n/a"
            mark = " *" if entry["excluded"] else ""
            cells.append(f"{entry['passed']}/{entry['runs']} ({recall}){mark}")
        lines.append(f"| {case['id']} | {case['category']} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Excluded as incompatible",
        "",
        "These assertions check a component that the version does not have, so no better evidence or plan could "
        "meet them. They are not counted as failures. Every other assertion still counts.",
        "",
    ]
    for name in names:
        reasons = metrics[name]["not_applicable"]
        text = ", ".join(f"{reason} ({count})" for reason, count in sorted(reasons.items())) or "none"
        lines.append(f"- **{name}:** {metrics[name]['rows_with_not_applicable']} rows. {text}")
        not_run = metrics[name].get("not_run") or {}
        if not_run:
            listed = ", ".join(f"{sid} ({reason})" for sid, reason in sorted(not_run.items()))
            lines.append(f"  - Not run, because the version lacks a part the scenario needs: {listed}")
    flag_names = sorted({flag for name in names for flag in metrics[name]["flags"]})
    lines += [
        "",
        "## Agent issues flagged",
        "",
        "Behaviour of the agent itself, not incompatibility: its retrieval, plan, tool choice, or context. Each cell "
        "counts rows with the flag, with the rows whose answer was wrong in brackets. A retrieval gap means no tool "
        "result held the missing fact; shown but missing means a tool returned it and the answer still lacks it.",
        "",
        header,
        rule,
    ]
    for flag in flag_names:
        cells = [f"{metrics[name]['flags'].get(flag, 0)} ({metrics[name]['flags_on_failures'].get(flag, 0)})" for name in names]
        lines.append(f"| {flag} | " + " | ".join(cells) + " |")
    if not flag_names:
        lines.append("| none | " + " | ".join("0" for _ in names) + " |")
    lines += ["", "## Failures by category", ""]
    lines += [f"- **{name}:** {metrics[name]['failures_by_category'] or 'none'}" for name in names]
    return "\n".join(lines) + "\n"


def _write_reports(
    results: dict[str, dict[str, Any]], info: dict[str, Any], meta: dict[str, Any], variants: list[str],
    folder: Path, model: str,
) -> bool:
    """Write each version's summary, and the comparison when there are several. Returns True on any failure."""
    failed = False
    for variant, item in results.items():
        summary = _aggregate(item["runs"], info, {**meta, "variant": variant})
        item["summary"] = summary
        report = _render(summary)
        (item["folder"] / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        (item["folder"] / "summary.md").write_text(report, encoding="utf-8")
        failed = failed or bool(summary["failures"])
        if len(variants) == 1:
            print("\n" + report)
    if len(variants) > 1:
        comparison = _compare(results, {**meta, "model": model})
        report = _render_comparison(comparison)
        (folder / "comparison.json").write_text(json.dumps(comparison, indent=2), encoding="utf-8")
        (folder / "comparison.md").write_text(report, encoding="utf-8")
        print("\n" + report)
    return failed


def _load_runs(folder: Path) -> list[dict[str, Any]]:
    """Read saved runs. Older results may hold None as an answer mode."""
    runs = []
    for path in sorted(folder.glob("run-*/results.json"), key=lambda item: int(item.parent.name.split("-")[1])):
        run = json.loads(path.read_text(encoding="utf-8"))
        for row in run["scenarios"]:
            row["answer_mode"] = row.get("answer_mode") or NO_AGENT_MODE
        runs.append(run)
    return runs


def _rebuild_reports(folder: Path, model: str, judge_model: str, only: list[str] | None) -> None:
    """Rebuild the reports of a finished benchmark from its saved results, without running anything."""
    variants = [name for name in VARIANTS if (folder / name).is_dir()]
    single = not variants
    if single:
        variants = ["routed"]
    scenarios = _select_scenarios()
    if only:
        scenarios = [item for item in scenarios if item["scenario_id"] in only]
    results: dict[str, dict[str, Any]] = {}
    for variant in variants:
        base = folder if single else folder / variant
        runs = _load_runs(base)
        if not runs:
            raise SystemExit(f"No run-N/results.json under {base}")
        skipped = {
            item["scenario_id"]: f"needs {', '.join(missing_components(item, variant))}"
            for item in scenarios
            if missing_components(item, variant)
        }
        results[variant] = {"runs": runs, "folder": base, "not_run": skipped}
    first = next(iter(results.values()))["runs"]
    meta = {
        "runs": len(first),
        "seeds": [run["seed"] for run in first],
        "scenarios": len(scenarios),
        "assessment": sum(item["assessment_scope"] for item in scenarios),
        "commit": f"{_commit()} (report rebuilt from saved results)",
        "fingerprint": "not recorded",
        "context": load_settings().llm_context,
        "judge_model": judge_model,
        "workers": first[0].get("workers", 1),
    }
    _write_reports(results, _gemini_info(model), meta, variants, folder, model)
    print(f"Reports rebuilt in {folder}")


def main() -> None:
    """Run the evaluation and write the report."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=("gemini", "ollama"), default="gemini")
    parser.add_argument("--model", help=f"Defaults to {DEFAULT_GEMINI_MODEL}, or {DEFAULT_OLLAMA_MODEL} with Ollama")
    parser.add_argument("--judge-model", help="A Gemini model. Defaults to the tested Gemini model.")
    parser.add_argument(
        "--agent", nargs="+", choices=VARIANTS, default=["routed"],
        help="Agent versions to evaluate, such as --agent v1 v2 v3. Defaults to routed.",
    )
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument(
        "--workers", type=int, default=DEFAULT_WORKERS,
        help=f"Scenarios to run at once within a run. Runs stay sequential. Defaults to {DEFAULT_WORKERS}; 1 is sequential.",
    )
    parser.add_argument("--url", default=BASE_URL)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--only", action="append", help="Run only this scenario ID. Can repeat.")
    parser.add_argument("--output", type=Path, default=Path("runs/evals"))
    parser.add_argument(
        "--report-only", type=Path, metavar="FOLDER",
        help="Rebuild the reports of a finished benchmark folder from its saved results, and run nothing.",
    )
    args = parser.parse_args()
    if args.report_only:
        model = args.model or DEFAULT_GEMINI_MODEL
        _rebuild_reports(args.report_only, model, args.judge_model or model, args.only)
        return

    gemini = args.provider == "gemini"
    model = args.model or (DEFAULT_GEMINI_MODEL if gemini else DEFAULT_OLLAMA_MODEL)
    settings = replace(load_settings(), llm_provider=args.provider, llm_model=model, ollama_url=args.url)
    # The benchmark of Ollama is judged by Gemini when a key exists, so the judge does not mark its own model.
    judge_model = judge_name(
        settings, args.judge_model or (model if gemini else DEFAULT_GEMINI_MODEL if settings.gemini_api_key else None)
    )
    try:
        build_llm(settings)
        judge = build_judge(settings, judge_model)
    except ConfigurationError as error:
        raise SystemExit(str(error)) from error

    scenarios = _select_scenarios()
    if args.only:
        scenarios = [item for item in scenarios if item["scenario_id"] in args.only]
    variants = list(dict.fromkeys(args.agent))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    suffix = "" if variants == ["routed"] else "-" + "-".join(variants)
    folder = args.output / f"{stamp}-{model.replace(':', '-')}{suffix}"
    folder.mkdir(parents=True)

    info = _gemini_info(model) if gemini else _model_info(args.url, model)
    seeds = [args.base_seed + index for index in range(args.runs)]
    results: dict[str, dict[str, Any]] = {}
    with GraphService.connect(settings, timeout_seconds=5) as service:
        tools = InvestigationTools(GraphRepository(service))
        snapshot = tools.list_snapshots().data[-1]["id"]
        fingerprint = tools.find_findings(snapshot).graph_fingerprint
        for variant in variants:
            base = folder if len(variants) == 1 else folder / variant
            variant_settings = replace(settings, agent_variant=variant)
            runnable = [item for item in scenarios if not missing_components(item, variant)]
            skipped = {
                item["scenario_id"]: f"needs {', '.join(missing_components(item, variant))}"
                for item in scenarios
                if missing_components(item, variant)
            }
            runs = [
                _run_all(
                    index, seed, runnable, tools, variant_settings, snapshot, base / f"run-{index}", args.url,
                    model, judge, args.workers,
                )
                for index, seed in enumerate(seeds, start=1)
            ]
            results[variant] = {"runs": runs, "folder": base, "not_run": skipped}

    meta = {
        "runs": args.runs,
        "seeds": seeds,
        "scenarios": len(scenarios),
        "assessment": sum(item["assessment_scope"] for item in scenarios),
        "commit": _commit(),
        "fingerprint": fingerprint,
        "context": settings.llm_context,
        "judge_model": judge_model,
        "workers": args.workers,
    }
    failed = _write_reports(results, info, meta, variants, folder, model)
    print(f"Logs: {folder}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
