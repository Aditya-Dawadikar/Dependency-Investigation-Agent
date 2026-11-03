# Which affected copies come from grunt?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Findings

0 findings on 0 copies.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| grunt | 1.0.3 | node_modules/grunt | 0 |

## Explanation

The evidence lists grunt@1.0.3 at node_modules/grunt with no matched advisory. [E1]

No affected copies of grunt@1.0.3 are reported in the evidence. [E1]

A missing advisory finding for grunt@1.0.3 means only that no ingested advisory matched. [E1]

The evidence does not state whether grunt@1.0.3 is reached through production or development dependencies in the lockfile. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] grunt@1.0.3 at node_modules/grunt; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt)