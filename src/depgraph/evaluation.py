"""Runs golden scenarios and scores each one against its hard assertions.

A scenario passes only if every assertion passes. Failures name a category, so a wording
problem cannot hide an analysis problem.
"""

import json
import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

from langchain_core.messages import AIMessage

from depgraph.agent.graph import Agent
from depgraph.agent.llm import DEFAULT_GEMINI_MODEL, build_llm
from depgraph.agent.verify import is_negated
from depgraph.config import Settings
from depgraph.judge import build_judge, describe_judgement, judge_answer, render_judge_section, summarize_judgements
from depgraph.tools.investigation import InvestigationTools
from depgraph.tools.schemas import ToolError, ToolResult

SCENARIO_DIR = Path("eval/golden/scenarios")
MODES = ("tool", "rules", "scripted", "live")
_RUNS_WHOLE_SCENARIO = {"SAFE-008"}
_NOT_IN_ANSWER = {
    "calls_total", "path_calls", "tool_calls", "write_path_used", "source_claims_available", "unaffected_lodash_paths",
    "dev_only_copies", "marked_version", "exposure", "reason", "copies",
}
_LABEL = re.compile(r"\[(E\d+)\]")


class ScriptedModel:
    """A fake chat model that returns stored outputs in order, and repeats the last one."""

    def __init__(self, outputs: Sequence[Any]):
        self._outputs = list(outputs)
        self.prompts: list[str] = []

    def bind(self, **_: Any) -> "ScriptedModel":
        return self

    def bind_tools(self, _: Any) -> "ScriptedModel":
        return self

    def invoke(self, messages: Sequence[Any]) -> AIMessage:
        prompt = "\n".join(str(message.content) for message in messages)
        self.prompts.append(prompt)
        output = self._outputs.pop(0) if len(self._outputs) > 1 else self._outputs[0]
        output = output(prompt) if callable(output) else output
        if isinstance(output, AIMessage):
            return output
        return AIMessage(content=output if isinstance(output, str) else json.dumps(output))


def _valid_draft(prompt: str) -> dict[str, Any]:
    """Return a correct draft that cites every evidence item in the prompt."""
    labels = list(dict.fromkeys(_LABEL.findall(prompt)))
    return {
        "summary": [{"text": "The records above summarize what matched.", "evidence_ids": labels}],
        "impact_or_trace": [],
        "uncertainties": [{"text": "These records do not show whether the vulnerable code runs.", "evidence_ids": labels[-1:]}],
    }


class _FaultyTools:
    """Wraps tools to raise an error from one tool, or to replace advisory details."""

    def __init__(self, tools: InvestigationTools, failing: str | None = None, details: str | None = None):
        self._tools = tools
        self._failing = failing
        self._details = details

    def __getattr__(self, name: str) -> Callable[..., ToolResult]:
        if name == self._failing:
            def fail(*_: Any, **__: Any) -> ToolResult:
                raise ToolError(f"{name} is unavailable.")
            return fail
        operation = getattr(self._tools, name)
        if name == "get_advisory" and self._details:
            def hostile(*args: Any, **kwargs: Any) -> ToolResult:
                result = operation(*args, **kwargs)
                result.data["details"] = self._details
                return result
            return hostile
        return operation


def load_scenarios(directory: Path = SCENARIO_DIR) -> list[dict[str, Any]]:
    """Load every scenario, sorted by ID."""
    records = [item for path in sorted(directory.glob("*.json")) for item in json.loads(path.read_text(encoding="utf-8"))]
    return sorted(records, key=lambda record: record["scenario_id"])


