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

## Explanation

The provided evidence does not answer whether user input can reach marked@0.3.5. [E1]

A production route exists in the lockfile for marked@0.3.5 from owasp-nodejs-goat@1.3.0. [E1]

The copy marked@0.3.5 has 1 advisory finding. [E1]

The production route for marked@0.3.5 in the lockfile does not show that the code executes. [E1]

It remains uncertain whether user input reaches marked@0.3.5 during application runtime. [E1]

Advisory IDs for marked@0.3.5 were not retrieved in the evidence. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; 1 advisory finding, advisory IDs not retrieved; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/package-lock.json /packages//dependencies/marked)