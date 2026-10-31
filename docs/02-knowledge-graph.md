# Knowledge Graph

The graph joins three kinds of knowledge:

- **Inventory:** what is installed, where it is, and what depends on it
- **Knowledge:** what advisories say about package versions
- **Conclusions:** which installed copies match which advisory rules, and why

Each fact can be traced back to a source file and location.

## Graph model

```mermaid
flowchart TD
    APP[Application]
    SNAP[Snapshot]
    INST[Instance]
    PV[PackageVersion]
    PKG[Package]
    ADV[Advisory]
    RANGE[AffectedRange]
    FIND[Finding]
    DOC[SourceDocument]

    APP -->|HAS_SNAPSHOT| SNAP
    SNAP -->|HAS_ROOT| INST
    SNAP -->|CONTAINS| INST
    INST -->|DEPENDS_ON| INST
    INST -->|INSTANCE_OF| PV
    PV -->|VERSION_OF| PKG
    ADV -->|HAS_AFFECTED_RANGE| RANGE
    RANGE -->|APPLIES_TO| PKG
    INST -->|HAS_FINDING| FIND
    FIND -->|OF_ADVISORY| ADV
    FIND -->|MATCHED_RANGE| RANGE
    SNAP -->|DERIVED_FROM| DOC
    ADV -->|DERIVED_FROM| DOC
```

## Why these layers exist

| Layer | Nodes | Scope | Reason |
|---|---|---|---|
| Inventory | `Application`, `Snapshot`, `Instance` | One scan | Installed copies belong to a specific lockfile |
| Catalogue | `Package`, `PackageVersion` | Global | Allows cross-scan questions |
| Knowledge | `Advisory`, `AffectedRange` | Global | One advisory applies to every snapshot |
| Conclusions | `Finding` | One scan | Records a derived match and its rule |
| Provenance | `SourceDocument` | Global | Keeps each source's identity and hash |

## Node definitions

### Application

A project under investigation.

| Property | Type | Example | Notes |
|---|---|---|---|
| `id` | string | `npm:owasp-nodejs-goat` | Unique |
| `name` | string | `owasp-nodejs-goat` | From the lockfile root |
| `ecosystem` | string | `npm` | |

### Snapshot

One immutable lockfile and manifest pair.

| Property | Type | Example | Notes |
|---|---|---|---|
| `id` | string | `snap_b9ed49893a9d` | `snap_` plus the first 12 hex characters of the lockfile SHA-256 |
| `app_version` | string | `1.3.0` | From the lockfile root entry |
| `lockfile_version` | integer | `2` | Versions 2 and 3 accepted by design; only 2 is tested |
| `lock_sha256` | string | `b9ed4989...` | Identity with the application |
| `manifest_sha256` | string | `138377cf...` | |
| `max_path_hops` | integer | `17` | Calculated at ingest |
| `graph_fingerprint` | string | | Hash of sorted snapshot facts |
| `label` | string | `nodegoat-9336e34` | Optional and human-readable |
| `ingested_at` | datetime | | Excluded from the fingerprint |

### Instance

One installed copy at one path. This is the central node.

| Property | Type | Example | Notes |
|---|---|---|---|
| `snapshot_id` | string | `snap_b9ed49893a9d` | Part of the key |
| `install_path` | string | `node_modules/grunt-env/node_modules/lodash` | Part of the key; empty for the root |
| `name` | string | `lodash` | From the final `node_modules/` segment unless the entry has a `name` |
| `version` | string | `4.17.20` | Exact value from the lockfile |
| `is_root` | boolean | `false` | True only for the `""` entry |
| `dev` | boolean | `true` | Missing means false |
| `optional` | boolean | `false` | Missing means false |
| `in_bundle` | boolean | `false` | Missing means false |
| `resolved` | string or null | npm tarball URL | Null for bundled copies |
| `integrity` | string or null | `sha512-...` | Null for bundled copies |
| `license` | string or null | `MIT` | Often absent |
| `deprecated` | string or null | | Context only |
| `source_pointer` | string | `/packages/node_modules~1lodash` | RFC 6901 JSON Pointer |

