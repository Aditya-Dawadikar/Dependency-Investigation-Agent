"""Runs a retrieval plan with no model: dependency order, for_each expansion, and the gate.

A step runs after the step it takes rows from, so steps fall into levels. Steps in one
level are independent. Before a level runs, the gate estimates all of its calls together,
so the user is asked once, before any of them run, if the level is too large.

A for_each that finds no rows makes no calls. It never falls back to an unscoped call,
which would read the whole application. Steps that return nothing are reported as gaps.
"""

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from depgraph.agent.events import RunLog
from depgraph.agent.gate import Call, GatedRunner
from depgraph.agent.scope import FACTS, Step, SubQuestion, Where
from depgraph.tools.investigation import DEFAULT_PATH_LIMIT
from depgraph.tools.schemas import ToolResult

# Tools whose list results from several scoped calls are merged into one, for the report.
MERGED_TOOLS = ("find_findings", "get_production_exposure", "get_review_order", "get_evidence_quality",
                "list_instances")


@dataclass
class StepOutcome:
    """What one step did."""
    step: Step
    calls: int = 0
    rows: int = 0
    results: list[ToolResult] = field(default_factory=list)
    note: str | None = None


def levels(steps: Sequence[Step]) -> list[list[Step]]:
    """Group steps by dependency depth. A step's inputs are always in an earlier level."""
    depth: dict[str, int] = {}
    for step in steps:
        depth[step.id] = depth[step.for_each.step] + 1 if step.for_each else 0
    grouped: dict[int, list[Step]] = {}
    for step in steps:
        grouped.setdefault(depth[step.id], []).append(step)
    return [grouped[key] for key in sorted(grouped)]


def _matches(row: dict[str, Any], where: Where) -> bool:
    if where.exposure is not None and row.get("exposure") != where.exposure:
        return False
    if where.dev_only is not None and bool(row.get("dev_only", row.get("lockfile_dev_flag"))) != where.dev_only:
        return False
    if where.has_findings is not None and bool(row.get("findings", "advisory" in row)) != where.has_findings:
        return False
    return where.version is None or (row.get("version") or row.get("resolved_version")) == where.version


def _values(row: dict[str, Any], name: str) -> list[str]:
    """Read one field from a row. Parents and dependencies name the package under another key."""
    if name == "install_path":
        value = row.get("install_path")
        return [value] if value else []
    if name == "package":
        value = row.get("package") or row.get("parent") or row.get("dependency")
        return [value] if value else []
    if row.get("advisory"):
        return [row["advisory"]]
    return [label.split(" ")[0] for label in row.get("advisories") or []]


def inputs(step: Step, outcomes: dict[str, StepOutcome]) -> list[str] | None:
    """The values a step takes from an earlier step's rows, or None if it takes none."""
    if step.for_each is None:
        return None
    rows = [row for result in outcomes[step.for_each.step].results
            if isinstance(result.data, list) for row in result.data if isinstance(row, dict)]
    found = [value for row in rows if _matches(row, step.for_each.where) for value in _values(row, step.for_each.field)]
    return list(dict.fromkeys(found))


def calls_for(step: Step, values: list[str] | None) -> list[Call]:
    """Turn one step into concrete tool calls."""
    if values is not None and not values:
        return []
    args = step.args
    taken = step.for_each.field if step.for_each else None
    extra = values or []
    packages = list(dict.fromkeys(args.packages + (extra if taken == "package" else [])))
    paths = list(dict.fromkeys(args.install_paths + (extra if taken == "install_path" else [])))
    advisories = list(dict.fromkeys(args.advisories + (extra if taken == "advisory" else [])))
    tool = FACTS[step.fact].tool

    def scope() -> dict[str, Any]:
        return {key: value for key, value in (("packages", packages), ("install_paths", paths)) if value}

    if step.fact == "instances":
        return [(tool, {"names": packages})] if packages else []
    if step.fact == "findings":
        if advisories:
            return [(tool, {"advisory": advisory, **scope()}) for advisory in advisories]
        return [(tool, scope())]
    if step.fact in ("production_exposure", "review_order", "evidence_quality"):
        return [(tool, scope())]
    if step.fact == "dependency_paths":
        return [(tool, {"install_path": path, "production_only": args.production_only, "limit": DEFAULT_PATH_LIMIT})
                for path in paths]
    if step.fact in ("parents", "dependencies"):
        return [(tool, {"install_path": path}) for path in paths]
    if step.fact == "advisory":
        return [(tool, {"advisory": advisory}) for advisory in advisories]
    if step.fact == "simulate":
        overrides = {item.install_path: item.version for item in args.overrides}
        return [(tool, {"overrides": overrides})] if overrides else []
    if step.fact == "coverage":
        return [(tool, {})]
    if packages and args.version:
        return [(tool, {"name": packages[0], "version": args.version})]
    return []


