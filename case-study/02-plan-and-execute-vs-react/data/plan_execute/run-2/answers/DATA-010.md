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

The supplied evidence does not answer whether lodash is included in the production image because image composition and dependency scopes are not specified. [E1][E2][E3][E4][E5][E6]

The copy lodash@4.17.20 has 2 advisory findings and is reached via owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20. [E2]

The copy lodash@4.17.11 has 3 advisory findings and is reached via owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11. [E4]

The copy lodash@4.13.1 has 3 advisory findings and is reached via owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1. [E5]

The copy lodash@2.4.2 has 1 advisory finding and is reached via owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2. [E6]

It is uncertain whether any of the dependency paths represent production routes or dev-only routes. [E1][E2][E3][E4][E5][E6]

An advisory match for lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, or lodash@2.4.2 shows that an installed version falls within an affected range, but it does not prove that the code runs or that the application is exploitable. [E2][E4][E5][E6]

Advisory IDs for lodash@4.17.20, lodash@4.17.11, lodash@4.13.1, and lodash@2.4.2 were not retrieved. [E2][E4][E5][E6]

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

[E1] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-contrib-jshint@3.2.0 > jshint@2.13.6 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-contrib-jshint; and 2 more)
[E2] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; 2 advisory findings, advisory IDs not retrieved; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-env; and 1 more)
[E3] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > jshint@2.12.0 > lodash@4.17.21 (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/jshint; and 1 more)
[E4] lodash@4.17.11 at node_modules/lodash; 3 advisory findings, advisory IDs not retrieved; 34 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/async; and 140 more)
[E5] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; 3 advisory findings, advisory IDs not retrieved; 12 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/grunt-if; and 106 more)
[E6] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; 1 advisory finding, advisory IDs not retrieved; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/package-lock.json /packages//devDependencies/zaproxy; and 1 more)