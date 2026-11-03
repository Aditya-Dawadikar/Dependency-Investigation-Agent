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

0 matched copies have a production dependency route. 4 matched copies are dev-only in the lockfile.

| Exposure | Package | Version | Install path | Advisories |
|---|---|---|---|---|
| dev_only | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE) |
| dev_only | lodash | 4.17.11 | node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH), GHSA-29mw-wpgm-hmr9 (MODERATE), GHSA-p6mc-m468-83gw (HIGH) |
| dev_only | lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | GHSA-35jh-r3h4-6jhm (HIGH) |

## Explanation

The provided evidence does not state whether lodash is in the production image. [E1][E2][E3][E4][E5][E6]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile. [E4]

The copy lodash@4.17.20 matches advisories GHSA-35jh-r3h4-6jhm and GHSA-29mw-wpgm-hmr9, which means its installed version falls within a published affected range. [E1]

The copy lodash@4.17.11 matches advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw, which means its installed version falls within a published affected range. [E2]

The copy lodash@4.13.1 matches advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw, which means its installed version falls within a published affected range. [E3]

The copy lodash@2.4.2 matches advisory GHSA-35jh-r3h4-6jhm, which means its installed version falls within a published affected range. [E4]

The evidence does not answer whether lodash is included in the production image. [E1][E2][E3][E4][E5][E6]

An advisory match does not prove that the application is exploitable or that vulnerable code runs. [E1][E2][E3][E4]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Missing information:** An image or SBOM is needed to confirm deployed contents. The lockfile only gives a dev-only or production classification.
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
[E5] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash)
[E6] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash)