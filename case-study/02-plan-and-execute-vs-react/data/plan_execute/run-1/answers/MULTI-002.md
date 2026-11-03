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

## Direct parents
- node_modules/marked: 1 (application root)
- node_modules/underscore: 1 (application root)
- node_modules/grunt-env/node_modules/lodash: 1 (node_modules/grunt-env)
- node_modules/lodash: 10 (node_modules/async, node_modules/cypress, node_modules/globule, node_modules/grunt-contrib-watch, node_modules/grunt-if/node_modules/jshint, node_modules/grunt-jsbeautifier, node_modules/grunt-legacy-log, node_modules/grunt-legacy-log-utils, node_modules/grunt-legacy-util, node_modules/grunt-retire/node_modules/form-data/node_modules/async)
- node_modules/nyc/node_modules/lodash: 4 (node_modules/nyc/node_modules/babel-generator, node_modules/nyc/node_modules/babel-template, node_modules/nyc/node_modules/babel-traverse, node_modules/nyc/node_modules/babel-types)
- node_modules/zaproxy/node_modules/lodash: 1 (node_modules/zaproxy)
- node_modules/retire/node_modules/underscore: 1 (node_modules/retire)

## Explanation

The package marked@0.3.5 has a production route in the lockfile. [E1]

The package underscore@1.9.1 has a production route in the lockfile. [E2]

The package lodash@4.17.20 is reached through development dependencies in the lockfile. [E3]

The package lodash@4.17.11 is reached through development dependencies in the lockfile. [E4]

The package lodash@4.13.1 is reached through development dependencies in the lockfile. [E5]

The package lodash@2.4.2 is reached through development dependencies in the lockfile. [E6]

The package underscore@1.8.3 is reached through development dependencies in the lockfile. [E7]

The package marked@0.3.5 has a production route in the lockfile and its direct parent is owasp-nodejs-goat@1.3.0. [E1][E8]

The package underscore@1.9.1 has a production route in the lockfile and its direct parent is owasp-nodejs-goat@1.3.0. [E2][E9]

The package lodash@4.17.20 is reached through development dependencies in the lockfile and its direct parent is grunt-env@1.0.1. [E3][E10]

The package lodash@4.17.11 is reached through development dependencies in the lockfile and its direct parents are async@2.6.1, cypress@3.3.1, globule@1.2.1, grunt-contrib-watch@1.1.0, jshint@2.9.7, grunt-jsbeautifier@0.2.13, grunt-legacy-log@2.0.0, grunt-legacy-log-utils@2.0.1, grunt-legacy-util@1.1.1, and async@2.6.1. [E4][E11]

The package lodash@4.13.1 is reached through development dependencies in the lockfile and its direct parents are babel-generator@6.11.4, babel-template@6.9.0, babel-traverse@6.11.4, and babel-types@6.11.1. [E5][E12]

The package lodash@2.4.2 is reached through development dependencies in the lockfile and its direct parent is zaproxy@0.2.0. [E6][E13]

The package underscore@1.8.3 is reached through development dependencies in the lockfile and its direct parent is retire@1.1.6. [E7][E14]

A production route for marked@0.3.5 does not show that the vulnerable code runs or prove that the application is exploitable. [E1]

A production route for underscore@1.9.1 does not show that the vulnerable code runs or prove that the application is exploitable. [E2]

Reaching lodash@4.17.20 through development dependencies in the lockfile does not show that it is harmless. [E3]

Reaching lodash@4.17.11 through development dependencies in the lockfile does not show that it is harmless. [E4]

Reaching lodash@4.13.1 through development dependencies in the lockfile does not show that it is harmless. [E5]

Reaching lodash@2.4.2 through development dependencies in the lockfile does not show that it is harmless. [E6]

Reaching underscore@1.8.3 through development dependencies in the lockfile does not show that it is harmless. [E7]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 direct parent (inputs/package-lock.json /packages/node_modules~1marked; inputs/package-lock.json /packages//dependencies/marked)
[E2] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 direct parent (inputs/package-lock.json /packages/node_modules~1underscore; inputs/package-lock.json /packages//dependencies/underscore)
[E3] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9; 1 direct parent (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1grunt-env/dependencies/lodash)
[E4] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw; 10 direct parents (inputs/package-lock.json /packages/node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1async/dependencies/lodash; and 9 more)
[E5] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw; 4 direct parents (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1babel-generator/dependencies/lodash; and 3 more)
[E6] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 direct parent (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1zaproxy/dependencies/lodash)
[E7] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 direct parent (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/package-lock.json /packages/node_modules~1retire/dependencies/underscore)
[E8] Direct parents of node_modules/marked (1): the application root, owasp-nodejs-goat@1.3.0 (inputs/package-lock.json /packages//dependencies/marked)
[E9] Direct parents of node_modules/underscore (1): the application root, owasp-nodejs-goat@1.3.0 (inputs/package-lock.json /packages//dependencies/underscore)
[E10] Direct parents of node_modules/grunt-env/node_modules/lodash (1): grunt-env@1.0.1 at node_modules/grunt-env (inputs/package-lock.json /packages/node_modules~1grunt-env/dependencies/lodash)
[E11] Direct parents of node_modules/lodash (10): async@2.6.1 at node_modules/async, cypress@3.3.1 at node_modules/cypress, globule@1.2.1 at node_modules/globule, grunt-contrib-watch@1.1.0 at node_modules/grunt-contrib-watch, jshint@2.9.7 at node_modules/grunt-if/node_modules/jshint, grunt-jsbeautifier@0.2.13 at node_modules/grunt-jsbeautifier, grunt-legacy-log@2.0.0 at node_modules/grunt-legacy-log, grunt-legacy-log-utils@2.0.1 at node_modules/grunt-legacy-log-utils, grunt-legacy-util@1.1.1 at node_modules/grunt-legacy-util, async@2.6.1 at node_modules/grunt-retire/node_modules/form-data/node_modules/async (inputs/package-lock.json /packages/node_modules~1async/dependencies/lodash; inputs/package-lock.json /packages/node_modules~1cypress/dependencies/lodash; and 8 more)
[E12] Direct parents of node_modules/nyc/node_modules/lodash (4): babel-generator@6.11.4 at node_modules/nyc/node_modules/babel-generator, babel-template@6.9.0 at node_modules/nyc/node_modules/babel-template, babel-traverse@6.11.4 at node_modules/nyc/node_modules/babel-traverse, babel-types@6.11.1 at node_modules/nyc/node_modules/babel-types (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1babel-generator/dependencies/lodash; inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1babel-template/dependencies/lodash; and 2 more)
[E13] Direct parents of node_modules/zaproxy/node_modules/lodash (1): zaproxy@0.2.0 at node_modules/zaproxy (inputs/package-lock.json /packages/node_modules~1zaproxy/dependencies/lodash)
[E14] Direct parents of node_modules/retire/node_modules/underscore (1): retire@1.1.6 at node_modules/retire (inputs/package-lock.json /packages/node_modules~1retire/dependencies/underscore)