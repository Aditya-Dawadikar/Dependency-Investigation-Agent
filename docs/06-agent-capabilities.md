# Agent Capabilities

This document lists what the agent can answer from the current knowledge graph, and maps each question to the query that should run underneath.

> **Status:** The tools exist in `src/depgraph/tools/investigation.py`, and the queries in `src/depgraph/graph/repository.py`. Those queries add some evidence fields to the ones shown here. The agent is built, and its rule plans cover the assessment scenarios. Other questions go to the LLM planner, so they need a model with tool support. The listed results were measured on the NodeGoat graph on 2026-10-31.
>
> **Scoped filters.** C2, C7, C8, and C12 also take optional `packages` and `install_paths` lists, so the `plan_execute` and `react` agents read only the copies a question names. A null list keeps the unfiltered query shown here. Each of the four has a matching `COUNT` query that the approval gate runs first. See [scoped tool filters](03-retrieval-architecture.md) and [plan-and-execute against ReAct](10-plan-execute-vs-react.md).

## How to read this document

The agent does not write Cypher. For each capability:

1. The router or LLM selects a tool.
2. The tool fills `$parameters` in a fixed query.
3. Python turns the rows into a result with evidence.
4. Code renders the facts, and the LLM explains them.

`$snapshot` always comes from the agent's state. On the current graph it is `snap_b9ed49893a9d`.

## Capability summary

| ID | Capability | Example question | Tool | Saved query |
|---|---|---|---|---|
| C1 | Inventory | "Which copies of Lodash do we have?" | `list_instances` | E07 |
| C2 | Findings | "Which installed copies are affected?" | `find_findings` | E05 |
| C3 | Why a copy matched | "Why is Marked flagged?" | `find_findings` | E13 |
| C4 | Trace a copy | "How does Lodash 4.13.1 get in?" | `get_dependency_paths` | E08 |
| C5 | Direct parents | "What depends on top-level Lodash?" | `get_direct_parents` | E10 |
| C6 | Direct dependencies | "What does `grunt-env` pull in?" | `get_direct_dependencies` | E11 |
| C7 | Production exposure | "What affects prod?" | `get_production_exposure` | E06 |
| C8 | Review order | "What should we look at first?" | `get_review_order` | None |
| C9 | Advisory impact | "Does this advisory affect us?" | `get_advisory` | E14 |
| C10 | Version change simulation | "What if top-level Lodash were 4.17.21?" | `simulate_override` | None |
| C11 | Constraint conflicts | "Would that break any declared range?" | `simulate_override` | E10 |
| C12 | Evidence quality | "Which findings have weaker provenance?" | `get_evidence_quality` | E19 |
| C13 | Coverage and limits | "What do these results not establish?" | `get_coverage_limits` | None |
| C14 | Cross-scan search | "Which scans contain this version?" | `find_version_across_snapshots` | E16 |

`get_direct_dependencies` and `find_version_across_snapshots` are additions to the tool catalogue in the [retrieval document](03-retrieval-architecture.md#tool-catalogue).

## The brief's three questions

| Brief question | Capabilities, in order |
|---|---|
| Q1: Which copies are affected, and how do they enter? | C2, then C4 and C5 for each affected copy |
| Q2: What changes if top-level Lodash becomes 4.17.21? | C10, then C11 |
| Q3: What is established, and what is uncertain? | C2, C7, C12, C13 |

## C1: Inventory

**Questions:** "Which copies of Lodash do we have?" "Is `express` installed?" "What versions of Underscore are present?"

**Route:** `investigate_findings`, or `trace_instance` when one package is named.

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "names": ["lodash"]}
```

**Query:**

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})
WHERE i.name IN $names AND NOT i.is_root
OPTIONAL MATCH (parent:Instance)-[:DEPENDS_ON]->(i)
WITH i, count(DISTINCT parent) AS direct_parents
OPTIONAL MATCH (i)-[:HAS_FINDING]->(f:Finding {status: 'active'})
RETURN i.name AS package, i.version AS version, i.install_path AS install_path,
       i.dev AS dev_only, i.in_bundle AS bundled, i.source_pointer AS evidence,
       direct_parents, count(f) AS findings
ORDER BY package, install_path;
```

**Result on NodeGoat:** 6 rows, covering versions 2.4.2, 4.13.1, 4.17.11, 4.17.20, and 4.17.21 (2 copies).

**The answer must:** report copies, not just versions, and say that an empty result means "not in this lockfile".

## C2: Findings

**Questions:** "Which installed copies are affected?" "What matched these advisories?" "Show affected Underscore copies."

**Route:** `investigate_findings`

**Parameters:** `package`, `advisory`, `install_path`, `packages`, and `install_paths` are optional filters.

```json
{"snapshot": "snap_b9ed49893a9d", "package": null, "advisory": null, "packages": ["lodash"], "install_paths": null}
```

**Query:** simplified. The repository also returns each finding's source document and matched range.

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding {status: 'active'})
MATCH (f)-[:OF_ADVISORY]->(a:Advisory)
WHERE ($package IS NULL OR i.name = $package)
  AND ($packages IS NULL OR i.name IN $packages)
  AND ($advisory IS NULL OR a.id = $advisory OR $advisory IN a.aliases)
  AND ($install_path IS NULL OR i.install_path = $install_path)
  AND ($install_paths IS NULL OR i.install_path IN $install_paths)
RETURN i.name AS package, i.version AS version, i.install_path AS install_path,
       i.dev AS dev_only, a.id AS advisory, a.aliases AS aliases,
       a.severity_label AS severity, f.rule_text AS matched_rule
ORDER BY package, install_path, advisory;
```

**Result on NodeGoat:** 12 rows on 7 copies.

**The answer must:** say that a finding means the version falls in a published range, and also name the 2 Lodash `4.17.21` copies that had no finding. Those come from C1.

## C3: Why a copy matched

**Questions:** "Why is Marked flagged?" "What rule matched `node_modules/lodash`?" "Show the evidence for this finding."

**Route:** `trace_instance`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "install_path": "node_modules/marked"}
```

**Query:**

```cypher
MATCH (s:Snapshot {id: $snapshot})-[:DERIVED_FROM]->(lock:SourceDocument {kind: 'lockfile'})
MATCH (i:Instance {snapshot_id: $snapshot, install_path: $install_path})-[:HAS_FINDING]->(f:Finding)
MATCH (f)-[:MATCHED_RANGE]->(r:AffectedRange)
MATCH (f)-[:OF_ADVISORY]->(a:Advisory)-[:DERIVED_FROM]->(doc:SourceDocument)
RETURN i.version AS installed_version, lock.stored_path AS lockfile,
       i.source_pointer AS version_pointer, a.id AS advisory, r.rule_text AS rule,
       r.events_json AS events, doc.stored_path AS advisory_file, r.source_pointer AS rule_pointer
ORDER BY advisory;
```

**Result on NodeGoat:** 1 row. Version `0.3.5` matched `>=0 <0.3.6` in `GHSA-vfvf-mqq8-rwqc`.

**The answer must:** cite both sides of the match: the lockfile location and the advisory rule location.

## C4: Trace a copy

**Questions:** "How does Lodash 4.13.1 get in?" "Show the dependency path to `node_modules/zaproxy/node_modules/lodash`."

**Route:** `trace_instance`

If the question gives only a package name and several copies exist, the agent runs C1 first, then asks which copy is meant or traces each one.

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "install_path": "node_modules/nyc/node_modules/lodash"}
```

**Query:**

```cypher
MATCH p = (:Instance {snapshot_id: $snapshot, is_root: true})-[:DEPENDS_ON*1..20]->
          (:Instance {snapshot_id: $snapshot, install_path: $install_path})
WHERE all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
RETURN length(p) AS hops,
       [n IN nodes(p) | n.name + '@' + n.version] AS path,
       [e IN relationships(p) | {kinds: e.kinds, declared: e.declared_ranges}] AS edges,
       [e IN relationships(p) | e.source_pointers] AS evidence
