// Exploration queries. Each one can be pasted into Neo4j Browser on its own.
// Queries use the most recently ingested snapshot. Values to edit are in the first WITH line.
// Queries marked (graph) are best viewed in the Browser's graph view.

// name: E01 Node counts by label
MATCH (n)
UNWIND labels(n) AS label
RETURN label, count(*) AS nodes
ORDER BY label;

// name: E02 Relationship counts by type
MATCH ()-[r]->()
RETURN type(r) AS relationship, count(*) AS total
ORDER BY relationship;

// name: E03 Snapshots
MATCH (a:Application)-[:HAS_SNAPSHOT]->(s:Snapshot)
OPTIONAL MATCH (s)-[:CONTAINS]->(i:Instance)
WITH a, s, count(i) AS instances
OPTIONAL MATCH (f:Finding {snapshot_id: s.id})
RETURN a.name AS application, s.app_version AS version, s.id AS snapshot, s.label AS label,
       s.ingested_at AS ingested_at, instances, count(f) AS findings
ORDER BY ingested_at DESC;

// name: E04 Advisories and their findings
MATCH (a:Advisory)
OPTIONAL MATCH (f:Finding {status: 'active'})-[:OF_ADVISORY]->(a)
RETURN a.id AS advisory, a.aliases AS aliases, a.severity_label AS severity, a.summary AS summary,
       a.modified AS modified, count(f) AS findings
ORDER BY findings DESC, advisory;

// name: E05 All findings
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (i:Instance {snapshot_id: s.id})-[:HAS_FINDING]->(f:Finding {status: 'active'})-[:OF_ADVISORY]->(a:Advisory)
RETURN i.name AS package, i.version AS version, i.install_path AS install_path, a.id AS advisory,
       a.severity_label AS severity, f.rule_text AS matched_rule,
       CASE WHEN i.dev THEN 'dev only' ELSE 'production path' END AS scope
ORDER BY scope DESC, package, install_path, advisory;

// name: E06 Affected copies by production or dev scope
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (i:Instance {snapshot_id: s.id})-[:HAS_FINDING]->(f:Finding {status: 'active'})
RETURN CASE WHEN i.dev THEN 'dev only' ELSE 'production path' END AS scope,
       i.name AS package, i.version AS version, i.install_path AS install_path,
       count(f) AS findings
ORDER BY scope DESC, package, install_path;

// name: E07 All copies of the target packages
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
WITH s, ['lodash', 'marked', 'underscore'] AS names
MATCH (i:Instance {snapshot_id: s.id})
WHERE i.name IN names
OPTIONAL MATCH (parent:Instance)-[:DEPENDS_ON]->(i)
WITH i, count(DISTINCT parent) AS direct_parents
OPTIONAL MATCH (i)-[:HAS_FINDING]->(f:Finding {status: 'active'})
RETURN i.name AS package, i.version AS version, i.install_path AS install_path, i.dev AS dev_only,
       i.in_bundle AS bundled, direct_parents, count(f) AS findings
ORDER BY package, install_path;

// name: E08 Dependency paths to one copy
WITH 'node_modules/grunt-env/node_modules/lodash' AS target
MATCH (s:Snapshot) WITH target, s ORDER BY s.ingested_at DESC LIMIT 1
MATCH p = (:Instance {snapshot_id: s.id, is_root: true})-[:DEPENDS_ON*1..20]->(:Instance {snapshot_id: s.id, install_path: target})
WHERE all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
RETURN length(p) AS hops, [n IN nodes(p) | n.name + '@' + n.version] AS path
ORDER BY hops, path;

// name: E09 Shortest path to one copy (graph)
WITH 'node_modules/nyc/node_modules/lodash' AS target
MATCH (s:Snapshot) WITH target, s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (root:Instance {snapshot_id: s.id, is_root: true}), (copy:Instance {snapshot_id: s.id, install_path: target})
MATCH p = shortestPath((root)-[:DEPENDS_ON*]->(copy))
RETURN p;

// name: E10 Direct parents of one copy
WITH 'node_modules/lodash' AS target
MATCH (s:Snapshot) WITH target, s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (parent:Instance {snapshot_id: s.id})-[e:DEPENDS_ON]->(:Instance {snapshot_id: s.id, install_path: target})
RETURN parent.name AS parent, parent.version AS version, parent.install_path AS install_path,
       e.kinds AS kinds, e.declared_ranges AS declared_ranges, parent.dev AS dev_only
ORDER BY parent;

// name: E11 Direct dependencies of one copy
WITH 'node_modules/grunt-env' AS target
MATCH (s:Snapshot) WITH target, s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (:Instance {snapshot_id: s.id, install_path: target})-[e:DEPENDS_ON]->(child:Instance)
RETURN child.name AS dependency, child.version AS resolved_version, child.install_path AS install_path,
       e.kinds AS kinds, e.declared_ranges AS declared_ranges
