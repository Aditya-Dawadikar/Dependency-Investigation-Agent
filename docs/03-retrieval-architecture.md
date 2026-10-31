# Retrieval Architecture

Retrieval turns source files into a queryable graph, then answers questions with deterministic tools. No LLM takes part at any stage in this document.

## Layers

```mermaid
flowchart TD
    subgraph Write["Write path, CLI only"]
        W1[Input loader]
        W2[Lockfile parser]
        W3[Dependency resolver]
        W4[Advisory parser]
        W5[Version matcher]
        W6[Graph writer]
    end
    subgraph Read["Read path"]
        R1[Repository: fixed Cypher]
        R2[Tool functions]
        R3[Evidence builder]
        R4[Result envelope]
    end
    DB[(Neo4j)]
    F[Input files]

    F --> W1 --> W2 --> W3 --> W6
    W1 --> W4 --> W6
    W6 --> W5 --> W6
    W6 --> DB
    DB --> R1 --> R2 --> R3 --> R4
    F --> R3
```

### Proposed module layout

```text
src/depgraph/
    config.py                 Settings from environment
    cli.py                    Command entry points
    models.py                 Typed domain objects
    ingest/
        loader.py             Read, hash, parse, validate
        lockfile.py           Parse packages into instances
        resolver.py           Nearest-ancestor resolution
        advisories.py         Parse OSV records
        pipeline.py           Orchestrate one ingest
    matching/
        versions.py           Version parsing and comparison
        osv.py                Evaluate OSV ranges
    graph/
        schema.py             Constraints and indexes
        writer.py             Transactional writes
        repository.py         All read Cypher
    tools/
        schemas.py            Tool input and output models
        investigate.py        Findings, paths, exposure
        override.py           Hypothetical simulation
        evidence.py           Evidence creation and resolution
    agent/                    See the generation document
```

Only `graph/` contains Cypher, and only `graph/writer.py` can write.

## Ingestion pipeline

### Step 1: Load and identify

For each file:

1. Read raw bytes and calculate SHA-256.
2. Check whether the hash is already known.
3. Parse JSON.
4. Validate the expected structure.

Hashes are calculated from bytes, not parsed JSON, so that provenance reflects the actual file. Input files are never rewritten.

### Step 2: Parse the lockfile

```python
def parse_lockfile(raw: dict) -> LockfileData:
    version = raw.get("lockfileVersion")
    packages = raw.get("packages")
    if version not in (2, 3) or not isinstance(packages, dict):
        raise UnsupportedLockfile(version)
    ...
```

Each key in `packages` becomes one `Instance`. The empty key is the root. Names come from the text after the final `node_modules/`, which handles nested paths and scoped packages. An explicit `name` field takes priority, which handles aliases. NodeGoat has no aliased entries, so alias handling needs a dedicated test.

### Step 3: Resolve edges

```python
EDGE_SECTIONS = ("dependencies", "optionalDependencies", "peerDependencies")

def resolve(packages: Mapping[str, dict], source: str, dep: str) -> str | None:
    current = source
    while True:
        prefix = f"{current}/" if current else ""
        candidate = f"{prefix}node_modules/{dep}"
        if candidate in packages:
            return candidate
        if not current:
            return None
        current = current[: current.rfind("node_modules/")].rstrip("/")
```

Then, for each entry and section, the resolved child is grouped by `(source, target)`. This creates one edge with parallel `kinds`, `declared_ranges`, and `source_pointers` lists. `devDependencies` is added only for the root.

An unresolved optional or peer dependency is legitimate and is logged. An unresolved `dependencies` entry raises an ingest warning and is stored on the snapshot report.

### Step 4: Audit path depth

Ingest runs a cycle-guarded walk and stores the longest simple path as `Snapshot.max_path_hops`. On NodeGoat it is 17. If this exceeds `PATH_MAX_HOPS`, the snapshot is flagged and path tools add a truncation warning. A work budget stops this walk on a pathological lockfile, and the result is then marked unknown instead of guessed.

