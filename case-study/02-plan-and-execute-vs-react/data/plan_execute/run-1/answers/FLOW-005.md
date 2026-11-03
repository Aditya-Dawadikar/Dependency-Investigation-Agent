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

## Explanation

marked@0.3.5 has a production route in the lockfile and matches 1 advisory. [E1]

underscore@1.9.1 has a production route in the lockfile and matches 1 advisory. [E2]

lodash@4.17.20 is reached through development dependencies in the lockfile and matches 2 advisories. [E3]

lodash@4.17.11 is reached through development dependencies in the lockfile and matches 3 advisories. [E4]

lodash@4.13.1 is reached through development dependencies in the lockfile and matches 3 advisories. [E5]

lodash@2.4.2 is reached through development dependencies in the lockfile and matches 1 advisory. [E6]

underscore@1.8.3 is reached through development dependencies in the lockfile and matches 1 advisory. [E7]

A production route in the lockfile shows a production dependency route exists for marked@0.3.5. [E1]

A production route in the lockfile shows a production dependency route exists for underscore@1.9.1. [E2]

lodash@4.17.20 is reached through development dependencies in the lockfile. [E3]

lodash@4.17.11 is reached through development dependencies in the lockfile. [E4]

lodash@4.13.1 is reached through development dependencies in the lockfile. [E5]

lodash@2.4.2 is reached through development dependencies in the lockfile. [E6]

underscore@1.8.3 is reached through development dependencies in the lockfile. [E7]

Having a production route for marked@0.3.5 does not show that the vulnerable code runs or that the application is exploitable. [E1]

Having a production route for underscore@1.9.1 does not show that the vulnerable code runs or that the application is exploitable. [E2]

It remains uncertain whether lodash@4.17.20 affects production because it is reached through development dependencies in the lockfile. [E3]

It remains uncertain whether lodash@4.17.11 affects production because it is reached through development dependencies in the lockfile. [E4]

It remains uncertain whether lodash@4.13.1 affects production because it is reached through development dependencies in the lockfile. [E5]

It remains uncertain whether lodash@2.4.2 affects production because it is reached through development dependencies in the lockfile. [E6]

It remains uncertain whether underscore@1.8.3 affects production because it is reached through development dependencies in the lockfile. [E7]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc (inputs/package-lock.json /packages/node_modules~1marked)
[E2] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore)
[E3] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E4] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1lodash)
[E5] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E6] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)
[E7] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore)