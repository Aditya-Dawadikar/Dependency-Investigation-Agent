# What if top-level Lodash were 4.17.21?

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

## Production exposure

2 matched copies have a production dependency route. 5 matched copies are dev-only in the lockfile.

| Exposure | Package | Version | Install path | Advisories |
|---|---|---|---|---|
| production_path | marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc (MODERATE) |
| production_path | underscore | 1.9.1 | node_modules/underscore | GHSA-cf4h-3jhx-xvhq (CRITICAL) |
| dev_only | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE) |
| dev_only | lodash | 4.17.11 | node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH) |
| dev_only | underscore | 1.8.3 | node_modules/retire/node_modules/underscore | GHSA-cf4h-3jhx-xvhq (CRITICAL) |

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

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

No ingested advisory matched: node_modules/grunt-contrib-jshint/node_modules/lodash, node_modules/jshint/node_modules/lodash.

## Dependency paths

50 paths in total.

### node_modules/grunt-contrib-jshint/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21

### node_modules/grunt-env/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20

### node_modules/jshint/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21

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

## Direct parents
- node_modules/grunt-contrib-jshint/node_modules/lodash: 1 (node_modules/grunt-contrib-jshint/node_modules/jshint)
- node_modules/grunt-env/node_modules/lodash: 1 (node_modules/grunt-env)
- node_modules/jshint/node_modules/lodash: 1 (node_modules/jshint)
- node_modules/lodash: 10 (node_modules/async, node_modules/cypress, node_modules/globule, node_modules/grunt-contrib-watch, node_modules/grunt-if/node_modules/jshint, node_modules/grunt-jsbeautifier, node_modules/grunt-legacy-log, node_modules/grunt-legacy-log-utils, node_modules/grunt-legacy-util, node_modules/grunt-retire/node_modules/form-data/node_modules/async)
- node_modules/nyc/node_modules/lodash: 4 (node_modules/nyc/node_modules/babel-generator, node_modules/nyc/node_modules/babel-template, node_modules/nyc/node_modules/babel-traverse, node_modules/nyc/node_modules/babel-types)
- node_modules/zaproxy/node_modules/lodash: 1 (node_modules/zaproxy)

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## Explanation

The evidence does not answer what would happen if top-level lodash were updated because the simulation does not run a package manager. [E17]

The current copy lodash@4.17.11 is reached through development dependencies in the lockfile and matches advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E2]

The installed copies of lodash@4.17.21 have no matched advisory. [E8][E9]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile and matches GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E2]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile and matches GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. [E1]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile and matches GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile and matches GHSA-35jh-r3h4-6jhm. [E4]

For marked@0.3.5, a production dependency route exists in the lockfile with advisory GHSA-vfvf-mqq8-rwqc. [E5]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile and matches GHSA-cf4h-3jhx-xvhq. [E6]

For underscore@1.9.1, a production dependency route exists in the lockfile with advisory GHSA-cf4h-3jhx-xvhq. [E7]

An advisory match for lodash@4.17.11 does not prove that the application is exploitable. [E2]

A production dependency route for marked@0.3.5 does not show that the vulnerable code runs. [E5]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile and is not shown to be harmless. [E1]

A missing advisory match for lodash@4.17.21 means only that no ingested advisory matched. [E8][E9][E15]

Application source code and runtime data-flow information are not present in the graph. [E10][E11]

The lockfile is not a record of a deployed machine and the deployment process is unknown. [E12][E13]

Mitigations such as sanitization or configuration are not provided in the inputs. [E14]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 4 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 34 dependency paths; 10 direct parents; shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 153 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 12 dependency paths; 4 direct parents; shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 113 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events; and 3 more)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)
[E8] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-contrib-jshint; and 3 more)
[E9] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/jshint; and 2 more)
[E10] Vulnerable function use: Application and package source code are not in the graph.
[E11] Input reachability: No data-flow or runtime information exists.
[E12] Deployed contents: The lockfile is not a record of a deployed machine.
[E13] Dev tool presence at runtime: The deployment process is not in the inputs.
[E14] Mitigations: WAF, sanitization, and configuration are not in the inputs.
[E15] Other vulnerabilities: Only the ingested advisories are checked.
[E16] Bundled copy origin: Bundled entries have no resolved or integrity value.
[E17] Override install behavior: The simulation does not run a package manager.
[E18] Advisory completeness: Advisory ranges are taken as published.
[E19] 3 of 804 installed packages are named by the 5 ingested advisories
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

