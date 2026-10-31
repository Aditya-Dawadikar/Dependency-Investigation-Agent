import argparse
import json
import logging
import time
from pathlib import Path

from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable

from depgraph.config import load_settings
from depgraph.graph.saved_queries import load_queries, run_query
from depgraph.graph.schema import apply_schema
from depgraph.ingest.pipeline import ingest_advisory, ingest_manifest, ingest_snapshot

CONNECT_TIMEOUT_SECONDS = 90
QUERY_DIR = Path("queries")
QUERY_FILES = ("explore.cypher", "validate-invariants.cypher", "validate-nodegoat.cypher")
VALIDATION_FILES = QUERY_FILES[1:]


def _connect():
    settings = load_settings()
    driver = GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password))
    deadline = time.monotonic() + CONNECT_TIMEOUT_SECONDS
    while True:
        try:
            driver.verify_connectivity()
            return driver
        except ServiceUnavailable:
            if time.monotonic() > deadline:
                raise SystemExit("Neo4j is unavailable. Start it with: docker compose up -d")
            time.sleep(2)


def _print_results(results) -> None:
    for name, status, warnings in results:
        print(f"{status:<10} {name}")
        for warning in warnings:
            print(f"  warning: {warning}")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="depgraph")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest").add_subparsers(dest="source", required=True)

    all_inputs = ingest.add_parser("all")
    all_inputs.add_argument("--manifest", type=Path, default=Path("inputs/MANIFEST.json"))

    lockfile = ingest.add_parser("lockfile")
    lockfile.add_argument("--lock", type=Path, required=True)
    lockfile.add_argument("--manifest", type=Path, required=True)
    lockfile.add_argument("--label")

    advisory = ingest.add_parser("advisory")
    advisory.add_argument("file", type=Path)
    advisory.add_argument("--force", action="store_true")

    query = commands.add_parser("query").add_subparsers(dest="action", required=True)
    query.add_parser("list")
    query.add_parser("run").add_argument("id")

    commands.add_parser("validate")
    return parser


def _saved_queries(files: tuple[str, ...]):
    return [query for name in files for query in load_queries(QUERY_DIR / name)]


def _list_queries() -> None:
    for query in _saved_queries(QUERY_FILES):
        print(f"{query.id}  {query.title}")


def _run_saved_query(session, query_id: str) -> None:
    matches = [query for query in _saved_queries(QUERY_FILES) if query.id == query_id.upper()]
    if not matches:
        raise SystemExit(f"Unknown query: {query_id}. Run: depgraph query list")
    for row in run_query(session, matches[0]):
        print(json.dumps(row, default=str))


def _validate(session) -> None:
    failures = 0
    queries = _saved_queries(VALIDATION_FILES)
    for query in queries:
        rows = run_query(session, query)
        passed = len(rows) == 1 and rows[0]["passed"] is True
        failures += not passed
        print(f"{'PASS' if passed else 'FAIL'}  {query.id}  {query.title}")
        if not passed:
            print(f"      {rows}")
    print(f"{len(queries) - failures} of {len(queries)} checks passed")
    if failures:
        raise SystemExit(1)


def main() -> None:
    args = _parser().parse_args()
    if args.command == "query" and args.action == "list":
        _list_queries()
        return

    # Optional properties such as Advisory.withdrawn may not exist yet, which Neo4j reports as a warning.
    logging.getLogger("neo4j.notifications").setLevel(logging.ERROR)
    driver = _connect()
    try:
        with driver.session() as session:
            if args.command == "query":
                _run_saved_query(session, args.id)
                return
            if args.command == "validate":
                _validate(session)
                return

            apply_schema(session)
            if args.source == "all":
                _print_results(ingest_manifest(session, args.manifest))
            elif args.source == "lockfile":
                _print_results([ingest_snapshot(session, args.lock, args.manifest, args.label)])
            else:
                _print_results([ingest_advisory(session, args.file, force=args.force)])
    finally:
        driver.close()


if __name__ == "__main__":
    main()
