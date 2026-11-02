# Can user input reach Marked?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | 1 |

## Dependency paths

1 paths in total.

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

## expand

| hops | path | edges |
|---|---|---|
| 1 | ['owasp-nodejs-goat@1.3.0', 'marked@0.3.5'] | [{'declared': ['0.3.5'], 'kinds': ['dependencies']}] |

## Explanation

The provided evidence does not state whether user input can reach marked@0.3.5. [E1]

The records establish 1 dependency path from owasp-nodejs-goat@1.3.0 to marked@0.3.5 at node_modules/marked. [E1]

There is 1 advisory finding for marked@0.3.5 located at node_modules/marked. [E1]

It remains uncertain whether user input can reach marked@0.3.5 or if the affected code runs. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; 1 advisory finding, advisory IDs not retrieved; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/package-lock.json /packages//dependencies/marked)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.