def _label(step: Step, calls: Sequence[Call], rows: int) -> str:
    return f"{step.id} {step.fact}: {len(calls)} call{'s' if len(calls) != 1 else ''}, about {rows} rows"


def run_plan(runner: GatedRunner, steps: Sequence[Step], log: RunLog) -> dict[str, StepOutcome]:
    """Run every step in dependency order.

    Raises:
        ApprovalRequired: Before a level whose reads would pass the question's budget.
    """
    outcomes: dict[str, StepOutcome] = {}
    for depth, level in enumerate(levels(steps)):
        planned = {step.id: calls_for(step, inputs(step, outcomes)) for step in level}
        batch = [call for step in level for call in planned[step.id]]
        labels = [_label(step, planned[step.id], sum(runner.gate.estimate(*call) for call in planned[step.id]))
                  for step in level if planned[step.id]]
        log.add("decision", "execute", decision="level", level=depth + 1,
                steps=[{"id": step.id, "fact": step.fact, "calls": len(planned[step.id])} for step in level])
        runner.gate.admit(runner, batch, labels)
        for step in level:
            outcome = StepOutcome(step)
            for tool, arguments in planned[step.id]:
                result = runner.call(tool, **arguments)
                outcome.calls += 1
                if result is not None:
                    outcome.results.append(result)
                    outcome.rows += len(result.data) if isinstance(result.data, list) else 1
            if not planned[step.id]:
                outcome.note = "no rows to take from the earlier step" if step.for_each else "nothing to fetch"
            elif not outcome.results:
                outcome.note = "every call failed"
            elif not outcome.rows:
                outcome.note = "no rows returned"
            outcomes[step.id] = outcome
            log.add("decision", "execute", decision="step", step=step.id, fact=step.fact, calls=outcome.calls,
                    rows=outcome.rows, note=outcome.note)
    return outcomes


def gaps(sub_questions: Sequence[SubQuestion], outcomes: dict[str, StepOutcome]) -> list[str]:
    """Warn about each sub-question whose steps found nothing. The answer must say it is open."""
    warnings = []
    for item in sub_questions:
        found = [outcomes[ref] for ref in item.answered_by if ref in outcomes]
        if found and not any(outcome.rows for outcome in found):
            notes = "; ".join(f"{outcome.step.fact}: {outcome.note}" for outcome in found if outcome.note)
            warnings.append(f'No records were found for "{item.text}" ({notes}).')
    return warnings


def merge_results(results: Sequence[ToolResult]) -> list[ToolResult]:
    """Merge several scoped results of one list tool, so each is reported once. Others are kept as they are."""
    merged: list[ToolResult] = []
    groups: dict[str, list[ToolResult]] = {}
    for result in results:
        if result.tool in MERGED_TOOLS and isinstance(result.data, list):
            if result.tool not in groups:
                groups[result.tool] = []
                merged.append(result)
            groups[result.tool].append(result)
        else:
            merged.append(result)
    output = []
    for result in merged:
        group = groups.get(result.tool) if result.tool in MERGED_TOOLS else None
        if not group or len(group) == 1:
            output.append(result)
            continue
        rows = list({json.dumps(row, sort_keys=True, default=str): row for item in group for row in item.data}.values())
        evidence = list({item.id: item for part in group for item in part.evidence}.values())
        warnings = list(dict.fromkeys(warning for part in group for warning in part.warnings))
        output.append(result.model_copy(update={
            "arguments": {"merged_calls": [part.arguments for part in group]},
            "data": rows, "evidence": evidence, "warnings": warnings,
            "total": len(rows), "returned": len(rows), "truncated": False,
        }))
    return output
