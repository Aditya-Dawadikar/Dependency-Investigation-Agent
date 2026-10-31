"""Transactional graph writes for ingestion.

Each public function runs in one transaction, so a failure leaves the graph unchanged.
"""

import hashlib
import json
from datetime import UTC, datetime

from depgraph.graph.service import GraphService
from depgraph.ingest.advisories import AdvisoryData
from depgraph.ingest.lockfile import LockfileData
from depgraph.ingest.loader import SourceFile
from depgraph.matching.osv import MATCHER_VERSION, in_range


def _write_document(tx, source: SourceFile, kind: str, meta: dict) -> None:
    tx.run(
        """
        MERGE (d:SourceDocument {sha256: $sha256})
        SET d.kind = $kind, d.stored_path = $path, d.source_url = $url,
            d.bytes = $bytes, d.fetched_at = $fetched_at
        """,
        sha256=source.sha256,
        kind=kind,
        path=source.path.as_posix(),
        url=meta.get("url"),
        bytes=source.bytes,
        fetched_at=meta.get("fetched_at"),
    ).consume()


def _finding_id(snapshot_id: str, install_path: str, advisory_id: str, range_id: str) -> str:
    key = "|".join((snapshot_id, install_path, advisory_id, range_id))
    return "fnd_" + hashlib.sha256(key.encode()).hexdigest()[:16]


def _refresh_findings(tx, snapshot_id: str | None, advisory_id: str | None) -> list[str]:
    """Recalculate findings for one snapshot, one advisory, or both.

    Returns:
        Warnings for versions that could not be evaluated.
    """
    ranges = tx.run(
        """
        MATCH (a:Advisory)-[:HAS_AFFECTED_RANGE]->(r:AffectedRange {ecosystem: 'npm'})
        WHERE $advisory IS NULL OR a.id = $advisory
        RETURN r.id AS id, r.advisory_id AS advisory_id, r.package_name AS name,
               r.events_json AS events, r.rule_text AS rule_text,
               a.withdrawn IS NOT NULL AS withdrawn
        """,
        advisory=advisory_id,
    ).data()
    names = sorted({range_["name"] for range_ in ranges})
    instances = tx.run(
        """
        MATCH (i:Instance)
        WHERE i.name IN $names AND NOT i.is_root
          AND ($snapshot IS NULL OR i.snapshot_id = $snapshot)
        RETURN i.snapshot_id AS snapshot_id, i.install_path AS install_path,
               i.name AS name, i.version AS version
        """,
        names=names,
        snapshot=snapshot_id,
    ).data()

    now = datetime.now(UTC)
    findings = []
    warnings = []
    for instance in instances:
        for range_ in ranges:
            if range_["name"] != instance["name"]:
                continue
            try:
                matched = in_range(instance["version"], json.loads(range_["events"]))
            except ValueError as error:
                warnings.append(f"{instance['install_path']}@{instance['version']}: {error}")
                continue
            if matched:
                findings.append(
                    {
                        "id": _finding_id(
                            instance["snapshot_id"], instance["install_path"], range_["advisory_id"], range_["id"]
                        ),
                        "snapshot_id": instance["snapshot_id"],
                        "install_path": instance["install_path"],
                        "version": instance["version"],
                        "advisory_id": range_["advisory_id"],
                        "range_id": range_["id"],
                        "rule_text": range_["rule_text"],
                        "status": "withdrawn" if range_["withdrawn"] else "active",
                        "matcher_version": MATCHER_VERSION,
                        "matched_at": now,
                    }
                )

    tx.run(
        """
        MATCH (f:Finding)
        WHERE ($snapshot IS NULL OR f.snapshot_id = $snapshot)
          AND ($advisory IS NULL OR f.advisory_id = $advisory)
        DETACH DELETE f
        """,
        snapshot=snapshot_id,
        advisory=advisory_id,
    ).consume()
    tx.run(
        """
        UNWIND $findings AS row
        MATCH (i:Instance {snapshot_id: row.snapshot_id, install_path: row.install_path})
        MATCH (a:Advisory {id: row.advisory_id})
        MATCH (r:AffectedRange {id: row.range_id})
        CREATE (f:Finding)
        SET f = row
        CREATE (i)-[:HAS_FINDING]->(f)
        CREATE (f)-[:OF_ADVISORY]->(a)
        CREATE (f)-[:MATCHED_RANGE]->(r)
        """,
        findings=findings,
    ).consume()
    return warnings