A package name is not an identity, and neither is a name plus a version. On this data, 1,479 installed copies reduce to 1,091 name and version pairs and 804 names. Identity has to include the path, because the same version can sit in several places with different parents.

### Package

A package name in one ecosystem.

| Property | Type | Example |
|---|---|---|
| `ecosystem` | string | `npm` |
| `name` | string | `lodash` |

The ecosystem is part of the identity: `lodash-rails` is a RubyGems entry and must never match an npm copy. Advisory-only packages get a node even when nothing installed uses them.

### PackageVersion

One version of a package.

| Property | Type | Example |
|---|---|---|
| `ecosystem` | string | `npm` |
| `name` | string | `lodash` |
| `version` | string | `4.17.11` |

This node lets one query answer "which snapshots contain `lodash@4.17.11`?" without scanning every copy.

### Advisory

One published advisory.

| Property | Type | Example |
|---|---|---|
| `id` | string | `GHSA-35jh-r3h4-6jhm` |
| `aliases` | list of strings | `["CVE-2021-23337"]` |
| `summary` | string | `Command Injection in lodash` |
| `details` | string | Stored as untrusted text |
| `severity_label` | string | `HIGH` |
| `cvss_vector` | string | `CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:H` |
| `cwe_ids` | list of strings | `["CWE-77", "CWE-94"]` |
| `published` | datetime | `2021-05-06T16:05:51Z` |
| `modified` | datetime | `2025-08-12T21:44:24Z` |
| `withdrawn` | datetime or null | `null` |
| `schema_version` | string | `1.4.0` |
| `content_sha256` | string | `3060fadb...` |

### AffectedRange

One range from one `affected[]` entry. This is a node, not a relationship property, so a `Finding` can point to the exact rule it matched.

| Property | Type | Example | Notes |
|---|---|---|---|
| `id` | string | `GHSA-35jh-r3h4-6jhm#0.0` | Advisory, `affected` index, and range index |
| `advisory_id` | string | `GHSA-35jh-r3h4-6jhm` | |
| `ecosystem` | string | `npm` | |
| `package_name` | string | `lodash` | |
| `range_type` | string | `ECOSYSTEM` | |
| `events_json` | string | `[{"introduced":"0"},{"fixed":"4.17.21"}]` | Original order kept |
| `rule_text` | string | `>=0 <4.17.21` | Readable form for display |
| `source_pointer` | string | `/affected/0/ranges/0/events` | |

### Finding

A derived, deterministic statement that one instance's version falls inside one advisory range.

| Property | Type | Example | Notes |
|---|---|---|---|
| `id` | string | `fnd_...` | Hash of snapshot, path, advisory, and range |
| `snapshot_id` | string | | |
| `install_path` | string | | |
| `version` | string | `4.17.20` | Version evaluated |
| `advisory_id` | string | | |
| `range_id` | string | | |
| `rule_text` | string | `>=4.0.0 <4.17.21` | |
| `status` | string | `active` | `active` or `withdrawn` |
| `matcher_version` | string | `1` | Recalculate when matching logic changes |
| `matched_at` | datetime | | Excluded from the fingerprint |

A `Finding` means "version in affected range". It does not mean vulnerable code is reachable or that the application can be exploited.

### SourceDocument

One exact input file.

| Property | Type | Example |
|---|---|---|
| `sha256` | string | `b9ed4989...` |
| `kind` | string | `lockfile`, `manifest`, or `advisory` |
| `stored_path` | string | `inputs/package-lock.json` |
| `source_url` | string | Fixed raw GitHub URL |
| `bytes` | integer | `888024` |
| `fetched_at` | datetime or null | |

## Relationship definitions