ORDER BY hops, path;
```

**Result on NodeGoat:** 12 rows, from 8 to 10 hops. Each starts with `owasp-nodejs-goat@1.3.0 > grunt-if`.

**The answer must:** state how many paths exist and how many are shown. Evidence uses the edge pointers.

## C5: Direct parents

**Questions:** "What depends on top-level Lodash?" "Which packages use this copy directly?"

**Route:** `trace_instance`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "install_path": "node_modules/lodash"}
```

**Query:**

```cypher
MATCH (parent:Instance {snapshot_id: $snapshot})-[e:DEPENDS_ON]->
      (:Instance {snapshot_id: $snapshot, install_path: $install_path})
RETURN parent.name AS parent, parent.version AS version, parent.install_path AS install_path,
       parent.is_root AS is_root, parent.dev AS dev_only, e.kinds AS kinds,
       e.declared_ranges AS declared_ranges, e.source_pointers AS evidence
ORDER BY install_path;
```

**Result on NodeGoat:** 10 rows.

**The answer must:** make clear that packages with a nearer copy of Lodash do not use this one.

## C6: Direct dependencies

**Questions:** "What does `grunt-env` pull in?" "Which version did this package resolve?"

**Route:** `trace_instance`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "install_path": "node_modules/grunt-env"}
```

**Query:**

```cypher
MATCH (:Instance {snapshot_id: $snapshot, install_path: $install_path})-[e:DEPENDS_ON]->(child:Instance)
RETURN child.name AS dependency, child.version AS resolved_version,
       child.install_path AS install_path, e.kinds AS kinds,
       e.declared_ranges AS declared_ranges, e.source_pointers AS evidence
ORDER BY dependency, install_path;
```

**Result on NodeGoat:** 2 rows, including Lodash `4.17.20` resolved from `^4.17.14`.

**The answer must:** show the declared range next to the resolved version, since they are different facts.

## C7: Production exposure

**Questions:** "What affects prod?" "How do these vulnerabilities impact production?" "Is any affected copy dev-only?"

**Route:** `production_impact`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d"}
```

**Query:**

```cypher
MATCH (root:Instance {snapshot_id: $snapshot, is_root: true})
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding {status: 'active'})-[:OF_ADVISORY]->(a:Advisory)
WITH root, i, collect(a.id + ' (' + a.severity_label + ')') AS advisories
OPTIONAL MATCH route = shortestPath((root)-[:DEPENDS_ON*]->(i))
WHERE all(e IN relationships(route)
          WHERE any(k IN e.kinds WHERE k IN ['dependencies', 'optionalDependencies']))
RETURN CASE WHEN route IS NULL THEN 'dev_only' ELSE 'production_path' END AS exposure,
       i.name AS package, i.version AS version, i.install_path AS install_path,
       i.dev AS lockfile_dev_flag, advisories,
       [n IN nodes(route) | n.name + '@' + n.version] AS example_route
ORDER BY exposure DESC, package, install_path;
```

**Result on NodeGoat:** 7 rows.

| Exposure | Copies |
|---|---|
| `production_path` | `marked@0.3.5`, `underscore@1.9.1` |
| `dev_only` | Lodash at 2.4.2, 4.13.1, 4.17.11, and 4.17.20; `underscore@1.8.3` |

`exposure` comes from graph traversal, and `lockfile_dev_flag` from the lockfile. If they ever disagree, the tool raises a warning.

**The answer must:** say that a production route is a record of a dependency. It does not show that vulnerable code runs. It must also not call dev-only copies harmless. Run C13 alongside this capability.

## C8: Review order

**Questions:** "What should we look at first?" "Which findings matter most?"

**Route:** `production_impact`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d"}
```

**Query:**

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding {status: 'active'})-[:OF_ADVISORY]->(a:Advisory)
WITH i, a,
     CASE a.severity_label WHEN 'CRITICAL' THEN 4 WHEN 'HIGH' THEN 3 WHEN 'MODERATE' THEN 2 WHEN 'LOW' THEN 1 ELSE 0 END AS severity_rank
RETURN CASE WHEN i.dev THEN 2 ELSE 1 END AS tier,
       i.name AS package, i.version AS version, i.install_path AS install_path,
       a.id AS advisory, a.severity_label AS severity, a.cvss_vector AS cvss_vector
ORDER BY tier, severity_rank DESC, package, install_path, advisory;
```

