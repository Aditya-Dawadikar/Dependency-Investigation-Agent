// Structural checks that should hold for every snapshot and advisory.
// Each query returns one row: check, violations, passed.

// name: V01 Every snapshot has exactly one root
MATCH (s:Snapshot)
OPTIONAL MATCH (s)-[:HAS_ROOT]->(r:Instance)
WITH s, count(r) AS roots
WHERE roots <> 1
WITH count(s) AS violations
RETURN 'Every snapshot has exactly one root' AS check, violations, violations = 0 AS passed;

// name: V02 Every snapshot has a fingerprint and a known depth
MATCH (s:Snapshot)
WHERE s.graph_fingerprint IS NULL OR s.max_path_hops IS NULL
WITH count(s) AS violations
RETURN 'Every snapshot has a fingerprint and a known depth' AS check, violations, violations = 0 AS passed;

// name: V03 Path depth fits the traversal limit
MATCH (s:Snapshot)
WHERE s.max_path_hops > 20
WITH count(s) AS violations
RETURN 'Path depth fits the traversal limit' AS check, violations, violations = 0 AS passed;

// name: V04 Every snapshot has a lockfile and a manifest
MATCH (s:Snapshot)
OPTIONAL MATCH (s)-[:DERIVED_FROM]->(d:SourceDocument)
WITH s, collect(d.kind) AS kinds
WHERE NOT ('lockfile' IN kinds AND 'manifest' IN kinds)
WITH count(s) AS violations
RETURN 'Every snapshot has a lockfile and a manifest' AS check, violations, violations = 0 AS passed;

// name: V05 Every instance belongs to its own snapshot
MATCH (i:Instance)
OPTIONAL MATCH (s:Snapshot)-[:CONTAINS]->(i)
WITH i, collect(s.id) AS owners
WHERE owners <> [i.snapshot_id]
WITH count(i) AS violations
RETURN 'Every instance belongs to its own snapshot' AS check, violations, violations = 0 AS passed;

// name: V06 Every installed copy has a name and version
MATCH (i:Instance {is_root: false})
WHERE i.name IS NULL OR i.name = '' OR i.version IS NULL OR i.version = ''
WITH count(i) AS violations
RETURN 'Every installed copy has a name and version' AS check, violations, violations = 0 AS passed;

// name: V07 Every installed copy links to one matching version
MATCH (i:Instance {is_root: false})
OPTIONAL MATCH (i)-[:INSTANCE_OF]->(v:PackageVersion)
WITH i, collect(v) AS versions
WHERE size(versions) <> 1 OR versions[0].name <> i.name OR versions[0].version <> i.version
WITH count(i) AS violations
RETURN 'Every installed copy links to one matching version' AS check, violations, violations = 0 AS passed;

// name: V08 The root has no package version
MATCH (:Instance {is_root: true})-[r:INSTANCE_OF]->()
WITH count(r) AS violations
RETURN 'The root has no package version' AS check, violations, violations = 0 AS passed;

// name: V09 Every package version links to one package
MATCH (v:PackageVersion)
OPTIONAL MATCH (v)-[:VERSION_OF]->(p:Package)
WITH v, collect(p) AS packages
WHERE size(packages) <> 1 OR packages[0].name <> v.name
WITH count(v) AS violations
RETURN 'Every package version links to one package' AS check, violations, violations = 0 AS passed;

// name: V10 Dependency edges stay inside one snapshot
MATCH (a:Instance)-[e:DEPENDS_ON]->(b:Instance)
WHERE a.snapshot_id <> b.snapshot_id
WITH count(e) AS violations
RETURN 'Dependency edges stay inside one snapshot' AS check, violations, violations = 0 AS passed;

// name: V11 One edge per parent and child
MATCH (a:Instance)-[e:DEPENDS_ON]->(b:Instance)
WITH a, b, count(e) AS edges
WHERE edges > 1
WITH count(*) AS violations
RETURN 'One edge per parent and child' AS check, violations, violations = 0 AS passed;

// name: V12 Edge detail lists have equal lengths
MATCH ()-[e:DEPENDS_ON]->()
WHERE size(e.kinds) = 0 OR size(e.kinds) <> size(e.declared_ranges) OR size(e.kinds) <> size(e.source_pointers)
WITH count(e) AS violations
RETURN 'Edge detail lists have equal lengths' AS check, violations, violations = 0 AS passed;

// name: V13 Only the root has dev dependency edges
MATCH (a:Instance {is_root: false})-[e:DEPENDS_ON]->()
WHERE 'devDependencies' IN e.kinds
WITH count(e) AS violations
RETURN 'Only the root has dev dependency edges' AS check, violations, violations = 0 AS passed;

