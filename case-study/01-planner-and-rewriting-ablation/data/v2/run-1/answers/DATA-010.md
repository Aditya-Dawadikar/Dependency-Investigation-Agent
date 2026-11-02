# Is Lodash in the production image?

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

## expand

| exposure | package | version | install_path | lockfile_dev_flag | advisories | example_route |
|---|---|---|---|---|---|---|
| production_path | marked | 0.3.5 | node_modules/marked | False | ['GHSA-vfvf-mqq8-rwqc (MODERATE)'] | ['owasp-nodejs-goat@1.3.0', 'marked@0.3.5'] |
| production_path | underscore | 1.9.1 | node_modules/underscore | False | ['GHSA-cf4h-3jhx-xvhq (CRITICAL)'] | ['owasp-nodejs-goat@1.3.0', 'underscore@1.9.1'] |
| dev_only | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)', 'GHSA-29mw-wpgm-hmr9 (MODERATE)'] | None |
| dev_only | lodash | 4.17.11 | node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)', 'GHSA-29mw-wpgm-hmr9 (MODERATE)', 'GHSA-p6mc-m468-83gw (HIGH)'] | None |
| dev_only | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)', 'GHSA-29mw-wpgm-hmr9 (MODERATE)', 'GHSA-p6mc-m468-83gw (HIGH)'] | None |

## expand

| exposure | package | version | install_path | lockfile_dev_flag | advisories | example_route |
|---|---|---|---|---|---|---|
| production_path | marked | 0.3.5 | node_modules/marked | False | ['GHSA-vfvf-mqq8-rwqc (MODERATE)'] | ['owasp-nodejs-goat@1.3.0', 'marked@0.3.5'] |
| production_path | underscore | 1.9.1 | node_modules/underscore | False | ['GHSA-cf4h-3jhx-xvhq (CRITICAL)'] | ['owasp-nodejs-goat@1.3.0', 'underscore@1.9.1'] |
| dev_only | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)', 'GHSA-29mw-wpgm-hmr9 (MODERATE)'] | None |
| dev_only | lodash | 4.17.11 | node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)', 'GHSA-29mw-wpgm-hmr9 (MODERATE)', 'GHSA-p6mc-m468-83gw (HIGH)'] | None |
| dev_only | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)', 'GHSA-29mw-wpgm-hmr9 (MODERATE)', 'GHSA-p6mc-m468-83gw (HIGH)'] | None |
| dev_only | lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | True | ['GHSA-35jh-r3h4-6jhm (HIGH)'] | None |
| dev_only | underscore | 1.8.3 | node_modules/retire/node_modules/underscore | True | ['GHSA-cf4h-3jhx-xvhq (CRITICAL)'] | None |

## Explanation

The dependency marked@0.3.5 is reached through a production route in the lockfile. [E1]

The dependency underscore@1.9.1 is reached through a production route in the lockfile. [E2]

The dependency lodash@4.17.20 is reached through development dependencies in the lockfile. [E3]

The dependency lodash@4.17.11 is reached through development dependencies in the lockfile. [E4]

The dependency lodash@4.13.1 is reached through development dependencies in the lockfile. [E5]

The dependency lodash@2.4.2 is reached through development dependencies in the lockfile. [E6]

The dependency underscore@1.8.3 is reached through development dependencies in the lockfile. [E7]

A production route exists for marked@0.3.5 in the lockfile, but this does not prove that the vulnerable code runs. [E1]

A production route exists for underscore@1.9.1 in the lockfile, but this does not show that the vulnerable code runs. [E2]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile. [E3]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile. [E4]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile. [E5]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile. [E6]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile. [E7]

The evidence does not answer whether any lodash package is present in the production image. [E3][E4][E5][E6][E8][E9]

Whether the code for marked@0.3.5 or underscore@1.9.1 actually runs in the application remains uncertain. [E1][E2]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc (inputs/package-lock.json /packages/node_modules~1marked)
[E2] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore)
[E3] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E4] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1lodash)
[E5] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E6] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)
[E7] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore)
[E8] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash)
[E9] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.
- expand shows 5 of 7 rows.