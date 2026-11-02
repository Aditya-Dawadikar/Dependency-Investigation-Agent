# Override Simulation

`simulate_override` answers "what if this installed copy had a different version?" It is the only tool that produces facts the graph does not store. Every other tool reads what exists. This one computes a state that does not exist, from stored data, without writing anything.

> **Status: implemented and measured.** The code is `InvestigationTools.simulate_override` in `src/depgraph/tools/investigation.py`. Figures below were measured on 2026-11-02 against snapshot `snap_b9ed49893a9d`.

## Why it matters

A what-if cannot be answered by retrieval alone. The [planner ablation](../case-study/01-planner-and-rewriting-ablation/) showed this directly: graph RAG (v1), which only retrieves, failed every what-if question, while the versions that can call this tool passed them all. What decides the outcome is not how evidence is retrieved but whether something recognizes a what-if, extracts the copy and version, and calls this tool.

The model never computes these numbers. The verifier rejects any number that is not in the evidence, so without a simulation result an answer has nothing to cite.

## Contract

```python
simulate_override(snapshot: str, overrides: Mapping[str, str]) -> ToolResult
```

| Input | Meaning |
|---|---|
| `snapshot` | The snapshot ID. The agent's tool runner always injects it, so a model cannot choose another. |
| `overrides` | New versions keyed by exact install path, such as `{"node_modules/lodash": "4.17.21"}`. Several copies can change in one call. |

**Guarantees:**

1. **Nothing is written.** All work happens in memory over data read from Neo4j. The graph fingerprint is read before and after.
2. **Only the listed copies change.** Nested copies of the same package keep their versions, even if a package manager would deduplicate them.
3. **Dependency edges stay as stored.** If the new version would declare different dependencies, that is not modeled.
4. **No package manager runs.** The result is an inventory change, not a prediction of what `npm install` would resolve.
5. **Only ingested advisories are evaluated,** with the same range matcher that ingestion uses.

## Execution, step by step

```mermaid
sequenceDiagram
    participant C as Caller
    participant S as simulate_override
    participant R as Repository (Neo4j)
    participant M as Matcher (osv.in_range)

    C->>S: snapshot, overrides
    S->>R: Read snapshot, with its fingerprint
    loop each override
        S->>R: Read the installed copy
        S->>S: Check the version parses
    end
    S->>R: Read every active finding
    S->>R: Read the path count to each affected copy
    loop each override
        S->>R: Read the copy again
        S->>R: Read every npm advisory rule for its package
        S->>M: Is the new version in each rule's range?
        S->>R: Read the declared ranges on edges into the copy
        S->>S: Check the new version against each range
    end
    S->>S: Diff findings, recount copies
    loop each newly affected copy
        S->>R: Read its dependency paths
    end
    S->>R: Read the snapshot fingerprint again
    S-->>C: Change report, evidence, warnings
```

### 1. Read the snapshot

`_snapshot` reads the snapshot with its lockfile path, lockfile hash, and fingerprint. An unknown snapshot raises `UnknownSnapshot`, which lists the available ones.

### 2. Validate the request

In order, and before any analysis:

| Check | Error |
|---|---|
| `overrides` is not empty | `InvalidOverride: No override was requested.` |
| No key is `""`, the application root | `InvalidOverride: The application root is not an installed copy.` |
| Each key is an installed copy in this snapshot | `UnknownInstance: Unknown install path: …` |
| Each version parses as semver, in loose mode (`nodesemver.valid(version, True)`) | `InvalidVersion: Invalid version: …` |

The first failure stops the call. Nothing partial is returned.

### 3. Read the current state

- **Base findings:** `find_findings(snapshot)` returns every active finding. Each becomes a key `(install_path, advisory, range_id)`. These were computed at ingestion by the same matcher, so they are not re-evaluated here.
- **Path counts:** `get_affected_path_counts(snapshot)` returns the number of distinct dependency paths from the root to each affected copy. A path repeats no node and has at most 20 hops.

### 4. Re-match the changed copies

For each overridden copy:

1. Read the copy to get its package name and current version.
2. `get_package_rules(name)` reads every npm advisory range that names the package, with its OSV events and whether its advisory is withdrawn.
3. Skip withdrawn advisories. For every other rule, `in_range(new_version, events)` decides whether the new version is affected. The OSV events are read in order:
   - `introduced` opens a range. `"0"` means from the start.
   - `fixed` closes it, **exclusive**: the fixed version is not affected.
   - `last_affected` closes it, **inclusive**.
   - A range left open is affected from its start upward.
   - Comparisons use npm semver in loose mode.
4. Each matching rule becomes a new key `(install_path, advisory, range_id)`.

### 5. Combine and diff

