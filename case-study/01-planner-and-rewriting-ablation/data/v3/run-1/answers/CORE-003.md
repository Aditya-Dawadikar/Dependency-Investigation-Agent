# What do these results establish about the application's security, and what remains uncertain?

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

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-p6mc-m468-83gw | ['CVE-2020-8203'] | HIGH | GHSA-p6mc-m468-83gw#0.0 | >=3.7.0 <4.17.19 | [{"introduced":"3.7.0"},{"fixed":"4.17.19"}] | /affected/0/ranges/0/events | inputs/GHSA-p6mc-m468-83gw.json | 3c0edf5556b7771a7bba4ec53f05abf701299c1916be6907b1b6671f88c51ed5 |

## expand

| package | version | install_path | dev_only | version_pointer | advisory | aliases | severity | range_id | matched_rule | events | rule_pointer | advisory_file | advisory_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | True | /packages/node_modules~1grunt-env~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.17.11 | node_modules/lodash | True | /packages/node_modules~1lodash | GHSA-p6mc-m468-83gw | ['CVE-2020-8203'] | HIGH | GHSA-p6mc-m468-83gw#0.0 | >=3.7.0 <4.17.19 | [{"introduced":"3.7.0"},{"fixed":"4.17.19"}] | /affected/0/ranges/0/events | inputs/GHSA-p6mc-m468-83gw.json | 3c0edf5556b7771a7bba4ec53f05abf701299c1916be6907b1b6671f88c51ed5 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | /packages/node_modules~1nyc~1node_modules~1lodash | GHSA-29mw-wpgm-hmr9 | ['CVE-2020-28500'] | MODERATE | GHSA-29mw-wpgm-hmr9#0.0 | >=4.0.0 <4.17.21 | [{"introduced":"4.0.0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-29mw-wpgm-hmr9.json | 9144b12df529c7d7eedba9b61a9691732779279a55b47395f413f89cb0ae8ad2 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | /packages/node_modules~1nyc~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | True | /packages/node_modules~1nyc~1node_modules~1lodash | GHSA-p6mc-m468-83gw | ['CVE-2020-8203'] | HIGH | GHSA-p6mc-m468-83gw#0.0 | >=3.7.0 <4.17.19 | [{"introduced":"3.7.0"},{"fixed":"4.17.19"}] | /affected/0/ranges/0/events | inputs/GHSA-p6mc-m468-83gw.json | 3c0edf5556b7771a7bba4ec53f05abf701299c1916be6907b1b6671f88c51ed5 |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | True | /packages/node_modules~1zaproxy~1node_modules~1lodash | GHSA-35jh-r3h4-6jhm | ['CVE-2021-23337'] | HIGH | GHSA-35jh-r3h4-6jhm#0.0 | >=0 <4.17.21 | [{"introduced":"0"},{"fixed":"4.17.21"}] | /affected/0/ranges/0/events | inputs/GHSA-35jh-r3h4-6jhm.json | 3060fadb9a686e5041d53fe5c20c7844b2a0a49ce8d7b3d89d70703be02ec4f1 |
| marked | 0.3.5 | node_modules/marked | False | /packages/node_modules~1marked | GHSA-vfvf-mqq8-rwqc | ['CVE-2016-10531'] | MODERATE | GHSA-vfvf-mqq8-rwqc#0.0 | >=0 <0.3.6 | [{"introduced":"0"},{"fixed":"0.3.6"}] | /affected/0/ranges/0/events | inputs/GHSA-vfvf-mqq8-rwqc.json | cbac111fd744ba660ff137c1d8c67fc483d8629a7f00352454e6f63dc367a766 |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | True | /packages/node_modules~1retire~1node_modules~1underscore | GHSA-cf4h-3jhx-xvhq | ['CVE-2021-23358'] | CRITICAL | GHSA-cf4h-3jhx-xvhq#0.0 | >=1.3.2 <1.12.1 | [{"introduced":"1.3.2"},{"fixed":"1.12.1"}] | /affected/0/ranges/0/events | inputs/GHSA-cf4h-3jhx-xvhq.json | bd76dd2cc73459b055d201c3558ec0ce4f65b9b3acfa5d4e6c7244a11bf7b003 |
| underscore | 1.9.1 | node_modules/underscore | False | /packages/node_modules~1underscore | GHSA-cf4h-3jhx-xvhq | ['CVE-2021-23358'] | CRITICAL | GHSA-cf4h-3jhx-xvhq#0.0 | >=1.3.2 <1.12.1 | [{"introduced":"1.3.2"},{"fixed":"1.12.1"}] | /affected/0/ranges/0/events | inputs/GHSA-cf4h-3jhx-xvhq.json | bd76dd2cc73459b055d201c3558ec0ce4f65b9b3acfa5d4e6c7244a11bf7b003 |

## expand

| package | version | install_path | findings | bundled | has_resolved_url | has_integrity |
|---|---|---|---|---|---|---|
| lodash | 4.13.1 | node_modules/nyc/node_modules/lodash | 3 | True | False | False |
| lodash | 4.17.20 | node_modules/grunt-env/node_modules/lodash | 2 | False | True | True |
| lodash | 4.17.11 | node_modules/lodash | 3 | False | True | True |
| lodash | 2.4.2 | node_modules/zaproxy/node_modules/lodash | 1 | False | True | True |
| marked | 0.3.5 | node_modules/marked | 1 | False | True | True |
| underscore | 1.8.3 | node_modules/retire/node_modules/underscore | 1 | False | True | True |
| underscore | 1.9.1 | node_modules/underscore | 1 | False | True | True |

## Explanation

The investigation shows that 3 of 804 installed packages are named by the 5 ingested advisories. [E18]

An advisory match means an installed version falls within a published affected range, but it does not prove the application is exploitable. [E17]

A missing finding means only that no ingested advisory matched. [E14]

For marked@0.3.5, a production dependency route exists in the lockfile, but this does not show that the vulnerable code runs. [E5]

For underscore@1.9.1, a production dependency route exists in the lockfile, but this does not show that the vulnerable code runs. [E7]

The copy lodash@4.17.20 is reached through development dependencies in the lockfile. [E1]

The copy lodash@4.17.11 is reached through development dependencies in the lockfile. [E2]

The copy lodash@4.13.1 is reached through development dependencies in the lockfile. [E3]

The copy lodash@2.4.2 is reached through development dependencies in the lockfile. [E4]

The copy underscore@1.8.3 is reached through development dependencies in the lockfile. [E6]

Vulnerable function usage remains uncertain because application and package source code are not in the graph. [E9]

Input reachability is unknown because no data-flow or runtime information exists. [E10]

Actual deployed contents are uncertain because the lockfile is not a record of a deployed machine. [E11]

Development tool presence at runtime remains unknown because the deployment process is not in the inputs. [E12]

Existing mitigations are uncertain because WAF, sanitization, and configuration are not in the inputs. [E13]

The existence of unmentioned vulnerabilities remains unknown because only the ingested advisories are checked. [E14]

Bundled copy origins are uncertain because 1 of 7 affected copies lacks resolved and integrity values, and bundled entries have no resolved or integrity value. [E8][E15]

Override installation behavior is unconfirmed because the simulation does not run a package manager. [E16]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] lodash@4.17.20 at node_modules/grunt-env/node_modules/lodash; dev-only; 2 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 1 more)
[E2] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 2 more)
[E3] lodash@4.13.1 at node_modules/nyc/node_modules/lodash; dev-only; 3 advisories: GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, GHSA-p6mc-m468-83gw (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/GHSA-29mw-wpgm-hmr9.json /affected/0/ranges/0/events; and 2 more)
[E4] lodash@2.4.2 at node_modules/zaproxy/node_modules/lodash; dev-only; 1 advisory: GHSA-35jh-r3h4-6jhm (inputs/package-lock.json /packages/node_modules~1zaproxy~1node_modules~1lodash; inputs/GHSA-35jh-r3h4-6jhm.json /affected/0/ranges/0/events)
[E5] marked@0.3.5 at node_modules/marked; production route; 1 advisory: GHSA-vfvf-mqq8-rwqc (inputs/package-lock.json /packages/node_modules~1marked; inputs/GHSA-vfvf-mqq8-rwqc.json /affected/0/ranges/0/events)
[E6] underscore@1.8.3 at node_modules/retire/node_modules/underscore; dev-only; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1retire~1node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)
[E7] underscore@1.9.1 at node_modules/underscore; production route; 1 advisory: GHSA-cf4h-3jhx-xvhq (inputs/package-lock.json /packages/node_modules~1underscore; inputs/GHSA-cf4h-3jhx-xvhq.json /affected/0/ranges/0/events)
[E8] 1 of 7 affected copies lack resolved and integrity values: node_modules/nyc/node_modules/lodash (inputs/package-lock.json /packages/node_modules~1nyc~1node_modules~1lodash; inputs/package-lock.json /packages/node_modules~1grunt-env~1node_modules~1lodash; and 5 more)
[E9] Vulnerable function use: Application and package source code are not in the graph.
[E10] Input reachability: No data-flow or runtime information exists.
[E11] Deployed contents: The lockfile is not a record of a deployed machine.
[E12] Dev tool presence at runtime: The deployment process is not in the inputs.
[E13] Mitigations: WAF, sanitization, and configuration are not in the inputs.
[E14] Other vulnerabilities: Only the ingested advisories are checked.
[E15] Bundled copy origin: Bundled entries have no resolved or integrity value.
[E16] Override install behavior: The simulation does not run a package manager.
[E17] Advisory completeness: Advisory ranges are taken as published.
[E18] 3 of 804 installed packages are named by the 5 ingested advisories

## Warnings

- The planning limit of 4 rounds was reached, so this answer may be partial.
- expand shows 5 of 12 rows.