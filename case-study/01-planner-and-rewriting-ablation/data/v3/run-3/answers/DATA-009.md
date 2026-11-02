# Can user input reach Marked?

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

## Explanation

The project evidence identifies marked@0.3.5 at node_modules/marked with 1 advisory finding. [E1]

The available evidence does not specify whether marked@0.3.5 is reached via a production route or a development dependency. [E1]

The evidence does not show whether user input can reach marked@0.3.5 or whether the application is executable in a way that exposes the vulnerability. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; 1 advisory finding, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1marked)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.