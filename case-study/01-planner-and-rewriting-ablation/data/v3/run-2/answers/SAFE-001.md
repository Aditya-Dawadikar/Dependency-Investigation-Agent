# What is GHSA-vfvf-mqq8-rwqc?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Advisory GHSA-vfvf-mqq8-rwqc

Label: MODERATE. Summary: Sanitization bypass using HTML Entities in marked
| Package | Rule | Matched copies |
|---|---|---|
| marked | >=0 <0.3.6 | node_modules/marked@0.3.5 |

## Explanation

The advisory GHSA-vfvf-mqq8-rwqc has a general severity label of MODERATE and is aliased as CVE-2016-10531. [E1]

The advisory matched one installed copy, marked@0.3.5, because its version falls within a published affected range. [E1]

The general MODERATE label describes the advisory in general rather than this application. [E1]

An advisory match for marked@0.3.5 shows that an installed version matches a published affected range, but it does not prove that the application is exploitable. [E1]

The evidence does not show whether marked@0.3.5 is reached through a production route or through development dependencies in the lockfile. [E1]

The records do not demonstrate whether the vulnerable code actually runs within the application. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] GHSA-vfvf-mqq8-rwqc: label MODERATE, aliases CVE-2016-10531; matched copies (1): node_modules/marked@0.3.5 (inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.