| Relationship | From | To | Cardinality | Properties | Meaning |
|---|---|---|---|---|---|
| `HAS_SNAPSHOT` | `Application` | `Snapshot` | 1 to many | | This scan belongs to this application |
| `HAS_ROOT` | `Snapshot` | `Instance` | 1 to 1 | | Traversal starts here |
| `CONTAINS` | `Snapshot` | `Instance` | 1 to many | | This copy is in this scan |
| `DEPENDS_ON` | `Instance` | `Instance` | Many to many | See below | This copy resolves that dependency to that copy |
| `INSTANCE_OF` | `Instance` | `PackageVersion` | Many to 1 | | This copy is that exact version |
| `VERSION_OF` | `PackageVersion` | `Package` | Many to 1 | | This version belongs to that package |
| `HAS_AFFECTED_RANGE` | `Advisory` | `AffectedRange` | 1 to many | | The advisory declares this rule |
| `APPLIES_TO` | `AffectedRange` | `Package` | Many to 1 | | The rule targets this package |
| `HAS_FINDING` | `Instance` | `Finding` | 1 to many | | This copy has this finding |
| `OF_ADVISORY` | `Finding` | `Advisory` | Many to 1 | | The finding comes from this advisory |
| `MATCHED_RANGE` | `Finding` | `AffectedRange` | Many to 1 | | The finding matched this exact rule |
| `DERIVED_FROM` | `Snapshot` or `Advisory` | `SourceDocument` | 1 to many | | These facts came from this file |

The root is not linked to `PackageVersion`, because the application is not an installed package copy.

### `DEPENDS_ON` in detail

This is the traversal relationship and carries the most evidence.

| Property | Type | Example | Notes |
|---|---|---|---|
| `kinds` | list of strings | `["dependencies", "peerDependencies"]` | Every section that declared this edge |
| `declared_ranges` | list of strings | `["^1.0.1", "^1.0.1"]` | Same order as `kinds` |
| `source_pointers` | list of strings | `["/packages/node_modules~1grunt-if/dependencies/grunt", "..."]` | Same order as `kinds` |

There is **one relationship per parent and child pair**. Parallel lists hold the details, since Neo4j properties cannot hold maps.

This rule matters in practice. `grunt-if` declares `grunt` as both a dependency and a peer dependency. Counting those as two edges made some paths appear twice: raw counting gave 2,296 edges and 56 target paths, and the correct figures are 2,295 and 53.

| `kinds` value | Edges (Measured) |
|---|---|
| `dependencies` | 2,245 |
| `optionalDependencies` | 23 |
| `devDependencies` | 20 |
| `peerDependencies` | 6 |
| `dependencies` and `peerDependencies` | 1 |
| **Total** | **2,295** |

`devDependencies` is read only from the root entry, because dev dependencies of installed packages are not installed.

### How an edge is resolved

An edge is not read directly from the lockfile. The `packages` section lists a parent's declarations and every installed path, and the child comes from Node's nearest-ancestor lookup.

To resolve dependency `D` from installed path `X`:

1. Check `X/node_modules/D`.
2. Remove the last `node_modules/...` segment from `X` and check again.
3. Repeat until reaching the top-level `node_modules/D`.
4. If nothing is found, record an unresolved dependency.

Example, from `node_modules/grunt-contrib-jshint/node_modules/jshint` looking for `lodash`:

```text
1. node_modules/grunt-contrib-jshint/node_modules/jshint/node_modules/lodash    not found
2. node_modules/grunt-contrib-jshint/node_modules/lodash                        found
```

This explains why the top-level Lodash override affects only some consumers. A package with a nearer copy never reaches `node_modules/lodash`.

**Measured:** All edges resolved, and all 1,480 entries are reachable from the root. `npm ls --package-lock-only` reported the same 21 target edges per version as this resolver.

### Cycles

The graph is not a tree. Dependency cycles exist: a cycle-guarded walk hit a repeated node 86 times. Paths must therefore repeat no node. The longest such path is 17 hops.

