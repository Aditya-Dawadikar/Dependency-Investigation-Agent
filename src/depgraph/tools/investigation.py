"""Investigation tools: facts from the repository, with evidence and validation."""

import hashlib
import json
from collections.abc import Mapping, Sequence
from typing import Any

import nodesemver

from depgraph.graph.repository import COUNTED_TOOLS, GraphRepository
from depgraph.matching.osv import in_range
from depgraph.tools.schemas import (
    Evidence,
    EvidenceType,
    InvalidOverride,
    InvalidVersion,
    ToolResult,
    UnknownAdvisory,
    UnknownInstance,
    UnknownSnapshot,
)

Row = dict[str, Any]

DEFAULT_PATH_LIMIT = 50
APPLICATION_ROOT = "application root"

COVERAGE_LIMITS = (
    ("Vulnerable function use", "Application and package source code are not in the graph."),
    ("Input reachability", "No data-flow or runtime information exists."),
    ("Deployed contents", "The lockfile is not a record of a deployed machine."),
    ("Dev tool presence at runtime", "The deployment process is not in the inputs."),
    ("Mitigations", "WAF, sanitization, and configuration are not in the inputs."),
    ("Other vulnerabilities", "Only the ingested advisories are checked."),
    ("Bundled copy origin", "Bundled entries have no resolved or integrity value."),
    ("Override install behavior", "The simulation does not run a package manager."),
    ("Advisory completeness", "Advisory ranges are taken as published."),
)


