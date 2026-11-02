# What do these results not establish?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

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

## expand

| package | version | install_path | findings | bundled | has_resolved_url | has_integrity |
|---|---|---|---|---|---|---|
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | 3 | True | False | False |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | 2 | False | True | True |
| lodash | 4.17.11 | node_modules/lodash | 3 | False | True | True |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | 1 | False | True | True |
| marked | 0.3.5 | node_modules/marked | 1 | False | True | True |

## Explanation

The records establish that 1 of 7 affected copies lacks resolved and integrity values at node_modules/nyc/node_modules/lodash. [E1]

An advisory match for the affected copy at node_modules/nyc/node_modules/lodash does not prove that the application is exploitable. [E1]

The records do not establish resolved and integrity values for 1 of 7 affected copies at node_modules/nyc/node_modules/lodash. [E1]

The records do not establish whether vulnerable code runs for the copy at node_modules/nyc/node_modules/lodash. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Incomplete evidence:** Coverage data could not be read, so this evidence is incomplete.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] 1 of 7 affected copies lack resolved and integrity values: node_modules/nyc/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; and 5 more)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.
- expand shows 5 of 7 rows.