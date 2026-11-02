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

This change reduces total findings from 12 to 9, affected copies from 7 to 6, and affected paths from 51 to 17, while leaving 1 declared range conflict. [E1]

The package at node_modules/cypress declares 4.17.11, which conflicts with lodash@4.17.21. [E1]

The copy lodash@4.17.11 at node_modules/lodash has 3 advisory findings. [E5]

An advisory match means an installed version falls within a published affected range. It does not prove the application is exploitable. [E1][E5]

Following the hypothetical change, the copy lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash remains affected with 2 advisory findings. [E1][E3]

The copy lodash@4.13.1 at node_modules/nyc/node_modules/lodash remains affected with 3 advisory findings. [E1][E6]

The copy lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash remains affected with 1 advisory finding. [E1][E7]

The copies marked@0.3.5, underscore@1.8.3, and underscore@1.9.1 also remain affected. [E1]

The copy lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash has no matched advisory, which means only that no ingested advisory matched. [E2]

The copy lodash@4.17.21 at node_modules/jshint/node_modules/lodash has no matched advisory, which means only that no ingested advisory matched. [E4]

The advisory IDs for the findings on lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, and lodash@2.4.2 were not retrieved. [E3][E5][E6][E7]

The evidence does not specify whether any dependency path represents a production route or is reached through development dependencies in the lockfile. [E1]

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

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-p6mc-m468-83gw | ['CVE-2020-8203'] | HIGH | GHSA-p6mc-m468-83gw#0.0 | >=3.7.0 <4.17.19 | [{"introduced":"3.7.0"},{"fixed":"4.17.19"}] | /affected/0/ranges/0/events | inputs/GHSA-p6mc-m468-83gw.json | 3c0edf5556b7771a7bba4ec53f05abf701299c1916be6907b1b6671f88c51ed5 |

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-p6mc-m468-83gw | ['CVE-2020-8203'] | HIGH | GHSA-p6mc-m468-83gw#0.0 | >=3.7.0 <4.17.19 | [{"introduced":"3.7.0"},{"fixed":"4.17.19"}] | /affected/0/ranges/0/events | inputs/GHSA-p6mc-m468-83gw.json | 3c0edf5556b7771a7bba4ec53f05abf701299c1916be6907b1b6671f88c51ed5 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | /packages/node_modules~1nyc~1node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | /packages/node_modules~1nyc~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | /packages/node_modules~1nyc~1node_modules~1lodash | GHSA-p6mc-m468-83gw | ['CVE-2020-8203'] | HIGH | GHSA-p6mc-m468-83gw#0.0 | >=3.7.0 <4.17.19 | [{"introduced":"3.7.0"},{"fixed":"4.17.19"}] | /affected/0/ranges/0/events | inputs/GHSA-p6mc-m468-83gw.json | 3c0edf5556b7771a7bba4ec53f05abf701299c1916be6907b1b6671f88c51ed5 |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | True | /packages/node_modules~1zaproxy~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| marked | 0.3.5 | node_modules/marked | False | /packages/node_modules~1marked | GHSA-vfvf-mqq8-rwqc | ['CVE-2016-10531'] | MODERATE | GHSA-vfvf-mqq8-rwqc#0.0 | >=0 <0.3.6 | [{"introduced":"0"},{"fixed":"0.3.6"}] | /affected/0/ranges/0/events | inputs/GHSA-vfvf-mqq8-rwqc.json | cbac111fd744ba660ff137c1d8c67fc483d8629a7f00352454e6f63dc367a766 |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | True | /packages/node_modules~1retire~1node_modules~1underscore | GHSA-cf4h-3jhx-xvhq | ['CVE-2021-23358'] | CRITICAL | GHSA-cf4h-3jhx-xvhq#0.0 | >=1.3.2 <1.12.1 | [{"introduced":"1.3.2"},{"fixed":"1.12.1"}] | /affected/0/ranges/0/events | inputs/GHSA-cf4h-3jhx-xvhq.json | bd76dd2cc73459b055d201c3558ec0ce4f65b9b3acfa5d4e6c7244a11bf7b003 |
| underscore | 1.9.1 | node_modules/underscore | False | /packages/node_modules~1underscore | GHSA-cf4h-3jhx-xvhq | ['CVE-2021-23358'] | CRITICAL | GHSA-cf4h-3jhx-xvhq#0.0 | >=1.3.2 <1.12.1 | [{"introduced":"1.3.2"},{"fixed":"1.12.1"}] | /affected/0/ranges/0/events | inputs/GHSA-cf4h-3jhx-xvhq.json | bd76dd2cc73459b055d201c3558ec0ce4f65b9b3acfa5d4e6c7244a11bf7b003 |

## Explanation

A production dependency route exists in the lockfile for marked@0.3.5 and underscore@1.9.1. [E5][E7]

The copies lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, and underscore@1.8.3 are reached through development dependencies in the lockfile. [E1][E2][E3][E4][E6]

The dev-only copy lodash@4.17.20 is reached through development dependencies in the lockfile at node_modules/grunt-env/node_modules/lodash and matches advisories GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. [E1]

The dev-only copy lodash@4.17.11 is reached through development dependencies in the lockfile at node_modules/lodash and matches advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E2]

The dev-only copy lodash@4.13.1 is reached through development dependencies in the lockfile at node_modules/nyc/node_modules/lodash and matches advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E3]

The dev-only copy lodash@2.4.2 is reached through development dependencies in the lockfile at node_modules/zaproxy/node_modules/lodash and matches advisory GHSA-35jh-r3h4-6jhm. [E4]

A production route exists in the lockfile for marked@0.3.5 at node_modules/marked, matching advisory GHSA-vfvf-mqq8-rwqc. [E5]

The dev-only copy underscore@1.8.3 is reached through development dependencies in the lockfile at node_modules/retire/node_modules/underscore and matches advisory GHSA-cf4h-3jhx-xvhq. [E6]

A production route exists in the lockfile for underscore@1.9.1 at node_modules/underscore, matching advisory GHSA-cf4h-3jhx-xvhq. [E7]

A production route for marked@0.3.5 does not show that the vulnerable code runs. [E5]

A production route for underscore@1.9.1 does not show that the vulnerable code runs. [E7]

The dev-only copies lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, and underscore@1.8.3 are reached through development dependencies in the lockfile and are not shown to be harmless. [E1][E2][E3][E4][E6]

An advisory match for marked@0.3.5 and underscore@1.9.1 does not prove the application is exploitable. [E5][E7]

An advisory match for lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, lodash@2.4.2, and underscore@1.8.3 does not prove the application is exploitable. [E1][E2][E3][E4][E6]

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
- expand shows 5 of 12 rows.