"""Neo4j constraints and indexes for the knowledge graph."""

from depgraph.graph.service import GraphService

SCHEMA_STATEMENTS = (
    "CREATE CONSTRAINT application_id IF NOT EXISTS FOR (n:Application) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT snapshot_id IF NOT EXISTS FOR (n:Snapshot) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT instance_key IF NOT EXISTS FOR (n:Instance) REQUIRE (n.snapshot_id, n.install_path) IS UNIQUE",
    "CREATE CONSTRAINT package_key IF NOT EXISTS FOR (n:Package) REQUIRE (n.ecosystem, n.name) IS UNIQUE",
    "CREATE CONSTRAINT package_version_key IF NOT EXISTS FOR (n:PackageVersion) REQUIRE (n.ecosystem, n.name, n.version) IS UNIQUE",
    "CREATE CONSTRAINT advisory_id IF NOT EXISTS FOR (n:Advisory) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT affected_range_id IF NOT EXISTS FOR (n:AffectedRange) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT finding_id IF NOT EXISTS FOR (n:Finding) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT source_document_sha IF NOT EXISTS FOR (n:SourceDocument) REQUIRE n.sha256 IS UNIQUE",
    "CREATE INDEX instance_name IF NOT EXISTS FOR (n:Instance) ON (n.snapshot_id, n.name)",
    "CREATE INDEX finding_scope IF NOT EXISTS FOR (n:Finding) ON (n.snapshot_id, n.advisory_id)",
    "CREATE INDEX affected_range_package IF NOT EXISTS FOR (n:AffectedRange) ON (n.ecosystem, n.package_name)",
)


def apply_schema(service: GraphService) -> None:
    """Create any missing constraints and indexes, then wait until they are online."""
    for statement in SCHEMA_STATEMENTS:
        service.execute(statement)
    service.execute("CALL db.awaitIndexes()")