// name: V14 Every installed copy is reachable from its root
MATCH (r:Instance {is_root: true}), (i:Instance {snapshot_id: r.snapshot_id, is_root: false})
OPTIONAL MATCH p = shortestPath((r)-[:DEPENDS_ON*]->(i))
WITH i, p
WHERE p IS NULL
WITH count(i) AS violations
RETURN 'Every installed copy is reachable from its root' AS check, violations, violations = 0 AS passed;

// name: V15 Production copies have a production route
MATCH (r:Instance {is_root: true}), (i:Instance {snapshot_id: r.snapshot_id, is_root: false, dev: false})
OPTIONAL MATCH p = shortestPath((r)-[:DEPENDS_ON*]->(i))
WHERE all(e IN relationships(p) WHERE any(k IN e.kinds WHERE k IN ['dependencies', 'optionalDependencies']))
WITH i, p
WHERE p IS NULL
WITH count(i) AS violations
RETURN 'Production copies have a production route' AS check, violations, violations = 0 AS passed;

// name: V16 Dev-only copies have no production route
MATCH (r:Instance {is_root: true}), (i:Instance {snapshot_id: r.snapshot_id, is_root: false, dev: true})
OPTIONAL MATCH p = shortestPath((r)-[:DEPENDS_ON*]->(i))
WHERE all(e IN relationships(p) WHERE any(k IN e.kinds WHERE k IN ['dependencies', 'optionalDependencies']))
WITH i, p
WHERE p IS NOT NULL
WITH count(i) AS violations
RETURN 'Dev-only copies have no production route' AS check, violations, violations = 0 AS passed;

// name: V17 Every advisory has a source file and a range
MATCH (a:Advisory)
WHERE NOT EXISTS { (a)-[:DERIVED_FROM]->(:SourceDocument {kind: 'advisory'}) }
   OR NOT EXISTS { (a)-[:HAS_AFFECTED_RANGE]->(:AffectedRange) }
WITH count(a) AS violations
RETURN 'Every advisory has a source file and a range' AS check, violations, violations = 0 AS passed;

// name: V18 Every range has one advisory and one matching package
MATCH (r:AffectedRange)
OPTIONAL MATCH (a:Advisory)-[:HAS_AFFECTED_RANGE]->(r)
OPTIONAL MATCH (r)-[:APPLIES_TO]->(p:Package)
WITH r, collect(DISTINCT a) AS advisories, collect(DISTINCT p) AS packages
WHERE size(advisories) <> 1 OR size(packages) <> 1
   OR advisories[0].id <> r.advisory_id
   OR packages[0].name <> r.package_name
   OR packages[0].ecosystem <> r.ecosystem
WITH count(r) AS violations
RETURN 'Every range has one advisory and one matching package' AS check, violations, violations = 0 AS passed;

// name: V19 Every finding links one copy, advisory, and range
MATCH (f:Finding)
OPTIONAL MATCH (i:Instance)-[:HAS_FINDING]->(f)
OPTIONAL MATCH (f)-[:OF_ADVISORY]->(a:Advisory)
OPTIONAL MATCH (f)-[:MATCHED_RANGE]->(r:AffectedRange)
WITH f, collect(DISTINCT i) AS copies, collect(DISTINCT a) AS advisories, collect(DISTINCT r) AS ranges
WHERE size(copies) <> 1 OR size(advisories) <> 1 OR size(ranges) <> 1
WITH count(f) AS violations
RETURN 'Every finding links one copy, advisory, and range' AS check, violations, violations = 0 AS passed;

// name: V20 Findings agree with the copy and rule they link
MATCH (i:Instance)-[:HAS_FINDING]->(f:Finding)-[:MATCHED_RANGE]->(r:AffectedRange)
WHERE i.is_root
   OR f.version <> i.version
   OR f.install_path <> i.install_path
   OR f.snapshot_id <> i.snapshot_id
   OR f.range_id <> r.id
   OR f.advisory_id <> r.advisory_id
   OR f.rule_text <> r.rule_text
   OR r.package_name <> i.name
   OR r.ecosystem <> 'npm'
WITH count(f) AS violations
RETURN 'Findings agree with the copy and rule they link' AS check, violations, violations = 0 AS passed;

// name: V21 Finding status follows advisory withdrawal
MATCH (f:Finding)-[:OF_ADVISORY]->(a:Advisory)
WHERE (a.withdrawn IS NOT NULL) <> (f.status = 'withdrawn')
WITH count(f) AS violations
RETURN 'Finding status follows advisory withdrawal' AS check, violations, violations = 0 AS passed;