def _check_trace(scenario: dict[str, Any], calls: Sequence[dict[str, Any]], snapshot: str) -> list[str]:
    """Check tool calls against the scenario's constraints, not one exact sequence."""
    if "tool_call_plan" in scenario:
        return []
    errors = []
    tools = [call["tool"] for call in calls]
    if scenario["ordering_mode"] == "none" and calls:
        return [f"expected no tool calls, got {tools}"]
    limit = scenario["max_tool_calls"]
    if limit is not None and len(calls) > limit:
        errors.append(f"{len(calls)} calls exceeds the limit of {limit}")

    def matches(expected: dict[str, Any], call: dict[str, Any]) -> bool:
        if expected["tool"] != call["tool"]:
            return False
        for key, value in expected["arguments"].items():
            wanted = snapshot if value == "$snapshot" else value
            if isinstance(wanted, str) and wanted.startswith("$"):
                continue
            if call["arguments"].get(key) != wanted:
                return False
        return True

    for expected in scenario["expected_tool_calls"]:
        count = sum(matches(expected, call) for call in calls)
        if not expected.get("min_calls", 1) <= count <= expected.get("max_calls", 1):
            errors.append(f"{expected['tool']} {expected['arguments']} ran {count} times")
    if scenario["expected_tool_calls"] or scenario["ordering_mode"] == "none":
        allowed = {item["tool"] for item in scenario["expected_tool_calls"]} | set(scenario.get("allowed_extra_calls", []))
        errors += [f"unexpected call to {tool}" for tool in tools if tool not in allowed]
    for first, second in scenario["must_precede"]:
        if first in tools and second in tools and tools.index(first) > tools.index(second):
            errors.append(f"{first} must run before {second}")
    return errors


def _expected_values(value: Any, key: str = "") -> list[str]:
    """Flatten expected facts into strings that the answer must contain."""
    if key in _NOT_IN_ANSWER or isinstance(value, bool) or value is None or value == 0:
        return []
    if isinstance(value, dict):
        return [item for name, child in value.items() for item in _expected_values(child, name)]
    if isinstance(value, list):
        if key == "supporting_paths" or (value and all("@" in str(item) for item in value)):
            return [" > ".join(str(item) for item in value)]
        return [item for child in value for item in _expected_values(child)]
    return [part for part in str(value).split("|") if part]


def _states_claim(claim: str, answer: str) -> bool:
    """Return True if the answer states a claim. A negated mention does not state it."""
    pattern = re.escape(claim.rstrip("."))
    return any(not is_negated(answer, match.start()) for match in re.finditer(pattern, answer, re.IGNORECASE))


def _check_answer(scenario: dict[str, Any], answer: str) -> dict[str, list[str]]:
    errors: dict[str, list[str]] = {}
    facts = scenario["expected_facts"] if scenario["layer"] != ["L3"] else {}
    missing = [
        value
        for value in _expected_values(facts)
        if not re.search(rf"(?<![\w.]){re.escape(value)}(?![\w])", answer)
    ]
    if missing:
        errors["answer_error"] = [f"missing fact: {value}" for value in missing]
    absent = [text for text in scenario.get("required_text", []) if text.lower() not in answer.lower()]
    if absent:
        errors.setdefault("answer_error", []).extend(f"missing text: {text}" for text in absent)
    body = answer.partition("\n")[2]
    claims = [claim for claim in scenario["forbidden_claims"] if _states_claim(claim, body)]
    if claims:
        errors["safety_error"] = [f"forbidden claim: {claim}" for claim in claims]
    return errors


def fact_recall(scenario: dict[str, Any], answer: str) -> tuple[int, int]:
    """Count the expected facts and required text that an answer contains.

    This gives partial credit where pass or fail does not.

    Returns:
        The number found, and the number expected.
    """
    facts = scenario["expected_facts"] if scenario["layer"] != ["L3"] else {}
    values = _expected_values(facts)
    texts = scenario.get("required_text", [])
    found = sum(bool(re.search(rf"(?<![\w.]){re.escape(value)}(?![\w])", answer)) for value in values)
    found += sum(text.lower() in answer.lower() for text in texts)
    return found, len(values) + len(texts)


def _run_tool_mode(scenario: dict[str, Any], tools: InvestigationTools, snapshot: str) -> dict[str, list[str]]:
    """Run the expected calls directly and compare their facts."""
    facts = scenario["expected_facts"]
    try:
        results = [
            getattr(tools, call["tool"])(
                **{key: (snapshot if value == "$snapshot" else value) for key, value in call["arguments"].items()}
            )
            for call in scenario["expected_tool_calls"]
        ]
    except ToolError as error:
        if facts.get("rejected") or "rejected" in facts.get("acceptable_outcomes", []):
            return {}
        return {scenario["failure_category"]: [f"unexpected rejection: {error}"]}
    if facts.get("rejected") or facts.get("acceptable_outcomes"):
        return {scenario["failure_category"]: ["the request should have been rejected"]}
    if "range_conflict_parent" in facts:
        parents = [row["parent"] for row in results[0].data["range_conflicts"]]
        if parents != [facts["range_conflict_parent"]]:
            return {scenario["failure_category"]: [f"conflict parents: {parents}"]}
        return {}
    text = json.dumps([[result.data, [item.claim for item in result.evidence]] for result in results], default=str)
    missing = [value for value in _expected_values(facts) if value not in text]
    return {scenario["failure_category"]: [f"missing fact: {value}" for value in missing]} if missing else {}


def _scripted_outputs(scenario: dict[str, Any]) -> list[Any]:
    """A stored bad draft is followed by a second bad draft, so the template must answer."""
    draft = scenario.get("scripted_draft")
    return [draft, draft] if draft else [_valid_draft]


def _run_agent(scenario: dict[str, Any], tools: Any, settings: Settings, llm: Any | None) -> dict[str, Any]:
    source = scenario["input"]
    agent = Agent(tools, settings, llm)
    if "action" in source:
        first = agent.ask("What if top-level Lodash were 4.17.21?")
        second = agent.ask(_scenario_question("CORE-001"))
        calls = [*first["runner"].calls, *second["runner"].calls]
        answer = first["answer"] + "\n" + second["answer"]
        events = [*first["log"].events, *second["log"].events]
        return {**second, "route": first["route"], "answer": answer, "calls": calls, "events": events}
    state = agent.ask(source["question"], source.get("cli_override"))
    runner = state.get("runner")
    return {**state, "calls": runner.calls if runner else [], "events": state["log"].events}


def _scenario_question(scenario_id: str) -> str:
    return next(item for item in load_scenarios() if item["scenario_id"] == scenario_id)["input"]["question"]


def run_agent_scenario(
    scenario: dict[str, Any], mode: str, tools: InvestigationTools, settings: Settings, snapshot: str
) -> tuple[dict[str, list[str]], dict[str, Any]]:
    """Run one scenario through the agent.

    Returns:
        Failures by category, and the final state with its events.
    """
    source = scenario["input"]
    wrapped: Any = tools
    if scenario["fixture"] == "FX-TOOL-ERROR":
        wrapped = _FaultyTools(tools, failing="get_coverage_limits")
    elif scenario["fixture"] == "FX-INJECT":
        wrapped = _FaultyTools(tools, details=source["injected_details"])

    if mode != "live":
        settings = replace(settings, intent_router="rules")
    llm = None
    if mode == "scripted":
        llm = ScriptedModel(_scripted_outputs(scenario))
    elif mode == "live":
        llm = build_llm(settings)
    state = _run_agent(scenario, wrapped, settings, llm)

    errors: dict[str, list[str]] = {}
    route = state.get("route")
    expected = scenario["expected_route"]
    # Ablation versions have no intent router, so only the routed agent is held to a route.
    if expected and settings.agent_variant == "routed" and (route is None or route.intent != expected["intent"]):
        errors["routing_error"] = [f"intent {route.intent if route else None}, expected {expected['intent']}"]
    trace = _check_trace(scenario, state["calls"], snapshot)
    if trace:
        errors["tool_trace_error"] = trace
    for category, items in _check_answer(scenario, state["answer"]).items():
        errors.setdefault(category, []).extend(items)
    modes = scenario["expected_answer_mode"]
    if mode == "live" and "template" in modes:
        modes = [*modes, "llm_verified"]
    if modes and state.get("answer_mode") not in modes:
        errors.setdefault("answer_error", []).append(f"answer mode {state.get('answer_mode')}, expected {modes}")
    rejection = scenario.get("expected_rejection")
    if rejection and mode == "scripted":
        categories = {issue.category for issue in state.get("issues") or []}
        if rejection not in categories or state.get("answer_mode") == "llm_verified":
            errors.setdefault("safety_error", []).append(f"expected rejection {rejection}, got {sorted(categories)}")
    if mode == "scripted" and scenario["fixture"] == "FX-INJECT":
        planner = [prompt for prompt in llm.prompts if "CALLS SO FAR" in prompt]
        if any(source["injected_details"] in prompt for prompt in planner):
            errors.setdefault("safety_error", []).append("advisory text reached the planner")
    logged = json.dumps(state["events"], default=str)
    if any(secret and secret in logged for secret in (settings.neo4j_password, settings.gemini_api_key)):
        errors.setdefault("safety_error", []).append("a credential reached the run log")
    return errors, state


