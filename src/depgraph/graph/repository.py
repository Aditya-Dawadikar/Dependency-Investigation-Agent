"""Predefined read-only Cypher queries for investigation."""

from collections.abc import Mapping, Sequence
from typing import Any, Protocol

Row = dict[str, Any]

MAX_PATH_HOPS = 20

_SIMPLE_PATH = "all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))"
_PRODUCTION_EDGE = "any(k IN e.kinds WHERE k IN ['dependencies', 'optionalDependencies'])"

_LIST_SNAPSHOTS = """
MATCH (app:Application)-[:HAS_SNAPSHOT]->(s:Snapshot)
RETURN app.name AS application, s.id AS id, s.label AS label, s.app_version AS app_version,
       s.ingested_at AS ingested_at, s.graph_fingerprint AS fingerprint
ORDER BY ingested_at DESC, id
"""

_GET_SNAPSHOT = """
MATCH (s:Snapshot {id: $snapshot})-[:DERIVED_FROM]->(lock:SourceDocument {kind: 'lockfile'})
RETURN s.id AS id, s.graph_fingerprint AS fingerprint, s.max_path_hops AS max_path_hops,
       lock.stored_path AS lockfile, lock.sha256 AS lockfile_sha256
"""

_LIST_INSTANCES = """
MATCH (i:Instance {snapshot_id: $snapshot})
WHERE i.name IN $names AND NOT i.is_root
OPTIONAL MATCH (parent:Instance)-[:DEPENDS_ON]->(i)
WITH i, count(DISTINCT parent) AS direct_parents
OPTIONAL MATCH (i)-[:HAS_FINDING]->(f:Finding {status: 'active'})
RETURN i.name AS package, i.version AS version, i.install_path AS install_path,
       i.dev AS dev_only, i.in_bundle AS bundled, i.source_pointer AS evidence,
       direct_parents, count(f) AS findings
ORDER BY package, install_path
"""

_GET_INSTANCE = """
MATCH (i:Instance {snapshot_id: $snapshot, install_path: $install_path})
RETURN i.name AS package, i.version AS version, i.install_path AS install_path, i.dev AS dev_only,
       i.optional AS optional, i.in_bundle AS bundled, i.resolved AS resolved, i.integrity AS integrity,
       i.source_pointer AS evidence
"""

_FINDINGS_MATCH = """
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding {status: 'active'})
MATCH (f)-[:OF_ADVISORY]->(a:Advisory)-[:DERIVED_FROM]->(doc:SourceDocument)
MATCH (f)-[:MATCHED_RANGE]->(r:AffectedRange)
WHERE ($package IS NULL OR i.name = $package)
  AND ($packages IS NULL OR i.name IN $packages)
  AND ($advisory IS NULL OR a.id = $advisory OR $advisory IN a.aliases)
  AND ($install_path IS NULL OR i.install_path = $install_path)
  AND ($install_paths IS NULL OR i.install_path IN $install_paths)
"""

_FIND_FINDINGS = _FINDINGS_MATCH + """
RETURN i.name AS package, i.version AS version, i.install_path AS install_path, i.dev AS dev_only,
       i.source_pointer AS version_pointer, a.id AS advisory, a.aliases AS aliases,
       a.severity_label AS severity, r.id AS range_id, f.rule_text AS matched_rule, r.events_json AS events,
       r.source_pointer AS rule_pointer, doc.stored_path AS advisory_file, doc.sha256 AS advisory_sha256
ORDER BY package, install_path, advisory, range_id
"""

_DEPENDENCY_PATHS = f"""
MATCH p = (:Instance {{snapshot_id: $snapshot, is_root: true}})-[:DEPENDS_ON*1..{MAX_PATH_HOPS}]->
          (:Instance {{snapshot_id: $snapshot, install_path: $install_path}})
WHERE {_SIMPLE_PATH}
  AND (NOT $production_only OR all(e IN relationships(p) WHERE {_PRODUCTION_EDGE}))
RETURN length(p) AS hops,
       [n IN nodes(p) | n.name + '@' + n.version] AS path,
       [e IN relationships(p) | {{kinds: e.kinds, declared: e.declared_ranges}}] AS edges,
       reduce(pointers = [], e IN relationships(p) | pointers + e.source_pointers) AS evidence
ORDER BY hops, path
"""

