"""Tests for the core graph service."""

from datetime import UTC, date, datetime

import pytest

from depgraph.graph.service import GraphService, InvalidIdentifier, NodeRef

LABEL = "DepgraphTestNode"


@pytest.fixture
def clean_nodes(service):
    yield
    service.write(f"MATCH (n:{LABEL}) DETACH DELETE n")


@pytest.mark.parametrize("name", ["Bad Label", "x) DETACH DELETE (n", "a-b", "", "1abc"])
def test_identifiers_are_validated_before_querying(name):
    service = GraphService(driver=None)
    with pytest.raises(InvalidIdentifier):
        service.get_node(name, {"id": 1})
    with pytest.raises(InvalidIdentifier):
        service.get_node(LABEL, {name: 1})


def test_empty_key_is_rejected():
    with pytest.raises(InvalidIdentifier):
        GraphService(driver=None).delete_node(LABEL, {})


def test_node_crud(service, clean_nodes):
    assert service.create_node(LABEL, {"id": "a", "value": 1}) == {"id": "a", "value": 1}
    assert service.get_node(LABEL, {"id": "a"}) == {"id": "a", "value": 1}
    assert service.update_node(LABEL, {"id": "a"}, {"value": 2}) == {"id": "a", "value": 2}
    assert service.find_nodes(LABEL, {"value": 2}) == [{"id": "a", "value": 2}]
    assert service.update_node(LABEL, {"id": "missing"}, {"value": 3}) is None
    assert service.delete_node(LABEL, {"id": "a"}) == 1
    assert service.get_node(LABEL, {"id": "a"}) is None


def test_values_are_parameterized(service, clean_nodes):
    hostile = "x' }) DETACH DELETE n //"
    service.create_node(LABEL, {"id": hostile})
    assert service.get_node(LABEL, {"id": hostile}) == {"id": hostile}


def test_relationship_crud(service, clean_nodes):
    service.create_node(LABEL, {"id": "a"})
    service.create_node(LABEL, {"id": "b"})
    source, target = NodeRef(LABEL, {"id": "a"}), NodeRef(LABEL, {"id": "b"})
    assert service.create_relationship(source, "LINKS_TO", target, {"weight": 1}) == 1
    rows = service.read(f"MATCH (:{LABEL} {{id: 'a'}})-[r:LINKS_TO]->() RETURN r.weight AS weight")
    assert rows == [{"weight": 1}]
    assert service.delete_relationship(source, "LINKS_TO", target) == 1


def test_results_use_native_python_types(service):
    rows = service.read("RETURN datetime('2026-01-02T03:04:05Z') AS moment, [date('2026-01-02')] AS days")
    assert rows[0]["moment"] == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    assert isinstance(rows[0]["moment"], datetime)
    assert rows[0]["days"] == [date(2026, 1, 2)]


def test_failed_transaction_rolls_back(service, clean_nodes):
    def work(tx):
        tx.run(f"CREATE (:{LABEL} {{id: 'rollback'}})").consume()
        raise ValueError("stop")

    with pytest.raises(ValueError):
        service.write_transaction(work)
    assert service.get_node(LABEL, {"id": "rollback"}) is None


def test_read_cannot_write(service, clean_nodes):
    with pytest.raises(Exception):
        service.read(f"CREATE (:{LABEL} {{id: 'blocked'}})")
    assert service.get_node(LABEL, {"id": "blocked"}) is None
