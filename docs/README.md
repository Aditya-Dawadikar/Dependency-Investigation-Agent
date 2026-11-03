# Dependency Investigation Agent: Design Documentation

This folder describes the knowledge graph and the agent that investigates it.

> **Status: partly implemented.** Ingestion, version matching, the graph service, the query repository, the read-only tools with the override simulation, the LangGraph agent, and the evaluator exist in `src/depgraph`. The fixed inputs load into Neo4j with `depgraph ingest all`. Run the agent with `depgraph ask q1`, talk to it with `depgraph chat`, and run the golden scenarios with `depgraph eval`. Six agent versions share one LangGraph graph: the default `routed` agent, the `v1` to `v3` ablations, and the scoped `plan_execute` and `react` agents with the approval gate. Measured results are in the [case studies](../case-study/README.md). Delete commands and persistent session memory are still design. Graph and data figures were measured on the fixed assessment inputs.
>
> Two ingestion rules are currently stricter than the retrieval document: an advisory with a `limit` event or an explicit `versions` list is rejected rather than evaluated.

## Documents

| Document | Contents |
|---|---|
| [Architecture decisions](01-architecture-decisions.md) | Chosen stack, alternatives rejected, measured evidence, and open items |
| [Knowledge graph](02-knowledge-graph.md) | Nodes, relationships, properties, constraints, provenance, CRUD lifecycle, and expected counts |
| [Retrieval architecture](03-retrieval-architecture.md) | Ingestion, resolution, matching, Cypher queries, tools, evidence, and the override simulation |
| [Generation architecture](04-generation-architecture.md) | LangGraph state machine, LLM use, prompts, answer verification, fallback, and failure handling |
| [Saved queries](05-saved-queries.md) | Exploration and validation queries, and how to run them |
| [Agent capabilities](06-agent-capabilities.md) | Questions the agent can answer and the query behind each one |
| [Golden dataset guidelines](07-golden-dataset-guidelines.md) | Scenario schema, catalog, reference facts, metrics, and gates for evaluation |
| [Context and memory](08-context-and-memory.md) | LLM context, token budget, result expansion, session memory, and turn selection |
| [Override simulation](09-override-simulation.md) | How `simulate_override` computes a what-if step by step, its result, worked examples, edge cases, and how the agent reaches it |
| [Plan-and-execute against ReAct](10-plan-execute-vs-react.md) | The two competing agents: the shared interpreter, entity register, scoped retrieval, and approval gate; the upfront plan and its executor; ReAct's stop rules; and how the evals compare them |

## System summary

```mermaid
flowchart LR
    subgraph Inputs
        L[package.json and lockfile]
        A[OSV advisories]
    end
    subgraph Rules["Deterministic Python"]
        I[Ingestion and CRUD]
        M[Version matcher]
        T[Read-only retrieval tools]
    end
    DB[(Neo4j)]
    subgraph Agent["LangGraph agent"]
        P[Route or interpret,<br/>then plan]
        G{Approval gate:<br/>COUNT first}
        C[Compose explanation]
        V[Verify answer]
    end
    LLM[Gemini, with local Ollama as fallback]
    U[CLI user]

    L --> I
    A --> I
    I --> DB
    I --> M
    M --> DB
    P -->|tool calls| G
    G -->|within budget| T
    G -.->|over budget: ask| U
    DB --> T
    T --> P
    P <--> LLM
    P --> C
    C <--> LLM
    C --> V
    V --> U
    U --> P
```

The approval gate applies to `plan_execute` and `react`. The other versions call the tools directly.

Three rules hold across the whole design:

1. **Rules establish facts.** Version matching, dependency paths, counts, and override results come from deterministic code and stored data. The LLM never computes them.
2. **The LLM explains and never writes.** It can call read-only, parameterized tools. It cannot generate Cypher or change the graph.
3. **A match is not proof of exploitability.** Answers report what the records show and state what they do not establish.

## Evidence labels

| Label | Meaning |
|---|---|
| **Measured** | Observed by running code against the fixed inputs |
| **Design** | Intended behavior that has not been implemented |
| **Not yet tested** | An assumption that implementation must confirm |

All measurements were taken on 2026-10-31 with exploratory scripts. Treat them as baselines until hand-checked golden data confirms them.
