# What if top-level Lodash were 4.17.21?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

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

Changing node_modules/lodash from 4.17.11 to 4.17.21 removes 3 findings, adds 0 findings, and leaves 9 findings unchanged. [E1]

This hypothetical change reduces findings from 12 to 9, affected copies from 7 to 6, and affected paths from 51 to 17 while resulting in 1 declared range conflict. [E1]

The packages that remain affected are lodash@4.17.20, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, and underscore@1.9.1. [E1]

A conflict arises because node_modules/cypress declares 4.17.11, which is not satisfied by 4.17.21. [E1]

The evidence does not establish whether application runtime execution is impacted by this change. [E1]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Override install behavior:** The simulation does not run a package manager.
- **Other vulnerabilities:** Only the ingested advisories are checked.
- **Vulnerable function use:** Application and package source code are not in the graph.

## Evidence

[E1] Hypothetical change of node_modules/lodash from 4.17.11 to 4.17.21: 3 findings removed, 0 added, 9 unchanged; findings 12 to 9, affected copies 7 to 6, affected paths 51 to 17, 1 declared range conflict; still affected: lodash@4.17.20, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, underscore@1.9.1; conflicts: node_modules/cypress declares 4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 3 more)

## Warnings

- node_modules/cypress declares 4.17.11, which 4.17.21 does not satisfy.
# Which installed copies of lodash, marked, and underscore are affected by the selected advisories? Explain how each affected copy enters the application, with a dependency path that supports the finding.

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

9 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| lodash | 4.17.21 | node_modules/grunt-contrib-jshint/node_modules/lodash | 0 |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | 2 |
| lodash | 4.17.21 | node_modules/jshint/node_modules/lodash | 0 |
| lodash | 4.17.11 | node_modules/lodash | 3 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | 3 |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | 1 |
| marked | 0.3.5 | node_modules/marked | 1 |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | 1 |
| underscore | 1.9.1 | node_modules/underscore | 1 |

No ingested advisory matched: node_modules/grunt-contrib-jshint/node_modules/lodash, node_modules/jshint/node_modules/lodash.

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

## Dependency paths

51 paths in total.

### node_modules/grunt-env/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20

### node_modules/lodash
Showing 5 of 34 paths.
- owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > cypress@3.3.1 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > grunt-contrib-watch@1.1.0 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > grunt-jsbeautifier@0.2.13 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > grunt-contrib-watch@1.1.0 > async@2.6.1 > lodash@4.17.11

### node_modules/nyc/node_modules/lodash
Showing 5 of 12 paths.
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-template@6.9.0 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-traverse@6.11.4 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-types@6.11.1 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > babel-types@6.11.1 > lodash@4.13.1

### node_modules/zaproxy/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

### node_modules/retire/node_modules/underscore
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3

### node_modules/underscore
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > underscore@1.9.1

## Explanation

The installed copies lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, and lodash@2.4.2 match published advisories and are reached through development dependencies in the lockfile. [E1][E2][E3][E4]

The copy marked@0.3.5 matches a published advisory and has a production route in the lockfile. [E5]

The copy underscore@1.8.3 matches a published advisory and is reached through development dependencies in the lockfile. [E6]

The copy underscore@1.9.1 matches a published advisory and has a production route in the lockfile. [E7]

For lodash@4.17.21, no ingested advisory matched. [E8][E9]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile via owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile via owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile via owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile via owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2. [E4]

The copy marked@0.3.5 has a production route in the lockfile via owasp-nodejs-goat@1.3.0 > marked@0.3.5. [E5]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile via owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3. [E6]

The copy underscore@1.9.1 has a production route in the lockfile via owasp-nodejs-goat@1.3.0 > underscore@1.9.1. [E7]

An advisory match for lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, or underscore@1.9.1 does not prove that the application is exploitable. [E1][E2][E3][E4][E5][E6][E7]

A production route for marked@0.3.5 or underscore@1.9.1 does not show that the vulnerable code runs. [E5][E7]

The dev-only copies lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, and underscore@1.8.3 are reached through development dependencies in the lockfile, which is not shown to be harmless. [E1][E2][E3][E4][E6]

For lodash@4.17.21, a missing finding means only that no ingested advisory matched. [E8][E9]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 3 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 34 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 143 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 12 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 109 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events; and 2 more)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 1 more)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3 (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 3 more)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > underscore@1.9.1 (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 1 more)
[E8] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash)
[E9] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash)