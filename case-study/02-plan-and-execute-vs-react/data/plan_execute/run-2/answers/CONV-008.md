Working...

# Which of those have a production dependency route?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Production exposure

0 matched copies have a production dependency route. 4 matched copies are dev-only in the lockfile.

| Exposure | Package | Version | Install path | Advisories |
|---|---|---|---|---|
| dev_only | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE) |
| dev_only | lodash | 4.17.11 | node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH) |

## Explanation

No affected copies of lodash are shown to have a production dependency route in the lockfile. [E1][E2][E3][E4]

lodash@4.17.20 is reached through development dependencies in the lockfile with advisories GHSA-35jh-r3h4-6jhm and GHSA-29mw-wpgm-hmr9. [E1]

lodash@4.17.11 is reached through development dependencies in the lockfile with advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw. [E2]

lodash@4.13.1 is reached through development dependencies in the lockfile with advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw. [E3]

lodash@2.4.2 is reached through development dependencies in the lockfile with advisory GHSA-35jh-r3h4-6jhm. [E4]

lodash@4.17.20 is reached through development dependencies in the lockfile at node_modules/grunt-env/node_modules/lodash. [E1]

lodash@4.17.11 is reached through development dependencies in the lockfile at node_modules/lodash. [E2]

lodash@4.13.1 is reached through development dependencies in the lockfile at node_modules/nyc/node_modules/lodash. [E3]

lodash@2.4.2 is reached through development dependencies in the lockfile at node_modules/zaproxy/node_modules/lodash. [E4]

An advisory match means an installed version falls within a published affected range, but it does not prove the application is exploitable. [E1][E2][E3][E4]

The evidence does not detail the specific issue descriptions for GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, or GHSA-p6mc-m468-83gw. [E1][E2][E3][E4]

The evidence does not show whether vulnerable code runs for these development dependencies. [E1][E2][E3][E4]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Deployed contents:** The lockfile is not a record of a deployed machine.
- **Dev tool presence at runtime:** The deployment process is not in the inputs.
- **Mitigations:** WAF, sanitization, and configuration are not in the inputs.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1lodash)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)

[llm_verified, 21.7 s, gemini-3.5-flash]