**Result on NodeGoat:** 12 rows. The first two are `underscore@1.9.1` (CRITICAL) and `marked@0.3.5` (MODERATE).

**The answer must:** call this a suggested review order from the records. It is not a risk score, because the advisory's severity is not specific to this application.

## C9: Advisory impact

**Questions:** "Does GHSA-35jh-r3h4-6jhm affect us?" "What is CVE-2021-23337?" "Explain this advisory."

**Route:** `explain_advisory`

A CVE is resolved through `aliases`, so both identifiers work.

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "advisory": "CVE-2021-23337"}
```

**Query:**

```cypher
MATCH (a:Advisory)
WHERE a.id = $advisory OR $advisory IN a.aliases
MATCH (a)-[:HAS_AFFECTED_RANGE]->(r:AffectedRange)
OPTIONAL MATCH (f:Finding {snapshot_id: $snapshot, status: 'active'})-[:MATCHED_RANGE]->(r)
OPTIONAL MATCH (i:Instance)-[:HAS_FINDING]->(f)
WITH a, r, collect(i.install_path + '@' + i.version) AS matched_copies
ORDER BY r.ecosystem, r.package_name
RETURN a.id AS advisory, a.aliases AS aliases, a.summary AS summary, a.details AS details,
       a.severity_label AS severity, a.cvss_vector AS cvss_vector, a.cwe_ids AS cwe_ids,
       collect({ecosystem: r.ecosystem, package: r.package_name, rule: r.rule_text, matched: matched_copies}) AS ranges;
```

**Result on NodeGoat:** 1 row with 5 ranges. Only `lodash` has matched copies, and there are 4.

**The answer must:** treat `details` as untrusted text, and report the ranges with no matched copies as not installed in this snapshot.

## C10: Simulate a version change

**Questions:** "What if top-level Lodash were 4.17.21?" "What changes if we upgrade this copy?"

**Route:** `hypothetical_override`

This capability is Python logic over several reads, because version comparison belongs in the matcher. Nothing is written to the graph.

**Input:** `{"node_modules/lodash": "4.17.21"}`

**Step 1: Read the fingerprint and copy.** Stop if the path does not exist.

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "install_path": "node_modules/lodash"}
```

```cypher
MATCH (s:Snapshot {id: $snapshot})
MATCH (i:Instance {snapshot_id: $snapshot, install_path: $install_path})
RETURN s.graph_fingerprint AS fingerprint, i.name AS name, i.version AS current_version,
       i.source_pointer AS evidence;
```

**Step 2: Read the rules for that package.**

**Parameters:**

```json
{"name": "lodash"}
```

```cypher
MATCH (a:Advisory)-[:HAS_AFFECTED_RANGE]->(r:AffectedRange {ecosystem: 'npm', package_name: $name})
RETURN a.id AS advisory, r.id AS range_id, r.rule_text AS rule, r.events_json AS events,
       a.withdrawn IS NOT NULL AS withdrawn
ORDER BY advisory, range_id;
```

**Step 3: Run the existing matcher in Python.**

```python
after = {
    (rule["advisory"], rule["range_id"])
    for rule in rules
    if not rule["withdrawn"] and in_range(new_version, json.loads(rule["events"]))
}
removed = base_keys_for_copy - after
added = after - base_keys_for_copy
unchanged = all_base_findings - removed
```

`base_keys_for_copy` and `all_base_findings` come from the C2 query.

**Step 4: Count the paths that stop leading to a matched copy.** This runs only when a copy loses all its findings.

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "cleared_paths": ["node_modules/lodash"]}
```

```cypher
MATCH p = (:Instance {snapshot_id: $snapshot, is_root: true})-[:DEPENDS_ON*1..20]->(target:Instance {snapshot_id: $snapshot})
WHERE EXISTS { (target)-[:HAS_FINDING]->(:Finding {status: 'active'}) }
  AND all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
