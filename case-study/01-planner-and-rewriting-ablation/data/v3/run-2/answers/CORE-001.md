# Which installed copies of lodash, marked, and underscore are affected by the selected advisories? Explain how each affected copy enters the application, with a dependency path that supports the finding.

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Findings

9 findings on 4 copies.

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

## Explanation

The copy lodash@4.17.20 matched advisories GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. [E1]

The copy lodash@4.17.11 matched advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E2]

The copy lodash@4.13.1 matched advisories GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, and GHSA-p6mc-m468-83gw. [E3]

The copy lodash@2.4.2 matched advisory GHSA-35jh-r3h4-6jhm. [E4]

The copy marked@0.3.5 matched advisory GHSA-vfvf-mqq8-rwqc. [E5]

The copy underscore@1.8.3 matched advisory GHSA-cf4h-3jhx-xvhq. [E6]

The copy underscore@1.9.1 matched advisory GHSA-cf4h-3jhx-xvhq. [E7]

The copy lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 at node_modules/lodash is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 at node_modules/nyc/node_modules/lodash is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash is reached through development dependencies in the lockfile. [E4]

A production route exists in the lockfile for marked@0.3.5 at node_modules/marked. [E5]

The copy underscore@1.8.3 at node_modules/retire/node_modules/underscore is reached through development dependencies in the lockfile. [E6]

A production route exists in the lockfile for underscore@1.9.1 at node_modules/underscore. [E7]

An advisory match for lodash@4.17.20 does not prove the application is exploitable, and being reached through development dependencies does not show it to be harmless. [E1]

An advisory match for lodash@4.17.11 does not prove the application is exploitable, and being reached through development dependencies does not show it to be harmless. [E2]

An advisory match for lodash@4.13.1 does not prove the application is exploitable, and being reached through development dependencies does not show it to be harmless. [E3]

An advisory match for lodash@2.4.2 does not prove the application is exploitable, and being reached through development dependencies does not show it to be harmless. [E4]

An advisory match for marked@0.3.5 does not prove the application is exploitable, and having a production route does not show that the vulnerable code runs. [E5]

An advisory match for underscore@1.8.3 does not prove the application is exploitable, and being reached through development dependencies does not show it to be harmless. [E6]

An advisory match for underscore@1.9.1 does not prove the application is exploitable, and having a production route does not show that the vulnerable code runs. [E7]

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