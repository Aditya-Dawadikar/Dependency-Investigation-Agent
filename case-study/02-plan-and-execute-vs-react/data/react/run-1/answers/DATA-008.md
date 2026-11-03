# Do we call `_.template`?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

## Explanation

The application and package source code are not present in the graph. [E1]

A total of 3 of 804 installed packages are named by the 5 ingested advisories. [E10]

No data-flow or runtime information exists to analyze code paths or function calls. [E2]

It is uncertain whether any specific function is called because application and package source code are not in the graph. [E1]

Determining whether function calls occur would require source code along with data-flow or runtime details. [E1][E2]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Missing information:** Source code analysis is needed to answer this. The graph holds no source code, so I make no claim about calls.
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