```text
kept     = base keys whose copy was not overridden
after    = kept ∪ new keys
removed  = base − after
added    = after − base
unchanged = base ∩ after
```

Findings of copies that did not change are carried over exactly as stored. Copies are counted as the distinct install paths among the keys.

### 6. Recount paths

```text
paths_after = paths_before
            − paths to copies that are no longer affected
            + paths to copies that became affected
```

Edges do not change, so a copy that stays affected keeps its path count. A newly affected copy had no stored count, so its paths are read with `get_dependency_paths`. That is one extra query per newly affected copy.

### 7. Check declared ranges

For each overridden copy, `get_declared_ranges` reads every incoming edge: the parent, the dependency kind, the declared range, and its lockfile pointer. `nodesemver.satisfies(new_version, declared_range, loose=True)` tests each one. A range the new version does not satisfy becomes a **conflict**. An edge from the application root is named `application root`.

A conflict is a warning, not an error. The brief asks for a hypothetical inventory change, so the simulation completes either way.

### 8. Read the fingerprint again

If the fingerprint changed during the call, for example because ingestion ran at the same time, the result carries the warning "The graph changed during the simulation, so this result may be inconsistent."

### 9. Build the result

The result is a standard `ToolResult` with the data below, evidence, and warnings.

## Result reference

| Field | Meaning |
|---|---|
| `hypothetical` | Always `true` |
| `changes` | Each change: `install_path`, `from`, `to` |
| `removed`, `added`, `unchanged` | Finding keys `[install_path, advisory, range_id]`, sorted |
| `remaining` | Each copy that keeps findings afterwards, with its package, current version, and advisories |
| `findings_before`, `findings_after` | Finding counts |
| `affected_copies_before`, `affected_copies_after` | Distinct affected copies |
| `affected_paths_before`, `affected_paths_after` | Paths from the root to affected copies |
| `range_conflicts` | Each declared range the new version breaks: `parent`, `kind`, `declared_range`, `install_path`, `version`, and the lockfile pointer |
| `limits` | "Dependency edges and nested copies were not changed." "No package manager was run." "Only ingested advisories were evaluated." |

**Evidence:**

- **Each conflict:** an `edge` item pointing at the declaring entry in the lockfile.
- **Each changed copy:** its base findings, as an `inventory` item for the copy's version and an `advisory_rule` item for each matched rule.
- **The summary:** one `derived` item that states the whole change and lists the items it is derived from. For example: "Hypothetical change of node_modules/lodash from 4.17.11 to 4.17.21: 3 findings removed, 0 added, 9 unchanged; findings 12 to 9, affected copies 7 to 6, affected paths 51 to 17, 1 declared range conflict".

**Warnings:** one line per conflict, such as "node_modules/cypress declares 4.17.11, which 4.17.21 does not satisfy.", and the fingerprint warning when it applies.

## Worked examples

All measured. A single-copy change takes 8 graph reads, plus 1 for each copy it newly affects, and about 35 ms on this graph.

| Change | Findings | Affected copies | Paths | Removed | Added | Conflicts |
|---|---|---|---|---|---|---|
| Top-level Lodash 4.17.11 → **4.17.21** (brief Q2) | 12 → 9 | 7 → 6 | 51 → 17 | 3 | 0 | 1: `cypress` declares `4.17.11` |
| Top-level Lodash → **4.17.20** | 12 → 11 | 7 → 7 | 51 → 51 | 1: `GHSA-p6mc-m468-83gw` | 0 | 1: `cypress` |
| A clean copy, `node_modules/jshint/node_modules/lodash` 4.17.21 → **4.17.11** | 12 → 15 | 7 → 8 | 51 → 52 | 0 | 3 | 1: `jshint` declares `~4.17.19` |
| Top-level Lodash → 4.17.21 **and** Underscore → 1.12.1 | 12 → 8 | 7 → 5 | 51 → 16 | 4 | 0 | 1: `cypress` |
| Marked 0.3.5 → **0.3.6** | 12 → 11 | 7 → 6 | 51 → 50 | 1 | 0 | 1: the application root declares `0.3.5` |

**Why 4.17.21 removes all three Lodash findings, and 4.17.20 only one:**

| Advisory | Affected range | 4.17.11 | 4.17.20 | 4.17.21 |
|---|---|---|---|---|
| `GHSA-29mw-wpgm-hmr9` | ≥4.0.0 <4.17.21 | affected | affected | not affected |
| `GHSA-35jh-r3h4-6jhm` | ≥0 <4.17.21 | affected | affected | not affected |
| `GHSA-p6mc-m468-83gw` | ≥3.7.0 <4.17.19 | affected | not affected | not affected |

**Why paths fall from 51 to 17:** the top-level copy alone has 34 of the 51 paths to affected copies. When it is no longer affected, its 34 paths are subtracted.

**The brief's parent range check,** for top-level Lodash at 4.17.21, covers 10 incoming edges. Only one conflicts:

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

A real package manager might install a separate copy for `cypress` rather than change the shared one. The simulation does not model that.

## Edge cases and known limits

| Case | Behavior | Status |
|---|---|---|
| Version with a `v` prefix, such as `v4.17.21` | Accepted by loose parsing and matched as 4.17.21. The result echoes `v4.17.21` unchanged. | Measured. Open as `GAP-004`: decide the rule. |
| Prerelease, such as `4.17.21-beta.1` | A prerelease sorts before its release, so it stays inside `<4.17.21` ranges: only 1 finding is removed. npm ranges exclude prereleases, so all 10 parent ranges conflict. Both follow npm semver. | Measured. Open as `GAP-005`: decide whether prereleases are supported. |
| Declared range that is not semver | `satisfies` returns false, so it is reported as a conflict. This lockfile has 2 such ranges in 2,296, both from the root: `grunt-env: "latest"` and `grunt-if` as a tarball URL. Simulating either package would report a false conflict. | Measured |
| Added findings | They are counted in the summary, but their advisory rules are not cited one by one. The "clean copy" example adds 3 findings and returns 2 evidence items. | Measured |
| Deduplication and hoisting | Not modeled. Changing one copy never moves or merges another. | Design |
| New version's own dependencies | Not modeled. Stored edges are kept. | Design |
| Advisories not in the graph | Not evaluated. | Design |
| Paths longer than 20 hops | Not counted. The longest path in this snapshot is 17 hops. | Measured |
| Root override, empty request | Rejected. `GAP-001` and `GAP-002` now pass. | Measured |
| Conflict from the root | Named `application root`. `GAP-003` now passes. | Measured |

## How the agent reaches it

The tool needs an exact install path and a version. Each route to it has to supply both, and none may guess.

| Entry | How the path and version are found |
|---|---|
| CLI: `depgraph ask q2 --override node_modules/lodash=4.17.21` | Given directly. The rule guard routes it to the fixed `override` plan without reading the question. |
| Rule router | "What if", "suppose", or "what would" mark a hypothetical. A `node_modules/…` path, or "top-level X" read as `node_modules/X`, plus a stated version runs the simulation. A target with no version asks "Which version should the simulation use for …?" A package name alone runs `list_instances`, and asks which copy if there is more than one. |
| Model intent router | Same plans. Code keeps only entities that appear in the question, so a guessed version becomes a clarifying question. |
| Tool planner (free-form, v2, v3) | The model calls `simulate_override` with an `overrides` object. The planner prompt says never to guess an install path. The planner sees only a digest of the result, never its numbers. |
| Chat session | "What about 4.17.20?" reruns the last what-if with the new version. A reply to "Which version…?" or "Which copy…?" completes the call. "In that scenario…" is refused, because each simulation stands alone, and later answers use the real graph. |
| Graph RAG (v1) | Never calls it. |

## How the result is shown and checked

- **Facts:** code renders a "Hypothetical change" section. It shows the change, "Nothing in the graph changed", the before and after table, the removed and added findings, the copies that keep findings, and any conflicts.
- **Evidence card:** one `simulation` card carries the summary claim, the copies still affected, and the conflicts. The model can cite only this.
- **Limits:** a `hypothetical_override` answer lists override install behavior, other vulnerabilities, and vulnerable function use as limits.
- **Verifier:** for `hypothetical_override`, a sentence such as "Lodash has been upgraded" is rejected as override wording, and the answer must state what remains uncertain. The ablation versions v1, v2, and v3 label every question `free_form`, so these two checks do not apply to their what-if answers.
- **Template:** without a model, the explanation states the change in numbers, the copies that keep findings, and that a conflict is a warning, not a prediction.

## Tests and scenarios

| Where | What it covers |
|---|---|
| `tests/test_tools.py` | The brief's result, added findings from a clean copy, partial removal, bad input, root and empty requests |
| `tests/test_agent.py`, `tests/test_intent.py` | The brief question targets only the top-level copy. An ambiguous what-if asks rather than simulates. A stated top-level change simulates. CLI overrides skip the model. |
| `tests/test_chat.py` | "What about" changes the version, a chosen copy keeps the version, a simulation is not carried forward |
| `OVER-001`, `GAP-001` to `GAP-003` | The tool directly |
| `CORE-002`, `OVER-013` | The brief question, and that the base findings and fingerprint stay unchanged |
| `CONV-003`, `CONV-005`, `CONV-006` | What-ifs in conversation, and that they do not leak into later turns |
| `VERIFY-016` | Override wording is rejected |
