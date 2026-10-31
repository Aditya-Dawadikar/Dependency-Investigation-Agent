"""Ingestion workflows that load, parse, and store input files."""

import json
from pathlib import Path

from depgraph.graph.service import GraphService
from depgraph.graph.writer import write_advisory, write_snapshot
from depgraph.ingest.advisories import parse_advisory
from depgraph.ingest.loader import load_json
from depgraph.ingest.lockfile import parse_lockfile


def ingest_advisory(service: GraphService, path: Path, meta: dict | None = None, force: bool = False):
    """Store one advisory and refresh its findings.

    Returns:
        The advisory ID, a status, and any warnings.
    """
    source = load_json(path)
    data = parse_advisory(source.data, source.sha256)
    status, warnings = write_advisory(service, data, source, meta or {}, force)
    return data.advisory["id"], status, warnings


def ingest_snapshot(
    service: GraphService, lock_path: Path, manifest_path: Path, label=None, lock_meta=None, manifest_meta=None
):
    """Store one lockfile and manifest as a snapshot and match its copies.

    Returns:
        The snapshot ID, a status, and any warnings.
    """
    lock = load_json(lock_path)
    manifest = load_json(manifest_path)
    snapshot_id = f"snap_{lock.sha256[:12]}"
    data = parse_lockfile(lock.data, snapshot_id)
    status, warnings = write_snapshot(
        service, data, snapshot_id, lock, manifest, lock_meta or {}, manifest_meta or {}, label
    )
    if data.unresolved:
        warnings = warnings + [f"{len(data.unresolved)} unresolved dependencies"]
    return snapshot_id, status, warnings


def ingest_manifest(service: GraphService, manifest_path: Path) -> list[tuple[str, str, list[str]]]:
    """Ingest the lockfile, package manifest, and advisories listed in a manifest file."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    base = manifest_path.parent
    files = manifest["files"]

    def meta(entry: dict) -> dict:
        return {"url": entry["url"], "fetched_at": manifest["fetched_at"]}

    lock = next(entry for entry in files if entry["kind"] == "lockfile")
    package = next(entry for entry in files if entry["kind"] == "manifest")
    results = [
        ingest_snapshot(
            service, base / lock["file"], base / package["file"], manifest["label"], meta(lock), meta(package)
        )
    ]
    for entry in files:
        if entry["kind"] == "advisory":
            results.append(ingest_advisory(service, base / entry["file"], meta(entry)))
    return results
