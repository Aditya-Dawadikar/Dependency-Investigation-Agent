# What do these results not establish?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** Rule-based template

## Explanation

Unavailable: get_coverage_limits is unavailable.

Unavailable: get_coverage_limits is unavailable.

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Incomplete evidence:** Coverage data could not be read, so this evidence is incomplete.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.
- **Bundled copy origin:** Bundled entries have no resolved or integrity value.
- **Override install behavior:** The simulation does not run a package manager.
- **Advisory completeness:** Advisory ranges are taken as published.

## Warnings

- Not retrieved: coverage for: What do these results not establish?.