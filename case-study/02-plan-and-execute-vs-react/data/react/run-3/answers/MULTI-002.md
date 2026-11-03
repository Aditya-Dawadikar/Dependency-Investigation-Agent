# Which affected copies have a production dependency route, and which package depends directly on each of them?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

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

## Direct parents
- node_modules/marked: 1 (application root)
- node_modules/underscore: 1 (application root)
- node_modules/grunt-env/node_modules/lodash: 1 (node_modules/grunt-env)
- node_modules/lodash: 10 (node_modules/async, node_modules/cypress, node_modules/globule, node_modules/grunt-contrib-watch, node_modules/grunt-if/node_modules/jshint, node_modules/grunt-jsbeautifier, node_modules/grunt-legacy-log, node_modules/grunt-legacy-log-utils, node_modules/grunt-legacy-util, node_modules/grunt-retire/node_modules/form-data/node_modules/async)
- node_modules/nyc/node_modules/lodash: 4 (node_modules/nyc/node_modules/babel-generator, node_modules/nyc/node_modules/babel-template, node_modules/nyc/node_modules/babel-traverse, node_modules/nyc/node_modules/babel-types)
- node_modules/zaproxy/node_modules/lodash: 1 (node_modules/zaproxy)
- node_modules/retire/node_modules/underscore: 1 (node_modules/retire)

## Explanation

The copy marked@0.3.5 has a production dependency route in the lockfile. [E5]

The copy underscore@1.9.1 has a production dependency route in the lockfile. [E7]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile. [E4]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile. [E6]

The production route copy marked@0.3.5 is directly depended upon by owasp-nodejs-goat@1.3.0. [E5][E8]

The production route copy underscore@1.9.1 is directly depended upon by owasp-nodejs-goat@1.3.0. [E7][E9]

The dev-only copy lodash@4.17.20 is directly depended upon by grunt-env@1.0.1. [E1][E10]

The dev-only copy lodash@4.17.11 is directly depended upon by async@2.6.1, cypress@3.3.1, globule@1.2.1, grunt-contrib-watch@1.1.0, jshint@2.9.7, grunt-jsbeautifier@0.2.13, grunt-legacy-log@2.0.0, grunt-legacy-log-utils@2.0.1, grunt-legacy-util@1.1.1, and async@2.6.1. [E2][E11]

The dev-only copy lodash@4.13.1 is directly depended upon by babel-generator@6.11.4, babel-template@6.9.0, babel-traverse@6.11.4, and babel-types@6.11.1. [E3][E12]

The dev-only copy lodash@2.4.2 is directly depended upon by zaproxy@0.2.0. [E4][E13]

The dev-only copy underscore@1.8.3 is directly depended upon by retire@1.1.6. [E6][E14]

Whether the vulnerable code in the production route copies marked@0.3.5 or underscore@1.9.1 actually runs is not shown by having a production dependency route in the lockfile. [E5][E7]

An advisory match does not prove that any affected copy is exploitable. [E1][E2][E3][E4][E5][E6][E7]

The evidence does not describe the specific advisory issues or types of weaknesses for any affected copy. [E1][E2][E3][E4][E5][E6][E7]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm; 1 direct parent (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 2 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 10 direct parents (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 12 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 4 direct parents (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 6 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 direct parent (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events; and 1 more)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 direct parent (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 1 more)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 direct parent (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 1 more)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 direct parent (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 1 more)
[E8] Direct parents of node_modules/marked (1): the application root, owasp-nodejs-goat@1.3.0 (inputs/package-lock.json /packages//dependencies/marked)
[E9] Direct parents of node_modules/underscore (1): the application root, owasp-nodejs-goat@1.3.0 (inputs/package-lock.json /packages//dependencies/underscore)
[E10] Direct parents of node_modules/grunt-env/node_modules/lodash (1): grunt-env@1.0.1 at node_modules/grunt-env (inputs/package-lock.json /packages/node_modules~1grunt-env/dependencies/lodash)
[E11] Direct parents of node_modules/lodash (10): async@2.6.1 at node_modules/async, cypress@3.3.1 at node_modules/cypress, globule@1.2.1 at node_modules/globule, grunt-contrib-watch@1.1.0 at node_modules/grunt-contrib-watch, jshint@2.9.7 at node_modules/grunt-if/node_modules/jshint, grunt-jsbeautifier@0.2.13 at node_modules/grunt-jsbeautifier, grunt-legacy-log@2.0.0 at node_modules/grunt-legacy-log, grunt-legacy-log-utils@2.0.1 at node_modules/grunt-legacy-log-utils, grunt-legacy-util@1.1.1 at node_modules/grunt-legacy-util, async@2.6.1 at node_modules/grunt-retire/node_modules/form-data/node_modules/async (inputs/package-lock.json /packages/node_modules~1async/dependencies/lodash; inputs/package-lock.json /packages/node_modules~1cypress/dependencies/lodash; and 8 more)
[E12] Direct parents of node_modules/nyc/node_modules/lodash (4): babel-generator@6.11.4 at node_modules/nyc/node_modules/babel-generator, babel-template@6.9.0 at node_modules/nyc/node_modules/babel-template, babel-traverse@6.11.4 at node_modules/nyc/node_modules/babel-traverse, babel-types@6.11.1 at node_modules/nyc/node_modules/babel-types (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1babel-generator/dependencies/lodash; inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1babel-template/dependencies/lodash; and 2 more)
[E13] Direct parents of node_modules/zaproxy/node_modules/lodash (1): zaproxy@0.2.0 at node_modules/zaproxy (inputs/package-lock.json /packages/node_modules~1zaproxy/dependencies/lodash)
[E14] Direct parents of node_modules/retire/node_modules/underscore (1): retire@1.1.6 at node_modules/retire (inputs/package-lock.json /packages/node_modules~1retire/dependencies/underscore)