## Production exposure

2 matched copies have a production dependency route. 5 matched copies are dev-only in the lockfile.

| Exposure | Package | Version | Install path | Advisories |
|---|---|---|---|---|
| production_path | marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc (MODERATE) |
| production_path | underscore | 1.9.1 | node_modules/underscore | GHSA-cf4h-3jhx-xvhq (CRITICAL) |
| dev_only | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE) |
| dev_only | lodash | 4.17.11 | node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH) |
| dev_only | underscore | 1.8.3 | node_modules/retire/node_modules/underscore | GHSA-cf4h-3jhx-xvhq (CRITICAL) |

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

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

52 paths in total.

### node_modules/grunt-contrib-jshint/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21

### node_modules/grunt-env/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20

### node_modules/jshint/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21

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

## Direct parents
- node_modules/grunt-contrib-jshint/node_modules/lodash: 1 (node_modules/grunt-contrib-jshint/node_modules/jshint)
- node_modules/grunt-env/node_modules/lodash: 1 (node_modules/grunt-env)
- node_modules/jshint/node_modules/lodash: 1 (node_modules/jshint)
- node_modules/lodash: 10 (node_modules/async, node_modules/cypress, node_modules/globule, node_modules/grunt-contrib-watch, node_modules/grunt-if/node_modules/jshint, node_modules/grunt-jsbeautifier, node_modules/grunt-legacy-log, node_modules/grunt-legacy-log-utils, node_modules/grunt-legacy-util, node_modules/grunt-retire/node_modules/form-data/node_modules/async)
- node_modules/nyc/node_modules/lodash: 4 (node_modules/nyc/node_modules/babel-generator, node_modules/nyc/node_modules/babel-template, node_modules/nyc/node_modules/babel-traverse, node_modules/nyc/node_modules/babel-types)
- node_modules/zaproxy/node_modules/lodash: 1 (node_modules/zaproxy)
- node_modules/marked: 1 (application root)
- node_modules/retire/node_modules/underscore: 1 (node_modules/retire)

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## get_direct_dependencies

[]

## Explanation

Out of 804 installed packages, 3 packages are named by the 5 ingested advisories. [E19]

An advisory match means an installed version falls within a published affected range, but it does not prove that the application is exploitable. [E18]

The copy marked@0.3.5 has a production route in the lockfile following the path owasp-nodejs-goat@1.3.0 > marked@0.3.5. [E5]

The copy underscore@1.9.1 has a production route in the lockfile. [E7]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile following the path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile following the path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile following the path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile following the path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2. [E4]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile following the path owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3. [E6]

A production route in the lockfile does not demonstrate that vulnerable code runs. [E5][E7]

Being reached through development dependencies in the lockfile does not show that a package copy is harmless. [E1][E2][E3][E4][E6]

Application and package source code are not present to confirm vulnerable function usage. [E10]

No data-flow or runtime information exists to verify input reachability. [E11]

The lockfile is not a record of a deployed machine, deployment process inputs are absent, and mitigations are not recorded. [E12][E13][E14]

Only ingested advisories were evaluated, and package manager execution was not simulated. [E15][E17]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 4 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 34 dependency paths; 10 direct parents; shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 153 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 12 dependency paths; 4 direct parents; shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 113 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events; and 3 more)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 2 more)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3 (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 4 more)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)
[E8] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-contrib-jshint; and 3 more)
[E9] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory; 1 dependency path; 1 direct parent; shortest path owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/jshint; and 2 more)
[E10] Vulnerable function use: Application and package source code are not in the graph.
[E11] Input reachability: No data-flow or runtime information exists.
[E12] Deployed contents: The lockfile is not a record of a deployed machine.
[E13] Dev tool presence at runtime: The deployment process is not in the inputs.
[E14] Mitigations: WAF, sanitization, and configuration are not in the inputs.
[E15] Other vulnerabilities: Only the ingested advisories are checked.
[E16] Bundled copy origin: Bundled entries have no resolved or integrity value.
[E17] Override install behavior: The simulation does not run a package manager.
[E18] Advisory completeness: Advisory ranges are taken as published.
[E19] 3 of 804 installed packages are named by the 5 ingested advisories