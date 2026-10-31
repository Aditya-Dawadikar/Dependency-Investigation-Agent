# Saved Queries

Saved queries live in `queries/`, so they are versioned with the code and included in the submission.

| File | Queries | Purpose |
|---|---|---|
| `queries/explore.cypher` | E01 to E20 | Look around the graph and follow evidence |
| `queries/validate-invariants.cypher` | V01 to V21 | Structural rules for every snapshot and advisory |
| `queries/validate-nodegoat.cypher` | N01 to N16 | Expected values for the fixed NodeGoat snapshot |

All saved queries are read-only.

## Running them

From the repository root, with Neo4j running:

```text
uv run depgraph query list
uv run depgraph query run E05
uv run depgraph validate
```

`depgraph query run` prints one JSON object per row. `depgraph validate` runs all V and N checks, prints PASS or FAIL for each, and exits with status 1 if any check fails. Run it after every ingest.

To use Neo4j Browser, open http://127.0.0.1:7474, log in as `neo4j` with the password from `.env`, and paste one query. Exploration queries use the latest snapshot. Where a query has a value to change, such as an install path, it is in the first `WITH` line.

## Exploration queries

| ID | Query | Use it to |
|---|---|---|
| E01 | Node counts by label | Check the size of the graph |
| E02 | Relationship counts by type | Check the size of the graph |
| E03 | Snapshots | See what has been ingested |
| E04 | Advisories and their findings | See which advisories matched |
| E05 | All findings | Get the full Q1 finding list |
| E06 | Affected copies by scope | Separate production routes from dev-only copies |
| E07 | All copies of the target packages | Include copies with no finding |
| E08 | Dependency paths to one copy | List every path as text |
| E09 | Shortest path to one copy | Draw a path in the graph view |
| E10 | Direct parents of one copy | See what pulls in a copy, with declared ranges |
| E11 | Direct dependencies of one copy | See what a copy pulls in |
| E12 | Why a copy matched an advisory | Draw a finding, its rule, and its package |
| E13 | Evidence behind each finding | Get file and JSON Pointer references |
| E14 | Advisory rules | Read an advisory's ranges and match counts |
| E15 | Advisory packages with nothing installed | See packages that an advisory names but the inventory lacks |
| E16 | Snapshots containing a package version | Search across scans |
| E17 | Packages with the most installed versions | Find version sprawl |
| E18 | Most depended-on copies | Find heavily shared copies |
| E19 | Copies with weaker provenance | Find copies with no `resolved` or `integrity` value; limited to 100 rows |
| E20 | Direct production dependencies | Review the root's production dependencies |

E09 and E12 are best viewed in the Browser's graph view. E10 helps with Q2 by showing the declared ranges on top-level Lodash, including the Cypress pin. It does not simulate the override.

`has_finding: false` means only that no ingested advisory matched. It is not evidence that a package is safe.

## Validation queries

The two validation sets answer different questions:

- **Invariants** ask whether the graph is well formed. They should pass for any data.
- **NodeGoat checks** ask whether this snapshot still has the expected values. They are scoped to `snap_b9ed49893a9d`, so adding other lockfiles does not affect them.

Adding an advisory that applies to NodeGoat will correctly change N08, N09, N12, and N13. Review the new findings, then update those expected values if they are right. Do not change an expected value just to make a check pass.

V16 and V15 confirm that the lockfile's `dev` flag agrees with the graph: dev-only copies have no production route, and production copies have one.

## Verification

Measured on 2026-10-31:

- All 37 validation checks passed, in about 6 seconds including startup.
- Each of the 37 checks was tested with a fault made for it inside a transaction that was rolled back. All 37 faults were detected, and the graph fingerprint was unchanged afterward.
- All 20 exploration queries ran in under 0.3 seconds each.

Queries ran through the Python driver. Pasting them into the Browser has not been tested. The expected NodeGoat values are from the verified exploratory analysis and have not yet been hand-checked as golden data.

The fault tests prove that each check can fail. They do not prove that the checks cover every possible defect. They also confirm structure and these baselines, not the correctness of the advisories themselves.