The depth limit has to be a fixed literal in Cypher, so configuration selects it when building the query text from a validated integer.

### Step 5: Parse advisories

Each `affected[]` entry and each `ranges[]` entry becomes one `AffectedRange`:

| Advisory | Entries | npm ranges | RubyGems ranges |
|---|---|---|---|
| `GHSA-29mw-wpgm-hmr9` | 5 | 4 | 1 |
| `GHSA-35jh-r3h4-6jhm` | 5 | 4 | 1 |
| `GHSA-p6mc-m468-83gw` | 8 | 7 | 1 |
| `GHSA-cf4h-3jhx-xvhq` | 1 | 1 | 0 |
| `GHSA-vfvf-mqq8-rwqc` | 1 | 1 | 0 |
| **Total** | **20** | **17** | **3** |

Unsupported forms are not ignored. A range type other than `ECOSYSTEM` or `SEMVER`, or an event type outside `introduced`, `fixed`, `last_affected`, and `limit`, causes the advisory to be rejected with a clear error. The optional explicit `versions` list must also be evaluated. It is absent from these five files.

### Step 6: Match

```python
def in_range(version: str, events: list[dict]) -> bool:
    active_since = None
    for event in events:
        if "introduced" in event:
            active_since = event["introduced"]
        elif "fixed" in event and active_since is not None:
            if ge_introduced(version, active_since) and lt(version, event["fixed"]):
                return True
            active_since = None
        elif "last_affected" in event and active_since is not None:
            if ge_introduced(version, active_since) and le(version, event["last_affected"]):
                return True
            active_since = None
    return active_since is not None and ge_introduced(version, active_since)
```

Matching rules:

| Rule | Reason |
|---|---|
| Ecosystem and name must match exactly | Prevents `lodash-es`, `lodash.template`, and `lodash-rails` matching `lodash` |
| `introduced: "0"` means every version from the start | OSV convention |
| `fixed` is exclusive | The fixed version is not affected |
| `last_affected` is inclusive | That version is still affected |
| An open-ended `introduced` remains affected | There is no fix event |
| Parse failure is a warning | It must not become "not affected" |

The final return handles an open range. These five advisories do not have one, and the listing above is simplified. Implementation should follow OSV's sorted-event evaluation and include tests for multiple introduced and fixed pairs.

**Measured:** This logic with npm `semver` produced 12 matches on 7 copies. Name filtering confirmed that no advisory-only package is installed.

Boundary tests required:

| Version | Rule | Expected |
|---|---|---|
| `4.17.20` | Fixed `4.17.21` | Match |
| `4.17.21` | Fixed `4.17.21` | No match |
| `4.17.18` | Fixed `4.17.19` | Match |
| `4.17.19` | Fixed `4.17.19` | No match |
| `3.6.9` | Introduced `3.7.0` | No match |
| `3.7.0` | Introduced `3.7.0` | Match |
| `2.4.2` | Introduced `4.0.0` | No match |
| `0.3.5` | Fixed `0.3.6` | Match |
| `0.3.6` | Fixed `0.3.6` | No match |
| `1.3.1` | Introduced `1.3.2` | No match |
| `1.3.2` | Introduced `1.3.2` | Match |
| `1.12.1` | Fixed `1.12.1` | No match |
| `4.5.1` on `lodash.trim` | `last_affected` `4.5.1` | Match |
| `4.5.2` on `lodash.trim` | `last_affected` `4.5.1` | No match |

### Step 7: Write

Nodes and relationships are written with batched `UNWIND` inside one transaction, following the pattern measured in the spike:

```cypher
UNWIND $instances AS row
CREATE (i:Instance)
SET i = row;

UNWIND $edges AS row
MATCH (a:Instance {snapshot_id: $snapshot, install_path: row.source})
MATCH (b:Instance {snapshot_id: $snapshot, install_path: row.target})
CREATE (a)-[:DEPENDS_ON {
    kinds: row.kinds,
    declared_ranges: row.declared_ranges,
    source_pointers: row.source_pointers
}]->(b);
```

## Tool contract

Every tool:

- is read-only
- takes validated, typed inputs
- runs fixed, parameterized Cypher through `session.execute_read`
- is scoped to one snapshot, except catalogue lookups
- is deterministic for a given graph
- orders output consistently
- returns the envelope below

### Result envelope

```python
class ToolResult(BaseModel):
    tool: str
    arguments: dict[str, Any]
    snapshot_id: str | None
    graph_fingerprint: str | None
    data: Any
    evidence: list[Evidence]
    warnings: list[str]
    truncated: bool
    total: int | None
    returned: int | None
```

`truncated`, `total`, and `returned` keep a limited result honest: an answer can say "showing 5 of 34 paths" rather than imply the list is complete.

### Evidence model

```python
class Evidence(BaseModel):
    id: str                  # Stable hash, such as ev_3fa91c20
    type: Literal["inventory", "edge", "advisory_rule", "finding", "derived"]
    claim: str               # Plain statement of this fact
    source_sha256: str | None
    source_path: str | None
    json_pointer: str | None
    value: Any | None
```

`derived` evidence covers facts that rules calculated, such as a path count. It lists the evidence IDs it was built from.

Evidence IDs are hashes of the content, so the same fact has the same ID across runs. Rendering numbers them `[E1]`, `[E2]`, and so on for reading.

An evidence check can open the file, confirm its hash, resolve the pointer, and compare the value. This is the basis of the citation validity metric.

## Tool catalogue

| Tool | Purpose | Key inputs | Main output |
|---|---|---|---|
| `list_snapshots` | Show available scans | None | Snapshots |
| `resolve_package` | Normalize a name and detect typos | `name` | Exact package and copy count |
| `list_instances` | List copies | `snapshot_id`, `names`, `scope` | Instances |
| `get_instance` | Full detail for one copy | `snapshot_id`, `install_path` | Instance and flags |
| `find_findings` | List advisory matches | `snapshot_id`, optional `package`, `advisory_id`, `scope` | Findings and rules |
| `get_dependency_paths` | Trace a copy to the root | `snapshot_id`, `install_path`, `scope`, `limit` | Paths with edge evidence |
| `get_direct_parents` | Show immediate consumers | `snapshot_id`, `install_path` | Parents and declared ranges |
| `get_production_exposure` | Classify findings by production path | `snapshot_id`, optional `package` | Exposure table |
| `get_advisory` | Show advisory facts | `advisory_id` | Advisory and ranges |
| `simulate_override` | Run a hypothetical version change | `snapshot_id`, `overrides` | Change report |
| `get_coverage_limits` | Show what the data cannot establish | `snapshot_id` | Limits with reasons |

`scope` is `all`, `production`, or `dev_only`. `get_coverage_limits` can look unusual as a tool, but it makes Q3's limits data the agent retrieves and cites, rather than something the model has to remember.

## Key queries

### Find instances

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})
WHERE i.name IN $names
RETURN i
ORDER BY i.name, i.install_path;
```

### Find findings

```cypher
MATCH (i:Instance {snapshot_id: $snapshot})-[:HAS_FINDING]->(f:Finding {status: 'active'})
MATCH (f)-[:OF_ADVISORY]->(a:Advisory)
MATCH (f)-[:MATCHED_RANGE]->(r:AffectedRange)
WHERE ($package IS NULL OR i.name = $package)
  AND ($advisory IS NULL OR a.id = $advisory)
RETURN i, f, a, r
ORDER BY i.install_path, a.id;
```

### Enumerate dependency paths

```cypher
MATCH p = (root:Instance {snapshot_id: $snapshot, is_root: true})
          -[:DEPENDS_ON*1..20]->
          (target:Instance {snapshot_id: $snapshot, install_path: $install_path})
WHERE all(n IN nodes(p) WHERE single(m IN nodes(p) WHERE m = n))
RETURN [n IN nodes(p) | {
           path: n.install_path, name: n.name, version: n.version, dev: n.dev
       }] AS hops,
       [r IN relationships(p) | {
           kinds: r.kinds, declared: r.declared_ranges, pointers: r.source_pointers
       }] AS edges
