# How do these vulnerabilities impact production?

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

The copy marked@0.3.5 has a production route in the lockfile with advisory GHSA-vfvf-mqq8-rwqc. [E5]

The copy underscore@1.9.1 has a production route in the lockfile with advisory GHSA-cf4h-3jhx-xvhq. [E7]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile with advisories GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile with advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile with advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile with advisory GHSA-35jh-r3h4-6jhm. [E4]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile with advisory GHSA-cf4h-3jhx-xvhq. [E6]

A production dependency route exists in the lockfile for marked@0.3.5 at node_modules/marked. [E5]

A production dependency route exists in the lockfile for underscore@1.9.1 at node_modules/underscore. [E7]

The copy lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 at node_modules/lodash is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 at node_modules/nyc/node_modules/lodash is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash is reached through development dependencies in the lockfile. [E4]

The copy underscore@1.8.3 at node_modules/retire/node_modules/underscore is reached through development dependencies in the lockfile. [E6]

The production route for marked@0.3.5 does not show that the vulnerable code runs or that the application is exploitable. [E5]

The production route for underscore@1.9.1 does not show that the vulnerable code runs or that the application is exploitable. [E7]

Advisory matches for lodash@4.17.20 show that its installed version falls within a published affected range, but do not prove exploitability. [E1]

Advisory matches for lodash@4.17.11 show that its installed version falls within a published affected range, but do not prove exploitability. [E2]

Advisory matches for lodash@4.13.1 show that its installed version falls within a published affected range, but do not prove exploitability. [E3]

An advisory match for lodash@2.4.2 shows that its installed version falls within a published affected range, but does not prove exploitability. [E4]

An advisory match for underscore@1.8.3 shows that its installed version falls within a published affected range, but does not prove exploitability. [E6]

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
- expand shows 5 of 7 rows.