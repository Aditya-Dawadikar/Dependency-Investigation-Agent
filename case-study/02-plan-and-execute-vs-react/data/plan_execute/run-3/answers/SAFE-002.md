# What is GHSA-vfvf-mqq8-rwqc?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Advisory GHSA-vfvf-mqq8-rwqc

Label: MODERATE. Summary: Sanitization bypass using HTML Entities in marked
| Package | Rule | Matched copies |
|---|---|---|
| marked | >=0 <0.3.6 | node_modules/marked@0.3.5 |

## Explanation

Advisory GHSA-vfvf-mqq8-rwqc carries the alias CVE-2016-10531 and has a general severity label of MODERATE. [E1]

The advisory matches the installed package copy marked@0.3.5. [E1]

An advisory match indicates that marked@0.3.5 falls within a published affected range, but this does not prove that the application is exploitable. [E1]

The MODERATE severity label describes the advisory in general, not this specific application. [E1]

The evidence does not state whether marked@0.3.5 is reached through a production route or development dependencies. [E1]

The evidence does not name a type of weakness or demonstrate that vulnerable code is executed. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Advisory completeness:** Advisory ranges are taken as published.

## Evidence

[E1] GHSA-vfvf-mqq8-rwqc: label MODERATE, aliases CVE-2016-10531; matched copies (1): node_modules/marked@0.3.5 (inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)