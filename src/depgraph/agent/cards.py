"""Evidence cards: one compact, citable item per copy, advisory, simulation, or limit."""

from collections.abc import Sequence
from typing import Any

from depgraph.agent.models import Card
from depgraph.tools.investigation import build_evidence, counted
from depgraph.tools.schemas import Evidence, ToolResult

MAX_GENERIC_CARDS = 20


def _by_tool(results: Sequence[ToolResult], tool: str) -> list[ToolResult]:
    return [result for result in results if result.tool == tool]


def _ids(evidence: Sequence[Evidence]) -> list[str]:
    return list(dict.fromkeys(item.id for item in evidence))


def _at_pointer(result: ToolResult, pointer: str, source_path: str | None = None) -> list[Evidence]:
    """Return evidence at an exact source location.

    Claims cannot select evidence, because install paths can contain each other. Pointers
    repeat across advisory files, so an advisory pointer also needs its file.
    """
    return [
        item
        for item in result.evidence
        if item.json_pointer == pointer and (source_path is None or item.source_path == source_path)
    ]


def _copy_facts(results: Sequence[ToolResult]) -> dict[str, dict[str, Any]]:
    """Merge what the tools report about each copy."""
    copies: dict[str, dict[str, Any]] = {}

    def copy(row: dict[str, Any]) -> dict[str, Any]:
        return copies.setdefault(
            row["install_path"],
            {"name": f"{row['package']}@{row['version']}", "advisories": [], "sources": []},
        )

    for result in _by_tool(results, "find_findings"):
        for row in result.data:
            item = copy(row)
            item["advisories"].append(row["advisory"])
            item["scope"] = "dev-only" if row["dev_only"] else "production route"
            item["sources"] += _at_pointer(result, row["version_pointer"])
            item["sources"] += _at_pointer(result, row["rule_pointer"], row["advisory_file"])
    for result in _by_tool(results, "get_production_exposure"):
        for row in result.data:
            item = copy(row)
            item["scope"] = "dev-only" if row["exposure"] == "dev_only" else "production route"
            item["advisories"] += [label.split(" ")[0] for label in row["advisories"]]
            item["sources"] += _at_pointer(result, row["evidence"])
    for result in _by_tool(results, "list_instances"):
        for row in result.data:
            if row["install_path"] in copies or len(result.data) <= MAX_GENERIC_CARDS:
                item = copy(row)
                item["sources"] += _at_pointer(result, row["evidence"])
                item["finding_count"] = max(item.get("finding_count", 0), row.get("findings") or 0)
    for result in _by_tool(results, "get_dependency_paths"):
        install_path = result.arguments["install_path"]
        if install_path in copies:
            copies[install_path]["paths"] = result.total
            if result.data:
                copies[install_path]["shortest"] = " > ".join(result.data[0]["path"])
            copies[install_path]["sources"] += result.evidence
    for result in _by_tool(results, "get_direct_parents"):
        install_path = result.arguments["install_path"]
        if install_path in copies:
            copies[install_path]["parents"] = result.total
            copies[install_path]["sources"] += result.evidence
    return copies


def _copy_cards(results: Sequence[ToolResult]) -> list[tuple[str, str, str, list[str]]]:
    cards = []
    for install_path, item in _copy_facts(results).items():
        advisories = list(dict.fromkeys(item["advisories"]))
        parts = [f"{item['name']} at {install_path}"]
        if item.get("scope"):
            parts.append(item["scope"])
        if advisories:
            parts.append(f"{counted(len(advisories), 'advisory').replace('advisorys', 'advisories')}: {', '.join(advisories)}")
        elif item.get("finding_count"):
            # This run did not list findings, so the IDs are unknown here, but the copy has
            # some. Saying "no matched advisory" would contradict the findings question.
            parts.append(f"{counted(item['finding_count'], 'advisory finding')}, advisory IDs not retrieved")
        else:
            parts.append("no matched advisory")
        if "paths" in item:
            parts.append(counted(item["paths"], "dependency path"))
        if "parents" in item:
            parts.append(counted(item["parents"], "direct parent"))
        brief = "; ".join(parts)
        claim = f"{brief}; shortest path {item['shortest']}" if "shortest" in item else brief
        cards.append((f"copy:{install_path}", claim, brief, _ids(item["sources"])))
    return cards


def _advisory_cards(results: Sequence[ToolResult]) -> list[tuple[str, str, str, list[str]]]:
    cards = []
    for result in _by_tool(results, "get_advisory"):
        row = result.data
        matched = [copy for item in row["ranges"] for copy in item["matched"]]
        claim = (
            f"{row['advisory']}: label {row['severity']}, aliases {', '.join(row['aliases']) or 'none'}; "
            f"matched copies ({len(matched)}): {', '.join(matched) or 'none'}"
        )
        cards.append((f"advisory:{row['advisory']}", claim, claim, _ids(result.evidence)))
    return cards