def _update_fingerprints(tx) -> None:
    """Store a hash of each snapshot's instances, edges, and findings."""
    snapshots = [row["id"] for row in tx.run("MATCH (s:Snapshot) RETURN s.id AS id").data()]
    for snapshot_id in snapshots:
        instances = tx.run(
            """
            MATCH (i:Instance {snapshot_id: $id})
            RETURN i.install_path AS path, i.version AS version, i.dev AS dev
            ORDER BY path
            """,
            id=snapshot_id,
        ).data()
        edges = tx.run(
            """
            MATCH (a:Instance {snapshot_id: $id})-[e:DEPENDS_ON]->(b:Instance)
            RETURN a.install_path AS source, b.install_path AS target, e.kinds AS kinds
            ORDER BY source, target
            """,
            id=snapshot_id,
        ).data()
        findings = tx.run(
            "MATCH (f:Finding {snapshot_id: $id}) RETURN f.id AS id, f.status AS status ORDER BY id",
            id=snapshot_id,
        ).data()
        payload = json.dumps([instances, edges, findings], sort_keys=True, separators=(",", ":"))
        tx.run(
            "MATCH (s:Snapshot {id: $id}) SET s.graph_fingerprint = $fingerprint",
            id=snapshot_id,
            fingerprint=hashlib.sha256(payload.encode()).hexdigest(),
        ).consume()


def _advisory_tx(tx, data: AdvisoryData, source: SourceFile, meta: dict, force: bool) -> tuple[str, list[str]]:
    """Insert or replace an advisory and its findings.

    Returns:
        A status and any warnings. Unchanged and older files are not written.
    """
    advisory = data.advisory
    existing = tx.run(
        "MATCH (a:Advisory {id: $id}) RETURN a.content_sha256 AS sha256, a.modified AS modified",
        id=advisory["id"],
    ).single()
    if existing and existing["sha256"] == advisory["content_sha256"]:
        return "unchanged", []
    if existing and not force and advisory["modified"] < existing["modified"].to_native():
        return "refused: older than the stored advisory", []

    _write_document(tx, source, "advisory", meta)
    tx.run("MATCH (f:Finding {advisory_id: $id}) DETACH DELETE f", id=advisory["id"]).consume()
    tx.run("MATCH (r:AffectedRange {advisory_id: $id}) DETACH DELETE r", id=advisory["id"]).consume()
    tx.run(
        """
        MERGE (a:Advisory {id: $row.id})
        SET a = $row
        WITH a
        OPTIONAL MATCH (a)-[old:DERIVED_FROM]->()
        DELETE old
        WITH DISTINCT a
        MATCH (d:SourceDocument {sha256: $sha256})
        CREATE (a)-[:DERIVED_FROM]->(d)
        """,
        row=advisory,
        sha256=source.sha256,
    ).consume()
    tx.run(
        """
        UNWIND $ranges AS row
        MATCH (a:Advisory {id: row.advisory_id})
        CREATE (r:AffectedRange)
        SET r = row
        CREATE (a)-[:HAS_AFFECTED_RANGE]->(r)
        MERGE (p:Package {ecosystem: row.ecosystem, name: row.package_name})
        CREATE (r)-[:APPLIES_TO]->(p)
        """,
        ranges=data.ranges,
    ).consume()
    warnings = _refresh_findings(tx, None, advisory["id"])
    _update_fingerprints(tx)
    return "updated" if existing else "created", warnings


