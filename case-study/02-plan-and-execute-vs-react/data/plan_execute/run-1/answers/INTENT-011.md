# Are we secure?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## get_review_order

| tier | package | version | install_path | advisory | severity | cvss_vector |
|---|---|---|---|---|---|---|
| 1 | underscore | 1.9.1 | node_modules/underscore | GHSA-cf4h-3jhx-xvhq | CRITICAL | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H |
| 1 | marked | 0.3.5 | node_modules/marked | GHSA-vfvf-mqq8-rwqc | MODERATE | CVSS:3.0/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N |
| 2 | underscore | 1.8.3 | node_modules/retire/node_modules/underscore | GHSA-cf4h-3jhx-xvhq | CRITICAL | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H |
| 2 | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:H |
| 2 | lodash | 4.17.11 | node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:H |
| 2 | lodash | 4.17.11 | node_modules/lodash | GHSA-p6mc-m468-83gw | HIGH | CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:H/A:H |
| 2 | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:H |
| 2 | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-p6mc-m468-83gw | HIGH | CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:N/I:H/A:H |
| 2 | lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | GHSA-35jh-r3h4-6jhm | HIGH | CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:U/C:H/I:H/A:H |
| 2 | lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | GHSA-29mw-wpgm-hmr9 | MODERATE | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:L |
| 2 | lodash | 4.17.11 | node_modules/lodash | GHSA-29mw-wpgm-hmr9 | MODERATE | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:L |
| 2 | lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | GHSA-29mw-wpgm-hmr9 | MODERATE | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:L |

## Evidence quality

| Package | Version | Install path | Integrity value |
|---|---|---|---|
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | no |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | yes |
| lodash | 4.17.11 | node_modules/lodash | yes |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | yes |
| marked | 0.3.5 | node_modules/marked | yes |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | yes |
| underscore | 1.9.1 | node_modules/underscore | yes |

## Coverage

5 advisories were checked. They name 3 of 804 installed packages (1479 installed copies), so having no finding says very little about the other 801.

## Explanation

Out of 804 installed packages, 3 are named by the 5 ingested advisories. [E11]

The copy underscore@1.9.1 is installed at node_modules/underscore. [E12]

The copy marked@0.3.5 is installed at node_modules/marked. [E13]

The copy underscore@1.8.3 is installed at node_modules/retire/node_modules/underscore. [E14]

The copy lodash@4.17.20 is installed at node_modules/grunt-env/node_modules/lodash. [E15]

The copy lodash@4.17.11 is installed at node_modules/lodash. [E16]

The copy lodash@4.13.1 is installed at node_modules/nyc/node_modules/lodash. [E17]

The copy lodash@2.4.2 is installed at node_modules/zaproxy/node_modules/lodash. [E18]

One of 7 affected copies, lodash@4.13.1 at node_modules/nyc/node_modules/lodash, lacks resolved and integrity values. [E1][E17]

Bundled entries have no resolved or integrity value. [E8]

Application and package source code are not in the graph. [E2]

No data-flow or runtime information exists. [E3]

The lockfile is not a record of a deployed machine. [E4]

The deployment process is not in the inputs. [E5]

WAF, sanitization, and configuration are not in the inputs. [E6]

Only the ingested advisories are checked. [E7]

The simulation does not run a package manager. [E9]

Advisory ranges are taken as published. [E10]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] 1 of 7 affected copies lack resolved and integrity values: node_modules/nyc/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; and 5 more)
[E2] Vulnerable function use: Application and package source code are not in the graph.
[E3] Input reachability: No data-flow or runtime information exists.
[E4] Deployed contents: The lockfile is not a record of a deployed machine.
[E5] Dev tool presence at runtime: The deployment process is not in the inputs.
[E6] Mitigations: WAF, sanitization, and configuration are not in the inputs.
[E7] Other vulnerabilities: Only the ingested advisories are checked.
[E8] Bundled copy origin: Bundled entries have no resolved or integrity value.
[E9] Override install behavior: The simulation does not run a package manager.
[E10] Advisory completeness: Advisory ranges are taken as published.
[E11] 3 of 804 installed packages are named by the 5 ingested advisories
[E12] underscore@1.9.1 is installed at node_modules/underscore (inputs/package-lock.json /packages/node_modules~1underscore)
[E13] marked@0.3.5 is installed at node_modules/marked (inputs/package-lock.json /packages/node_modules~1marked)
[E14] underscore@1.8.3 is installed at node_modules/retire/node_modules/underscore (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore)
[E15] lodash@4.17.20 is installed at node_modules/grunt-env/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash)
[E16] lodash@4.17.11 is installed at node_modules/lodash (inputs/package-lock.json /packages/node_modules~1lodash)
[E17] lodash@4.13.1 is installed at node_modules/nyc/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash)
[E18] lodash@2.4.2 is installed at node_modules/zaproxy/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash)