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

## Dependency paths

50 paths in total.

### node_modules/grunt-contrib-jshint/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21

### node_modules/grunt-env/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20

### node_modules/jshint/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21

### node_modules/lodash
Showing 5 of 34 paths.
- owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > cypress@3.3.1 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > grunt-contrib-watch@1.1.0 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > grunt-jsbeautifier@0.2.13 > lodash@4.17.11
- owasp-nodejs-goat@1.3.0 > grunt-contrib-watch@1.1.0 > async@2.6.1 > lodash@4.17.11

### node_modules/nyc/node_modules/lodash
Showing 5 of 12 paths.
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-template@6.9.0 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-traverse@6.11.4 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-types@6.11.1 > lodash@4.13.1
- owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > babel-types@6.11.1 > lodash@4.13.1

### node_modules/zaproxy/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2

## Explanation

The provided evidence does not demonstrate any production dependency route to determine if lodash is included in the production image. [E1][E2][E3][E4][E5][E6]

The package lodash@4.17.20 is reached through development dependencies in the lockfile. [E1]

The package lodash@4.17.11 is reached through development dependencies in the lockfile. [E2]

The package lodash@4.13.1 is reached through development dependencies in the lockfile. [E3]

The package lodash@2.4.2 is reached through development dependencies in the lockfile. [E4]

The package lodash@4.17.20 is reached through development dependencies in the lockfile and matches advisories GHSA-35jh-r3h4-6jhm and GHSA-29mw-wpgm-hmr9. [E1]

The package lodash@4.17.11 is reached through development dependencies in the lockfile and matches advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw. [E2]

The package lodash@4.13.1 is reached through development dependencies in the lockfile and matches advisories GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, and GHSA-p6mc-m468-83gw. [E3]

The package lodash@2.4.2 is reached through development dependencies in the lockfile and matches advisory GHSA-35jh-r3h4-6jhm. [E4]

The evidence does not answer whether lodash is packaged into the production image. [E1][E2][E3][E4][E5][E6]

An advisory match confirms that an installed version falls within a published affected range, but it does not prove the application is exploitable. [E1][E2][E3][E4]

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

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-env; and 1 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw; 34 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/async; and 140 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-35jh-r3h4-6jhm, GHSA-29mw-wpgm-hmr9, GHSA-p6mc-m468-83gw; 12 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-if; and 106 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/zaproxy; and 1 more)
[E5] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-contrib-jshint; and 2 more)
[E6] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/jshint; and 1 more)