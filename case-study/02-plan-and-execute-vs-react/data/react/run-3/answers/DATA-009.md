# Can user input reach Marked?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | 1 |

## Production exposure

1 matched copies have a production dependency route. 0 matched copies are dev-only in the lockfile.

| Exposure | Package | Version | Install path | Advisories |
|---|---|---|---|---|
| production_path | marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc (MODERATE) |

## Dependency paths

1 paths in total.

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

## Explanation

The package marked@0.3.5 has a production route in the lockfile originating from owasp-nodejs-goat@1.3.0. [E1]

The copy marked@0.3.5 matches advisory GHSA-vfvf-mqq8-rwqc. [E1]

A production route exists for marked@0.3.5 at node_modules/marked via owasp-nodejs-goat@1.3.0. [E1]

The advisory GHSA-vfvf-mqq8-rwqc applies to marked@0.3.5, indicating that its installed version falls within a published affected range. [E1]

The presence of a production route in the lockfile does not show that the vulnerable code runs or that user input reaches marked@0.3.5. [E1]

An advisory match for marked@0.3.5 does not prove that the application is exploitable. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/package-lock.json /packages//dependencies/marked)