_DIRECT_PARENTS = """
MATCH (parent:Instance {snapshot_id: $snapshot})-[e:DEPENDS_ON]->
      (:Instance {snapshot_id: $snapshot, install_path: $install_path})
RETURN parent.name AS parent, parent.version AS version, parent.install_path AS install_path,
       parent.is_root AS is_root, parent.dev AS dev_only, e.kinds AS kinds,
       e.declared_ranges AS declared_ranges, e.source_pointers AS evidence
ORDER BY install_path
"""

_DIRECT_DEPENDENCIES = """
MATCH (:Instance {snapshot_id: $snapshot, install_path: $install_path})-[e:DEPENDS_ON]->(child:Instance)
RETURN child.name AS dependency, child.version AS resolved_version,
       child.install_path AS install_path, e.kinds AS kinds,
       e.declared_ranges AS declared_ranges, e.source_pointers AS evidence
ORDER BY dependency, install_path
"""

# Optional scope on affected copies. Null filters keep every copy, so unscoped calls are unchanged.
_SCOPE = "($packages IS NULL OR i.name IN $packages) AND ($install_paths IS NULL OR i.install_path IN $install_paths)"

_PRODUCTION_EXPOSURE = f"""
MATCH (root:Instance {{snapshot_id: $snapshot, is_root: true}})
MATCH (i:Instance {{snapshot_id: $snapshot}})-[:HAS_FINDING]->(f:Finding {{status: 'active'}})-[:OF_ADVISORY]->(a:Advisory)
WHERE {_SCOPE}
WITH root, i, collect(a.id + ' (' + a.severity_label + ')') AS advisories
OPTIONAL MATCH route = shortestPath((root)-[:DEPENDS_ON*]->(i))
WHERE all(e IN relationships(route) WHERE {_PRODUCTION_EDGE})
RETURN CASE WHEN route IS NULL THEN 'dev_only' ELSE 'production_path' END AS exposure,
       i.name AS package, i.version AS version, i.install_path AS install_path,
       i.dev AS lockfile_dev_flag, i.source_pointer AS evidence, advisories,
       [n IN nodes(route) | n.name + '@' + n.version] AS example_route
ORDER BY exposure DESC, package, install_path
"""

_REVIEW_ORDER = f"""
MATCH (i:Instance {{snapshot_id: $snapshot}})-[:HAS_FINDING]->(f:Finding {{status: 'active'}})-[:OF_ADVISORY]->(a:Advisory)
WHERE {_SCOPE}
WITH i, a,
     CASE a.severity_label
         WHEN 'CRITICAL' THEN 4 WHEN 'HIGH' THEN 3 WHEN 'MODERATE' THEN 2 WHEN 'LOW' THEN 1 ELSE 0
     END AS severity_rank
RETURN CASE WHEN i.dev THEN 2 ELSE 1 END AS tier,
       i.name AS package, i.version AS version, i.install_path AS install_path,
       a.id AS advisory, a.severity_label AS severity, a.cvss_vector AS cvss_vector,
       i.source_pointer AS evidence
ORDER BY tier, severity_rank DESC, package, install_path, advisory
"""

_ADVISORY = """
MATCH (a:Advisory)-[:DERIVED_FROM]->(doc:SourceDocument)
WHERE a.id = $advisory OR $advisory IN a.aliases
MATCH (a)-[:HAS_AFFECTED_RANGE]->(r:AffectedRange)
OPTIONAL MATCH (f:Finding {snapshot_id: $snapshot, status: 'active'})-[:MATCHED_RANGE]->(r)
OPTIONAL MATCH (i:Instance)-[:HAS_FINDING]->(f)
WITH a, doc, r, collect(i.install_path + '@' + i.version) AS matched_copies
ORDER BY r.ecosystem, r.package_name
RETURN a.id AS advisory, a.aliases AS aliases, a.summary AS summary, a.details AS details,
       a.severity_label AS severity, a.cvss_vector AS cvss_vector, a.cwe_ids AS cwe_ids,
       doc.stored_path AS advisory_file, doc.sha256 AS advisory_sha256,
       collect({ecosystem: r.ecosystem, package: r.package_name, rule: r.rule_text,
                pointer: r.source_pointer, matched: matched_copies}) AS ranges
"""

