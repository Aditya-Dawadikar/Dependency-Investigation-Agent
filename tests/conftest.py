"""Shared fixtures. Tests that need Neo4j are skipped when it is unavailable."""

import pytest

from depgraph.config import load_settings
from depgraph.graph.repository import GraphRepository
from depgraph.graph.service import GraphService, GraphUnavailable
from depgraph.tools.investigation import InvestigationTools

SNAPSHOT = "snap_b9ed49893a9d"


@pytest.fixture(scope="session")
def service():
    try:
        graph = GraphService.connect(load_settings(), timeout_seconds=3)
    except GraphUnavailable as error:
        pytest.skip(str(error))
    with graph:
        yield graph


@pytest.fixture(scope="session")
def repository(service):
    return GraphRepository(service)


@pytest.fixture(scope="session")
def tools(repository):
    return InvestigationTools(repository)