ORDER BY size(hops), hops;
```

Cypher's variable-length match stops a relationship repeating, but not a node. The `single` filter is needed so that each path repeats no node.

**Measured:** Over all 9 targets, a matching query returned the same 53 path sets as an independent Python walk. It took 0.82 s on first run, then 0.15 to 0.32 s on later scoped runs in a 74,000-node store. The measured query filtered on `name`. The `install_path` form shown here should behave the same but has not been timed.

### Production paths

Production scope requires both conditions:

```cypher
WHERE all(n IN nodes(p)[1..] WHERE n.dev = false)
  AND all(r IN relationships(p)
          WHERE any(k IN r.kinds WHERE k IN ['dependencies', 'optionalDependencies']))
```

**Measured:** A traversal from root production dependencies over `dependencies` and `optionalDependencies` edges reached exactly the 463 non-dev entries. This confirms that graph traversal and the lockfile's `dev` flag agree. The Cypher above still needs its own test.

### Why `get_production_exposure` uses both

| Class | Definition | Copies in NodeGoat |
|---|---|---|
| `production_path` | Finding exists and a production path reaches the copy | `marked@0.3.5`, `underscore@1.9.1` |
| `dev_only` | Finding exists and only dev paths reach the copy | `lodash` at 4.17.20, 4.17.11, 4.13.1, and 2.4.2; `underscore@1.8.3` |
| `no_finding` | No matched advisory | `lodash@4.17.21`, 2 copies |

`production_path` means a route exists in the production dependency records. It is not a statement that vulnerable code runs.

## Path presentation

`node_modules/lodash` has 34 paths, so tools return everything, while rendering limits what is shown:

- Sort by hop count, then alphabetically.
- Show the shortest path as the main example.
- Show the direct parents, which summarize how the copy enters the tree.
- Show a total, such as `showing 5 of 34`.
- Save all paths in the full report.

Example output:

```text
owasp-nodejs-goat@1.3.0
  [devDependencies: ^2.0.0-rc.4] async@2.6.1
  [dependencies: ^4.17.10] lodash@4.17.11
```

## Override simulation

`simulate_override` answers a "what if" without writing to Neo4j.

```mermaid
sequenceDiagram
    participant A as Caller
    participant O as simulate_override
    participant R as Repository
    participant M as Matcher

    A->>O: snapshot and overrides
    O->>R: Read fingerprint
    O->>R: Read instances and advisory ranges
    O->>R: Read parent edges for overridden copies
    O->>O: Build version overlay in memory
    O->>M: Evaluate base versions
    O->>M: Evaluate overlaid versions
    O->>O: Diff findings
    O->>O: Check parent ranges
    O->>R: Read affected paths
    O->>R: Read fingerprint again
    O-->>A: Change report