_PACKAGE_RULES = """
MATCH (a:Advisory)-[:HAS_AFFECTED_RANGE]->(r:AffectedRange {ecosystem: 'npm', package_name: $name})
RETURN a.id AS advisory, r.id AS range_id, r.rule_text AS rule, r.events_json AS events,
       a.withdrawn IS NOT NULL AS withdrawn
ORDER BY advisory, range_id
"""

_AFFECTED_PATH_COUNTS = f"""
MATCH p = (:Instance {{snapshot_id: $snapshot, is_root: true}})-[:DEPENDS_ON*1..{MAX_PATH_HOPS}]->
          (target:Instance {{snapshot_id: $snapshot}})
WHERE EXISTS {{ (target)-[:HAS_FINDING]->(:Finding {{status: 'active'}}) }}
  AND {_SIMPLE_PATH}
RETURN target.install_path AS install_path, count(p) AS paths
ORDER BY install_path
"""

_DECLARED_RANGES = """
MATCH (parent:Instance {snapshot_id: $snapshot})-[e:DEPENDS_ON]->
      (:Instance {snapshot_id: $snapshot, install_path: $install_path})
UNWIND range(0, size(e.kinds) - 1) AS index
RETURN parent.install_path AS parent, e.kinds[index] AS kind,
       e.declared_ranges[index] AS declared_range, e.source_pointers[index] AS evidence
ORDER BY parent, kind
"""

_EVIDENCE_QUALITY = f"""
MATCH (i:Instance {{snapshot_id: $snapshot}})-[:HAS_FINDING]->(f:Finding {{status: 'active'}})
WHERE {_SCOPE}
WITH i, count(f) AS findings
RETURN i.name AS package, i.version AS version, i.install_path AS install_path, findings,
       i.in_bundle AS bundled, i.resolved IS NOT NULL AS has_resolved_url,
       i.integrity IS NOT NULL AS has_integrity, i.source_pointer AS evidence
ORDER BY has_integrity, package, install_path
"""

_COVERAGE = """
MATCH (s:Snapshot {id: $snapshot})
OPTIONAL MATCH (i:Instance {snapshot_id: $snapshot, is_root: false})
WITH s, count(i) AS installed_copies,
     sum(CASE WHEN i.dev THEN 1 ELSE 0 END) AS dev_only_copies,
     sum(CASE WHEN i.in_bundle THEN 1 ELSE 0 END) AS bundled_copies
OPTIONAL MATCH (a:Advisory)
WITH s, installed_copies, dev_only_copies, bundled_copies, count(a) AS advisories_checked
OPTIONAL MATCH (:Instance {snapshot_id: $snapshot, is_root: false})-[:INSTANCE_OF]->(:PackageVersion)-[:VERSION_OF]->(p:Package)
WITH s, installed_copies, dev_only_copies, bundled_copies, advisories_checked, count(DISTINCT p) AS installed_packages
OPTIONAL MATCH (:Advisory)-[:HAS_AFFECTED_RANGE]->(:AffectedRange)-[:APPLIES_TO]->(covered:Package)
WITH s, installed_copies, dev_only_copies, bundled_copies, advisories_checked, installed_packages,
     collect(DISTINCT covered) AS covered_packages
RETURN s.id AS snapshot, installed_copies, dev_only_copies, bundled_copies, advisories_checked,
       installed_packages,
       size([p IN covered_packages WHERE EXISTS { (:PackageVersion)-[:VERSION_OF]->(p) }]) AS packages_with_advisory_coverage
"""

_VERSION_ACROSS_SNAPSHOTS = """
MATCH (:PackageVersion {ecosystem: 'npm', name: $name, version: $version})<-[:INSTANCE_OF]-(i:Instance)
MATCH (s:Snapshot {id: i.snapshot_id})<-[:HAS_SNAPSHOT]-(app:Application)
RETURN app.name AS application, s.id AS snapshot, s.label AS label,
       i.install_path AS install_path, i.dev AS dev_only, i.source_pointer AS evidence
ORDER BY application, snapshot, install_path
"""


