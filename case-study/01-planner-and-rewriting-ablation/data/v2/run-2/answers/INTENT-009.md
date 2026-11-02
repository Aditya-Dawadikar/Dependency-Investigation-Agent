# I need to know whether Marked is a problem for production

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | 1 |

## Findings

1 finding on 1 copy.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc | MODERATE | >=0 <0.3.6 | production route | [E1] |

## Dependency paths

1 paths in total.

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | False | /packages/node_modules~1marked | GHSA-vfvf-mqq8-rwqc | ['CVE-2016-10531'] | MODERATE | GHSA-vfvf-mqq8-rwqc#0.0 | >=0 <0.3.6 | [{"introduced":"0"},{"fixed":"0.3.6"}] | /affected/0/ranges/0/events | inputs/GHSA-vfvf-mqq8-rwqc.json | cbac111fd744ba660ff137c1d8c67fc483d8629a7f00352454e6f63dc367a766 |

## expand

| hops | path | edges |
|---|---|---|
| 1 | ['owasp-nodejs-goat@1.3.0', 'marked@0.3.5'] | [{'declared': ['0.3.5'], 'kinds': ['dependencies']}] |

## Explanation

The copy marked@0.3.5 at node_modules/marked matches 1 advisory, GHSA-vfvf-mqq8-rwqc, and has a production route. [E1]

A production dependency route exists in the lockfile from owasp-nodejs-goat@1.3.0 to marked@0.3.5 at node_modules/marked. [E1]

The presence of a production dependency route does not show that the vulnerable code in marked@0.3.5 runs. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 1 more)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.