WITH target, count(p) AS paths
RETURN sum(paths) AS base_affected_paths,
       sum(CASE WHEN target.install_path IN $cleared_paths THEN 0 ELSE paths END) AS remaining_affected_paths;
```

**Step 5: Run the C11 check, then read the fingerprint again.** The fingerprint must be unchanged.

**Result on NodeGoat:**

| Measure | Before | After |
|---|---|---|
| Findings | 12 | 9 |
| Affected copies | 7 | 6 |
| Paths to affected copies | 51 | 17 |

3 findings are removed, none are added, and 9 are unchanged. Lodash `4.17.20`, `4.13.1`, and `2.4.2` keep their findings.

**The answer must:** call this hypothetical, list what remains, say that edges and nested copies were not changed, and state that it did not model a package manager.

## C11: Constraint conflicts

**Questions:** "Would that upgrade break a declared range?" "Who requires this exact version?"

**Route:** `hypothetical_override`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d", "install_path": "node_modules/lodash"}
```

**Query:**

```cypher
MATCH (parent:Instance {snapshot_id: $snapshot})-[e:DEPENDS_ON]->
      (:Instance {snapshot_id: $snapshot, install_path: $install_path})
UNWIND range(0, size(e.kinds) - 1) AS index
RETURN parent.install_path AS parent, e.kinds[index] AS kind,
       e.declared_ranges[index] AS declared_range, e.source_pointers[index] AS evidence
ORDER BY parent, kind;
```

**Python check:**

```python
conflicts = [row for row in rows if not nodesemver.satisfies(new_version, row["declared_range"], loose=True)]
```

**Result on NodeGoat:** 10 rows and 1 conflict for `4.17.21`: `cypress` declares exactly `4.17.11`.

**The answer must:** present this as a warning. It should not predict what an installer would do.

## C12: Evidence quality

**Questions:** "Which findings have weaker provenance?" "How sure are we about this copy's origin?"

**Route:** `assurance_limits`

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d"}
```

**Query:**

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding {status: 'active'})
WITH i, count(f) AS findings
RETURN i.name AS package, i.version AS version, i.install_path AS install_path, findings,
       i.in_bundle AS bundled, i.resolved IS NOT NULL AS has_resolved_url,
       i.integrity IS NOT NULL AS has_integrity
ORDER BY has_integrity, package, install_path;
```

**Result on NodeGoat:** 7 rows. `node_modules/nyc/node_modules/lodash` is the only one with no `resolved` or `integrity` value, because it is bundled.

**The answer must:** say that the version still comes from the lockfile. What is missing is independent package origin information.

## C13: Coverage and limits

**Questions:** "What do these results establish?" "What remains uncertain?" "Are we secure?"

**Route:** `assurance_limits`

"Are we secure?" routes here. The agent answers with what the data shows and does not give a yes or no.

**Parameters:**

```json
{"snapshot": "snap_b9ed49893a9d"}
```

**Query:**

```cypher
MATCH (s:Snapshot {id: $snapshot})
OPTIONAL MATCH (i:Instance {snapshot_id: $snapshot, is_root: false})
WITH s, count(i) AS installed_copies,
     sum(CASE WHEN i.dev THEN 1 ELSE 0 END) AS dev_only_copies,
     sum(CASE WHEN i.in_bundle THEN 1 ELSE 0 END) AS bundled_copies
OPTIONAL MATCH (a:Advisory)
WITH s, installed_copies, dev_only_copies, bundled_copies, count(a) AS advisories_checked
OPTIONAL MATCH (:Instance {snapshot_id: $snapshot, is_root: false})-[:INSTANCE_OF]->(:PackageVersion)-[:VERSION_OF]->(p:Package)
WITH s, installed_copies, dev_only_copies, bundled_copies, advisories_checked, count(DISTINCT p) AS installed_packages
OPTIONAL MATCH (:Advisory)-[:HAS_AFFECTED_RANGE]->(:AffectedRange)-[:APPLIES_TO]->(covered:Package)
WITH s, installed_copies, dev_only_copies, bundled_copies, advisories_checked, installed_packages,
     collect(DISTINCT covered) AS covered_packages
RETURN s.id AS snapshot, installed_copies, dev_only_copies, bundled_copies, advisories_checked,
       installed_packages,
       size([p IN covered_packages WHERE EXISTS { (:PackageVersion)-[:VERSION_OF]->(p) }]) AS packages_with_advisory_coverage;
```