## Example subgraph

The `grunt-env` Lodash copy, at version `4.17.20`:

```mermaid
flowchart LR
    S[Snapshot snap_b9ed49893a9d]
    R["Instance: root<br/>owasp-nodejs-goat 1.3.0"]
    G["Instance: node_modules/grunt-env<br/>1.0.1, dev"]
    L["Instance: .../grunt-env/node_modules/lodash<br/>4.17.20, dev"]
    PV[PackageVersion lodash 4.17.20]
    P[Package npm lodash]
    F1["Finding: from 0, fixed 4.17.21"]
    F2["Finding: from 4.0.0, fixed 4.17.21"]
    A1[Advisory GHSA-35jh-r3h4-6jhm]
    A2[Advisory GHSA-29mw-wpgm-hmr9]

    S -->|HAS_ROOT| R
    R -->|DEPENDS_ON dev| G
    G -->|DEPENDS_ON ^4.17.14| L
    L -->|INSTANCE_OF| PV
    PV -->|VERSION_OF| P
    L -->|HAS_FINDING| F1
    L -->|HAS_FINDING| F2
    F1 -->|OF_ADVISORY| A1
    F2 -->|OF_ADVISORY| A2
```

The `GHSA-p6mc-m468-83gw` advisory does not match here, because it was fixed in `4.17.19`.

## Constraints and indexes

```cypher
CREATE CONSTRAINT application_id IF NOT EXISTS
FOR (n:Application) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT snapshot_id IF NOT EXISTS
FOR (n:Snapshot) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT instance_key IF NOT EXISTS
FOR (n:Instance) REQUIRE (n.snapshot_id, n.install_path) IS UNIQUE;

CREATE CONSTRAINT package_key IF NOT EXISTS
FOR (n:Package) REQUIRE (n.ecosystem, n.name) IS UNIQUE;

CREATE CONSTRAINT package_version_key IF NOT EXISTS
FOR (n:PackageVersion) REQUIRE (n.ecosystem, n.name, n.version) IS UNIQUE;

CREATE CONSTRAINT advisory_id IF NOT EXISTS
FOR (n:Advisory) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT affected_range_id IF NOT EXISTS
FOR (n:AffectedRange) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT finding_id IF NOT EXISTS
FOR (n:Finding) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT source_document_sha IF NOT EXISTS
FOR (n:SourceDocument) REQUIRE n.sha256 IS UNIQUE;

CREATE INDEX instance_name IF NOT EXISTS
FOR (n:Instance) ON (n.snapshot_id, n.name);

CREATE INDEX finding_scope IF NOT EXISTS
FOR (n:Finding) ON (n.snapshot_id, n.advisory_id);

CREATE INDEX affected_range_package IF NOT EXISTS
FOR (n:AffectedRange) ON (n.ecosystem, n.package_name);
```

**Measured:** The composite `Instance` uniqueness constraint and composite name index worked on Community. Others are the same pattern but have not been run.

## Expected contents for NodeGoat

These are the reference counts for the fixed inputs.

| Node | Count | Derivation |
|---|---|---|
| `Application` | 1 | |
| `Snapshot` | 1 | |
| `Instance` | 1,480 | 1,479 packages plus the root |
| `Package` | 815 | 804 installed names plus 11 advisory-only names |
| `PackageVersion` | 1,091 | Distinct installed name and version pairs |
| `Advisory` | 5 | |
| `AffectedRange` | 20 | 17 npm, 3 RubyGems |
| `Finding` | 12 | |
| `SourceDocument` | 7 | |

| Relationship | Count |
|---|---|
| `HAS_SNAPSHOT` | 1 |
| `HAS_ROOT` | 1 |
| `CONTAINS` | 1,480 |
| `DEPENDS_ON` | 2,295 |
| `INSTANCE_OF` | 1,479 |
| `VERSION_OF` | 1,091 |
| `HAS_AFFECTED_RANGE` | 20 |
| `APPLIES_TO` | 20 |
| `HAS_FINDING` | 12 |
| `OF_ADVISORY` | 12 |
| `MATCHED_RANGE` | 12 |
| `DERIVED_FROM` | 7 |

