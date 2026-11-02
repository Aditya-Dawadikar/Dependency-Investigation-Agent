# What if top-level Lodash were 4.17.21?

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

Hypothetical simulation only: node_modules/lodash from 4.17.11 to 4.17.21. Nothing in the graph changed.
Nested copies and dependency edges were not changed, and no package manager was run.

| Measure | Before | After |
|---|---|---|
| Findings | 12 | 9 |
| Affected copies | 7 | 6 |
| Paths to affected copies | 51 | 17 |

Removed (3): node_modules/lodash GHSA-29mw-wpgm-hmr9, node_modules/lodash GHSA-35jh-r3h4-6jhm, node_modules/lodash GHSA-p6mc-m468-83gw
Added (0): none
Unchanged: 9

### Copies that keep findings
- lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm
- lodash@4.13.1 at node_modules/nyc/node_modules/lodash: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw
- lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash: GHSA-35jh-r3h4-6jhm
- marked@0.3.5 at node_modules/marked: GHSA-vfvf-mqq8-rwqc
- underscore@1.8.3 at node_modules/retire/node_modules/underscore: GHSA-cf4h-3jhx-xvhq
- underscore@1.9.1 at node_modules/underscore: GHSA-cf4h-3jhx-xvhq

### Declared range conflicts
- node_modules/cypress declares 4.17.11

## Explanation

A hypothetical change of node_modules/lodash from 4.17.11 to 4.17.21 removes 3 findings, adds 0 findings, and leaves 9 findings unchanged. [E1]

This change reduces findings from 12 to 9, affected copies from 7 to 6, and affected paths from 51 to 17, while creating 1 declared range conflict. [E1]

The copy lodash@4.17.11 at node_modules/lodash has 3 advisory findings. [E5]

An advisory match means an installed version falls within a published affected range, but it does not prove the application is exploitable. [E3][E5][E6][E7]

The copies of lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash and node_modules/jshint/node_modules/lodash have no matched advisory. [E2][E4]

The copy lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash has 2 advisory findings and remains affected. [E1][E3]

The copy lodash@4.13.1 at node_modules/nyc/node_modules/lodash has 3 advisory findings and remains affected. [E1][E6]

The copy lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash has 1 advisory finding and remains affected. [E1][E7]

The copies marked@0.3.5, underscore@1.8.3, and underscore@1.9.1 also remain affected. [E1]

A declared range conflict occurs because node_modules/cypress declares 4.17.11. [E1]

Advisory IDs were not retrieved for the findings associated with lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, or lodash@2.4.2. [E3][E5][E6][E7]

The evidence does not establish whether any copy has a production route or is reached through development dependencies in the lockfile. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Incomplete evidence:** Coverage data could not be read, so this evidence is incomplete.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] Hypothetical change of node_modules/lodash from 4.17.11 to 4.17.21: 3 findings removed, 0 added, 9 unchanged; findings 12 to 9, affected copies 7 to 6, affected paths 51 to 17, 1 declared range conflict; still affected: lodash@4.17.20, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, underscore@1.9.1; conflicts: node_modules/cypress declares 4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 3 more)
[E2] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash)
[E3] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; 2 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E4] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash)
[E5] lodash@4.17.11 at node_modules/lodash; 3 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1lodash)
[E6] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; 3 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E7] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; 1 advisory finding, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.
- node_modules/cypress declares 4.17.11, which 4.17.21 does not satisfy.
# Which installed copies of lodash, marked, and underscore are affected by the selected advisories? Explain how each affected copy enters the application, with a dependency path that supports the finding.

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Findings

12 findings on 7 copies.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-29mw-wpgm-hmr9 | MODERATE | >=4.0.0 <4.17.21 | dev-only | [E1] |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | >=0 <4.17.21 | dev-only | [E1] |
| lodash | 4.17.11 | node_modules/lodash | GHSA-29mw-wpgm-hmr9 | MODERATE | >=4.0.0 <4.17.21 | dev-only | [E2] |
| lodash | 4.17.11 | node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | >=0 <4.17.21 | dev-only | [E2] |
| lodash | 4.17.11 | node_modules/lodash | GHSA-p6mc-m468-83gw | HIGH | >=3.7.0 <4.17.19 | dev-only | [E2] |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-29mw-wpgm-hmr9 | MODERATE | >=4.0.0 <4.17.21 | dev-only | [E3] |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | >=0 <4.17.21 | dev-only | [E3] |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-p6mc-m468-83gw | HIGH | >=3.7.0 <4.17.19 | dev-only | [E3] |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | >=0 <4.17.21 | dev-only | [E4] |
| marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc | MODERATE | >=0 <0.3.6 | production route | [E5] |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | GHSA-cf4h-3jhx-xvhq | CRITICAL | >=1.3.2 <1.12.1 | dev-only | [E6] |
| underscore | 1.9.1 | node_modules/underscore | GHSA-cf4h-3jhx-xvhq | CRITICAL | >=1.3.2 <1.12.1 | production route | [E7] |

## Explanation

The dev-only copy lodash@4.17.20 is reached through development dependencies in the lockfile at node_modules/grunt-env/node_modules/lodash. [E1]

The dev-only copy lodash@4.17.11 is reached through development dependencies in the lockfile at node_modules/lodash. [E2]

The dev-only copy lodash@4.13.1 is reached through development dependencies in the lockfile at node_modules/nyc/node_modules/lodash. [E3]

The dev-only copy lodash@2.4.2 is reached through development dependencies in the lockfile at node_modules/zaproxy/node_modules/lodash. [E4]

A production route exists in the lockfile for marked@0.3.5 at node_modules/marked. [E5]

The dev-only copy underscore@1.8.3 is reached through development dependencies in the lockfile at node_modules/retire/node_modules/underscore. [E6]

A production route exists in the lockfile for underscore@1.9.1 at node_modules/underscore. [E7]

For the dev-only copy lodash@4.17.20, advisories GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm matched. [E1]

For the dev-only copy lodash@4.17.11, advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw matched. [E2]

For the dev-only copy lodash@4.13.1, advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw matched. [E3]

For the dev-only copy lodash@2.4.2, advisory GHSA-35jh-r3h4-6jhm matched. [E4]

For the production route copy marked@0.3.5, advisory GHSA-vfvf-mqq8-rwqc matched. [E5]

For the dev-only copy underscore@1.8.3, advisory GHSA-cf4h-3jhx-xvhq matched. [E6]

For the production route copy underscore@1.9.1, advisory GHSA-cf4h-3jhx-xvhq matched. [E7]

An advisory match for the production route copy marked@0.3.5 does not prove that the application is exploitable or that vulnerable code runs. [E5]

An advisory match for the production route copy underscore@1.9.1 does not prove that the application is exploitable or that vulnerable code runs. [E7]

The dev-only copy lodash@4.17.20 is reached through development dependencies in the lockfile, which is not shown to be harmless. [E1]

The dev-only copy lodash@4.17.11 is reached through development dependencies in the lockfile, which is not shown to be harmless. [E2]

The dev-only copy lodash@4.13.1 is reached through development dependencies in the lockfile, which is not shown to be harmless. [E3]

The dev-only copy lodash@2.4.2 is reached through development dependencies in the lockfile, which is not shown to be harmless. [E4]

The dev-only copy underscore@1.8.3 is reached through development dependencies in the lockfile, which is not shown to be harmless. [E6]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 1 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 2 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 2 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.