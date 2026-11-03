# What do these results establish about the application's security, and what remains uncertain?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

## Explanation

Out of 804 installed packages, 3 are named by the 5 ingested advisories. [E10]

The assessment relies on published advisory ranges and checks only the ingested advisories. [E6][E9]

The investigation establishes that 3 of 804 installed packages match the ingested advisory records. [E10]

Bundled entries do not contain resolved or integrity values, and the simulation does not run a package manager. [E7][E8]

It remains uncertain whether vulnerable functions are executed because source code for the application and packages is not in the graph. [E1]

Input reachability is unknown because no data-flow or runtime information exists. [E2]

Deployed contents and runtime dev tool presence remain unverified because the lockfile does not record a deployed machine and the deployment process is missing from the inputs. [E3][E4]

Potential mitigations such as WAF, sanitization, and configuration are not included in the inputs. [E5]

Vulnerabilities outside the ingested advisories are not checked. [E6]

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

[E1] Vulnerable function use: Application and package source code are not in the graph.
[E2] Input reachability: No data-flow or runtime information exists.
[E3] Deployed contents: The lockfile is not a record of a deployed machine.
[E4] Dev tool presence at runtime: The deployment process is not in the inputs.
[E5] Mitigations: WAF, sanitization, and configuration are not in the inputs.
[E6] Other vulnerabilities: Only the ingested advisories are checked.
[E7] Bundled copy origin: Bundled entries have no resolved or integrity value.
[E8] Override install behavior: The simulation does not run a package manager.
[E9] Advisory completeness: Advisory ranges are taken as published.
[E10] 3 of 804 installed packages are named by the 5 ingested advisories