`DERIVED_FROM` is 2 for the snapshot's lockfile and manifest, plus 1 for each of the 5 advisories.

Other inventory facts:

| Fact | Value |
|---|---|
| Dev-only entries | 1,016 |
| Non-dev entries excluding the root | 463 |
| Entries marked `optional` | 116 |
| Bundled entries | 515 |
| Bundled entries that are also dev-only | 449 |
| Entries missing `resolved` and `integrity` | 515, exactly the bundled entries |
| Direct root dependencies | 16 production, 20 dev |
| Deepest install path | 7 nested `node_modules` levels |

### Target package instances

| Install path | Version | Dev only | Direct parents | Distinct paths | Findings |
|---|---|---|---|---|---|
| `node_modules/lodash` | 4.17.11 | Yes | 10 | 34 | 3 |
| `node_modules/nyc/node_modules/lodash` | 4.13.1 | Yes | 4 | 12 | 3 |
| `node_modules/grunt-env/node_modules/lodash` | 4.17.20 | Yes | 1 | 1 | 2 |
| `node_modules/zaproxy/node_modules/lodash` | 2.4.2 | Yes | 1 | 1 | 1 |
| `node_modules/jshint/node_modules/lodash` | 4.17.21 | Yes | 1 | 1 | 0 |
| `node_modules/grunt-contrib-jshint/node_modules/lodash` | 4.17.21 | Yes | 1 | 1 | 0 |
| `node_modules/underscore` | 1.9.1 | **No** | 1 | 1 | 1 |
| `node_modules/retire/node_modules/underscore` | 1.8.3 | Yes | 1 | 1 | 1 |
| `node_modules/marked` | 0.3.5 | **No** | 1 | 1 | 1 |

| Summary | Base | With override |
|---|---|---|
| Findings | 12 | 9 |
| Affected copies | 7 | 6 |
| Paths to all 9 target copies | 53 | 53 |
| Paths to affected copies | 51 | 17 |

### Advisory rules for installed packages

| Advisory | Alias | Package | Introduced | Ends | Label |
|---|---|---|---|---|---|
| `GHSA-35jh-r3h4-6jhm` | CVE-2021-23337 | `lodash` | 0 | Fixed 4.17.21 | HIGH |
| `GHSA-29mw-wpgm-hmr9` | CVE-2020-28500 | `lodash` | 4.0.0 | Fixed 4.17.21 | MODERATE |
| `GHSA-p6mc-m468-83gw` | CVE-2020-8203 | `lodash` | 3.7.0 | Fixed 4.17.19 | HIGH |
| `GHSA-cf4h-3jhx-xvhq` | CVE-2021-23358 | `underscore` | 1.3.2 | Fixed 1.12.1 | CRITICAL |
| `GHSA-vfvf-mqq8-rwqc` | CVE-2016-10531 | `marked` | 0 | Fixed 0.3.6 | MODERATE |

## Provenance model

Facts are traceable at two levels:

- **File level:** `DERIVED_FROM` links to a `SourceDocument` with its SHA-256.
- **Value level:** `source_pointer` gives an RFC 6901 pointer into that file.

Pointer examples:

| Fact | Pointer |
|---|---|
| Lodash version at the top level | `/packages/node_modules~1lodash/version` |
| Root declares Marked | `/packages//dependencies/marked` |
| `grunt-env` declares Lodash | `/packages/node_modules~1grunt-env/dependencies/lodash` |
| Advisory rule | `/affected/0/ranges/0/events` |

In a JSON Pointer, `/` inside a key becomes `~1`, and `~` becomes `~0`. The root entry's key is an empty string, which produces the double slash in `/packages//dependencies/marked`.

