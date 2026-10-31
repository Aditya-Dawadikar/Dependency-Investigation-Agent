"""Fixed tool plans for known intents. A plan may use values from earlier results."""

from collections.abc import Callable

from depgraph.agent.models import Route
from depgraph.agent.results import ToolRunner
from depgraph.tools.investigation import DEFAULT_PATH_LIMIT
from depgraph.tools.schemas import ToolResult


def _paths(runner: ToolRunner, install_path: str) -> ToolResult | None:
    return runner.call("get_dependency_paths", install_path=install_path, production_only=False, limit=DEFAULT_PATH_LIMIT)


def _all_findings(runner: ToolRunner) -> ToolResult | None:
    return runner.call("find_findings", package=None, advisory=None, install_path=None)


def _findings(runner: ToolRunner, route: Route) -> str | None:
    """Find affected copies, then show how each one enters."""
    findings = _all_findings(runner)
    if findings is None:
        return None
    runner.call("list_instances", names=sorted({row["package"] for row in findings.data}))
    for install_path in dict.fromkeys(row["install_path"] for row in findings.data):
        _paths(runner, install_path)
        runner.call("get_direct_parents", install_path=install_path)
    return None


def _inventory(runner: ToolRunner, route: Route) -> str | None:
    runner.call("list_instances", names=list(route.packages))
    return None


def _trace(runner: ToolRunner, route: Route) -> str | None:
    """Trace the matching copies. With several copies and no version, ask which is meant."""
    instances = runner.call("list_instances", names=list(route.packages))
    if instances is None or not instances.data:
        return None
    rows = instances.data
    if route.version:
        rows = [row for row in rows if row["version"] == route.version]
        if not rows:
            return None
    elif len(rows) > 1:
        paths = "\n".join(f"- {row['install_path']} ({row['version']})" for row in rows)
        return f"There are {len(rows)} copies of {route.packages[0]}. Which one should I trace?\n{paths}"
    for row in rows:
        _paths(runner, row["install_path"])
    return None


def _override(runner: ToolRunner, route: Route) -> str | None:
    runner.call("simulate_override", overrides=route.overrides)
    return None


def _override_target(runner: ToolRunner, route: Route) -> str | None:
    """Resolve a package name to one copy. Several copies need a choice from the user."""
    if not route.packages:
        return "Which installed copy should change, and to which version?"
    instances = runner.call("list_instances", names=list(route.packages))
    if instances is None or not instances.data:
        return None
    rows = instances.data
    if len(rows) > 1:
        paths = "\n".join(f"- {row['install_path']} ({row['version']})" for row in rows)
        return f"There are {len(rows)} copies of {route.packages[0]}. Which one should change?\n{paths}"
    if not route.version:
        return f"Which version should the simulation use for {rows[0]['install_path']}?"
    runner.call("simulate_override", overrides={rows[0]["install_path"]: route.version})
    return None


def _limits(runner: ToolRunner, route: Route) -> str | None:
    runner.call("get_coverage_limits")
    return None


def _assurance(runner: ToolRunner, route: Route) -> str | None:
    _all_findings(runner)
    runner.call("get_production_exposure")
    runner.call("get_coverage_limits")
    return None


def _assurance_full(runner: ToolRunner, route: Route) -> str | None:
    _assurance(runner, route)
    runner.call("get_evidence_quality")
    return None


def _exposure(runner: ToolRunner, route: Route) -> str | None:
    runner.call("get_production_exposure")
    runner.call("get_coverage_limits")
    return None


def _impact(runner: ToolRunner, route: Route) -> str | None:
    """Classify exposure first, then read only the advisories with a production route."""
    exposure = runner.call("get_production_exposure")
    if exposure is not None:
        advisories = [
            label.split(" ")[0]
            for row in exposure.data
            if row["exposure"] == "production_path"
            for label in row["advisories"]
        ]
        for advisory in dict.fromkeys(advisories):
            runner.call("get_advisory", advisory=advisory)
    runner.call("get_coverage_limits")
    return None


def _advisory(runner: ToolRunner, route: Route) -> str | None:
    runner.call("get_advisory", advisory=route.advisory)
    return None


PLANS: dict[str, Callable[[ToolRunner, Route], str | None]] = {
    "findings": _findings,
    "inventory": _inventory,
    "trace": _trace,
    "override": _override,
    "override_target": _override_target,
    "limits": _limits,
    "assurance": _assurance,
    "assurance_full": _assurance_full,
    "exposure": _exposure,
    "impact": _impact,
    "advisory": _advisory,
}


def run_plan(runner: ToolRunner, route: Route) -> str | None:
    """Run a rule plan and return a clarifying question if the plan needs one."""
    return PLANS[route.plan](runner, route)
