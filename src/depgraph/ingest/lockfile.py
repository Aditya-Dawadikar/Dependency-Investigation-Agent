from collections.abc import Mapping
from dataclasses import dataclass

from depgraph.ingest.loader import json_pointer

EDGE_SECTIONS = ("dependencies", "optionalDependencies", "peerDependencies")
MAX_WALK_STEPS = 5_000_000


class UnsupportedLockfile(ValueError):
    pass


@dataclass
class LockfileData:
    app_name: str
    app_version: str
    lockfile_version: int
    instances: list[dict]
    edges: list[dict]
    unresolved: list[dict]
    max_path_hops: int | None


def resolve(packages: Mapping[str, dict], source: str, dep: str) -> str | None:
    current = source
    while True:
        prefix = f"{current}/" if current else ""
        candidate = f"{prefix}node_modules/{dep}"
        if candidate in packages:
            return candidate
        if not current:
            return None
        current = current[: current.rfind("node_modules/")].rstrip("/")


def _text_or_none(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _instance(snapshot_id: str, path: str, entry: dict, root_name: str) -> dict:
    tail = path.rsplit("node_modules/", 1)[-1] if path else root_name
    return {
        "snapshot_id": snapshot_id,
        "install_path": path,
        "name": entry.get("name") or tail,
        "version": entry.get("version", ""),
        "is_root": path == "",
        "dev": bool(entry.get("dev")),
        "optional": bool(entry.get("optional")),
        "in_bundle": bool(entry.get("inBundle")),
        "resolved": _text_or_none(entry.get("resolved")),
        "integrity": _text_or_none(entry.get("integrity")),
        "license": _text_or_none(entry.get("license")),
        "deprecated": _text_or_none(entry.get("deprecated")),
        "source_pointer": json_pointer("packages", path),
    }


def _edges(packages: Mapping[str, dict]) -> tuple[list[dict], list[dict]]:
    grouped: dict[tuple[str, str], dict] = {}
    unresolved = []
    for source, entry in packages.items():
        sections = EDGE_SECTIONS + (("devDependencies",) if source == "" else ())
        for section in sections:
            for dep, declared in entry.get(section, {}).items():
                target = resolve(packages, source, dep)
                if target is None:
                    unresolved.append({"source": source, "section": section, "dependency": dep})
                    continue
                edge = grouped.setdefault(
                    (source, target),
                    {
                        "source": source,
                        "target": target,
                        "kinds": [],
                        "declared_ranges": [],
                        "source_pointers": [],
                    },
                )
                edge["kinds"].append(section)
                edge["declared_ranges"].append(declared)
                edge["source_pointers"].append(json_pointer("packages", source, section, dep))
    return list(grouped.values()), unresolved


def _max_path_hops(edges: list[dict]) -> int | None:
    children: dict[str, list[str]] = {}
    for edge in edges:
        children.setdefault(edge["source"], []).append(edge["target"])

    deepest = 0
    steps = 0
    stack = [("", 0, frozenset({""}))]
    while stack:
        node, hops, seen = stack.pop()
        deepest = max(deepest, hops)
        for child in children.get(node, ()):
            if child in seen:
                continue
            steps += 1
            if steps > MAX_WALK_STEPS:
                return None
            stack.append((child, hops + 1, seen | {child}))
    return deepest


def parse_lockfile(raw: dict, snapshot_id: str) -> LockfileData:
    version = raw.get("lockfileVersion")
    packages = raw.get("packages")
    if version not in (2, 3) or not isinstance(packages, dict) or "" not in packages:
        raise UnsupportedLockfile(f"Unsupported lockfile version: {version}")

    root = packages[""]
    root_name = root.get("name") or raw.get("name", "")
    edges, unresolved = _edges(packages)
    return LockfileData(
        app_name=root_name,
        app_version=root.get("version", ""),
        lockfile_version=version,
        instances=[_instance(snapshot_id, path, entry, root_name) for path, entry in packages.items()],
        edges=edges,
        unresolved=unresolved,
        max_path_hops=_max_path_hops(edges),
    )
