# What is GHSA-vfvf-mqq8-rwqc?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Advisory GHSA-vfvf-mqq8-rwqc

Label: MODERATE. Summary: Sanitization bypass using HTML Entities in marked
| Package | Rule | Matched copies |
|---|---|---|
| marked | >=0 <0.3.6 | node_modules/marked@0.3.5 |

## Explanation

The advisory GHSA-vfvf-mqq8-rwqc, which has the alias CVE-2016-10531 and the label MODERATE, matched one copy of marked@0.3.5. [E1]

The advisory match indicates that the installed copy marked@0.3.5 falls within a published affected range. [E1]

The MODERATE label describes the advisory in general, not this specific application. [E1]

It remains uncertain whether the vulnerable code in marked@0.3.5 runs. [E1]

The evidence does not show whether marked@0.3.5 is on a production route or reached through development dependencies in the lockfile. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] GHSA-vfvf-mqq8-rwqc: label MODERATE, aliases CVE-2016-10531; matched copies (1): node_modules/marked@0.3.5 (inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.