def _simulation_cards(results: Sequence[ToolResult]) -> list[tuple[str, str, str, list[str]]]:
    cards = []
    for result in _by_tool(results, "simulate_override"):
        data = result.data
        summary = next(item for item in result.evidence if item.type == "derived")
        remaining = ", ".join(f"{row['package']}@{row['version']}" for row in data["remaining"]) or "none"
        conflicts = ", ".join(
            f"{row['parent']} declares {row['declared_range']}" for row in data["range_conflicts"]
        ) or "none"
        brief = summary.claim
        claim = f"{brief}; still affected: {remaining}; conflicts: {conflicts}"
        cards.append(("simulation", claim, claim, _ids([summary, *result.evidence])))
    return cards


def _coverage_cards(results: Sequence[ToolResult]) -> list[tuple[str, str, str, list[str]]]:
    cards = []
    for result in _by_tool(results, "get_coverage_limits"):
        for item in result.evidence:
            key = "coverage" if item.type == "derived" else f"limit:{item.claim.split(':')[0]}"
            cards.append((key, item.claim, item.claim, [item.id]))
    return cards


def _quality_cards(results: Sequence[ToolResult]) -> list[tuple[str, str, str, list[str]]]:
    cards = []
    for result in _by_tool(results, "get_evidence_quality"):
        weak = [row["install_path"] for row in result.data if not row["has_integrity"]]
        claim = (
            f"{len(weak)} of {len(result.data)} affected copies lack resolved and integrity values: "
            f"{', '.join(weak) or 'none'}"
        )
        cards.append(("quality", claim, claim, _ids(result.evidence)))
    return cards


def _relation_cards(results: Sequence[ToolResult]) -> list[tuple[str, str, str, list[str]]]:
    """Name each copy's direct parents and direct dependencies, so a model can cite who they are."""
    cards = []
    for result in _by_tool(results, "get_direct_parents"):
        target = result.arguments["install_path"]
        names = [f"{row['parent']}@{row['version']} at {row['install_path']}" if row["install_path"]
                 else f"the application root, {row['parent']}@{row['version']}" for row in result.data]
        claim = f"Direct parents of {target} ({len(names)}): {', '.join(names) or 'none'}"
        cards.append((f"parents:{target}", claim, claim, _ids(result.evidence)))
    for result in _by_tool(results, "get_direct_dependencies"):
        target = result.arguments["install_path"]
        names = [f"{row['dependency']}@{row['resolved_version']} at {row['install_path']}"
                 for row in result.data[:MAX_GENERIC_CARDS]]
        more = len(result.data) - len(names)
        claim = (f"{target} depends directly on {len(result.data)} copies: {', '.join(names) or 'none'}"
                 + (f", and {more} more" if more > 0 else ""))
        cards.append((f"dependencies:{target}", claim, claim, _ids(result.evidence)))
    return cards


def _other_cards(results: Sequence[ToolResult], relations: bool = False) -> list[tuple[str, str, str, list[str]]]:
    """Keep plain evidence for tools with no dedicated card."""
    covered = {
        "find_findings", "get_production_exposure", "list_instances", "get_dependency_paths",
        "get_direct_parents", "get_advisory", "simulate_override", "get_coverage_limits", "get_evidence_quality",
    }
    if relations:
        covered.add("get_direct_dependencies")
    items = [item for result in results if result.tool not in covered for item in result.evidence]
    return [(f"other:{item.id}", item.claim, item.claim, [item.id]) for item in items[:MAX_GENERIC_CARDS]]


def build_cards(results: Sequence[ToolResult], relations: bool = False) -> tuple[list[Card], list[Evidence]]:
    """Build labelled cards and the derived evidence that backs them.

    Labels follow result order, so the same run gives the same labels. relations adds cards
    that name each copy's direct parents and dependencies. The scoped agents use them,
    because their multi-hop answers turn on those names; the other versions are unchanged.
    """
    rows = [
        *_simulation_cards(results),
        *_copy_cards(results),
        *(_relation_cards(results) if relations else []),
        *_advisory_cards(results),
        *_quality_cards(results),
        *_coverage_cards(results),
        *_other_cards(results, relations),
    ]
    cards = []
    for index, (key, claim, brief, sources) in enumerate(rows, start=1):
        evidence = build_evidence("derived", claim, derived_from=sources)
        cards.append(Card(label=f"E{index}", key=key, evidence=evidence, brief=brief))
    return cards, [card.evidence for card in cards]
