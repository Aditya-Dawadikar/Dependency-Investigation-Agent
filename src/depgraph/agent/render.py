"""Code-rendered answer parts: facts, template explanations, limits, and the final layout."""

from collections.abc import Iterable, Sequence
from typing import Any

from depgraph.agent.models import Card, Route
from depgraph.tools.investigation import COVERAGE_LIMITS, counted
from depgraph.tools.schemas import Evidence, ToolResult

PATH_DISPLAY_LIMIT = 5
MAX_LISTED_SOURCES = 2
_ALL_LIMITS = tuple(name for name, _ in COVERAGE_LIMITS)
_INTENT_LIMITS = {
    "investigate_findings": ("Vulnerable function use", "Input reachability", "Other vulnerabilities"),
    "hypothetical_override": ("Override install behavior", "Other vulnerabilities", "Vulnerable function use"),
    "assurance_limits": _ALL_LIMITS,
    "production_impact": (
        "Vulnerable function use", "Input reachability", "Deployed contents", "Dev tool presence at runtime",
        "Mitigations", "Other vulnerabilities",
    ),
    "trace_instance": ("Vulnerable function use", "Deployed contents"),
    "explain_advisory": ("Vulnerable function use", "Input reachability", "Advisory completeness"),
    "free_form": ("Vulnerable function use", "Input reachability", "Other vulnerabilities"),
}
_GAPS = {
    "source": "Source code analysis is needed to answer this. The graph holds no source code, so I make no claim about calls.",
    "reachability": "Data-flow information is missing, so the records cannot show whether input reaches this package.",
    "image": "An image or SBOM is needed to confirm deployed contents. The lockfile only gives a dev-only or production classification.",
}