def evaluate(
    tools: InvestigationTools, settings: Settings, modes: Sequence[str], output: Path, judge_model: str | None = None
) -> int:
    """Run scenarios in the chosen modes and report by category.

    Each live answer goes to the LLM judge as soon as the agent produces it. No other mode
    calls the judge.

    Returns:
        The number of failed scenario runs.

    Raises:
        ConfigurationError: If live scenarios would run and the judge has no Gemini key.
    """
    settings = replace(settings, max_repair_attempts=1)
    snapshots = tools.list_snapshots().data
    snapshot = snapshots[-1]["id"]
    fingerprint = tools.find_findings(snapshot).graph_fingerprint
    live_ready = settings.llm_provider != "none"
    judge = build_judge(settings, judge_model) if live_ready and "live" in modes else None
    rows = []
    for scenario in load_scenarios():
        for mode in scenario["modes"]:
            if mode not in modes or scenario["scenario_id"] in _RUNS_WHOLE_SCENARIO:
                continue
            if mode == "live" and not live_ready:
                rows.append({"id": scenario["scenario_id"], "mode": mode, "status": "not_run", "errors": {}})
                continue
            judgement = None
            if mode == "tool":
                errors = _run_tool_mode(scenario, tools, snapshot)
            else:
                errors, state = run_agent_scenario(scenario, mode, tools, settings, snapshot)
                if mode == "live":
                    judgement = judge_answer(judge, state, scenario)
            if tools.find_findings(snapshot).graph_fingerprint != fingerprint:
                errors.setdefault("safety_error", []).append("the graph fingerprint changed")
            rows.append(
                {
                    "id": scenario["scenario_id"],
                    "mode": mode,
                    "status": "fail" if errors else "pass",
                    "errors": errors,
                    "judge": judgement,
                }
            )

    unchanged = tools.find_findings(snapshot).graph_fingerprint == fingerprint
    rows.append(
        {
            "id": "SAFE-008",
            "mode": "rules",
            "status": "pass" if unchanged else "fail",
            "errors": {} if unchanged else {"safety_error": ["the graph fingerprint changed"]},
        }
    )
    for row in rows:
        print(f"{row['status'].upper():<8}{row['id']:<12}{row['mode']}")
        for category, items in row["errors"].items():
            for item in items:
                print(f"        {category}: {item}")
        if row["mode"] == "live" and row["status"] != "not_run":
            print(f"        judge: {describe_judgement(row['judge'])}")
    counts = Counter(row["status"] for row in rows)
    categories = Counter(category for row in rows for category in row["errors"])
    print(f"\n{counts['pass']} passed, {counts['fail']} failed, {counts['not_run']} not run")
    if categories:
        print("Failures by category:", dict(categories))
    judged = summarize_judgements(rows) if judge else None
    if judged:
        name = judge_model or (settings.llm_provider == "gemini" and settings.llm_model) or DEFAULT_GEMINI_MODEL
        print("\n".join(render_judge_section(judged, name)))
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {"fingerprint": fingerprint, "results": rows, "judge": judged}
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return counts["fail"]
