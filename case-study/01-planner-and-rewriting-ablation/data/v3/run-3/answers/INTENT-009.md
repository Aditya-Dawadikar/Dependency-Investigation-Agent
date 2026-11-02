# I need to know whether Marked is a problem for production

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | 1 |

## expand

| package | version | install_path | dev_only | bundled | direct_parents | findings |
|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | False | False | 1 | 1 |

## Findings

1 finding on 1 copy.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc | MODERATE | >=0 <0.3.6 | production route | [E1] |

## Explanation

The package copy marked@0.3.5 is installed at node_modules/marked via a production route and has 1 advisory, GHSA-vfvf-mqq8-rwqc. [E1]

A production route in the lockfile exists for marked@0.3.5, confirming a production dependency route. [E1]

The advisory match for marked@0.3.5 means its installed version falls within a published affected range, though this does not prove the application is exploitable. [E1]

The evidence for marked@0.3.5 on a production route does not show whether the vulnerable code actually runs. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.