def write_advisory(service: GraphService, data: AdvisoryData, source: SourceFile, meta: dict, force: bool = False):
    """Store an advisory unless it is unchanged, or older and not forced."""
    return service.write_transaction(_advisory_tx, data, source, meta, force)


def _snapshot_tx(
    tx,
    data: LockfileData,
    snapshot_id: str,
    lock: SourceFile,
    manifest: SourceFile,
    lock_meta: dict,
    manifest_meta: dict,
    label: str | None,
) -> tuple[str, list[str]]:
    """Create a snapshot, its graph, and its findings.

    Returns:
        A status and any warnings. A known snapshot is not written again.
    """
    if tx.run("MATCH (s:Snapshot {id: $id}) RETURN s.id", id=snapshot_id).single():
        return "unchanged", []

    _write_document(tx, lock, "lockfile", lock_meta)
    _write_document(tx, manifest, "manifest", manifest_meta)
    tx.run(
        """
        MERGE (app:Application {id: $app_id})
        SET app.name = $name, app.ecosystem = 'npm'
        CREATE (s:Snapshot)
        SET s = $snapshot
        CREATE (app)-[:HAS_SNAPSHOT]->(s)
        WITH s
        MATCH (lock:SourceDocument {sha256: $lock_sha}), (manifest:SourceDocument {sha256: $manifest_sha})
        CREATE (s)-[:DERIVED_FROM]->(lock)
        CREATE (s)-[:DERIVED_FROM]->(manifest)
        """,
        app_id=f"npm:{data.app_name}",
        name=data.app_name,
        snapshot={
            "id": snapshot_id,
            "app_version": data.app_version,
            "lockfile_version": data.lockfile_version,
            "lock_sha256": lock.sha256,
            "manifest_sha256": manifest.sha256,
            "max_path_hops": data.max_path_hops,
            "label": label,
            "ingested_at": datetime.now(UTC),
        },
        lock_sha=lock.sha256,
        manifest_sha=manifest.sha256,
    ).consume()
    tx.run(
        """
        UNWIND $instances AS row
        CREATE (i:Instance)
        SET i = row
        WITH i
        MATCH (s:Snapshot {id: i.snapshot_id})
        CREATE (s)-[:CONTAINS]->(i)
        FOREACH (_ IN CASE WHEN i.is_root THEN [1] ELSE [] END | CREATE (s)-[:HAS_ROOT]->(i))
        """,
        instances=data.instances,
    ).consume()
    tx.run(
        """
        MATCH (i:Instance {snapshot_id: $snapshot, is_root: false})
        MERGE (p:Package {ecosystem: 'npm', name: i.name})
        MERGE (v:PackageVersion {ecosystem: 'npm', name: i.name, version: i.version})
        MERGE (v)-[:VERSION_OF]->(p)
        CREATE (i)-[:INSTANCE_OF]->(v)
        """,
        snapshot=snapshot_id,
    ).consume()
    tx.run(
        """
        UNWIND $edges AS row
        MATCH (a:Instance {snapshot_id: $snapshot, install_path: row.source})
        MATCH (b:Instance {snapshot_id: $snapshot, install_path: row.target})
        CREATE (a)-[:DEPENDS_ON {
            kinds: row.kinds,
            declared_ranges: row.declared_ranges,
            source_pointers: row.source_pointers
        }]->(b)
        """,
        edges=data.edges,
        snapshot=snapshot_id,
    ).consume()
    warnings = _refresh_findings(tx, snapshot_id, None)
    _update_fingerprints(tx)
    return "created", warnings


def write_snapshot(service: GraphService, data, snapshot_id, lock, manifest, lock_meta, manifest_meta, label=None):
    """Store a new snapshot. Snapshots are immutable, so a known one is left as it is."""
    return service.write_transaction(
        _snapshot_tx, data, snapshot_id, lock, manifest, lock_meta, manifest_meta, label
    )