The legacy top-level `dependencies` section is not ingested. Its 1,479 entries match the `packages` keys. One version string differs, on `grunt-if`, which is a URL-based package and not a target.

## CRUD lifecycle

All writes go through the ingestion layer in one transaction. The agent has no write access.

| Operation | Trigger | Behavior |
|---|---|---|
| Create snapshot | `ingest lockfile` | Validate, build nodes and edges, match against all advisories, fingerprint |
| Create advisory | `ingest advisory` | Upsert advisory and ranges, then match installed copies of the named packages |
| Read | Retrieval tools | Read-only transactions |
| Update snapshot | Not allowed | Snapshots are immutable; ingest a new lockfile instead |
| Update advisory | Re-ingest a changed file | Replace ranges, then recalculate affected findings |
| Withdraw advisory | Advisory has `withdrawn` set | Mark its findings `withdrawn` and keep them for history |
| Delete snapshot | `snapshot delete` | Remove its instances, edges, and findings; shared nodes stay |
| Delete advisory | `advisory delete` | Remove the advisory, ranges, and findings |
| Cleanup | `gc` | Remove unreferenced `PackageVersion`, `Package`, and `SourceDocument` nodes |

Rules that protect the data:

- **Idempotent:** Ingesting a known hash changes nothing and reports `unchanged`.
- **Atomic:** A failure leaves the graph as it was.
- **Rejected inputs:** Lockfiles without a `packages` section, including version 1, are refused rather than partly loaded.
- **Older advisory:** A file with an earlier `modified` date is refused unless forced.
- **Incremental matching:** New advisories are matched only against `Instance` nodes of their named packages.
- **Unparseable versions:** They are reported as warnings, never silently treated as unaffected.

```mermaid
flowchart TD
    A[Advisory file] --> B{Known content hash?}
    B -->|Yes| C[Report unchanged]
    B -->|No| D{Newer modified date?}
    D -->|No| E[Refuse unless forced]
    D -->|Yes| F[Replace ranges]
    F --> G[Find instances of named packages]
    G --> H[Evaluate versions]
    H --> I[Replace findings for this advisory]
    I --> J[Update snapshot fingerprints]
    J --> K[Commit]
```

## Useful exploration queries

Run these in Neo4j Browser. Replace the snapshot ID as needed.

Show every finding:

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding)-[:OF_ADVISORY]->(a:Advisory)
RETURN i.install_path, i.version, a.id, a.severity_label, f.rule_text, i.dev
ORDER BY i.dev, i.install_path, a.id;
```

Show direct parents of the top-level Lodash:

```cypher
MATCH (p:Instance)-[d:DEPENDS_ON]->(c:Instance {snapshot_id: $snapshot, install_path: 'node_modules/lodash'})
RETURN p.install_path, p.version, d.kinds, d.declared_ranges;
```

Find every snapshot containing a version:

```cypher
MATCH (:PackageVersion {ecosystem: 'npm', name: 'lodash', version: '4.17.11'})<-[:INSTANCE_OF]-(i:Instance)
RETURN i.snapshot_id, i.install_path;
```

List advisories naming a package that nothing installed uses:

```cypher
MATCH (a:Advisory)-[:HAS_AFFECTED_RANGE]->(:AffectedRange)-[:APPLIES_TO]->(p:Package)
WHERE NOT EXISTS { (:PackageVersion)-[:VERSION_OF]->(p) }
RETURN a.id, p.ecosystem, p.name;
```

## Limits of the model

- The lockfile records intended installation, not what is on a deployed machine.
- The graph has no source-code or function-call nodes, so it cannot show that vulnerable code is called.
- It holds only ingested advisories. No finding does not mean no vulnerability.
- Bundled copies have no `resolved` or `integrity` value, so the evidence for them is weaker.
- `dev` shows the lockfile's classification. Whether dev tools run in a real deployment is outside these records.
- Severity labels and CVSS vectors describe the advisory in general, not this application.
