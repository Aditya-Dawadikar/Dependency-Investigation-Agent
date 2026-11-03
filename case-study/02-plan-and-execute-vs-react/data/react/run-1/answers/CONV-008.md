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

The copy lodash@4.17.20 is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile. [E4]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile and matched advisories GHSA-35jh-r3h4-6jhm and GHSA-29mw-wpgm-hmr9, which means its installed version falls within a published affected range but does not prove exploitability. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile and matched advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw, which means its installed version falls within a published affected range but does not prove exploitability. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile and matched advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw, which means its installed version falls within a published affected range but does not prove exploitability. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile and matched advisory GHSA-35jh-r3h4-6jhm, which means its installed version falls within a published affected range but does not prove exploitability. [E4]

It remains uncertain whether the code in lodash@4.17.20, which is reached through development dependencies in the lockfile, is executed. [E1]

It remains uncertain whether the code in lodash@4.17.11, which is reached through development dependencies in the lockfile, is executed. [E2]

It remains uncertain whether the code in lodash@4.13.1, which is reached through development dependencies in the lockfile, is executed. [E3]

It remains uncertain whether the code in lodash@2.4.2, which is reached through development dependencies in the lockfile, is executed. [E4]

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

[llm_verified, 43.8 s, gemini-3.5-flash]