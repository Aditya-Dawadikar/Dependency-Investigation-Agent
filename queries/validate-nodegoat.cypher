// Baseline checks for the fixed NodeGoat snapshot.
// These are scoped to one snapshot, so they stay valid when other snapshots are added.
// Adding advisories can legitimately change the finding checks.
// Each query returns one row: check, actual, expected, passed.

// name: N01 Instances
MATCH (i:Instance {snapshot_id: 'snap_b9ed49893a9d'})
WITH count(i) AS actual
RETURN 'Instances' AS check, actual, 1480 AS expected, actual = 1480 AS passed;

// name: N02 Dependency edges
MATCH (:Instance {snapshot_id: 'snap_b9ed49893a9d'})-[e:DEPENDS_ON]->()
WITH count(e) AS actual
RETURN 'Dependency edges' AS check, actual, 2295 AS expected, actual = 2295 AS passed;

// name: N03 Installed package names
MATCH (:Instance {snapshot_id: 'snap_b9ed49893a9d', is_root: false})-[:INSTANCE_OF]->(:PackageVersion)-[:VERSION_OF]->(p:Package)
WITH count(DISTINCT p) AS actual
RETURN 'Installed package names' AS check, actual, 804 AS expected, actual = 804 AS passed;

// name: N04 Installed package versions
MATCH (:Instance {snapshot_id: 'snap_b9ed49893a9d', is_root: false})-[:INSTANCE_OF]->(v:PackageVersion)
WITH count(DISTINCT v) AS actual
RETURN 'Installed package versions' AS check, actual, 1091 AS expected, actual = 1091 AS passed;

// name: N05 Dev-only copies
MATCH (i:Instance {snapshot_id: 'snap_b9ed49893a9d', is_root: false, dev: true})
WITH count(i) AS actual
RETURN 'Dev-only copies' AS check, actual, 1016 AS expected, actual = 1016 AS passed;

// name: N06 Longest dependency path
MATCH (s:Snapshot {id: 'snap_b9ed49893a9d'})
WITH s.max_path_hops AS actual
RETURN 'Longest dependency path' AS check, actual, 17 AS expected, actual = 17 AS passed;

// name: N07 Target copies
MATCH (i:Instance {snapshot_id: 'snap_b9ed49893a9d'})
WHERE i.name IN ['lodash', 'marked', 'underscore']
WITH i ORDER BY i.name, i.version
WITH collect(i.name + '@' + i.version) AS actual
WITH actual, ['lodash@2.4.2', 'lodash@4.13.1', 'lodash@4.17.11', 'lodash@4.17.20', 'lodash@4.17.21', 'lodash@4.17.21', 'marked@0.3.5', 'underscore@1.8.3', 'underscore@1.9.1'] AS expected
RETURN 'Target copies' AS check, actual, expected, actual = expected AS passed;

// name: N08 Active findings
MATCH (f:Finding {snapshot_id: 'snap_b9ed49893a9d', status: 'active'})
WITH count(f) AS actual
RETURN 'Active findings' AS check, actual, 12 AS expected, actual = 12 AS passed;

// name: N09 Exact findings
MATCH (i:Instance {snapshot_id: 'snap_b9ed49893a9d'})-[:HAS_FINDING]->(:Finding {status: 'active'})-[:OF_ADVISORY]->(a:Advisory)
WITH i.install_path + ' ' + a.id AS finding
ORDER BY finding
WITH collect(finding) AS actual
WITH actual, [
    'node_modules/grunt-env/node_modules/lodash GHSA-29mw-wpgm-hmr9',
    'node_modules/grunt-env/node_modules/lodash GHSA-35jh-r3h4-6jhm',
    'node_modules/lodash GHSA-29mw-wpgm-hmr9',
    'node_modules/lodash GHSA-35jh-r3h4-6jhm',
    'node_modules/lodash GHSA-p6mc-m468-83gw',
    'node_modules/marked GHSA-vfvf-mqq8-rwqc',
    'node_modules/nyc/node_modules/lodash GHSA-29mw-wpgm-hmr9',
    'node_modules/nyc/node_modules/lodash GHSA-35jh-r3h4-6jhm',
    'node_modules/nyc/node_modules/lodash GHSA-p6mc-m468-83gw',
    'node_modules/retire/node_modules/underscore GHSA-cf4h-3jhx-xvhq',
    'node_modules/underscore GHSA-cf4h-3jhx-xvhq',
    'node_modules/zaproxy/node_modules/lodash GHSA-35jh-r3h4-6jhm'
] AS expected
RETURN 'Exact findings' AS check, size(actual) AS actual, size(expected) AS expected, actual = expected AS passed;