def counted(count: int, noun: str) -> str:
    """Return a count with its noun, such as "1 path" or "34 paths"."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def build_evidence(
    type_: EvidenceType,
    claim: str,
    source_path: str | None = None,
    source_sha256: str | None = None,
    json_pointer: str | None = None,
    value: Any = None,
    derived_from: Sequence[str] = (),
) -> Evidence:
    """Build an evidence record with an ID derived from its content."""
    key = json.dumps([type_, claim, source_sha256, json_pointer, value], default=str, sort_keys=True)
    return Evidence(
        id="ev_" + hashlib.sha256(key.encode()).hexdigest()[:8],
        type=type_,
        claim=claim,
        source_path=source_path,
        source_sha256=source_sha256,
        json_pointer=json_pointer,
        value=value,
        derived_from=list(derived_from),
    )


def _scope_arguments(packages: Sequence[str] | None, install_paths: Sequence[str] | None) -> dict[str, Any]:
    """Record scope filters only when set, so unscoped results keep their original arguments."""
    arguments: dict[str, Any] = {}
    if packages:
        arguments["packages"] = list(packages)
    if install_paths:
        arguments["install_paths"] = list(install_paths)
    return arguments


def _unique(evidence: Sequence[Evidence]) -> list[Evidence]:
    """Remove repeated evidence and keep the original order."""
    return list({item.id: item for item in evidence}.values())


class InvestigationTools:
    """Read-only operations that return facts with evidence. They contain no Cypher."""

    def __init__(self, repository: GraphRepository):
        self._repository = repository

    def list_snapshots(self) -> ToolResult:
        """List available snapshots."""
        rows = self._repository.list_snapshots()
        return ToolResult(tool="list_snapshots", arguments={}, data=rows, total=len(rows), returned=len(rows))

    def list_instances(self, snapshot: str, names: Sequence[str]) -> ToolResult:
        """List installed copies of the named packages."""
        source = self._snapshot(snapshot)
        rows = self._repository.list_instances(snapshot, names)
        evidence = [self._version_evidence(source, row) for row in rows]
        return self._result("list_instances", {"names": list(names)}, source, rows, evidence)

    def get_instance(self, snapshot: str, install_path: str) -> ToolResult:
        """Return one installed copy.

        Raises:
            UnknownInstance: If no copy exists at the path.
        """
        source = self._snapshot(snapshot)
        row = self._instance(snapshot, install_path)
        return self._result(
            "get_instance", {"install_path": install_path}, source, row, [self._version_evidence(source, row)]
        )

    def find_findings(
        self,
        snapshot: str,
        package: str | None = None,
        advisory: str | None = None,
        install_path: str | None = None,
        packages: Sequence[str] | None = None,
        install_paths: Sequence[str] | None = None,
    ) -> ToolResult:
        """List active findings, with evidence from the lockfile and the advisory.

        A finding means a version is in a published range. It does not prove exploitability.
        packages and install_paths scope the list to several names or copies at once.
        """
        source = self._snapshot(snapshot)
        rows = self._repository.find_findings(snapshot, package, advisory, install_path, packages, install_paths)
        evidence = [item for row in rows for item in self._finding_evidence(source, row)]
        arguments = {"package": package, "advisory": advisory, "install_path": install_path,
                     **_scope_arguments(packages, install_paths)}
        return self._result("find_findings", arguments, source, rows, evidence)

    def get_dependency_paths(
        self,
        snapshot: str,
        install_path: str,
        production_only: bool = False,
        limit: int = DEFAULT_PATH_LIMIT,
    ) -> ToolResult:
        """Trace a copy back to the root.

        The result reports the total path count when limit shortens the list.
        """
        source = self._snapshot(snapshot)
        self._instance(snapshot, install_path)
        rows = self._repository.get_dependency_paths(snapshot, install_path, production_only)
        shown = rows[:limit]
        evidence = [
            build_evidence("edge", " > ".join(row["path"]), source["lockfile"], source["lockfile_sha256"], pointer)
            for row in shown
            for pointer in row["evidence"]
        ]
        evidence.append(
            build_evidence(
                "derived",
                f"{install_path} has {counted(len(rows), 'dependency path')} from the application root",
                value=len(rows),
                derived_from=[item.id for item in _unique(evidence)],
            )
        )
        warnings = []
        if source["max_path_hops"] is None:
            warnings.append("The longest path is unknown, so this path list may be incomplete.")
        arguments = {"install_path": install_path, "production_only": production_only, "limit": limit}
        result = self._result(
            "get_dependency_paths",
            arguments,
            source,
            shown,
            evidence,
            warnings,
            total=len(rows),
        )
        result.overflow = rows[limit:]
        return result

    def get_direct_parents(self, snapshot: str, install_path: str) -> ToolResult:
        """List the packages that resolve directly to a copy."""
        return self._edges("get_direct_parents", snapshot, install_path, self._repository.get_direct_parents)

    def get_direct_dependencies(self, snapshot: str, install_path: str) -> ToolResult:
        """List the copies that a package resolves to directly."""
        return self._edges("get_direct_dependencies", snapshot, install_path, self._repository.get_direct_dependencies)

    def get_production_exposure(
        self, snapshot: str, packages: Sequence[str] | None = None, install_paths: Sequence[str] | None = None
    ) -> ToolResult:
        """Separate affected copies with a production route from dev-only copies.

        A production route is a dependency record. It does not show that vulnerable code runs.
        The result warns if traversal and the lockfile dev flag disagree. packages and
        install_paths limit it to those affected copies.
        """
        source = self._snapshot(snapshot)
        rows = self._repository.get_production_exposure(snapshot, packages, install_paths)
        evidence = [self._version_evidence(source, row) for row in rows]
        warnings = [
            f"{row['install_path']}: graph traversal and the lockfile dev flag disagree."
            for row in rows
            if (row["exposure"] == "dev_only") != row["lockfile_dev_flag"]
        ]
        arguments = _scope_arguments(packages, install_paths)
        return self._result("get_production_exposure", arguments, source, rows, evidence, warnings)

    def get_review_order(
        self, snapshot: str, packages: Sequence[str] | None = None, install_paths: Sequence[str] | None = None
    ) -> ToolResult:
        """Suggest a review order. This is not a risk score."""
        source = self._snapshot(snapshot)
        rows = self._repository.get_review_order(snapshot, packages, install_paths)
        evidence = [self._version_evidence(source, row) for row in rows]
        return self._result("get_review_order", _scope_arguments(packages, install_paths), source, rows, evidence)

    def get_advisory(self, snapshot: str, advisory: str) -> ToolResult:
        """Return an advisory by ID or alias with its matched copies.

        The details field is untrusted text from the advisory.

        Raises:
            UnknownAdvisory: If no advisory matches.
        """
        source = self._snapshot(snapshot)
        row = self._repository.get_advisory(snapshot, advisory)
        if row is None:
            raise UnknownAdvisory(f"Unknown advisory: {advisory}")
        evidence = [
            build_evidence(
                "advisory_rule",
                f"{row['advisory']} applies to {item['package']} at {item['rule']}",
                row["advisory_file"],
                row["advisory_sha256"],
                item["pointer"],
            )
            for item in row["ranges"]
        ]
        return self._result("get_advisory", {"advisory": advisory}, source, row, evidence)

    def simulate_override(self, snapshot: str, overrides: Mapping[str, str]) -> ToolResult:
        """Evaluate hypothetical versions for specific install paths.

        The graph is only read. Only the listed copies change, and dependency edges stay as
        they are. The result reports findings removed, added, and unchanged, affected path
        counts, and declared ranges that the new version does not satisfy.

        Args:
            snapshot: The snapshot ID.
            overrides: New versions, keyed by install path.

        Raises:
            UnknownInstance: If an install path does not exist.
            InvalidVersion: If a version cannot be parsed.
            InvalidOverride: If there is nothing to change, or a key is the application root.
        """
        source = self._snapshot(snapshot)
        if not overrides:
            raise InvalidOverride("No override was requested.")
        for install_path, version in overrides.items():
            if not install_path:
                raise InvalidOverride("The application root is not an installed copy.")
            self._instance(snapshot, install_path)
            if not nodesemver.valid(version, True):
                raise InvalidVersion(f"Invalid version: {version}")

        base = self._repository.find_findings(snapshot)
        base_keys = {self._finding_key(row) for row in base}
        path_counts = self._repository.get_affected_path_counts(snapshot)
        new_keys: set[tuple[str, str, str]] = set()
        changes = []
        conflicts = []
        for install_path, version in overrides.items():
            instance = self._instance(snapshot, install_path)
            rules = self._repository.get_package_rules(instance["package"])
            matched = {
                (install_path, rule["advisory"], rule["range_id"])
                for rule in rules
                if not rule["withdrawn"] and in_range(version, json.loads(rule["events"]))
            }
            new_keys |= matched
            changes.append({"install_path": install_path, "from": instance["version"], "to": version})
            conflicts += self._range_conflicts(snapshot, install_path, version)

        overridden = set(overrides)
        kept = {key for key in base_keys if key[0] not in overridden}
        after_keys = kept | new_keys
        cleared = {key[0] for key in base_keys} - {key[0] for key in after_keys}
        newly_affected = {key[0] for key in after_keys} - {key[0] for key in base_keys}
        paths_before = sum(path_counts.values())
        paths_after = paths_before - sum(path_counts.get(path, 0) for path in cleared)
        paths_after += sum(
            len(self._repository.get_dependency_paths(snapshot, path)) for path in newly_affected
        )

        after_fingerprint = self._snapshot(snapshot)["fingerprint"]
        warnings = [
            f"{item['parent']} declares {item['declared_range']}, which {item['version']} does not satisfy."
            for item in conflicts
        ]
        if after_fingerprint != source["fingerprint"]:
            warnings.append("The graph changed during the simulation, so this result may be inconsistent.")

        data = {
            "hypothetical": True,
            "changes": changes,
            "removed": sorted(base_keys - after_keys),
            "added": sorted(after_keys - base_keys),
            "unchanged": sorted(base_keys & after_keys),
            "remaining": self._remaining(base, after_keys),
            "findings_before": len(base_keys),
            "findings_after": len(after_keys),
            "affected_copies_before": len({key[0] for key in base_keys}),
            "affected_copies_after": len({key[0] for key in after_keys}),
            "affected_paths_before": paths_before,
            "affected_paths_after": paths_after,
            "range_conflicts": conflicts,
            "limits": [
                "Dependency edges and nested copies were not changed.",
                "No package manager was run.",
                "Only ingested advisories were evaluated.",
            ],
        }
        evidence = [
            build_evidence(
                "edge",
                f"{item['parent']} declares {item['declared_range']}",
                source["lockfile"],
                source["lockfile_sha256"],
                item["evidence"],
                item["declared_range"],
            )
            for item in conflicts
        ]
        evidence += self._override_evidence(source, base, data, evidence)
        return self._result("simulate_override", {"overrides": dict(overrides)}, source, data, evidence, warnings)

    def get_evidence_quality(
        self, snapshot: str, packages: Sequence[str] | None = None, install_paths: Sequence[str] | None = None
    ) -> ToolResult:
        """Show which affected copies lack independent origin details."""
        source = self._snapshot(snapshot)
        rows = self._repository.get_evidence_quality(snapshot, packages, install_paths)
        evidence = [self._version_evidence(source, row) for row in rows]
        return self._result("get_evidence_quality", _scope_arguments(packages, install_paths), source, rows, evidence)

    def count_rows(self, snapshot: str, tool: str, **arguments: Any) -> int | None:
        """Count the rows a tool call would return, without reading them.

        Returns:
            The count, or None if the tool has no count query. Such tools return one
            object of bounded size, such as an advisory or the coverage summary.
        """
        if tool not in COUNTED_TOOLS:
            return None
        return self._repository.count_rows(tool, snapshot, **arguments)

    def get_coverage_limits(self, snapshot: str) -> ToolResult:
        """Return coverage counts and what the data cannot establish."""
        source = self._snapshot(snapshot)
        coverage = self._repository.get_coverage(snapshot)
        data = {
            "coverage": coverage,
            "limits": [{"limit": limit, "reason": reason} for limit, reason in COVERAGE_LIMITS],
        }
        evidence = [build_evidence("limit", f"{limit}: {reason}") for limit, reason in COVERAGE_LIMITS]
        evidence.append(
            build_evidence(
                "derived",
                f"{coverage['packages_with_advisory_coverage']} of {coverage['installed_packages']} installed "
                f"packages are named by the {coverage['advisories_checked']} ingested advisories",
                value=coverage,
            )
        )
        return self._result("get_coverage_limits", {}, source, data, evidence)

    def find_version_across_snapshots(self, name: str, version: str) -> ToolResult:
        """Find an exact package version in every snapshot."""
        rows = self._repository.find_version_across_snapshots(name, version)
        return ToolResult(
            tool="find_version_across_snapshots",
            arguments={"name": name, "version": version},
            data=rows,
            total=len(rows),
            returned=len(rows),
        )

    def _snapshot(self, snapshot: str) -> Row:
        """Return snapshot details.

        Raises:
            UnknownSnapshot: If the snapshot does not exist.
        """
        source = self._repository.get_snapshot(snapshot)
        if source is None:
            available = [row["id"] for row in self._repository.list_snapshots()]
            raise UnknownSnapshot(f"Unknown snapshot: {snapshot}. Available: {available}")
        return source

    def _instance(self, snapshot: str, install_path: str) -> Row:
        """Return an installed copy.

        Raises:
            UnknownInstance: If no copy exists at the path.
        """
        row = self._repository.get_instance(snapshot, install_path)
        if row is None:
            raise UnknownInstance(f"Unknown install path: {install_path}")
        return row

    def _edges(self, tool: str, snapshot: str, install_path: str, read) -> ToolResult:
        source = self._snapshot(snapshot)
        self._instance(snapshot, install_path)
        rows = read(snapshot, install_path)
        evidence = [
            build_evidence(
                "edge",
                f"Dependency edge recorded for {install_path}",
                source["lockfile"],
                source["lockfile_sha256"],
                pointer,
            )
            for row in rows
            for pointer in row["evidence"]
        ]
        return self._result(tool, {"install_path": install_path}, source, rows, evidence)

    def _remaining(self, base: Sequence[Row], kept: set[tuple[str, str, str]]) -> list[Row]:
        """Group findings that a simulation leaves in place by copy."""
        copies: dict[str, Row] = {}
        for row in base:
            if self._finding_key(row) in kept:
                copy = copies.setdefault(
                    row["install_path"],
                    {
                        "install_path": row["install_path"],
                        "package": row["package"],
                        "version": row["version"],
                        "advisories": [],
                    },
                )
                copy["advisories"].append(row["advisory"])
        return list(copies.values())

    def _override_evidence(
        self, source: Row, base: Sequence[Row], data: Row, conflicts: Sequence[Evidence]
    ) -> list[Evidence]:
        """Return the base findings and a derived summary of a simulation."""
        changed = {key[0] for key in data["removed"]} | {key[0] for key in data["added"]}
        changed |= {item["install_path"] for item in data["changes"]}
        findings = [
            item
            for row in base
            if row["install_path"] in changed
            for item in self._finding_evidence(source, row)
        ]
        changes = ", ".join(f"{item['install_path']} from {item['from']} to {item['to']}" for item in data["changes"])
        summary = build_evidence(
            "derived",
            f"Hypothetical change of {changes}: {counted(len(data['removed']), 'finding')} removed, "
            f"{len(data['added'])} added, {len(data['unchanged'])} unchanged; "
            f"findings {data['findings_before']} to {data['findings_after']}, "
            f"affected copies {data['affected_copies_before']} to {data['affected_copies_after']}, "
            f"affected paths {data['affected_paths_before']} to {data['affected_paths_after']}, "
            f"{counted(len(data['range_conflicts']), 'declared range conflict')}",
            derived_from=[item.id for item in _unique([*findings, *conflicts])],
        )
        return [*findings, summary]

    def _range_conflicts(self, snapshot: str, install_path: str, version: str) -> list[Row]:
        """Return declared ranges that a hypothetical version does not satisfy."""
        return [
            {**row, "parent": row["parent"] or APPLICATION_ROOT, "install_path": install_path, "version": version}
            for row in self._repository.get_declared_ranges(snapshot, install_path)
            if not nodesemver.satisfies(version, row["declared_range"], loose=True)
        ]

    @staticmethod
    def _finding_key(row: Row) -> tuple[str, str, str]:
        return row["install_path"], row["advisory"], row["range_id"]

    @staticmethod
    def _version_evidence(source: Row, row: Row) -> Evidence:
        return build_evidence(
            "inventory",
            f"{row['package']}@{row['version']} is installed at {row['install_path']}",
            source["lockfile"],
            source["lockfile_sha256"],
            row["evidence"],
            row["version"],
        )

    @staticmethod
    def _finding_evidence(source: Row, row: Row) -> list[Evidence]:
        return [
            build_evidence(
                "inventory",
                f"{row['package']}@{row['version']} is installed at {row['install_path']}",
                source["lockfile"],
                source["lockfile_sha256"],
                row["version_pointer"],
                row["version"],
            ),
            build_evidence(
                "advisory_rule",
                f"{row['advisory']} affects {row['package']} at {row['matched_rule']}",
                row["advisory_file"],
                row["advisory_sha256"],
                row["rule_pointer"],
                row["events"],
            ),
        ]

    @staticmethod
    def _result(
        tool: str,
        arguments: dict[str, Any],
        source: Row,
        data: Any,
        evidence: Sequence[Evidence] = (),
        warnings: Sequence[str] = (),
        total: int | None = None,
    ) -> ToolResult:
        returned = len(data) if isinstance(data, list) else None
        count = total if total is not None else returned
        return ToolResult(
            tool=tool,
            arguments=arguments,
            snapshot_id=source["id"],
            graph_fingerprint=source["fingerprint"],
            data=data,
            evidence=_unique(evidence),
            warnings=list(warnings),
            truncated=count is not None and returned is not None and returned < count,
            total=count,
            returned=returned,
        )
