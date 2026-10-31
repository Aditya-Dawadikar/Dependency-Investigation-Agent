"""Tests for layer boundaries and the investigation tools on the NodeGoat graph."""

import ast
from pathlib import Path

import pytest

from conftest import SNAPSHOT
from depgraph.graph.repository import GraphRepository
from depgraph.tools.investigation import InvestigationTools
from depgraph.tools.schemas import InvalidOverride, InvalidVersion, UnknownAdvisory, UnknownInstance, UnknownSnapshot

TOP_LODASH = "node_modules/lodash"


class FakeReader:
    def read(self, query, parameters=None):
        return []


def test_repository_works_with_any_reader():
    assert GraphRepository(FakeReader()).list_snapshots() == []


def test_unknown_snapshot_needs_no_database():
    tools = InvestigationTools(GraphRepository(FakeReader()))
    with pytest.raises(UnknownSnapshot):
        tools.find_findings("missing")


def test_repository_has_no_write_path():
    assert not hasattr(GraphRepository(FakeReader()), "write")


def test_tools_do_not_use_cypher_or_the_driver():
    source = Path("src/depgraph/tools/investigation.py").read_text(encoding="utf-8")
    imported = {
        node.module for node in ast.walk(ast.parse(source)) if isinstance(node, ast.ImportFrom)
    }
    assert "neo4j" not in imported
    assert "depgraph.graph.service" not in imported
    assert "MATCH (" not in source


def test_list_instances(tools):
    result = tools.list_instances(SNAPSHOT, ["lodash"])
    assert sorted(row["version"] for row in result.data) == [
        "2.4.2", "4.13.1", "4.17.11", "4.17.20", "4.17.21", "4.17.21",
    ]
    assert result.total == 6
    assert result.graph_fingerprint


def test_find_findings_with_evidence(tools):
    result = tools.find_findings(SNAPSHOT)
    assert len(result.data) == 12
    assert len({row["install_path"] for row in result.data}) == 7
    assert {item.type for item in result.evidence} == {"inventory", "advisory_rule"}


def test_find_findings_accepts_a_cve_alias(tools):
    result = tools.find_findings(SNAPSHOT, advisory="CVE-2021-23337")
    assert len(result.data) == 4


def test_get_instance_unknown_path(tools):
    with pytest.raises(UnknownInstance):
        tools.get_instance(SNAPSHOT, "node_modules/missing")


def test_dependency_paths_and_truncation(tools):
    full = tools.get_dependency_paths(SNAPSHOT, TOP_LODASH)
    assert full.total == 34
    assert not full.truncated
    limited = tools.get_dependency_paths(SNAPSHOT, TOP_LODASH, limit=5)
    assert (limited.returned, limited.total, limited.truncated) == (5, 34, True)


def test_production_paths(tools):
    assert tools.get_dependency_paths(SNAPSHOT, "node_modules/marked", production_only=True).total == 1
    assert tools.get_dependency_paths(SNAPSHOT, TOP_LODASH, production_only=True).total == 0


def test_direct_edges(tools):
    assert tools.get_direct_parents(SNAPSHOT, TOP_LODASH).total == 10
    dependencies = tools.get_direct_dependencies(SNAPSHOT, "node_modules/grunt-env")
    assert [row["dependency"] for row in dependencies.data] == ["ini", "lodash"]


def test_production_exposure(tools):
    result = tools.get_production_exposure(SNAPSHOT)
    production = [row["install_path"] for row in result.data if row["exposure"] == "production_path"]
    assert production == ["node_modules/marked", "node_modules/underscore"]
    assert len(result.data) == 7
    assert result.warnings == []


def test_review_order(tools):
    rows = tools.get_review_order(SNAPSHOT).data
    assert [(row["package"], row["severity"]) for row in rows[:2]] == [
        ("underscore", "CRITICAL"), ("marked", "MODERATE"),
    ]


def test_advisory_lookup(tools):
    row = tools.get_advisory(SNAPSHOT, "CVE-2021-23337").data
    assert row["advisory"] == "GHSA-35jh-r3h4-6jhm"
    matched = {item["package"]: len(item["matched"]) for item in row["ranges"]}
    assert matched["lodash"] == 4
    assert matched["lodash.template"] == 0
    with pytest.raises(UnknownAdvisory):
        tools.get_advisory(SNAPSHOT, "GHSA-none")