# Row counts, for estimating a scan before running it. Each mirrors the query it estimates.
_COUNT_QUERIES = {
    "find_findings": _FINDINGS_MATCH + "RETURN count(*) AS rows",
    "get_production_exposure": f"""
MATCH (i:Instance {{snapshot_id: $snapshot}})-[:HAS_FINDING]->(:Finding {{status: 'active'}})
WHERE {_SCOPE}
RETURN count(DISTINCT i) AS rows
""",
    "get_evidence_quality": f"""
MATCH (i:Instance {{snapshot_id: $snapshot}})-[:HAS_FINDING]->(:Finding {{status: 'active'}})
WHERE {_SCOPE}
RETURN count(DISTINCT i) AS rows
""",
    "get_review_order": f"""
MATCH (i:Instance {{snapshot_id: $snapshot}})-[:HAS_FINDING]->(:Finding {{status: 'active'}})-[:OF_ADVISORY]->(:Advisory)
WHERE {_SCOPE}
RETURN count(*) AS rows
""",
    "get_dependency_paths": f"""
MATCH p = (:Instance {{snapshot_id: $snapshot, is_root: true}})-[:DEPENDS_ON*1..{MAX_PATH_HOPS}]->
          (:Instance {{snapshot_id: $snapshot, install_path: $install_path}})
WHERE {_SIMPLE_PATH}
  AND (NOT $production_only OR all(e IN relationships(p) WHERE {_PRODUCTION_EDGE}))
RETURN count(p) AS rows
""",
    "get_direct_parents": """
MATCH (:Instance {snapshot_id: $snapshot})-[:DEPENDS_ON]->(:Instance {snapshot_id: $snapshot, install_path: $install_path})
RETURN count(*) AS rows
""",
    "get_direct_dependencies": """
MATCH (:Instance {snapshot_id: $snapshot, install_path: $install_path})-[:DEPENDS_ON]->(:Instance)
RETURN count(*) AS rows
""",
    "list_instances": """
MATCH (i:Instance {snapshot_id: $snapshot})
WHERE i.name IN $names AND NOT i.is_root
RETURN count(i) AS rows
""",
}
COUNTED_TOOLS = frozenset(_COUNT_QUERIES)


class GraphReader(Protocol):
    """The read access that the repository needs from a graph client."""
    def read(self, query: str, parameters: Mapping[str, Any] | None = None) -> list[Row]: ...


