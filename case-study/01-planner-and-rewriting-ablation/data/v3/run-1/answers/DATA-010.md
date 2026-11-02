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

## Explanation

The supplied evidence does not specify whether any dependency is on a production route or reached through development dependencies. [E1][E2][E3][E4][E5][E6]

The evidence records 2 advisory findings for lodash@4.17.20. [E2]

The evidence records 3 advisory findings for lodash@4.17.11. [E4]

The evidence records 3 advisory findings for lodash@4.13.1. [E5]

The evidence records 1 advisory finding for lodash@2.4.2. [E6]

A missing finding for lodash@4.17.21 means only that no ingested advisory matched. [E1][E3]

It is uncertain whether any copy of lodash is on a production route or reached through development dependencies. [E1][E2][E3][E4][E5][E6]

An advisory match means an installed version falls within a published affected range, but it does not prove the application is exploitable. [E2][E4][E5][E6]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.21 at node_modules/grunt-contrib-jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt-contrib-jshint~1node_modules~1lodash)
[E2] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; 2 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E3] lodash@4.17.21 at node_modules/jshint/node_modules/lodash; no matched advisory (inputs/package-lock.json /packages/node_modules~1jshint~1node_modules~1lodash)
[E4] lodash@4.17.11 at node_modules/lodash; 3 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1lodash)
[E5] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; 3 advisory findings, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E6] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; 1 advisory finding, advisory IDs not retrieved (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.