```

Algorithm:

1. Check that each override key is an existing `install_path`.
2. Check that each new version parses.
3. Build `effective_version(path) = overlay.get(path, stored_version)`.
4. Run the same matcher on base and overlaid versions.
5. Group findings as `removed`, `added`, and `unchanged`.
6. Check each incoming edge's declared range against the new version.
7. Attach paths to each changed copy. Edges are never altered.
8. Confirm the fingerprint did not change.

Reuse of the same matcher is deliberate, since a separate override path could disagree with it.

### Expected result for the brief's override

Override: `packages["node_modules/lodash"]` to `4.17.21`

| Result | Value |
|---|---|
| Findings removed | 3: all three Lodash advisories on the top-level copy |
| Findings added | 0 |
| Findings unchanged | 9 |
| Affected copies | 7 to 6 |
| Paths to affected copies | 51 to 17 |
| Copies still affected | Lodash 4.17.20, 4.13.1, 2.4.2; Underscore 1.9.1, 1.8.3; Marked 0.3.5 |
| Dependency edges changed | 0 |
| Base graph fingerprint | Unchanged |
| Parent range conflicts | 1 of 10 |

Parent range check, measured with npm `semver`:

| Parent | Declared | 4.17.21 satisfies it? |
|---|---|---|
| `async` | `^4.17.10` | Yes |
| **`cypress`** | **`4.17.11`** | **No** |
| `globule` | `~4.17.10` | Yes |
| `grunt-contrib-watch` | `^4.17.10` | Yes |
| `grunt-if/node_modules/jshint` | `~4.17.10` | Yes |
| `grunt-jsbeautifier` | `>=2.4.1` | Yes |
| `grunt-legacy-log` | `~4.17.5` | Yes |
| `grunt-legacy-log-utils` | `~4.17.10` | Yes |
| `grunt-legacy-util` | `~4.17.10` | Yes |
| `grunt-retire/node_modules/form-data/node_modules/async` | `^4.17.10` | Yes |

The conflict is a warning. The brief defines a hypothetical inventory change, so the simulation still completes. A real package manager might install another copy for `cypress` rather than changing it, which the simulation does not model.

The report also states two limits. Replacing a version keeps the stored edges, even if the new version declared different dependencies. It also says nothing about advisories outside the graph.

## Answering the brief's questions

| Question | Tools, in order |
|---|---|
| Q1: Affected copies and how they enter | `list_instances`, `find_findings`, `get_dependency_paths`, `get_direct_parents` |
| Q2: Top-level Lodash override | `simulate_override`, `get_dependency_paths` |
| Q3: What is and is not established | `find_findings`, `get_production_exposure`, `get_coverage_limits` |
| Trace one copy | `resolve_package`, `get_instance`, `get_dependency_paths`, `find_findings` |
| Production impact | `get_production_exposure`, `get_dependency_paths`, `get_advisory`, `get_coverage_limits` |

## Coverage limits returned by `get_coverage_limits`

| Limit | Why it cannot be established |
|---|---|
| Vulnerable function use | Application and package source code are not in the graph |
| Input reachability | No data-flow or runtime information exists |
| Deployed contents | The lockfile is not a record of a deployed machine |
| Dev tool presence at runtime | Deployment process is not in the inputs |
| Mitigations | WAF, sanitization, and configuration are not in the inputs |
| Other vulnerabilities | Only the ingested advisories are checked |
| Bundled copy origin | Bundled entries have no `resolved` or `integrity` value |
| Override install behavior | The simulation does not run a package manager |
| Advisory completeness | Advisory ranges are taken as published |

## Error handling

| Condition | Response |
|---|---|
| Unknown snapshot | Typed error listing available snapshots |
| Unknown package | Typed error with close names |
| Package exists with no target copy | Empty data, plus a note |
| Unknown install path | Typed error; no guessing |
| Invalid override version | Validation error |
| Neo4j unavailable | Clear error naming the start command |
| Path limit exceeded | Results plus `truncated: true` |
| Unknown path depth | Warning that completeness is not assured |

Tools raise typed errors, and the agent turns them into a user-facing answer. A tool failure must not be reported as "no results".

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `NEO4J_URI` | `bolt://127.0.0.1:7687` | Database address |
| `NEO4J_USER` | `neo4j` | User |
| `NEO4J_PASSWORD` | None | Must be set; never committed |
| `PATH_MAX_HOPS` | `20` | Traversal bound |
| `PATH_DISPLAY_LIMIT` | `5` | Paths shown per copy in text |
| `DEFAULT_SNAPSHOT` | Latest | Snapshot when none is given |

## Tests

| Layer | Examples |
|---|---|
| Parser | Root entry, nested names, scoped names, aliases, unsupported versions |
| Resolver | Nearest copy wins, hoisted fallback, unresolved dependency |
| Edges | `grunt-if` to `grunt` becomes one edge with two kinds |
| Matcher | Boundary table and ecosystem isolation |
| Graph | Expected counts, constraints, idempotent ingest, rollback on failure |
| Paths | Set equality with an independent walk |
| Filters | `name =` and `name IN` give consistent results |
| Scope | Production scope reaches the expected copies |
| Override | Diff, conflict, and unchanged fingerprint |
| Evidence | Every pointer resolves to the stated value |