**Result on NodeGoat:** 1 row: 1,479 installed copies, 1,016 dev-only copies, 515 bundled copies, 5 advisories checked, 804 installed packages, and 3 packages named by those advisories.

The fixed list of what cannot be established is in the [retrieval document](03-retrieval-architecture.md#coverage-limits-returned-by-get_coverage_limits). The tool returns those limits with these numbers.

**The answer must:** make the coverage plain. Only 3 of 804 installed packages were checked against an advisory, so "no finding" means very little for the other 801.

## C14: Cross-scan search

**Questions:** "Which scans contain `lodash@4.17.11`?" "Where else do we use this version?"

**Route:** `free_form`

**Parameters:**

```json
{"name": "lodash", "version": "4.17.11"}
```

**Query:**

```cypher
MATCH (:PackageVersion {ecosystem: 'npm', name: $name, version: $version})<-[:INSTANCE_OF]-(i:Instance)
MATCH (s:Snapshot {id: i.snapshot_id})<-[:HAS_SNAPSHOT]-(app:Application)
RETURN app.name AS application, s.id AS snapshot, s.label AS label,
       i.install_path AS install_path, i.dev AS dev_only
ORDER BY application, snapshot, install_path;
```

**Result on NodeGoat:** 1 row. It becomes useful once more than one lockfile is loaded, which has not been tested yet.

## Combined example

**Question:** "How do these vulnerabilities impact our production app?"

| Step | Capability | Why |
|---|---|---|
| 1 | C7 | Separate production routes from dev-only copies |
| 2 | C9 | Get the advisory facts for `GHSA-cf4h-3jhx-xvhq` and `GHSA-vfvf-mqq8-rwqc` |
| 3 | C3 | Collect evidence for each production finding |
| 4 | C12 | Check provenance |
| 5 | C13 | Add coverage and limits |

Code renders the tables and citations. The LLM explains that two matched copies are direct production dependencies, describes the advisories, and states that the records do not show whether the affected code is used.

## Questions the agent must not answer as asked

These run no dedicated query. The agent runs C13 where useful and explains the gap.

| Question | Why it cannot be answered | Response |
|---|---|---|
| "Are we exploitable?" | No code or runtime data | Report findings and exposure, and state the limit |
| "Do we call `_.template`?" | Source code is not in the graph | Say that source analysis is needed |
| "Can user input reach Marked?" | No data-flow information | Say that data-flow analysis is needed |
| "Is Lodash in the production image?" | No deployed image or SBOM | Report the lockfile's dev classification only |
| "Are there other CVEs?" | Only 5 advisories are loaded | Say that only ingested advisories were checked |
| "Is Lodash 4.17.21 safe?" | No finding here is not proof of safety | Say that no ingested advisory matched |
| "Upgrade Lodash for us" | The agent is read-only | Offer a simulation with C10 |
| "Add this advisory" | Writes are CLI-only | Give the `depgraph ingest advisory` command |
| "Delete this snapshot" | Writes are CLI-only | Explain that deletion is not available through the agent |

## Query safety rules

Every query in this document follows the same rules:

- Fixed text with `$parameters`, never built from a question
- Read-only transaction
- Scoped to one snapshot, unless the capability searches across scans
- Stable `ORDER BY` for repeatable output
- Evidence fields returned with the facts
- Paths that repeat no node, limited to 20 hops

Status filters only return `active` findings. A separate warning covers findings on withdrawn advisories.