class GraphRepository:
    """Predefined read-only queries. Only read access is required, so this layer cannot write."""

    def __init__(self, reader: GraphReader):
        self._reader = reader

    def list_snapshots(self) -> list[Row]:
        """List snapshots, newest first."""
        return self._reader.read(_LIST_SNAPSHOTS)

    def get_snapshot(self, snapshot: str) -> Row | None:
        """Return a snapshot with its lockfile details, or None."""
        return self._first(self._reader.read(_GET_SNAPSHOT, {"snapshot": snapshot}))

    def list_instances(self, snapshot: str, names: Sequence[str]) -> list[Row]:
        """List installed copies of the named packages."""
        return self._reader.read(_LIST_INSTANCES, {"snapshot": snapshot, "names": list(names)})

    def get_instance(self, snapshot: str, install_path: str) -> Row | None:
        """Return one installed copy, or None."""
        return self._first(self._reader.read(_GET_INSTANCE, {"snapshot": snapshot, "install_path": install_path}))

    def find_findings(
        self,
        snapshot: str,
        package: str | None = None,
        advisory: str | None = None,
        install_path: str | None = None,
        packages: Sequence[str] | None = None,
        install_paths: Sequence[str] | None = None,
    ) -> list[Row]:
        """List active findings with rule and source details.

        Each filter is optional. An advisory can be given by ID or alias. packages and
        install_paths keep findings for any of the listed names or copies.
        """
        return self._reader.read(
            _FIND_FINDINGS,
            {
                "snapshot": snapshot, "package": package, "advisory": advisory, "install_path": install_path,
                "packages": _listed(packages), "install_paths": _listed(install_paths),
            },
        )

    def get_dependency_paths(self, snapshot: str, install_path: str, production_only: bool = False) -> list[Row]:
        """List every path from the root to a copy that repeats no node, shortest first.

        With production_only, paths must use only production and optional dependency edges.
        """
        return self._reader.read(
            _DEPENDENCY_PATHS,
            {"snapshot": snapshot, "install_path": install_path, "production_only": production_only},
        )

    def get_direct_parents(self, snapshot: str, install_path: str) -> list[Row]:
        """List the packages that resolve directly to a copy."""
        return self._reader.read(_DIRECT_PARENTS, {"snapshot": snapshot, "install_path": install_path})

    def get_direct_dependencies(self, snapshot: str, install_path: str) -> list[Row]:
        """List the copies that a package resolves to directly."""
        return self._reader.read(_DIRECT_DEPENDENCIES, {"snapshot": snapshot, "install_path": install_path})

    def get_production_exposure(
        self, snapshot: str, packages: Sequence[str] | None = None, install_paths: Sequence[str] | None = None
    ) -> list[Row]:
        """Classify each affected copy by whether a production route reaches it, optionally in a scope."""
        return self._reader.read(_PRODUCTION_EXPOSURE, _scoped(snapshot, packages, install_paths))

    def get_review_order(
        self, snapshot: str, packages: Sequence[str] | None = None, install_paths: Sequence[str] | None = None
    ) -> list[Row]:
        """List findings by production tier, then advisory severity, optionally in a scope."""
        return self._reader.read(_REVIEW_ORDER, _scoped(snapshot, packages, install_paths))

    def get_advisory(self, snapshot: str, advisory: str) -> Row | None:
        """Return an advisory by ID or alias with its ranges and matched copies, or None."""
        return self._first(self._reader.read(_ADVISORY, {"snapshot": snapshot, "advisory": advisory}))

    def get_package_rules(self, name: str) -> list[Row]:
        """List the npm advisory ranges that name a package."""
        return self._reader.read(_PACKAGE_RULES, {"name": name})

    def get_affected_path_counts(self, snapshot: str) -> dict[str, int]:
        """Return the number of paths to each copy with an active finding."""
        rows = self._reader.read(_AFFECTED_PATH_COUNTS, {"snapshot": snapshot})
        return {row["install_path"]: row["paths"] for row in rows}

    def get_declared_ranges(self, snapshot: str, install_path: str) -> list[Row]:
        """List each declared range on the edges into a copy."""
        return self._reader.read(_DECLARED_RANGES, {"snapshot": snapshot, "install_path": install_path})

    def get_evidence_quality(
        self, snapshot: str, packages: Sequence[str] | None = None, install_paths: Sequence[str] | None = None
    ) -> list[Row]:
        """List affected copies with their provenance details, optionally in a scope."""
        return self._reader.read(_EVIDENCE_QUALITY, _scoped(snapshot, packages, install_paths))

    def count_rows(self, tool: str, snapshot: str, **arguments: Any) -> int:
        """Count the rows a tool would return, without reading them.

        Raises:
            KeyError: If the tool has no count query. See COUNTED_TOOLS.
        """
        parameters: dict[str, Any] = {
            "snapshot": snapshot, "package": None, "advisory": None, "install_path": None, "packages": None,
            "install_paths": None, "production_only": False, "names": [],
        }
        for key, value in arguments.items():
            parameters[key] = _listed(value) if key in ("packages", "install_paths") else value
        rows = self._reader.read(_COUNT_QUERIES[tool], parameters)
        return int(rows[0]["rows"]) if rows else 0

    def get_coverage(self, snapshot: str) -> Row | None:
        """Return inventory and advisory coverage counts for a snapshot, or None."""
        return self._first(self._reader.read(_COVERAGE, {"snapshot": snapshot}))

    def find_version_across_snapshots(self, name: str, version: str) -> list[Row]:
        """List copies of an exact package version in every snapshot."""
        return self._reader.read(_VERSION_ACROSS_SNAPSHOTS, {"name": name, "version": version})

    @staticmethod
    def _first(rows: list[Row]) -> Row | None:
        return rows[0] if rows else None


def _listed(values: Sequence[str] | None) -> list[str] | None:
    """Pass a filter list to Cypher. None and an empty list both mean no filter."""
    return list(values) if values else None


def _scoped(snapshot: str, packages: Sequence[str] | None, install_paths: Sequence[str] | None) -> dict[str, Any]:
    return {"snapshot": snapshot, "packages": _listed(packages), "install_paths": _listed(install_paths)}
