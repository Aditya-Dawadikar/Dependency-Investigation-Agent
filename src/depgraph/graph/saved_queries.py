"""Loading and running the named queries in the queries folder."""

from dataclasses import dataclass
from pathlib import Path

from depgraph.graph.repository import GraphReader

HEADER = "// name: "


@dataclass(frozen=True)
class SavedQuery:
    """One named Cypher query from a saved query file."""
    id: str
    title: str
    cypher: str


def load_queries(path: Path) -> list[SavedQuery]:
    """Split a .cypher file into queries using its "// name:" headers."""
    queries = []
    title = None
    lines: list[str] = []

    def flush() -> None:
        if title is not None:
            query_id, _, description = title.partition(" ")
            queries.append(SavedQuery(query_id, description, "\n".join(lines).strip().rstrip(";")))

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(HEADER):
            flush()
            title = line.removeprefix(HEADER).strip()
            lines = []
        elif title is not None:
            lines.append(line)
    flush()
    return queries


def run_query(reader: GraphReader, query: SavedQuery) -> list[dict]:
    """Run a saved query in a read-only transaction."""
    return reader.read(query.cypher)