def _table(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def _labels(cards: Sequence[Card]) -> dict[str, str]:
    return {card.key: card.label for card in cards}


def _render_findings(result: ToolResult, scopes: dict[str, str], cards: dict[str, str]) -> str:
    rows = [
        (
            row["package"], row["version"], row["install_path"], row["advisory"], row["severity"], row["matched_rule"],
            scopes.get(row["install_path"], "dev-only" if row["dev_only"] else "production route"),
            f"[{cards.get('copy:' + row['install_path'], '-')}]",
        )
        for row in result.data
    ]
    copies = len({row["install_path"] for row in result.data})
    table = _table(("Package", "Version", "Install path", "Advisory", "Label", "Matched rule", "Scope", "Evidence"), rows)
    return f"## Findings\n\n{counted(result.total, 'finding')} on {counted(copies, 'copy').replace('copys', 'copies')}.\n\n{table}"


def _render_instances(result: ToolResult, affected: set[str]) -> str:
    rows = [(row["package"], row["version"], row["install_path"], row["findings"]) for row in result.data]
    clear = [row["install_path"] for row in result.data if not row["findings"]]
    text = f"## Installed copies\n\n{result.total} copies.\n\n" + _table(("Package", "Version", "Install path", "Findings"), rows)
    if not result.data:
        return f"## Installed copies\n\nNo copies of {', '.join(result.arguments['names'])} are in this lockfile."
    if clear and affected:
        text += f"\n\nNo ingested advisory matched: {', '.join(clear)}."
    return text


def _render_paths(results: Sequence[ToolResult]) -> str:
    total = sum(result.total or 0 for result in results)
    sections = [f"## Dependency paths\n\n{total} paths in total."]
    for result in results:
        install_path = result.arguments["install_path"]
        shown = result.data[:PATH_DISPLAY_LIMIT]
        lines = [f"### {install_path}", f"Showing {len(shown)} of {counted(result.total, 'path')}."]
        lines += [f"- {' > '.join(row['path'])}" for row in shown]
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def _render_parents(results: Sequence[ToolResult]) -> str:
    sections = ["## Direct parents"]
    for result in results:
        names = ", ".join(row["install_path"] or "application root" for row in result.data)
        sections.append(f"- {result.arguments['install_path']}: {result.total} ({names})")
    return "\n".join(sections)


def _render_exposure(result: ToolResult) -> str:
    rows = [
        (row["exposure"], row["package"], row["version"], row["install_path"], ", ".join(row["advisories"]))
        for row in result.data
    ]
    production = sum(row["exposure"] == "production_path" for row in result.data)
    summary = (
        f"{production} matched copies have a production dependency route. "
        f"{len(result.data) - production} matched copies are dev-only in the lockfile."
    )
    return f"## Production exposure\n\n{summary}\n\n" + _table(("Exposure", "Package", "Version", "Install path", "Advisories"), rows)


def _render_simulation(result: ToolResult) -> str:
    data = result.data
    changes = ", ".join(f"{item['install_path']} from {item['from']} to {item['to']}" for item in data["changes"])
    measures = [
        ("Findings", data["findings_before"], data["findings_after"]),
        ("Affected copies", data["affected_copies_before"], data["affected_copies_after"]),
        ("Paths to affected copies", data["affected_paths_before"], data["affected_paths_after"]),
    ]
    lines = [
        "## Hypothetical change",
        "",
        f"Hypothetical simulation only: {changes}. Nothing in the graph changed.",
        "Nested copies and dependency edges were not changed, and no package manager was run.",
        "",
        _table(("Measure", "Before", "After"), measures),
        "",
        f"Removed ({len(data['removed'])}): " + (", ".join(f"{path} {advisory}" for path, advisory, _ in data["removed"]) or "none"),
        f"Added ({len(data['added'])}): " + (", ".join(f"{path} {advisory}" for path, advisory, _ in data["added"]) or "none"),
        f"Unchanged: {len(data['unchanged'])}",
        "",
        "### Copies that keep findings",
        *[
            f"- {row['package']}@{row['version']} at {row['install_path']}: {', '.join(row['advisories'])}"
            for row in data["remaining"]
        ],
    ]
    conflicts = data["range_conflicts"]
    if conflicts:
        lines += ["", "### Declared range conflicts"]
        lines += [f"- {row['parent']} declares {row['declared_range']}" for row in conflicts]
    return "\n".join(lines)


def _render_advisory(result: ToolResult) -> str:
    row = result.data
    lines = [f"## Advisory {row['advisory']}", "", f"Label: {row['severity']}. Summary: {row['summary']}", ""]
    rows = [(item["package"], item["rule"], ", ".join(item["matched"]) or "not installed") for item in row["ranges"]]
    return "\n".join(lines) + _table(("Package", "Rule", "Matched copies"), rows)


def _render_quality(result: ToolResult) -> str:
    rows = [
        (row["package"], row["version"], row["install_path"], "yes" if row["has_integrity"] else "no")
        for row in result.data
    ]
    return "## Evidence quality\n\n" + _table(("Package", "Version", "Install path", "Integrity value"), rows)


def _render_coverage(result: ToolResult) -> str:
    coverage = result.data["coverage"]
    named = coverage["packages_with_advisory_coverage"]
    installed = coverage["installed_packages"]
    return (
        "## Coverage\n\n"
        f"{coverage['advisories_checked']} advisories were checked. They name {named} of {installed} installed "
        f"packages ({coverage['installed_copies']} installed copies), so having no finding says very little "
        f"about the other {installed - named}."
    )


def _render_generic(result: ToolResult) -> str:
    if isinstance(result.data, list) and result.data and isinstance(result.data[0], dict):
        headers = [key for key in result.data[0] if key != "evidence"]
        return f"## {result.tool}\n\n" + _table(headers, ([row.get(key) for key in headers] for row in result.data))
    return f"## {result.tool}\n\n{result.data}"


def render_facts(results: Sequence[ToolResult], cards: Sequence[Card]) -> str:
    """Render the factual sections from tool results."""
    labels = _labels(cards)
    by_tool: dict[str, list[ToolResult]] = {}
    for result in results:
        by_tool.setdefault(result.tool, []).append(result)
    scopes = {
        row["install_path"]: "dev-only" if row["exposure"] == "dev_only" else "production route"
        for result in by_tool.get("get_production_exposure", [])
        for row in result.data
    }
    affected = {row["install_path"] for result in by_tool.get("find_findings", []) for row in result.data}

    sections = []
    for tool, group in by_tool.items():
        if tool == "find_findings":
            sections.append(_render_findings(group[0], scopes, labels))
        elif tool == "list_instances":
            sections += [_render_instances(result, affected) for result in group]
        elif tool == "get_dependency_paths":
            sections.append(_render_paths(group))
        elif tool == "get_direct_parents":
            sections.append(_render_parents(group))
        elif tool == "get_production_exposure":
            sections.append(_render_exposure(group[0]))
        elif tool == "simulate_override":
            sections += [_render_simulation(result) for result in group]
        elif tool == "get_advisory":
            sections += [_render_advisory(result) for result in group]
        elif tool == "get_evidence_quality":
            sections.append(_render_quality(group[0]))
        elif tool == "get_coverage_limits":
            sections.append(_render_coverage(group[0]))
        else:
            sections += [_render_generic(result) for result in group]
    return "\n\n".join(sections)


def _copy_list(rows: Iterable[dict[str, Any]]) -> str:
    return ", ".join(f"{row['package']}@{row['version']}" for row in rows)


def _entry_lines(results: Iterable[ToolResult]) -> list[str]:
    """Describe how each traced copy enters, from its shortest path."""
    lines = []
    for result in results:
        if result.tool != "get_dependency_paths" or not result.data:
            continue
        install_path = result.arguments["install_path"]
        hops = result.data[0]["path"]
        name = hops[-1]
        if len(hops) == 2:
            lines.append(f"{name} at {install_path} is a direct dependency of the application.")
        else:
            lines.append(
                f"{name} at {install_path} has {counted(result.total, 'dependency path')}. "
                f"The shortest enters through {hops[1]} and takes {len(hops) - 1} hops."
            )
    return lines


def template_explanation(route: Route, results: Sequence[ToolResult], failures: Sequence[str]) -> list[str]:
    """Write the rule-based explanation. No model is involved."""
    by_tool = {result.tool: result for result in results}
    lines = []
    exposure = by_tool.get("get_production_exposure")
    findings = by_tool.get("find_findings")
    simulation = by_tool.get("simulate_override")
    if findings:
        copies = len({row["install_path"] for row in findings.data})
        lines.append(
            f"{len(findings.data)} findings on {copies} copies show that installed versions fall within published "
            "affected ranges. They do not prove that the application is exploitable."
        )
    lines += _entry_lines(results)
    if exposure:
        production = [row for row in exposure.data if row["exposure"] == "production_path"]
        dev_only = [row for row in exposure.data if row["exposure"] == "dev_only"]
        lines.append(
            f"{len(production)} matched copies have a production dependency route: {_copy_list(production)}. "
            f"{len(dev_only)} matched copies are reached only through development dependencies: {_copy_list(dev_only)}."
        )
        lines.append("A dev-only classification does not show that a copy is harmless.")
    if simulation:
        data = simulation.data
        lines.append(
            f"In this hypothetical change, findings would go from {data['findings_before']} to "
            f"{data['findings_after']}, affected copies from {data['affected_copies_before']} to "
            f"{data['affected_copies_after']}, and paths to affected copies from {data['affected_paths_before']} to "
            f"{data['affected_paths_after']}."
        )
        lines.append(f"{_copy_list(data['remaining'])} keep their findings.")
        if data["range_conflicts"]:
            lines.append("A declared range conflict is a warning. It does not predict what an installer would do.")
    if "get_advisory" in by_tool and route.intent == "explain_advisory":
        lines.append("An advisory describes the package in general. A match does not prove that this application is exploitable.")
    if route.intent == "assurance_limits" and findings:
        lines.append("The findings above are what the records establish. The limits below are what remains uncertain.")
    lines += [f"Unavailable: {failure}" for failure in failures]
    return lines or ["The records returned no matching data. This does not establish that nothing is present elsewhere."]


def render_limits(route: Route, results: Sequence[ToolResult], failures: Sequence[str]) -> str:
    """Render the limits section, which holds even when the coverage tool failed."""
    wanted = _INTENT_LIMITS.get(route.intent, ())
    reasons = dict(COVERAGE_LIMITS)
    lines = [f"- **{name}:** {reasons[name]}" for name in wanted]
    lines.insert(
        0,
        "- **What a match means:** A finding means an installed version falls within a published affected range. "
        "Findings do not prove that the application is exploitable, and a production route does not show that "
        "the vulnerable code runs.",
    )
    if route.gap:
        lines.insert(1, f"- **Missing information:** {_GAPS[route.gap]}")
    coverage = next((result for result in results if result.tool == "get_coverage_limits"), None)
    if coverage is None and failures:
        lines.insert(1, "- **Incomplete evidence:** Coverage data could not be read, so this evidence is incomplete.")
    return "\n".join(lines)


def _source_of(evidence: Evidence, registry: dict[str, Evidence], seen: set[str]) -> list[Evidence]:
    if evidence.id in seen:
        return []
    seen.add(evidence.id)
    if evidence.json_pointer:
        return [evidence]
    found = []
    for item in evidence.derived_from:
        if item in registry:
            found += _source_of(registry[item], registry, seen)
    return found


def render_evidence(cards: Sequence[Card], registry: dict[str, Evidence]) -> str:
    """List each card with the source locations behind it."""
    lines = []
    for card in cards:
        sources = _source_of(card.evidence, registry, set())
        located = [f"{item.source_path} {item.json_pointer}" for item in sources[:MAX_LISTED_SOURCES]]
        if len(sources) > MAX_LISTED_SOURCES:
            located.append(f"and {len(sources) - MAX_LISTED_SOURCES} more")
        suffix = f" ({'; '.join(located)})" if located else ""
        lines.append(f"[{card.label}] {card.evidence.claim}{suffix}")
    return "\n".join(lines)


def render_answer(
    question: str,
    snapshot: str | None,
    source: str,
    facts: str,
    explanation: Sequence[str],
    limits: str,
    evidence: str,
    warnings: Sequence[str],
) -> str:
    """Assemble the final answer in its fixed order."""
    parts = [f"# {question}", f"**Snapshot:** {snapshot}\n**Explanation source:** {source}"]
    if facts:
        parts.append(facts)
    parts.append("## Explanation\n\n" + "\n\n".join(explanation))
    if limits:
        parts.append("## What this does not establish\n\n" + limits)
    if evidence:
        parts.append("## Evidence\n\n" + evidence)
    if warnings:
        parts.append("## Warnings\n\n" + "\n".join(f"- {warning}" for warning in warnings))
    return "\n\n".join(parts)
