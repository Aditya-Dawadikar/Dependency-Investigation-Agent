# Which affected copies come from grunt?

**Snapshot:** snap_b9ed49893a9d
**Explanation source:** LLM, verified

## Installed copies

1 copies.

| Package | Version | Install path | Findings |
|---|---|---|---|
| grunt | 1.0.3 | node_modules/grunt | 0 |

## Findings

0 findings on 0 copies.

| Package | Version | Install path | Advisory | Label | Matched rule | Scope | Evidence |
|---|---|---|---|---|---|---|---|

## get_direct_dependencies

| dependency | resolved_version | install_path | kinds | declared_ranges |
|---|---|---|---|---|
| coffeescript | 1.10.0 | node_modules/coffeescript | ['dependencies'] | ['~1.10.0'] |
| dateformat | 1.0.12 | node_modules/dateformat | ['dependencies'] | ['~1.0.12'] |
| eventemitter2 | 0.4.14 | node_modules/eventemitter2 | ['dependencies'] | ['~0.4.13'] |
| exit | 0.1.2 | node_modules/exit | ['dependencies'] | ['~0.1.1'] |
| findup-sync | 0.3.0 | node_modules/findup-sync | ['dependencies'] | ['~0.3.0'] |
| glob | 7.0.6 | node_modules/grunt/node_modules/glob | ['dependencies'] | ['~7.0.0'] |
| grunt-cli | 1.2.0 | node_modules/grunt/node_modules/grunt-cli | ['dependencies'] | ['~1.2.0'] |
| grunt-known-options | 1.1.1 | node_modules/grunt-known-options | ['dependencies'] | ['~1.1.0'] |
| grunt-legacy-log | 2.0.0 | node_modules/grunt-legacy-log | ['dependencies'] | ['~2.0.0'] |
| grunt-legacy-util | 1.1.1 | node_modules/grunt-legacy-util | ['dependencies'] | ['~1.1.1'] |
| iconv-lite | 0.4.23 | node_modules/iconv-lite | ['dependencies'] | ['~0.4.13'] |
| js-yaml | 3.5.5 | node_modules/js-yaml | ['dependencies'] | ['~3.5.2'] |
| minimatch | 3.0.4 | node_modules/minimatch | ['dependencies'] | ['~3.0.2'] |
| mkdirp | 0.5.1 | node_modules/mkdirp | ['dependencies'] | ['~0.5.1'] |
| nopt | 3.0.6 | node_modules/grunt/node_modules/nopt | ['dependencies'] | ['~3.0.6'] |
| path-is-absolute | 1.0.1 | node_modules/path-is-absolute | ['dependencies'] | ['~1.0.0'] |
| rimraf | 2.6.3 | node_modules/rimraf | ['dependencies'] | ['~2.6.2'] |

## Explanation

There is no matched advisory for grunt@1.0.3 at node_modules/grunt. [E1]

The location node_modules/grunt depends directly on 17 copies: coffeescript@1.10.0 at node_modules/coffeescript, dateformat@1.0.12 at node_modules/dateformat, eventemitter2@0.4.14 at node_modules/eventemitter2, exit@0.1.2 at node_modules/exit, findup-sync@0.3.0 at node_modules/findup-sync, glob@7.0.6 at node_modules/grunt/node_modules/glob, grunt-cli@1.2.0 at node_modules/grunt/node_modules/grunt-cli, grunt-known-options@1.1.1 at node_modules/grunt-known-options, grunt-legacy-log@2.0.0 at node_modules/grunt-legacy-log, grunt-legacy-util@1.1.1 at node_modules/grunt-legacy-util, iconv-lite@0.4.23 at node_modules/iconv-lite, js-yaml@3.5.5 at node_modules/js-yaml, minimatch@3.0.4 at node_modules/minimatch, mkdirp@0.5.1 at node_modules/mkdirp, nopt@3.0.6 at node_modules/grunt/node_modules/nopt, path-is-absolute@1.0.1 at node_modules/path-is-absolute, and rimraf@2.6.3 at node_modules/rimraf. [E2]

It is uncertain whether any of the direct dependencies of node_modules/grunt have matching advisories or whether a production route exists in the lockfile. [E1][E2]

## What this does not establish

- **What a match means:** A finding means an installed version falls within a published affected range. Findings do not prove that the application is exploitable, and a production route does not show that the vulnerable code runs.
- **Vulnerable function use:** Application and package source code are not in the graph.
- **Input reachability:** No data-flow or runtime information exists.
- **Other vulnerabilities:** Only the ingested advisories are checked.

## Evidence

[E1] grunt@1.0.3 at node_modules/grunt; no matched advisory (inputs/package-lock.json /packages/node_modules~1grunt)
[E2] node_modules/grunt depends directly on 17 copies: coffeescript@1.10.0 at node_modules/coffeescript, dateformat@1.0.12 at node_modules/dateformat, eventemitter2@0.4.14 at node_modules/eventemitter2, exit@0.1.2 at node_modules/exit, findup-sync@0.3.0 at node_modules/findup-sync, glob@7.0.6 at node_modules/grunt/node_modules/glob, grunt-cli@1.2.0 at node_modules/grunt/node_modules/grunt-cli, grunt-known-options@1.1.1 at node_modules/grunt-known-options, grunt-legacy-log@2.0.0 at node_modules/grunt-legacy-log, grunt-legacy-util@1.1.1 at node_modules/grunt-legacy-util, iconv-lite@0.4.23 at node_modules/iconv-lite, js-yaml@3.5.5 at node_modules/js-yaml, minimatch@3.0.4 at node_modules/minimatch, mkdirp@0.5.1 at node_modules/mkdirp, nopt@3.0.6 at node_modules/grunt/node_modules/nopt, path-is-absolute@1.0.1 at node_modules/path-is-absolute, rimraf@2.6.3 at node_modules/rimraf (inputs/package-lock.json /packages/node_modules~1grunt/dependencies/coffeescript; inputs/package-lock.json /packages/node_modules~1grunt/dependencies/dateformat; and 15 more)