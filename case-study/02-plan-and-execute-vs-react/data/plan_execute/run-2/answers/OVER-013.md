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

Hypothetically updating node_modules/lodash from 4.17.11 to 4.17.21 removes 3 findings, adds 0 findings, and leaves 9 findings unchanged. [E1]

This change reduces total findings from 12 to 9, affected copies from 7 to 6, and affected paths from 51 to 17, while creating 1 declared range conflict. [E1]

A declared range conflict occurs because node_modules/cypress declares 4.17.11. [E1]

The copies that remain affected after the change are lodash@4.17.20, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, and underscore@1.9.1. [E1]

The evidence does not state whether lodash@4.17.20, lodash@4.13.1, lodash@2.4.2, marked@0.3.5, underscore@1.8.3, or underscore@1.9.1 are reached through a production route or development dependencies in the lockfile. [E1]

The evidence does not prove the application is exploitable or show that vulnerable code runs. [E1]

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

The dev-only copy lodash@4.17.20 is matched by advisories GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. [E1]

The dev-only copy lodash@4.17.11 is matched by advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E2]

The dev-only copy lodash@4.13.1 is matched by advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E3]

The dev-only copy lodash@2.4.2 is matched by advisory GHSA-35jh-r3h4-6jhm. [E4]

The production route copy marked@0.3.5 is matched by advisory GHSA-vfvf-mqq8-rwqc. [E5]

The dev-only copy underscore@1.8.3 is matched by advisory GHSA-cf4h-3jhx-xvhq. [E6]

The production route copy underscore@1.9.1 is matched by advisory GHSA-cf4h-3jhx-xvhq. [E7]

The dev-only copy lodash@4.17.20 is reached through development dependencies in the lockfile via shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 along 1 dependency path. [E1]

The dev-only copy lodash@4.17.11 is reached through development dependencies in the lockfile via shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 across 34 dependency paths. [E2]

The dev-only copy lodash@4.13.1 is reached through development dependencies in the lockfile via shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 across 12 dependency paths. [E3]

The dev-only copy lodash@2.4.2 is reached through development dependencies in the lockfile via shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 along 1 dependency path. [E4]

The production route copy marked@0.3.5 enters via a production dependency route in the lockfile along shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 across 1 dependency path. [E5]

The dev-only copy underscore@1.8.3 is reached through development dependencies in the lockfile via shortest path owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3 along 1 dependency path. [E6]

The production route copy underscore@1.9.1 enters via a production dependency route in the lockfile along shortest path owasp-nodejs-goat@1.3.0 > underscore@1.9.1 across 1 dependency path. [E7]

For the production route copy marked@0.3.5, having a production dependency route in the lockfile does not show that the vulnerable code runs, nor does an advisory match prove the application is exploitable. [E5]

For the production route copy underscore@1.9.1, having a production dependency route in the lockfile does not show that the vulnerable code runs, nor does an advisory match prove the application is exploitable. [E7]

For the dev-only copy lodash@4.17.20, being reached through development dependencies in the lockfile is not shown to be harmless, nor does matching an advisory prove exploitability. [E1]

For the dev-only copy lodash@4.17.11, being reached through development dependencies in the lockfile is not shown to be harmless, nor does matching an advisory prove exploitability. [E2]

For the dev-only copy lodash@4.13.1, being reached through development dependencies in the lockfile is not shown to be harmless, nor does matching an advisory prove exploitability. [E3]

For the dev-only copy lodash@2.4.2, being reached through development dependencies in the lockfile is not shown to be harmless, nor does matching an advisory prove exploitability. [E4]

For the dev-only copy underscore@1.8.3, being reached through development dependencies in the lockfile is not shown to be harmless, nor does matching an advisory prove exploitability. [E6]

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