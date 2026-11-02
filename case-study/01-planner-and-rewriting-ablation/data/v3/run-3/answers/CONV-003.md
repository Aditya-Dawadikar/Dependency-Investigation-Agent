(Taking that as: What if top-level Lodash were 4.17.20?)
Working...

# What if top-level Lodash were 4.17.20?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

6 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| lodash | 4.17.21 | node_modules/grunt-contrib-jshint/node_modules/lodash | 0 |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | 2 |
| lodash | 4.17.21 | node_modules/jshint/node_modules/lodash | 0 |
| lodash | 4.17.11 | node_modules/lodash | 3 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | 3 |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | 1 |

## Hypothetical change

Hypothetical simulation only: node_modules/lodash from 4.17.11 to 4.17.20. Nothing in the graph changed.
Nested copies and dependency edges were not changed, and no package manager was run.

| Measure | Before | After |
|---|---|---|
| Findings | 12 | 11 |
| Affected copies | 7 | 7 |
| Paths to affected copies | 51 | 51 |

Removed (1): node_modules/lodash GHSA-p6mc-m468-83gw
Added (0): none
Unchanged: 11

### Copies that keep findings
- lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm
- lodash@4.17.11 at node_modules/lodash: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm
- lodash@4.13.1 at node_modules/nyc/node_modules/lodash: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw
- lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash: GHSA-35jh-r3h4-6jhm
- marked@0.3.5 at node_modules/marked: GHSA-vfvf-mqq8-rwqc
- underscore@1.8.3 at node_modules/retire/node_modules/underscore: GHSA-cf4h-3jhx-xvhq
- underscore@1.9.1 at node_modules/underscore: GHSA-cf4h-3jhx-xvhq

### Declared range conflicts
- node_modules/cypress declares 4.17.11

## Explanation

A hypothetical change of node_modules/lodash from 4.17.11 to 4.17.20 reduces findings from 12 to 11, removing 1 finding while leaving 11 unchanged. [E1]

This change maintains 7 affected copies and 51 affected paths, while introducing 1 declared range conflict because node_modules/cypress declares 4.17.11. [E1]

The copies that remain affected are lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, and underscore@1.9.1. [E1]

The copy lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash has 2 advisory findings. [E3]

The copy lodash@4.17.11 at node_modules/lodash has 3 advisory findings. [E5]

The copy lodash@4.13.1 at node_modules/nyc/node_modules/lodash has 3 advisory findings. [E6]

The copy lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash has 1 advisory finding. [E7]

No matched advisory exists for lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash or lodash@4.17.21 at node_modules/jshint/node_modules/lodash. [E2][E4]

The specific advisory IDs for the findings on lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, and lodash@2.4.2 were not retrieved. [E3][E5][E6][E7]

An advisory match indicates that an installed version falls within an affected range, but it does not prove that the application is exploitable. [E1][E3][E5][E6][E7]

The evidence does not specify whether these dependency routes are production routes or dev-only routes. [E1][E2][E3][E4][E5][E6][E7]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Incomplete evidence:** Coverage data could not be read, so this evidence is incomplete.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] Hypothetical change of node_modules/lodash from 4.17.11 to 4.17.20: 1 finding removed, 0 added, 11 unchanged; findings 12 to 11, affected copies 7 to 7, affected paths 51 to 51, 1 declared range conflict; still affected: lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, underscore@1.9.1; conflicts: node_modules/cypress declares 4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 3 more)
[E2] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash)
[E3] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; 2 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E4] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash)
[E5] lodash@4.17.11 at node_modules/lodash; 3 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1lodash)
[E6] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; 3 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E7] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; 1 advisory finding, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.
- node_modules/cypress declares 4.17.11, which 4.17.20 does not satisfy.

[llm_verified, 36.6 s, gemini-3.5-flash]