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

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

## Dependency paths

1 paths in total.

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

## Explanation

The lockfile includes marked@0.3.5 at node_modules/marked along a production route with shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5, matching advisory GHSA-vfvf-mqq8-rwqc. [E1]

An advisory match indicates that installed marked@0.3.5 on a production route falls within an affected range published in GHSA-vfvf-mqq8-rwqc, but this does not prove the application is exploitable. [E1][E10]

A production route exists for marked@0.3.5 via dependency path owasp-nodejs-goat@1.3.0 > marked@0.3.5. [E1]

The presence of a production route for marked@0.3.5 shows that a production dependency route exists in the lockfile, but it does not show that the vulnerable code runs. [E1]

Input reachability for marked@0.3.5 on its production route is uncertain because no data-flow or runtime information exists. [E1][E3]

Vulnerable function use for marked@0.3.5 on its production route is unconfirmed because application and package source code are not in the graph. [E1][E2]

Mitigations such as WAF, sanitization, and configuration are not in the inputs. [E6]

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
[E2] Vulnerable function use: Application and package source code are not in the graph.
[E3] Input reachability: No data-flow or runtime information exists.
[E4] Deployed contents: The lockfile is not a record of a deployed machine.
[E5] Dev tool presence at runtime: The deployment process is not in the inputs.
[E6] Mitigations: WAF, sanitization, and configuration are not in the inputs.
[E7] Other vulnerabilities: Only the ingested advisories are checked.
[E8] Bundled copy origin: Bundled entries have no resolved or integrity value.
[E9] Override install behavior: The simulation does not run a package manager.
[E10] Advisory completeness: Advisory ranges are taken as published.
[E11] 3 of 804 installed packages are named by the 5 ingested advisories