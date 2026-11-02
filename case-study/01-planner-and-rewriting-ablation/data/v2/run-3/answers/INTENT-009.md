# I need to know whether Marked is a problem for production

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Findings

1 finding on 1 copy.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc | MODERATE | >=0 <0.3.6 | production route | [E1] |

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | False | /packages/node_modules~1marked | GHSA-vfvf-mqq8-rwqc | ['CVE-2016-10531'] | MODERATE | GHSA-vfvf-mqq8-rwqc#0.0 | >=0 <0.3.6 | [{"introduced":"0"},{"fixed":"0.3.6"}] | /affected/0/ranges/0/events | inputs/GHSA-vfvf-mqq8-rwqc.json | cbac111fd744ba660ff137c1d8c67fc483d8629a7f00352454e6f63dc367a766 |

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| marked | 0.3.5 | node_modules/marked | False | /packages/node_modules~1marked | GHSA-vfvf-mqq8-rwqc | ['CVE-2016-10531'] | MODERATE | GHSA-vfvf-mqq8-rwqc#0.0 | >=0 <0.3.6 | [{"introduced":"0"},{"fixed":"0.3.6"}] | /affected/0/ranges/0/events | inputs/GHSA-vfvf-mqq8-rwqc.json | cbac111fd744ba660ff137c1d8c67fc483d8629a7f00352454e6f63dc367a766 |

## Dependency paths

1 paths in total.

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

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

## Explanation

The copy marked@0.3.5 is present on a production route with 1 advisory match GHSA-vfvf-mqq8-rwqc. [E1]

The copy underscore@1.9.1 is present on a production route with 1 advisory match GHSA-cf4h-3jhx-xvhq. [E2]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile with 2 advisory matches GHSA-35jh-r3h4-6jhm and GHSA-29mw-wpgm-hmr9. [E3]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile with 3 advisory matches GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw. [E4]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile with 3 advisory matches GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw. [E5]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile with 1 advisory match GHSA-35jh-r3h4-6jhm. [E6]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile with 1 advisory match GHSA-cf4h-3jhx-xvhq. [E7]

The production route for marked@0.3.5 means a production dependency route exists in the lockfile, but it does not show that the vulnerable code runs. [E1]

An advisory match for marked@0.3.5 means the installed version falls within a published affected range, but it does not prove the application is exploitable. [E1]

The production route for underscore@1.9.1 means a production dependency route exists in the lockfile, but it does not show that the vulnerable code runs. [E2]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 1 more)
[E2] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore)
[E3] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E4] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1lodash)
[E5] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E6] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)
[E7] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.