def test_brief_override(tools, service):
    before = service.read("MATCH (n:Instance {install_path: 'node_modules/lodash'}) RETURN n.version AS version")
    result = tools.simulate_override(SNAPSHOT, {TOP_LODASH: "4.17.21"})
    data = result.data
    assert data["hypothetical"] is True
    assert (len(data["removed"]), len(data["added"]), len(data["unchanged"])) == (3, 0, 9)
    assert (data["findings_before"], data["findings_after"]) == (12, 9)
    assert (data["affected_copies_before"], data["affected_copies_after"]) == (7, 6)
    assert (data["affected_paths_before"], data["affected_paths_after"]) == (51, 17)
    assert [item["parent"] for item in data["range_conflicts"]] == ["node_modules/cypress"]
    assert {key[0] for key in data["removed"]} == {TOP_LODASH}
    assert len(result.warnings) == 1
    assert service.read(
        "MATCH (n:Instance {install_path: 'node_modules/lodash'}) RETURN n.version AS version"
    ) == before


def test_override_can_add_findings(tools):
    clean = "node_modules/jshint/node_modules/lodash"
    data = tools.simulate_override(SNAPSHOT, {clean: "4.17.20"}).data
    assert len(data["added"]) == 2
    assert data["findings_after"] == 14
    assert data["affected_copies_after"] == 8
    assert data["affected_paths_after"] == 52


def test_override_partial_removal(tools):
    data = tools.simulate_override(SNAPSHOT, {TOP_LODASH: "4.17.19"}).data
    assert len(data["removed"]) == 1
    assert data["affected_copies_after"] == 7
    assert data["affected_paths_after"] == 51


def test_override_rejects_bad_input(tools):
    with pytest.raises(InvalidVersion):
        tools.simulate_override(SNAPSHOT, {TOP_LODASH: "not-a-version"})
    with pytest.raises(UnknownInstance):
        tools.simulate_override(SNAPSHOT, {"node_modules/missing": "1.0.0"})


def test_override_rejects_root_and_empty_requests(tools):
    with pytest.raises(InvalidOverride):
        tools.simulate_override(SNAPSHOT, {"": "9.9.9"})
    with pytest.raises(InvalidOverride):
        tools.simulate_override(SNAPSHOT, {})


def test_override_names_the_application_root(tools):
    data = tools.simulate_override(SNAPSHOT, {"node_modules/marked": "0.3.6"}).data
    assert [item["parent"] for item in data["range_conflicts"]] == ["application root"]


def test_override_evidence_supports_its_counts(tools):
    evidence = tools.simulate_override(SNAPSHOT, {TOP_LODASH: "4.17.21"}).evidence
    summary = next(item for item in evidence if item.type == "derived")
    assert "3 findings removed" in summary.claim
    assert "affected paths 51 to 17" in summary.claim
    known = {item.id for item in evidence}
    assert summary.derived_from and set(summary.derived_from) <= known


def test_paths_keep_rows_past_the_limit(tools):
    result = tools.get_dependency_paths(SNAPSHOT, TOP_LODASH, limit=5)
    assert len(result.overflow) == 29
    assert "overflow" not in result.model_dump()
    assert any(item.claim.startswith(f"{TOP_LODASH} has 34") for item in result.evidence)


def test_limits_can_be_cited(tools):
    evidence = tools.get_coverage_limits(SNAPSHOT).evidence
    assert sum(item.type == "limit" for item in evidence) == 9
    assert any("3 of 804" in item.claim for item in evidence)


def test_evidence_quality(tools):
    rows = tools.get_evidence_quality(SNAPSHOT).data
    assert [row["install_path"] for row in rows if not row["has_integrity"]] == [
        "node_modules/nyc/node_modules/lodash"
    ]


def test_coverage_limits(tools):
    data = tools.get_coverage_limits(SNAPSHOT).data
    assert data["coverage"]["installed_packages"] == 804
    assert data["coverage"]["packages_with_advisory_coverage"] == 3
    assert len(data["limits"]) == 9


def test_version_across_snapshots(tools):
    rows = tools.find_version_across_snapshots("lodash", "4.17.11").data
    assert [row["install_path"] for row in rows] == [TOP_LODASH]


def test_results_serialize_to_json(tools):
    assert tools.list_snapshots().model_dump_json()
    assert tools.simulate_override(SNAPSHOT, {TOP_LODASH: "4.17.21"}).model_dump_json()