// name: N10 Affected copies with a production route
MATCH (i:Instance {snapshot_id: 'snap_b9ed49893a9d', dev: false})
WHERE EXISTS { (i)-[:HAS_FINDING]->(:Finding {status: 'active'}) }
WITH i ORDER BY i.install_path
WITH collect(i.install_path) AS actual
WITH actual, ['node_modules/marked', 'node_modules/underscore'] AS expected
RETURN 'Affected copies with a production route' AS check, actual, expected, actual = expected AS passed;

// name: N11 Paths to target copies
MATCH p = (:Instance {snapshot_id: 'snap_b9ed49893a9d', is_root: true})-[:DEPENDS_ON*1..20]->(b:Instance {snapshot_id: 'snap_b9ed49893a9d'})
WHERE b.name IN ['lodash', 'marked', 'underscore']
  AND all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
WITH count(p) AS actual
RETURN 'Paths to target copies' AS check, actual, 53 AS expected, actual = 53 AS passed;

// name: N12 Paths to affected copies
MATCH p = (:Instance {snapshot_id: 'snap_b9ed49893a9d', is_root: true})-[:DEPENDS_ON*1..20]->(b:Instance {snapshot_id: 'snap_b9ed49893a9d'})
WHERE b.name IN ['lodash', 'marked', 'underscore']
  AND EXISTS { (b)-[:HAS_FINDING]->(:Finding {status: 'active'}) }
  AND all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
WITH count(p) AS actual
RETURN 'Paths to affected copies' AS check, actual, 51 AS expected, actual = 51 AS passed;

// name: N13 Paths to affected copies other than top-level Lodash
MATCH p = (:Instance {snapshot_id: 'snap_b9ed49893a9d', is_root: true})-[:DEPENDS_ON*1..20]->(b:Instance {snapshot_id: 'snap_b9ed49893a9d'})
WHERE b.name IN ['lodash', 'marked', 'underscore']
  AND b.install_path <> 'node_modules/lodash'
  AND EXISTS { (b)-[:HAS_FINDING]->(:Finding {status: 'active'}) }
  AND all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
WITH count(p) AS actual
RETURN 'Paths to affected copies other than top-level Lodash' AS check, actual, 17 AS expected, actual = 17 AS passed;

// name: N14 Direct parents of top-level Lodash
MATCH (p:Instance)-[:DEPENDS_ON]->(:Instance {snapshot_id: 'snap_b9ed49893a9d', install_path: 'node_modules/lodash'})
WITH count(p) AS actual
RETURN 'Direct parents of top-level Lodash' AS check, actual, 10 AS expected, actual = 10 AS passed;

// name: N15 Cypress pins top-level Lodash
MATCH (:Instance {snapshot_id: 'snap_b9ed49893a9d', install_path: 'node_modules/cypress'})-[e:DEPENDS_ON]->(:Instance {install_path: 'node_modules/lodash'})
WITH e.declared_ranges AS actual
RETURN 'Cypress pins top-level Lodash' AS check, actual, ['4.17.11'] AS expected, actual = ['4.17.11'] AS passed;

// name: N16 Double-declared edge stays one edge
MATCH (:Instance {snapshot_id: 'snap_b9ed49893a9d', install_path: 'node_modules/grunt-if'})-[e:DEPENDS_ON]->(:Instance {install_path: 'node_modules/grunt'})
WITH collect(e.kinds) AS actual
WITH actual, [['dependencies', 'peerDependencies']] AS expected
RETURN 'Double-declared edge stays one edge' AS check, actual, expected, actual = expected AS passed;
