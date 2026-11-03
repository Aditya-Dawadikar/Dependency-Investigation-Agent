# What do these results establish about the application's security, and what remains uncertain?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

## Evidence quality

| Package | Version | Install path | Integrity value |
|---|---|---|---|
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | no |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | yes |
| lodash | 4.17.11 | node_modules/lodash | yes |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | yes |
| marked | 0.3.5 | node_modules/marked | yes |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | yes |
| underscore | 1.9.1 | node_modules/underscore | yes |

## Explanation

The analysis found that 3 of 804 installed packages are named by the 5 ingested advisories. [E11]

In addition, 1 of 7 affected copies, specifically node_modules/nyc/node_modules/lodash, lacks resolved and integrity values. [E1]

Bundled entries have no resolved or integrity value. [E8]

Advisory ranges are taken as published. [E10]

Only the ingested advisories are checked. [E7]

Application and package source code are not in the graph, so vulnerable function use is not established. [E2]

No data-flow or runtime information exists to confirm input reachability. [E3]

The lockfile is not a record of a deployed machine. [E4]

The deployment process is not in the inputs, so dev tool presence at runtime remains unknown. [E5]

Mitigations such as WAF, sanitization, and configuration are not in the inputs. [E6]

The simulation does not run a package manager, leaving override install behavior unconfirmed. [E9]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.
- **Bundled copy origin:** Bundled entries have no resolved or integrity value.
- **Override install behavior:** The simulation does not run a package manager.
- **Advisory completeness:** Advisory ranges are taken as published.

## Evidence

[E1] 1 of 7 affected copies lack resolved and integrity values: node_modules/nyc/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; and 5 more)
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