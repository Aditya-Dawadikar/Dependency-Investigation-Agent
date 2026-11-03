# Context and Memory Design

This document defines what the LLM sees on each call, how large results are opened step by step, and how a session remembers earlier turns without resending them.

> **Status: Stage 1 is built, and Stage 2 is partly built.** Cards, the budget, in-memory results, `expand`, and the context report are in `src/depgraph/agent`. `depgraph chat` has an in-memory session: rules in `agent/memory.py` rewrite follow-ups so that each turn stands alone. For small talk, the model sees recent small talk, no evidence, and no tools, and code discards a reply that states facts. A follow-up such as "why?" reruns the last question, so the model gets fresh evidence and the verifier checks its reply. For `plan_execute` and `react`, the session also keeps an entity register built from tool results, and their interpreter reads it with the earlier questions: see [interpreter context](#interpreter-context-for-the-scoped-agents). SQLite persistence, `--session`, handles across turns, user-stated facts, named scenarios, turn ranking, and the `insufficient` response from `compose` are still design. Results last for one run. Token budgets are starting values. It replaces the [context package](04-generation-architecture.md#context-package) and the `messages` field in the [agent state](04-generation-architecture.md#state).

## Design rules

1. **Context is a view, not a log.** Each LLM call gets a new payload, built only for that step.
2. **Stored facts stay complete.** Limiting the prompt never limits the stored result, so totals stay correct.
3. **Code selects and summarizes.** The LLM does not decide what is remembered, and it does not write summaries.
4. **Facts come from results, not earlier text.** An earlier answer is never sent back as a source.
5. **Unknown references are not guessed.** If a follow-up cannot be resolved, the agent asks.

## Architecture

This is the target design. What is built today is an in-memory session with no SQLite stores, results that last for one run, and, for the scoped agents, the register described [below](#interpreter-context-for-the-scoped-agents).

```mermaid
flowchart TD
    U[User question]
    S[Turn selector]
    T[Investigation tools]
    X[expand]
    B[Context builder]
    L[LLM: Gemini, Ollama fallback]
    V[Verifier]
    F[Finalize]
    A[Answer]

    subgraph Stores["Session stores in local SQLite"]
        R[(Result store: full results and evidence)]
        M[(Turn ledger: turns, entities, focus, scenarios)]
    end

    G[(Neo4j: read-only)]

    U --> S
    M --> S
    S --> B
    G --> T
    T --> R
    R --> X
    X --> B
    R --> B
    B --> L
    L -->|tool or expand request| B
    L --> V
    V -->|errors, one repair| B
    V --> F
    F --> M
    F --> A
```

| Part | Responsibility |
|---|---|
| Turn selector | Chooses which earlier turns are relevant |
| Investigation tools | Produce facts from Neo4j |
| Result store | Keeps every result under a handle |
| `expand` | Opens the next level of a stored result |
| Context builder | Builds the prompt and enforces the budget |
| Verifier | Checks the draft against the evidence the model was shown |
| Turn ledger | Records what happened in each turn |

Neo4j stays read-only for the agent, so sessions never affect the graph fingerprint.

## Why the context needs a design

**Measured** on the NodeGoat graph on 2026-10-31. Token counts are estimated as characters divided by 4.

| Question | Calls | Full results, tokens | Evidence items |
|---|---|---|---|
| Q1 | 16 | About 45,900 | 290 |
| Q2 | 1 | About 600 | 1 |
| Q3 | 4 | About 5,500 | 12 |
| Production impact | 4 | About 2,400 | 9 |

The window is 8,192 tokens. Q1's evidence alone is about 14,000 tokens, even with only the ID, type, and claim of each item.

## What the context contains

| Step | The model sees | The model never sees |
|---|---|---|
| Route, rule plans, verify, render | Nothing: these are code only | Not applicable |
| `llm_plan` | Rules, tool schemas without `snapshot`, focus, selected turns, digests of calls so far, question | Advisory text, evidence lists, raw rows |
| `compose` | Rules, intent guidance, focus, selected turns, evidence cards, limits, warnings, advisory text when needed, question | Raw JSON, hashes, full path lists, rendered tables |
| `repair` | Rejected draft, verifier errors, cards it may cite | Planning history, earlier attempts |

Keeping advisory text out of `llm_plan` means instructions planted in an advisory cannot choose a tool.

A planner digest keeps the exact values that later calls need:

```text
find_findings: 12 findings on 7 copies, handle r_41a2
paths: node_modules/marked, node_modules/underscore, ...
```

### Example

This `compose` payload is for a follow-up at turn 100. Its content and turn numbers are illustrative.

```text
RULES              Fixed rules for this step

FOCUS              snapshot=snap_b9ed49893a9d
                   copy=node_modules/nyc/node_modules/lodash
                   scenario=none

RELEVANT TURNS     T3: traced nyc Lodash: 12 paths, handle r_8c1f
                   T41: user chose the nyc copy (linked from T3)

USER-STATED        "We deploy without dev dependencies" (not evidence)

EVIDENCE           [E1] lodash@4.13.1 at the nyc path; dev-only; 12 paths
                   [E2] group grunt-if: expandable, handle r_8c1f.g1

LIMITS/WARNINGS    Limits for this intent; "showing 5 of 12 paths"

UNTRUSTED TEXT     Advisory text, only if the intent needs it

QUESTION           "Which of those paths are longest?"
OUTPUT FORMAT      Sentences with citations
```

The rest of the session is not sent. The question and output format come last, so they are the final thing the model reads.

## Evidence cards

A card is one `derived` evidence item that covers a copy, advisory, simulation, or limit. It replaces one item for each hop of each path:

```text
[E4] lodash@4.17.11 at node_modules/lodash; dev-only; 3 advisories;
     34 paths, shortest root > async > lodash; 10 direct parents
```

- Each card has a content-hash ID and `derived_from` links to its source evidence.
- The model cites short labels such as `E4`, and code maps them to real IDs.
- Citations still resolve to file pointers through `derived_from`.
- Full evidence stays in the result store and the full report.

**Measured:** Q1's whole prompt is about 900 tokens by estimate and 1,153 by Ollama's count, against about 45,900 tokens of full results.

## Token budget

Budget for `compose` at 8,192 tokens:

| Section | Maximum tokens |
|---|---|
| System rules | 350 |
| Intent guidance and output schema | 250 |
| Focus and selected turns | 950 |
| Evidence cards | 2,550 |
| Limits | 350 |
| Warnings | 200 |
| Advisory text | 400 |
| Question | 100 |
| Reserved for output | 1,500 |
| Safety margin | About 1,540 |

When the prompt is too large, code drops content in this order:

1. Advisory text
2. Example paths
3. Lower-ranked turns
4. Lower-ranked cards

Findings, limits, and warnings are never dropped. If the prompt still does not fit, the LLM is skipped, and `template_explain` answers with a warning.

Ollama may truncate oversized prompts without an error (**Not yet tested**). The builder therefore checks size before each call, and the trace records Ollama's reported prompt count. **Measured:** the estimate ran up to about 28% low on 6 prompts, which the safety margin covers.

## Handling large results

Tools never place a large result in the prompt. The result is stored, and the model receives a handle and the top levels:

| Level | Content | Example |
|---|---|---|
| 0 | Overview | 12 findings on 7 copies |
| 1 | One card per item | `lodash@4.17.11`, 34 paths |
| 2 | Groups | The 34 paths, grouped by direct parent |
| 3 | A page of items | Paths 1 to 5 of one group |
| 4 | Exact source | Edge pointer and value |

### Expansion

```python
expand(handle: str, group_by: str | None = None, offset: int = 0, limit: int = 5)
```

`expand` is a read-only tool over the result store. It runs no Cypher, so it cannot change a fact.

| Control | Rule |
|---|---|
| Depth | The five levels are the limit, so expansion always ends |
| Growth | A child replaces its parent card in the prompt |
| Eviction | When the budget is full, the least relevant items collapse to handles |
| Rounds | Each expansion uses a `MAX_TOOL_ROUNDS` round |
| Known intents | Rules decide what to expand |
| Free-form questions | The planner decides what to expand |
| During `compose` | The model can return `insufficient` with a handle, once per turn |
| Totals | Counts come from the full result, so a partial view can say "5 of 34" |
| Citations | The model can cite only what it was shown in that call |

### Required tool changes

- `get_dependency_paths` returns at most 50 rows, so `is-extendable` gives 50 of 186. The result store must keep every row.
- A very large result needs a hard limit. Past that limit, the result is marked `truncated` with an unknown total.

## Session memory

| Store | Contents | Lifetime | Written by |
|---|---|---|---|
| Result store | Complete tool results and evidence | Until the session is deleted or the fingerprint changes | Tool execution |
| Turn ledger | Turn records, entity index, focus, scenarios, user-stated facts | The session | `finalize` |
| Prompt | The selected view | One LLM call | Context builder |

### Turn record

```python
class TurnRecord(TypedDict):
    turn_id: str
    question: str
    intent: Intent
    entities: QuestionEntities
    result_handles: list[str]
    linked_turns: list[str]
    verified_sentences: list[Sentence]
    pending_clarification: str | None
    answer_mode: str
    graph_fingerprint: str
```

### Focus

Focus is the small current state of a session. It holds the snapshot, active copies and advisories, the active scenario, and any pending clarification. Most follow-ups resolve from focus alone.

### Scenarios

A hypothetical override is saved as a named scenario, separate from real findings. After a Lodash simulation, "Which copies are affected?" uses the real graph unless the user says "in that scenario".

### User-stated facts

Statements such as "We deploy without dev dependencies" are stored as `user_stated`. They can inform an answer as an assumption, but they cannot be cited as evidence.

## Interpreter context for the scoped agents

**Built.** `plan_execute` and `react` do not rely on the rule rewrite alone. Their interpreter, one structured model call in `agent/scope.py`, reads the question in its conversation:

```mermaid
flowchart LR
    subgraph Session["Chat session, memory.py"]
        Q[Earlier questions:<br/>as asked and as resolved]
        R[Entity register:<br/>from tool results only]
        P[Pending clarification<br/>or approval]
    end
    T[Tool results of each turn] -->|entities_from_results| R
    Q -->|last 6| I[Interpreter]
    R -->|last 40| I
    P --> I
    N[New question] --> I
    I --> G[Grounding checks in code]
    G -->|grounded| S[Scoped plan or ReAct loop]
    G -->|ungrounded| D[Identifier dropped,<br/>or rules interpret instead]
```

| Input | Contents | Never included |
|---|---|---|
| Earlier questions | Up to 6, each as asked and as the session resolved it | Answers, explanations, or any model-written text |
| Entity register | Up to 40 entries: copies, packages, versions, and advisories that `find_findings`, `list_instances`, `get_production_exposure`, `get_direct_parents`, `get_direct_dependencies`, `get_advisory`, and `simulate_override` returned, each with its turn and a short note such as "direct parent of node_modules/retire" | Hypothetical versions from a simulation, and advisory text |
| Pending question | The clarifying question the agent is waiting on | |

This keeps [design rule 4](#design-rules): the register holds identifiers that tools returned, never sentences. A follow-up such as "What else does its parent depend on?" (`CONV-007`) resolves to a copy that only an earlier result named. Any version, install path, or advisory ID in the interpretation must appear in the question, the earlier questions, or the register. An inferred one is dropped with a warning, and an invented what-if version rejects the interpretation, so the rules interpret the question instead.

The session defers a reference to the interpreter only when the rules find no subject for it and a model is set. Without a model, the rule rewrite and its "which one?" question apply as before. A known weakness: the register can carry an earlier package into a fresh question about the whole application, as `CONV-005` shows in [case study 02](../case-study/02-plan-and-execute-vs-react/).

## When to persist and summarize

| Moment | Action | LLM used? |
|---|---|---|
| Each tool call | Save the full result under a handle | No |
| End of each turn | Write the turn record and update focus | No |
| Failed verification | Save the trace, with no sentences stored as facts | No |
| Topic change, or focus and turn digests exceed 600 tokens | Combine older turns into a topic record, keeping their handles | No |
| Fingerprint change | Mark handles stale, and rerun tools when needed | No |
| User states a fact | Save it as `user_stated` | No |

Summaries are built by code from the structured turn records. An LLM summary could carry an error or injected advisory text into every later turn. Combining turns shrinks what is selected, and it does not delete anything from the ledger.

## Selecting the relevant turns

1. **Check for a pending clarification.** If one exists, always include it.
2. **Extract entities.** Rules find packages, versions, install paths, and advisory IDs.
3. **Classify the question.**
   - **Standalone:** All entities are explicit, so no earlier turns are sent.
   - **Follow-up:** A reference such as "that" or "the nyc one" resolves through focus.
   - **Unresolved:** The agent asks, and does not guess.
4. **Find candidates.** The entity index finds matching turns, and `linked_turns` adds their ancestors. Turn 100 can reach turn 3 without passing through the turns between them.
5. **Rank and cut.** Prefer linked turns, then entity overlap, then recency. Keep at most 3 turns and 800 tokens.
6. **Reload facts.** Current results come from each turn's handles. Stale handles cause a tool rerun.

Embeddings are left out for now. The important references are exact identifiers, which rules match repeatably. Add embeddings only if tests show that vague follow-ups are being missed.

## Security

| Threat | Control |
|---|---|
| Injected advisory text steers the planner | The planner never receives advisory text |
| Injected text enters memory | The ledger stores structured fields and verified sentences only |
| An invented fact is remembered | Rejected drafts are never saved as facts |
| A user assertion becomes evidence | `user_stated` items cannot be cited |
| A hypothetical becomes fact | Scenarios are stored apart from findings |
| An old fact is reused after new data | Handles are tied to the graph fingerprint |
| Data from another session leaks in | Selection is scoped to one session and one snapshot |

## Changes needed in existing code

| Change | Reason |
|---|---|
| Add evidence to `get_coverage_limits` | It returns none, so sentences about limits cannot pass the citation check |
| Add `derived` evidence to `simulate_override` | On O1 it returns 1 item, so "3 removed" and "17 paths" have no citation |
| Add `derived_from` to `Evidence` | Cards need it, and the field does not exist yet |
| Emit `derived` evidence for path counts | Totals exist only in `ToolResult.total` |
| Add evidence to `get_review_order` | It returns none. This affects `CAP-008`, which is outside the assessment scope |
| Keep all rows from `get_dependency_paths` | The result store needs the complete result |

Limit evidence has no source file, so the citation validity metric must treat it as a valid kind of citation.

## Planned modules

```text
src/depgraph/agent/
    context.py     build_plan_context, build_compose_context, build_repair_context
    results.py     Result store, handles, and expand
    memory.py      Turn ledger, focus, scenarios, and turn selection
                   (built so far: in-memory session, entity register, pending approval)
    scope.py       Built: ConversationContext, the register's entities, and the interpreter prompt
```

`AgentState` drops `messages` with `add_messages`, and adds `cards`, `session_id`, and `context_report`. Messages are rebuilt for each LLM call.

## Observability

Each run adds a context report to its trace:

- Estimated tokens per section, and Ollama's reported prompt count
- Items dropped or evicted
- Turns selected, and why
- Expansions made
- Prompt version

## Build order

| Stage | Scope | Reason |
|---|---|---|
| 1 | Evidence changes, cards, result store, and `expand` | Q1 needs these, even in a single run |
| 2 | Turn ledger, focus, and turn selection through `depgraph chat --session <id>` | Partly built: `depgraph chat` keeps an in-memory session with no `--session` |

`depgraph ask` stays stateless, so `REPEAT-002` remains valid. Only `depgraph chat` builds a conversation context for the scoped agents.

## Tests

Most tests need no model.

| Area | Test |
|---|---|
| Budget | Every intent stays within budget |
| Completeness | Q1's context keeps all 7 copies and 12 findings |
| Citations | Every card resolves to source evidence |
| Injection | Planner context contains no advisory text |
| Expansion | A partial view always reports the true total |
| Expansion | Expansion stops at level 4 and at the round limit |
| Selection | An unrelated turn 100 receives no earlier turns |
| Selection | A follow-up reaches its linked turn past 50 unrelated turns |
| Scenarios | A hypothetical does not affect later real answers |
| Staleness | A fingerprint change forces a tool rerun |
| Persistence | A rejected draft is never saved as a fact |
| Persistence | Injected advisory text never reaches the ledger |
