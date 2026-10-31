import logging
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, TypeVar

from neo4j import Driver, GraphDatabase
from neo4j.exceptions import AuthError, ServiceUnavailable

from depgraph.config import Settings

T = TypeVar("T")
Row = dict[str, Any]

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class GraphUnavailable(RuntimeError):
    pass


class InvalidIdentifier(ValueError):
    pass


def _identifier(value: str) -> str:
    # Neo4j cannot parameterize labels, types, or property names, so they are validated instead.
    if not _IDENTIFIER.match(value):
        raise InvalidIdentifier(f"Invalid graph identifier: {value!r}")
    return value


def _key_filter(alias: str, key: Mapping[str, Any], prefix: str) -> tuple[str, dict[str, Any]]:
    if not key:
        raise InvalidIdentifier("A node key must have at least one property")
    terms = [f"{alias}.{_identifier(name)} = ${prefix}{name}" for name in key]
    return " AND ".join(terms), {f"{prefix}{name}": value for name, value in key.items()}


def _native(value: Any) -> Any:
    # Keep driver types such as neo4j.time.DateTime inside this layer.
    if isinstance(value, dict):
        return {key: _native(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_native(item) for item in value]
    return value.to_native() if hasattr(value, "to_native") else value


@dataclass(frozen=True)
class NodeRef:
    label: str
    key: Mapping[str, Any] = field(default_factory=dict)


class GraphService:
    """Executes Cypher against Neo4j and provides generic node and relationship CRUD."""

    def __init__(self, driver: Driver):
        self._driver = driver

    @classmethod
    def connect(cls, settings: Settings, timeout_seconds: float = 90) -> "GraphService":
        # Optional properties such as Advisory.withdrawn may not exist yet, which Neo4j reports as a warning.
        logging.getLogger("neo4j.notifications").setLevel(logging.ERROR)
        driver = GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password))
        deadline = time.monotonic() + timeout_seconds
        while True:
            try:
                driver.verify_connectivity()
                return cls(driver)
            except ServiceUnavailable as error:
                if time.monotonic() > deadline:
                    driver.close()
                    raise GraphUnavailable("Neo4j is unavailable. Start it with: docker compose up -d") from error
                time.sleep(2)
            except AuthError as error:
                driver.close()
                raise GraphUnavailable("Neo4j rejected the configured credentials.") from error

    def close(self) -> None:
        self._driver.close()

    def __enter__(self) -> "GraphService":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def read(self, query: str, parameters: Mapping[str, Any] | None = None) -> list[Row]:
        with self._driver.session() as session:
            return _native(session.execute_read(lambda tx: tx.run(query, parameters or {}).data()))

    def write(self, query: str, parameters: Mapping[str, Any] | None = None) -> list[Row]:
        with self._driver.session() as session:
            return _native(session.execute_write(lambda tx: tx.run(query, parameters or {}).data()))

    def write_transaction(self, work: Callable[..., T], *args: Any) -> T:
        with self._driver.session() as session:
            return session.execute_write(work, *args)

    def execute(self, statement: str) -> None:
        # Schema statements and procedures run outside a managed transaction.
        with self._driver.session() as session:
            session.run(statement).consume()

    def create_node(self, label: str, properties: Mapping[str, Any]) -> Row:
        for name in properties:
            _identifier(name)
        rows = self.write(f"CREATE (n:{_identifier(label)}) SET n = $properties RETURN properties(n) AS node",
                          {"properties": dict(properties)})
        return rows[0]["node"]

    def get_node(self, label: str, key: Mapping[str, Any]) -> Row | None:
        condition, parameters = _key_filter("n", key, "key_")
        rows = self.read(f"MATCH (n:{_identifier(label)}) WHERE {condition} RETURN properties(n) AS node",
                         parameters)
        return rows[0]["node"] if rows else None

    def find_nodes(self, label: str, filters: Mapping[str, Any] | None = None, limit: int = 100) -> list[Row]:
        condition, parameters = _key_filter("n", filters, "key_") if filters else ("true", {})
        rows = self.read(
            f"MATCH (n:{_identifier(label)}) WHERE {condition} RETURN properties(n) AS node LIMIT $limit",
            {**parameters, "limit": limit},
        )
        return [row["node"] for row in rows]

    def update_node(self, label: str, key: Mapping[str, Any], changes: Mapping[str, Any]) -> Row | None:
        for name in changes:
            _identifier(name)
        condition, parameters = _key_filter("n", key, "key_")
        rows = self.write(
            f"MATCH (n:{_identifier(label)}) WHERE {condition} SET n += $changes RETURN properties(n) AS node",
            {**parameters, "changes": dict(changes)},
        )
        return rows[0]["node"] if rows else None

    def delete_node(self, label: str, key: Mapping[str, Any]) -> int:
        condition, parameters = _key_filter("n", key, "key_")
        rows = self.write(
            f"MATCH (n:{_identifier(label)}) WHERE {condition} DETACH DELETE n RETURN count(*) AS deleted",
            parameters,
        )
        return rows[0]["deleted"]

    def create_relationship(
        self, source: NodeRef, relationship: str, target: NodeRef, properties: Mapping[str, Any] | None = None
    ) -> int:
        for name in properties or {}:
            _identifier(name)
        source_filter, source_parameters = _key_filter("a", source.key, "source_")
        target_filter, target_parameters = _key_filter("b", target.key, "target_")
        rows = self.write(
            f"""
            MATCH (a:{_identifier(source.label)}), (b:{_identifier(target.label)})
            WHERE {source_filter} AND {target_filter}
            CREATE (a)-[r:{_identifier(relationship)}]->(b)
            SET r = $properties
            RETURN count(r) AS created
            """,
            {**source_parameters, **target_parameters, "properties": dict(properties or {})},
        )
        return rows[0]["created"]

    def delete_relationship(self, source: NodeRef, relationship: str, target: NodeRef) -> int:
        source_filter, source_parameters = _key_filter("a", source.key, "source_")
        target_filter, target_parameters = _key_filter("b", target.key, "target_")
        rows = self.write(
            f"""
            MATCH (a:{_identifier(source.label)})-[r:{_identifier(relationship)}]->(b:{_identifier(target.label)})
            WHERE {source_filter} AND {target_filter}
            DELETE r
            RETURN count(*) AS deleted
            """,
            {**source_parameters, **target_parameters},
        )
        return rows[0]["deleted"]
