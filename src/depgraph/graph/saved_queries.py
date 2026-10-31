from dataclasses import dataclass
from pathlib import Path

from depgraph.graph.repository import GraphReader

HEADER = "// name: "


@dataclass(frozen=True)
class SavedQuery:
    id: str
    title: str
    cypher: str


def load_queries(path: Path) -> list[SavedQuery]:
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
    return reader.read(query.cypher)