ORDER BY dependency;

// name: E12 Why a copy matched an advisory (graph)
WITH 'node_modules/marked' AS target
MATCH (s:Snapshot) WITH target, s ORDER BY s.ingested_at DESC LIMIT 1
MATCH p1 = (:Instance {snapshot_id: s.id, install_path: target})-[:HAS_FINDING]->(f:Finding)-[:OF_ADVISORY]->(:Advisory)-[:HAS_AFFECTED_RANGE]->(r:AffectedRange)
WHERE (f)-[:MATCHED_RANGE]->(r)
MATCH p2 = (r)-[:APPLIES_TO]->(:Package)<-[:VERSION_OF]-(:PackageVersion)<-[:INSTANCE_OF]-(:Instance {snapshot_id: s.id, install_path: target})
RETURN p1, p2;

// name: E13 Evidence behind each finding
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (i:Instance {snapshot_id: s.id})-[:HAS_FINDING]->(f:Finding)-[:MATCHED_RANGE]->(r:AffectedRange)
MATCH (f)-[:OF_ADVISORY]->(a:Advisory)-[:DERIVED_FROM]->(doc:SourceDocument)
MATCH (s)-[:DERIVED_FROM]->(lock:SourceDocument {kind: 'lockfile'})
RETURN i.install_path AS install_path, i.version AS version, lock.stored_path AS lockfile,
       i.source_pointer AS version_pointer, a.id AS advisory, doc.stored_path AS advisory_file,
       r.source_pointer AS rule_pointer, r.events_json AS events
ORDER BY install_path, advisory;

// name: E14 Advisory rules
WITH 'GHSA-35jh-r3h4-6jhm' AS advisory
MATCH (a:Advisory {id: advisory})-[:HAS_AFFECTED_RANGE]->(r:AffectedRange)
OPTIONAL MATCH (f:Finding)-[:MATCHED_RANGE]->(r)
RETURN r.ecosystem AS ecosystem, r.package_name AS package, r.rule_text AS rule, count(f) AS findings
ORDER BY ecosystem, package;

// name: E15 Advisory packages with nothing installed
MATCH (a:Advisory)-[:HAS_AFFECTED_RANGE]->(:AffectedRange)-[:APPLIES_TO]->(p:Package)
WHERE NOT EXISTS { (:PackageVersion)-[:VERSION_OF]->(p) }
RETURN p.ecosystem AS ecosystem, p.name AS package, collect(DISTINCT a.id) AS advisories
ORDER BY ecosystem, package;

// name: E16 Snapshots containing a package version
WITH 'lodash' AS package, '4.17.11' AS version
MATCH (:PackageVersion {ecosystem: 'npm', name: package, version: version})<-[:INSTANCE_OF]-(i:Instance)
RETURN i.snapshot_id AS snapshot, i.install_path AS install_path, i.dev AS dev_only
ORDER BY snapshot, install_path;

// name: E17 Packages with the most installed versions
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (i:Instance {snapshot_id: s.id, is_root: false})
RETURN i.name AS package, count(*) AS copies, count(DISTINCT i.version) AS versions,
       collect(DISTINCT i.version)[..8] AS sample_versions
ORDER BY versions DESC, copies DESC, package
LIMIT 25;

// name: E18 Most depended-on copies
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (parent:Instance {snapshot_id: s.id})-[:DEPENDS_ON]->(child:Instance)
RETURN child.name AS package, child.version AS version, child.install_path AS install_path,
       count(parent) AS direct_parents, child.dev AS dev_only
ORDER BY direct_parents DESC, package
LIMIT 25;

// name: E19 Copies with weaker provenance
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (i:Instance {snapshot_id: s.id, is_root: false})
WHERE i.resolved IS NULL OR i.integrity IS NULL
RETURN i.name AS package, i.version AS version, i.install_path AS install_path,
       i.in_bundle AS bundled, EXISTS { (i)-[:HAS_FINDING]->() } AS has_finding
ORDER BY has_finding DESC, package
LIMIT 100;

// name: E20 Direct production dependencies
MATCH (s:Snapshot) WITH s ORDER BY s.ingested_at DESC LIMIT 1
MATCH (:Instance {snapshot_id: s.id, is_root: true})-[e:DEPENDS_ON]->(child:Instance)
WHERE 'dependencies' IN e.kinds
RETURN child.name AS package, child.version AS version, e.declared_ranges AS declared_ranges,
       EXISTS { (child)-[:HAS_FINDING]->() } AS has_finding
ORDER BY has_finding DESC, package;
