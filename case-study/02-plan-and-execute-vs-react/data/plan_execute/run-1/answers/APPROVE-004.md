(Approved: List every affected copy and every dependency path to each affected copy.)
Working...

# List every affected copy and every dependency path to each affected copy.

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

## Dependency paths

51 paths in total.

### node_modules/grunt-env/node_modules/lodash
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20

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

### node_modules/marked
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > marked@0.3.5

### node_modules/retire/node_modules/underscore
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3

### node_modules/underscore
Showing 1 of 1 path.
- owasp-nodejs-goat@1.3.0 > underscore@1.9.1

## Explanation

The copy marked@0.3.5 is an affected package copy with a production route in the lockfile. [E5]

The copy underscore@1.9.1 is an affected package copy with a production route in the lockfile. [E7]

The copy lodash@4.17.20 is an affected package copy reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 is an affected package copy reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 is an affected package copy reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 is an affected package copy reached through development dependencies in the lockfile. [E4]

The copy underscore@1.8.3 is an affected package copy reached through development dependencies in the lockfile. [E6]

The copy marked@0.3.5 has 1 dependency path through owasp-nodejs-goat@1.3.0 > marked@0.3.5 and exists on a production route. [E5]

The copy underscore@1.9.1 has 1 dependency path through owasp-nodejs-goat@1.3.0 > underscore@1.9.1 and exists on a production route. [E7]

The copy lodash@4.17.20 has 1 dependency path through owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 and is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 has 34 dependency paths with the shortest path being owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 and is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 has 12 dependency paths with the shortest path being owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 and is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 has 1 dependency path through owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 and is reached through development dependencies in the lockfile. [E4]

The copy underscore@1.8.3 has 1 dependency path through owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3 and is reached through development dependencies in the lockfile. [E6]

For marked@0.3.5, having a production route in the lockfile does not show that the vulnerable code runs, and an advisory match does not prove the application is exploitable. [E5]

For underscore@1.9.1, having a production route in the lockfile does not show that the vulnerable code runs, and an advisory match does not prove the application is exploitable. [E7]

For lodash@4.17.20, an advisory match does not prove the application is exploitable, and being reached through development dependencies in the lockfile is not shown to be harmless. [E1]

For lodash@4.17.11, an advisory match does not prove the application is exploitable, and being reached through development dependencies in the lockfile is not shown to be harmless. [E2]

For lodash@4.13.1, an advisory match does not prove the application is exploitable, and being reached through development dependencies in the lockfile is not shown to be harmless. [E3]

For lodash@2.4.2, an advisory match does not prove the application is exploitable, and being reached through development dependencies in the lockfile is not shown to be harmless. [E4]

For underscore@1.8.3, an advisory match does not prove the application is exploitable, and being reached through development dependencies in the lockfile is not shown to be harmless. [E6]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20 (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 3 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 34 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > async@2.6.1 > lodash@4.17.11 (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 143 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw; 12 dependency paths; shortest path owasp-nodejs-goat@1.3.0 > grunt-if@0.2.0 > grunt-contrib-nodeunit@1.0.0 > nodeunit@0.9.5 > tap@7.1.2 > nyc@7.1.0 > istanbul-lib-instrument@1.1.0-alpha.4 > babel-generator@6.11.4 > lodash@4.13.1 (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 109 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > zaproxy@0.2.0 > lodash@2.4.2 (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events; and 2 more)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > marked@0.3.5 (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events; and 1 more)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3 (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 3 more)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq; 1 dependency path; shortest path owasp-nodejs-goat@1.3.0 > underscore@1.9.1 (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events; and 1 more)

[llm_verified, 24.1 s, gemini-3.5-flash]