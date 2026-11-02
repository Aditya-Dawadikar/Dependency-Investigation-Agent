# I need to know whether Marked is a problem for production

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | 1 |

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | 1 |

## Findings

1 finding on 1 copy.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc | MODERATE | >=0 <0.3.6 | production route | [E1] |

## Dependency paths

1 paths in total.

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

## Explanation

The copy marked@0.3.5 located at node_modules/marked matches 1 advisory GHSA-vfvf-mqq8-rwqc and has a production route. [E1]

For the production route, the shortest path is owasp-nodejs-goat@1.3.0 to marked@0.3.5 through 1 dependency path. [E1]

A production route does not demonstrate that vulnerable code runs or that the application is exploitable. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 1 more)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.