"""LLM tool planning for free-form questions, with every safeguard enforced in code."""

from typing import Any

from pydantic import BaseModel, Field, ValidationError

from depgraph.agent.context import build_plan_context, digest
from depgraph.agent.events import RunLog, invoke_logged
from depgraph.agent.results import ToolRunner
from depgraph.tools.investigation import DEFAULT_PATH_LIMIT
from depgraph.tools.schemas import ToolError, ToolResult


class ListInstances(BaseModel):
    """List installed copies of the named packages."""
    names: list[str]


class FindFindings(BaseModel):
    """List advisory matches, optionally filtered."""
    package: str | None = None
    advisory: str | None = None
    install_path: str | None = None


class GetDependencyPaths(BaseModel):
    """Trace one installed copy back to the application root."""
    install_path: str
    production_only: bool = False
    limit: int = Field(default=DEFAULT_PATH_LIMIT, ge=1, le=DEFAULT_PATH_LIMIT)


class InstallPath(BaseModel):
    """Identify one installed copy."""
    install_path: str


class NoArguments(BaseModel):
    """This tool takes no arguments."""


class GetAdvisory(BaseModel):
    """Show one advisory by ID or alias, with its matched copies."""
    advisory: str


class SimulateOverride(BaseModel):
    """Evaluate hypothetical versions, keyed by exact install path."""
    overrides: dict[str, str]


class FindVersion(BaseModel):
    """Find an exact package version in every snapshot."""
    name: str
    version: str


class Expand(BaseModel):
    """Open a page of an earlier result by its handle."""
    handle: str
    group_by: str | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=5, ge=1, le=20)


TOOL_ARGUMENTS: dict[str, type[BaseModel]] = {
    "list_instances": ListInstances,
    "find_findings": FindFindings,
    "get_dependency_paths": GetDependencyPaths,
    "get_direct_parents": InstallPath,
    "get_direct_dependencies": InstallPath,
    "get_production_exposure": NoArguments,
    "get_review_order": NoArguments,
    "get_advisory": GetAdvisory,
    "simulate_override": SimulateOverride,
    "get_evidence_quality": NoArguments,
    "get_coverage_limits": NoArguments,
    "find_version_across_snapshots": FindVersion,
    "expand": Expand,
}


def tool_schemas() -> list[dict[str, Any]]:
    """Return tool schemas for the model. The snapshot is not among the parameters."""
    return [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": model.__doc__ or name,
                "parameters": model.model_json_schema(),
            },
        }
        for name, model in TOOL_ARGUMENTS.items()
    ]


def _run_call(runner: ToolRunner, name: str, arguments: dict[str, Any]) -> tuple[ToolResult | None, str]:
    """Validate and run one model request. Rejected requests return an error for the planner."""
    model = TOOL_ARGUMENTS.get(name)
    if model is None:
        return None, f"{name}: rejected, not an available tool."
    try:
        values = model.model_validate(arguments).model_dump()
    except ValidationError as error:
        return None, f"{name}: rejected, invalid arguments: {error.errors()[0]['msg']}"
    if name == "expand":
        try:
            page = runner.expand(**values)
        except ToolError as error:
            return None, f"expand: {error}"
        runner.store["x_" + str(len(runner.store))] = page
        return page, digest(runner, page)
    result = runner.call(name, **values)
    if result is None:
        return None, f"{name}: failed: {runner.failures[-1]}"
    return result, digest(runner, result)


def plan_with_llm(
    llm: Any, runner: ToolRunner, question: str, max_rounds: int, max_calls: int, log: RunLog
) -> list[str]:
    """Let the model choose tools within the limits.

    Returns:
        Warnings about limits reached. Tool results go to the runner.
    """
    schemas = tool_schemas()
    log.show("planner_tools", "plan", tools=schemas, max_rounds=max_rounds, max_calls=max_calls)
    model = llm.bind_tools(schemas)
    digests: list[str] = []
    made = 0
    for round_number in range(1, max_rounds + 1):
        log.show("planner_round", "plan", round=round_number, calls_made=made, digests=list(digests))
        response = invoke_logged(model, build_plan_context(question, digests), log, "plan")
        requests = getattr(response, "tool_calls", None) or []
        if not requests:
            log.add("decision", "plan", decision="stop", round=round_number, calls_made=made)
            return []
        for request in requests:
            if made >= max_calls:
                log.add("decision", "plan", decision="call_limit", round=round_number, calls_made=made)
                return [f"The tool call limit of {max_calls} was reached, so this answer may be partial."]
            made += 1
            result, line = _run_call(runner, request["name"], request.get("args") or {})
            log.add(
                "decision", "plan", decision="tool_requested", round=round_number, tool=request["name"],
                arguments=request.get("args"), accepted=result is not None, outcome=line,
            )
            digests.append(line)
    log.add("decision", "plan", decision="round_limit", round=max_rounds, calls_made=made)
    return [f"The planning limit of {max_rounds} rounds was reached, so this answer may be partial."]
