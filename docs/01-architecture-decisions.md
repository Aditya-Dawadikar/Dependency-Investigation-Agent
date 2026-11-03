# Architecture Decisions

## Requirements behind these decisions

- New lockfiles, manifests, and advisories will be added over time.
- The graph needs create, read, update, delete, and query operations.
- Rule-based tools produce the facts, and the agent uses those tools.
- The agent explains production impact and traces vulnerabilities in natural language.

## Decision summary

| Area | Decision | Observed version |
|---|---|---|
| Language | Python 3.13 in one process | 3.13.1 |
| Graph store | Neo4j Community in local Docker | Image `neo4j:2026.07.1` |
| Database client | Official `neo4j` Python driver | 6.4.1 |
| Agent orchestration | LangGraph `StateGraph` | 1.2.19 |
| LLM runtime | Gemini API through `langchain-google-genai`, with local Ollama through `langchain-ollama` as the fallback | 4.4.2 and 1.1.0; Ollama 0.34.3 in Compose |
| Version logic | `node-semver` port, imported as `nodesemver` | 0.9.1 |
| Tool interface | In-process typed Python functions | Not applicable |
| Exploration | Neo4j Browser on localhost, plus CLI commands | Not applicable |
| LLM model | `gemini-3.5-flash`, with `qwen3:8b` as the fallback, chosen by benchmark | See [open items](#open-items) |
| Agent design | Scoped retrieval behind an approval gate. Plan-and-execute is the recommended default, and `routed` stays the default until the switch. | See [ADR-9](#adr-9-retrieve-only-what-the-question-needs-and-ask-before-a-large-read) |

## ADR-1: Use Neo4j as the graph store

**Decision:** Use Neo4j Community in Docker, bound to `127.0.0.1`.

**Why:** It gives persistence, transactions, a mature query language, and a browser for exploring relationships. It was the only tested candidate that returned correct results for every query shape.

| Check | Neo4j 2026.07.1 | LadybugDB 0.15.3 |
|---|---|---|
| Load 1,480 nodes and about 2,295 edges | 2.62 s in batches | 9.4 s, one statement per row |
| Transaction rollback | Passed | Passed |
| Exact target path query | Not run separately; covered by the path set check | Correct: 12 paths |
| `name = 'lodash'` grouped path query | Correct | Correct: 12 paths for `nyc` Lodash |
| `name IN [...]` grouped path query | Correct: 12 paths for `nyc` Lodash | **Wrong: 17 paths** |
| Path sets equal independent walk | Passed for all 53 paths | Not run across all targets |
| Idle memory | About 600 MB | Embedded |
| Memory with 50 snapshots | About 1.1 GB | Not tested |
| Image size | 1.09 GB | Not applicable |

LadybugDB's load time used a different loading method, so it is not a fair speed comparison. The disqualifying result is the wrong count, which repeated across runs.

**Scale test (Measured):** 50 copies of the snapshot produced 74,000 nodes and 114,750 relationships. Forty-nine snapshots loaded in 11.0 s. Snapshot-scoped path queries took 0.148 to 0.322 s, and deleting one snapshot took 0.475 s.

**Limit of that test:** These were 50 identical snapshots. It shows that queries scoped by snapshot remain usable as the store grows. It does not show how path enumeration behaves on one much larger or more densely connected lockfile.

**Rejected:**

- **Kùzu:** The repository is archived. Its final release is 0.11.3.
- **LadybugDB:** It is the active Kùzu fork and offers no-server setup, but it failed the correctness check above. Newer versions were reported in package listings, while PyPI offered 0.15.3 here. A retest would need a newer build.
- **SQLite or a JSON file:** Either would work for one snapshot. The requirement is now a persistent graph with CRUD, and hand-written traversal and migration would become the project's own graph layer.

**Costs accepted:** Reviewers need Docker. Neo4j uses more memory than an embedded store. Its image is large.

## ADR-2: Use one Python process, without a Node MCP server

**Decision:** Build the rules, tools, and agent in Python. Tools are ordinary typed functions called in process.

**Why:**

- LangGraph is a Python-first choice, so a Python-only design means one runtime and one test setup.
- An MCP server would add a process boundary, a second language, and duplicate schemas. Only one client needs these tools today.
- Node's main advantage was npm's own `semver`. The Python port removed that reason: `nodesemver.satisfies` agreed with npm `semver` on **2,246 of 2,246** real dependency ranges from this lockfile, using loose mode and with no parser errors.

**When to revisit:** Add MCP if a second client needs the same tools. Clean typed tools make that a thin wrapper around the existing functions. A Python MCP server would still avoid a second language. `mcp` and `langchain-mcp-adapters` are both available.

**Limit of the semver test:** It covered `satisfies` on dependency ranges. Advisory comparisons need their own tests against the OSV boundaries.

## ADR-3: Keep facts deterministic and restrict the LLM

**Decision:** The LLM selects tools for free-form questions and writes the explanation. It does not calculate facts, generate Cypher, or write to the graph.

**Why:** This is a security investigation, and a confident wrong path or version is worse than a plain answer. Tools with fixed queries can be unit tested, while generated Cypher can be valid and still wrong. The LadybugDB result above shows how easily a count can be wrong without any error.

**Consequence:** Tables, counts, paths, and versions in each answer are rendered by code. The LLM writes only the explanation around them. See [answer assembly](04-generation-architecture.md#answer-assembly).

**Rejected:** LangChain text-to-Cypher and a purely template-based agent. The first breaks repeatability and widens the attack surface. The second cannot deliver the natural explanations now required.

## ADR-4: Require a no-LLM mode

**Decision:** `LLM_PROVIDER=none` runs the whole system through the rule router and deterministic templates.

**Why:**

- Graph and retrieval evaluation stay repeatable without a model.
- A failed or slow LLM produces a plainer answer rather than no answer.
- Reviewers can run the core solution even if a model download fails.

## ADR-5: Store each lockfile as a separate snapshot

**Decision:** Every ingested lockfile becomes an immutable `Snapshot` with its own `Instance` nodes. Package and advisory nodes are shared.

**Why:** It supports multiple applications and repeated scans, comparison over time, clean deletion, and fast scoped queries. Identity by content hash makes re-ingestion a no-op.

**Rejected:** One global package graph. It cannot represent NodeGoat's six separate Lodash copies at different install paths. It would also lose which version came from which scan.

## ADR-6: Simulate overrides without writing

**Decision:** Overrides run as an in-memory overlay over data read from the graph.

**Why:** The brief calls this hypothetical. The base graph must stay unchanged, and a live override during review must not leave any state behind.

**Rejected:** Writing a temporary copy, or updating and rolling back. Both add failure modes for a read-only question.

## ADR-7: Use Neo4j Browser for exploration

**Decision:** Expose Neo4j Browser on localhost and document saved Cypher queries, alongside the CLI commands.

**Why:** The brief asks that relationships be easy to explore, and the constraints exclude a full UI. This meets the need with no application UI to build.

**Not yet tested:** The spike exposed only the Bolt port, so the browser port and saved queries need checking during implementation.

## ADR-8: Separate graph access into three layers

**Decision:** Each layer depends only on the one directly below it.

```text
Agent, CLI, or a future MCP server
        |
depgraph.tools.investigation   Typed operations, evidence, validation, override logic
        |
depgraph.graph.repository      Predefined read-only Cypher
        |
depgraph.graph.service         Connections, execution, transactions, generic CRUD
        |
Neo4j
```

**Why:**

- **Single responsibility:** Execution, query text, and investigation logic can each change alone.
- **Dependency inversion:** The repository needs only a `GraphReader` with a `read` method, so tests can supply a fake.
- **Interface segregation:** That same interface gives the repository and tools no write path, which enforces the read-only rule in code.
- **Encapsulation:** Driver objects and Neo4j value types stay inside the service.
- **Reuse:** An MCP server would be an adapter over the tools, with no change to the layers below.

Ingestion is a write path, so `graph/writer.py` uses the service's transactions directly. Its Cypher needs to stay in one transaction with its logic. The generic CRUD methods are for simple operations, and they validate labels, relationship types, and property names, since Neo4j cannot parameterize them.

## ADR-9: Retrieve only what the question needs, and ask before a large read

**Decision:** The `plan_execute` and `react` agents read only the packages and install paths the question names, after one interpreter call that reads the question in its conversation. Before each read, `COUNT` queries estimate its size. Past `SCAN_BUDGET_ROWS` (200) or `SCAN_MAX_CALLS` (40), the agent stops and asks the user to approve or narrow the question. Of the two, plan-and-execute is recommended as the default. The design is in [plan-and-execute against ReAct](10-plan-execute-vs-react.md).

**Why:** [Case study 01](../case-study/01-planner-and-rewriting-ablation/) found that graph RAG (`v1`) read the whole application for every question, so its cost grows with the lockfile and not with the question. It also found that the LLM tool planner (`v2`, `v3`) stopped by itself in only 5 of 93 and 2 of 93 runs. [Case study 02](../case-study/02-plan-and-execute-vs-react/) measured the fix on `gemini-3.5-flash`, over 3 runs:

| Measure | `plan_execute` | `react` |
|---|---|---|
| Answer correct | 94.3% | 94.3% |
| Model calls per question | 2.0 | 4.4 |
| Tokens per question | 6.2k | 10.8k |
| Median seconds | 20 | 33 |
| Approval estimate | Exact, before any read | Made per call, after some reads |

Planning upfront is as correct at about half the cost, and lets the gate quote the whole read before anything runs. ReAct's stop rules ended all 102 of its loops without a cap, so termination no longer decides between them.

**Costs accepted:** One extra model call per question for the interpreter. A question about the whole application can need an approval. The shared interpreter's narrowest-scope rule under-fetches on brief Q3 (`CORE-003`) and carries a package into a fresh question in `CONV-005`. Those rules need fixing before the switch.

**Rejected:** Caching repeated tool calls as the main fix. The runner already reuses identical calls, so a repeat costs a model round, not a graph read. The fix is not to make the call. A query rewriter in front of a planner, as in `v3`: the interpreter already resolves the question, so a separate rewrite step adds a call and nothing else. `v3` stays in the code only as a baseline.

## Effect on existing project instructions

| Instruction | Effect |
|---|---|
| "Build the graph once from those inputs" | Replaced by persistent ingestion with CRUD |
| No hosted service | Still met for what this project runs: Neo4j and Ollama are local. Gemini is an external API, so prompts, including package names and advisory text, go to Google. The brief allows any AI model. |
| No full UI | Still met: Neo4j Browser is an existing tool |
| No continuous monitoring or automatic upgrades | Still met: all ingestion and analysis is on demand |
| Inputs unchanged, NodeGoat not installed or run | Still met |
| Matching and queries deterministic | Still met: rules own them |

## Open items

1. **LLM model. Resolved.** The machine has an RTX 4060 with 8 GB of VRAM, 32 GB of RAM, and 24 logical CPUs. Qwen3 8B and Qwen2.5 7B were the local candidates, measured against [these criteria](04-generation-architecture.md#model-selection-benchmark). `gemini-3.5-flash` is the primary model, and `qwen3:8b` the fallback.
2. **Local model results.** `qwen3:8b` runs in the `llm` Compose profile on port 11435, entirely on GPU at 6.19 GB. `scripts/run_evals.py` measured it on 2026-10-31. It missed the targets for free-form tool selection (66.7%) and verified answers (76.2%), so it serves as the fallback. Those three runs were identical, because a seed has no effect at temperature 0, so they show repeatability and not variance. Gemini has since been benchmarked on every agent version, in the [case studies](../case-study/README.md).
3. **Default agent.** Case study 02 recommends `plan_execute` as the default. First fix the interpreter's scope rules, which fail `CORE-003` and `CONV-005` in both scoped agents, then rerun `routed` on the new scenarios to compare.
4. **Reviewer setup.** Docker and a model download add steps. [About.md](../About.md) lists them, along with no-LLM mode.
5. **Neo4j licensing.** Search results for the Community licence were only third-party. Confirm it on Neo4j's licensing page before relying on it.
6. **Issue tracker.** The GitHub issues still describe the earlier in-memory Node design and need updating.

## Sources

- [Kùzu on PyPI](https://pypi.org/project/kuzu/)
- [The Register on Kùzu being abandoned](https://hn.jakechampion.name/reader/https://www.theregister.com/2025/10/14/kuzudb_abandoned/)
- [LadybugDB port listing](https://ports.macports.org/port/ladybug/)
- [Neo4j Docker documentation](https://neo4j.com/docs/operations-manual/current/docker/introduction/index.html)
- [OSV schema](https://ossf.github.io/osv-schema/)
- [Conflicting report: Local LLM setup](https://docs.conduction.nl/nl/claude/local-llm/)
- [Conflicting report: Best Ollama models for agents](https://localaimaster.com/blog/best-ollama-models-for-agents)
