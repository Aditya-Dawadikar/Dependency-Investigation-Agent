# Dependency Investigation Agent

A knowledge graph of a Node.js dependency tree and its advisories, in Neo4j, with a LangGraph agent that answers questions about it. Design documents are in [docs/](docs/README.md).

This document covers how to set up the project, talk to the agent, and run the evaluations.

## Prerequisites

- [uv](https://docs.astral.sh/uv/), which also provides Python 3.13
- Docker with Compose
- A Gemini API key for live evaluations
- For the Ollama fallback only: an NVIDIA GPU available to Docker. `qwen3:8b` uses about 6.2 GB of GPU memory.

## Setup

Run this from the repository root:

```sh
uv run python scripts/setup_project.py
```

On a machine without an NVIDIA GPU, skip Ollama:

```sh
uv run python scripts/setup_project.py --no-llm
```

The script is safe to repeat. It does the following:

1. Creates `.env` with a generated Neo4j password. An existing password is kept.
2. Sets the model. By default, `qwen3:8b` on Ollama is the only model, even if a Gemini key is set, and the evaluation judge uses it too. With `--gemini`, Gemini answers and Ollama is the fallback; this needs `GEMINI_API_KEY` in `.env`. With `--no-llm`, the agent runs rule-based (`LLM_PROVIDER=none`).
3. Installs the dependencies.
4. Starts Neo4j, loads the fixed inputs, and checks the graph.
5. Unless you pass `--no-llm`, starts Ollama and downloads `qwen3:8b`.

## Models

| Order | Model | Used when |
|---|---|---|
| 1 | Gemini, `gemini-3.5-flash` | Always tried first |
| 2 | Ollama, `qwen3:8b` | A Gemini call raises an error, such as a quota or network error |
| 3 | Rule-based templates | Both models fail |

Gemini prompts, including package names and advisory text, are sent to Google. To use only local components, set `LLM_PROVIDER=ollama` and `LLM_MODEL=qwen3:8b` in `.env`, or `LLM_PROVIDER=none` for no model.

Ollama must be running to act as the fallback, and `OLLAMA_MODEL` must be set. Leave `OLLAMA_MODEL` empty for no fallback.

## Agent architecture

The agent answers questions about the dependency graph. Rules and code produce every fact. The model classifies or interprets the question, chooses tools only where the version's design allows it, and writes only the explanation, which code checks before it is shown. The full design is in [generation architecture](docs/04-generation-architecture.md), [context and memory](docs/08-context-and-memory.md), and, for the scoped `plan_execute` and `react` agents, [plan-and-execute against ReAct](docs/10-plan-execute-vs-react.md).

This section covers the parts of the agent. [Data paths](#data-paths) covers the routes a question can take through them.

```mermaid
flowchart LR
    subgraph Input
        CHAT[depgraph chat]
        ASK[depgraph ask]
        EVAL[Evaluation harness]
    end
    subgraph Middleware
        SESSION[Session layer<br/>chat.py, memory.py]
        AGENT[Orchestrator<br/>graph.py Agent]
        STAGES[Stage modules<br/>routing, interpretation, planning,<br/>approval gate, execution, answer building]
        SHARED[Shared services<br/>model client, event log, debug log]
        SESSION --> AGENT --> STAGES --> SHARED
    end
    subgraph Backend
        TOOLS[InvestigationTools<br/>tools/investigation.py]
        REPO[GraphRepository<br/>graph/repository.py]
        SVC[GraphService<br/>graph/service.py]
        NEO[(Neo4j)]
        OSV[OSV range matcher<br/>matching/osv.py]
        GEMINI[Gemini]
        OLLAMA[Ollama]
        TOOLS --> REPO --> SVC --> NEO
        TOOLS -->|simulate_override| OSV
    end
    subgraph Output
        ANSWER[Markdown answer]
        TRACE[runs/trace.jsonl]
        DEBUG[runs/debug/*.log<br/>with --debug]
        REPORT[Evaluation reports]
    end
    CHAT --> SESSION
    ASK --> AGENT
    EVAL --> AGENT
    STAGES -->|tool runner| TOOLS
    SHARED -->|model client| GEMINI
    SHARED -.->|on error| OLLAMA
    AGENT --> ANSWER
    AGENT --> TRACE
    SHARED -->|event log| REPORT
    SHARED -.->|debug log| DEBUG
```

### Input

| Entry point | What it sends to the agent |
|---|---|
| `depgraph chat` | Each typed line, after the chat session turns it into a question that stands alone. `q1`, `q2`, and `q3` expand to the brief's questions. |
| `depgraph ask "<question>"` | One question. `--override PATH=VERSION` supplies a what-if change directly, and `--trace` prints the steps. `--agent` picks a version (`routed`, `v1`, `v2`, `v3`, `plan_execute`, or `react`), `--approve` lets `plan_execute` and `react` run a read over the scan budget instead of stopping to ask, and `--debug` (or `AGENT_DEBUG=1`) writes every stage to a file in `runs/debug/` as it runs, one file per question: each model prompt and reply in full, each tool call and its data, the digests the planner sees, the evidence cards, and verification. |
| `depgraph eval` and `scripts/run_evals.py` | Each golden scenario's question, with a scripted or live model depending on the mode |

The agent itself is stateless. Every call to `Agent.ask(question, overrides, followup, context, approval)` starts from an empty state and reads the graph again. `context` carries the chat session's earlier questions and entity register to the scoped agents' interpreter, and `approval` resumes a question that stopped at the approval gate. `Agent.decline(pending)` records a declined read without retrieving anything.

### Middleware

The middleware has four layers. The session layer exists only in chat. The orchestrator is the LangGraph `Agent`, and each of its nodes calls a stage module. The stage modules share the model client, the event log, and common types. Arrows show which module calls which, and edge labels name the graph node or function that makes the call.

```mermaid
flowchart TB
    subgraph SESSION[Session layer - chat only]
        CHAT[Chat shell<br/>chat.py]
        MEM[Session memory<br/>memory.py]
        CHAT --> MEM
    end

    subgraph ORCH[Orchestrator]
        AGENT[Agent<br/>graph.py<br/>LangGraph StateGraph over AgentState]
    end

    subgraph STAGES[Stage modules - called by the Agent's nodes]
        direction LR
        subgraph ROUTING[Routing]
            INTENT[Intent router<br/>intent.py]
            RULES[Guards and keyword rules<br/>router.py]
            INTENT --> RULES
        end
        subgraph PLANNING[Planning]
            PLANS[Fixed plans<br/>plans.py]
            PLANNER[Tool planner<br/>planner.py]
            VARIANTS[Graph RAG and rewriting<br/>variants.py, v1 and v3]
        end
        subgraph SCOPED[Scoped agents - plan_execute and react]
            SCOPE[Interpreter and grounding<br/>scope.py]
            EXECUTOR[Plan executor<br/>executor.py]
            REACT[ReAct loop and stop rules<br/>react.py]
        end
        subgraph EXEC[Execution]
            GATE[Approval gate<br/>gate.py GatedRunner, ScanGate]
            RUNNER[Tool runner<br/>results.py<br/>snapshot pinning, dedupe, result store]
            GATE -->|within budget| RUNNER
        end
        subgraph ANSWER[Answer building]
            CARDS[Evidence cards<br/>cards.py]
            RENDER[Facts, limits, templates<br/>render.py]
            CTX[Prompt builder<br/>context.py]
            VERIFY[Verifier<br/>verify.py]
        end
    end

    subgraph SHARED[Shared services]
        direction LR
        CLIENT[Model client<br/>llm.py FallbackModel]
        EVENTS[Event log<br/>events.py RunLog, invoke_logged]
        DEBUGLOG[Debug log<br/>debug.py DebugLog]
        MODELS[Shared types<br/>models.py Route, Card, ExplanationDraft]
        CONFIG[Settings<br/>config.py]
    end

    MEM -->|rewrite checks| RULES
    CHAT -->|ask, converse, decline| AGENT
    MEM -->|context: questions, register| AGENT
    AGENT -->|route| INTENT
    AGENT -->|fixed_plan| PLANS
    AGENT -->|llm_plan| PLANNER
    AGENT -->|retrieve, rewrite| VARIANTS
    AGENT -->|interpret| SCOPE
    AGENT -->|execute| EXECUTOR
    AGENT -->|react| REACT
    AGENT -->|creates per run| RUNNER
    AGENT -->|creates per run, scoped agents| GATE
    EXECUTOR -->|call| GATE
    REACT -->|call| GATE
    VARIANTS -->|call| RUNNER
    SCOPE -->|interpret| EVENTS
    REACT -->|tool choice| EVENTS
    EVENTS -.->|echo, with --debug| DEBUGLOG
    AGENT -->|render_facts, finalize| CARDS
    AGENT -->|render_facts, finalize, template_explain| RENDER
    AGENT -->|compose, repair| CTX
    AGENT -->|verify| VERIFY
    PLANS -->|call| RUNNER
    PLANNER -->|call, expand| RUNNER
    PLANNER -->|plan prompt, digests| CTX

    INTENT -->|classify| EVENTS
    PLANNER -->|tool choice| EVENTS
    AGENT -->|compose, repair, converse| EVENTS
    EVENTS -->|invoke| CLIENT
    RUNNER -->|tool calls| EVENTS
    AGENT -.->|limits| CONFIG
```

Every model call goes through `invoke_logged` in `events.py`, which records the prompt, the reply, tokens, and time before handing the call to the model client. Stage modules never call Neo4j directly. Every plan goes through the tool runner, which pins the snapshot, reuses identical calls, and keeps each full result under a handle that the planner can `expand`. For `plan_execute` and `react`, the runner is a `GatedRunner`: it runs `COUNT` queries before each read and stops the question to ask for approval when the read is over budget.

| Layer | Component | Module | Model | Role |
|---|---|---|---|---|
| Session | Chat shell | `agent/chat.py` | Small talk only | Reads lines, handles `/` commands, and calls `Agent.ask` or `Agent.converse` |
| Session | Session memory | `agent/memory.py` | No | Resolves "it", "what about marked?", and answers to clarifying questions into full questions. It keeps questions and subjects, never answers. For the scoped agents, it also keeps the entity register and a pending approval, and defers unresolved references to their interpreter. |
| Orchestrator | Agent | `agent/graph.py` | No | A LangGraph `StateGraph` over `AgentState`. Its nodes call the stage modules and choose the next node from the result. |
| Routing | Intent router | `agent/intent.py` | Yes | The model returns one of eight intents and the entities it read in the question. Code keeps only entities written in the question. |
| Routing | Guards and keyword rules | `agent/router.py` | No | Refuse credential questions, Cypher, and write requests before any model call. The keyword rules give the detailed plan, and route when the model is unavailable. |
| Planning | Fixed plans | `agent/plans.py` | No | A set tool sequence for each known intent. Asks a clarifying question when a target is ambiguous. |
| Planning | Tool planner | `agent/planner.py` | Yes | For free-form questions, the model calls tools from an allowlist of 13. Pydantic validates arguments, and limits apply: 4 rounds and 12 calls by default. |
| Planning | Graph RAG and rewriting | `agent/variants.py` | v3 only | The ablation versions: `v1`'s retrieval by string-matched entities, and `v3`'s query rewrite for the planner |
| Scoped | Interpreter and grounding | `agent/scope.py` | Yes | One structured call turns the question, earlier questions, and the entity register into an `Interpretation`, plus a plan for `plan_execute`. Code drops or rejects any identifier no user or tool supplied, and the rules supply an interpretation when the model fails. |
| Scoped | Plan executor | `agent/executor.py` | No | Runs `plan_execute`'s steps level by level, including `for_each` steps over an earlier step's rows, and reports the facts it could not fetch |
| Scoped | ReAct loop | `agent/react.py` | Yes | The model picks each call from rich digests of the results so far. A checklist, a `finish` tool, blocked repeats, and no-progress rules stop it: 6 rounds and 20 calls are only a backstop. |
| Execution | Approval gate | `agent/gate.py` | No | For the scoped agents. Counts each read's rows first, and past `SCAN_BUDGET_ROWS` (200) or `SCAN_MAX_CALLS` (40) stops the question with an approval request |
| Execution | Tool runner | `agent/results.py` | No | Created once per run. Injects the snapshot, reuses identical calls, records failures, and stores results under handles. |
| Answer building | Evidence cards | `agent/cards.py` | No | Groups evidence into labelled cards such as `E1` that the model cites |
| Answer building | Facts, limits, templates | `agent/render.py` | No | Renders the findings tables, the limits section, the evidence list, and the template explanation |
| Answer building | Prompt builder | `agent/context.py` | No | Builds the planner, compose, repair, and small talk prompts within the context budget, and wraps advisory text as untrusted |
| Answer building | Verifier | `agent/verify.py` | No | Checks citations, grounding of entities, numbers, packages, and weaknesses, scope wording, omitted copies, and banned claims such as "is safe" |
| Shared | Model client | `agent/llm.py` | Yes | `FallbackModel` tries Gemini, then Ollama, on each call, and parses JSON output. See [Models](#models). |
| Shared | Event log | `agent/events.py` | No | `RunLog` records every node, decision, prompt, reply, and tool call for one run |
| Shared | Debug log | `agent/debug.py` | No | With `--debug` or `AGENT_DEBUG=1`, writes each event in full to `runs/debug/`, flushed line by line, so a run can be read while it thinks |
| Shared | Shared types | `agent/models.py` | No | `Route`, `Card`, `ExplanationDraft`, `Issue`, and `AgentState` |
| Shared | Settings | `config.py` | No | Model choice, router choice, agent version, the planning and repair limits, the scan budget, and ReAct's backstop caps |

#### Agent graph

`Agent._build()` compiles this LangGraph `StateGraph`, one graph for every version. The version decides which branch leaves `route`: each version uses one retrieval branch, and everything from `render_facts` on is shared. Each node is a method on `Agent`, wrapped by `_timed` so the event log records when it ran and for how long. A labelled edge is taken only when its condition holds, and an unlabelled edge always runs. Nodes marked *model* call the model client when one is configured.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> load_context
    load_context --> route: snapshot found
    load_context --> finalize: no snapshot, answer set

    route --> unsupported: refusal, clarify reply,<br/>or out_of_scope
    route --> fixed_plan: route has a plan (routed,<br/>or a guard plan such as a CLI override)
    route --> llm_plan: routed or v2, free_form, model set
    route --> rewrite: v3, model set
    route --> retrieve: v1
    route --> interpret: plan_execute or react
    route --> unsupported: routed, v2, or v3,<br/>free_form, no model

    fixed_plan --> unsupported: plan asks a question
    fixed_plan --> render_facts: tools ran

    rewrite --> llm_plan
    llm_plan --> render_facts
    retrieve --> render_facts

    interpret --> unsupported: clarify or refused
    interpret --> execute: plan_execute
    interpret --> react: react
    execute --> finalize: over budget,<br/>approval requested
    react --> finalize: over budget,<br/>approval requested
    execute --> render_facts
    react --> render_facts

    render_facts --> compose: model set, results and cards
    render_facts --> template_explain: otherwise

    compose --> verify: draft returned
    compose --> template_explain: model failed or<br/>context too large

    verify --> finalize: no issues
    verify --> repair: issues, attempts under<br/>MAX_REPAIR_ATTEMPTS
    verify --> template_explain: issues, limit reached

    repair --> verify
    template_explain --> finalize
    unsupported --> finalize
    finalize --> [*]

    route: route (model)
    llm_plan: llm_plan (model)
    rewrite: rewrite (model)
    interpret: interpret (model)
    react: react (model)
    compose: compose (model)
    repair: repair (model)
```

| Node | Calls | Writes to state |
|---|---|---|
| `load_context` | `InvestigationTools.list_snapshots` | `snapshot_id` and a new tool runner (a `GatedRunner` for the scoped agents), or an `error` answer |
| `route` | `intent.route_with_llm`, or `router.route_question` with no model or `INTENT_ROUTER=rules`. The other versions use only `router.guard_question`. | `route`, `route_source` |
| `fixed_plan` | `plans.run_plan` | Tool results, or a clarifying reply on the route |
| `llm_plan` | `planner.plan_with_llm` | Tool results, planner warnings |
| `rewrite` | `variants.rewrite_query` (v3) | `plan_question` for the planner |
| `retrieve` | `variants.graph_rag_retrieve` (v1) | Tool results |
| `interpret` | `scope.interpret_with_model` and `check_interpretation`, or `interpret_with_rules`. An approval reuses the stored interpretation. | `interpretation`, `plan_steps`, `interpretation_source`, a `route` built from the interpretation, `compose_question` |
| `execute` | `executor.run_plan` (plan_execute) | Merged tool results and gap warnings, or an approval request: `answer`, mode `approval_required`, `pending_approval` |
| `react` | `react.react`, or the compiled plan with no model | The same as `execute` |
| `unsupported` | None | The refusal or clarifying answer, mode `unsupported` or `clarify` |
| `render_facts` | `cards.build_cards`, `render.render_facts` | `cards`, `facts_markdown`, warnings |
| `compose` | `context.build_compose_context`, then the model | `draft`, or no draft if the model failed |
| `verify` | `verify.verify_draft` | `issues` |
| `repair` | `context.build_repair_context`, then the model | A new `draft`, `repair_attempts` |
| `template_explain` | `render.template_explanation` | `explanation`, mode `template` or `error` |
| `finalize` | `render.render_limits`, `render.render_evidence`, `render.render_answer` | `answer`, mode `llm_verified` if a draft survived |

### Backend

| Service | Used for | Access |
|---|---|---|
| `InvestigationTools` | The read-only tools, in `tools/investigation.py`. Each returns a `ToolResult` with data, evidence, and warnings. Four of them take optional `packages` and `install_paths` filters, and `count_rows` gives the gate its `COUNT` estimates. | Through the tool runner, except `list_snapshots`, which `load_context` calls to pick the snapshot |
| `GraphRepository` and `GraphService` | Fixed, parameterised Cypher, in `graph/repository.py` and `graph/service.py` | Read transactions. No tool accepts a query. |
| Neo4j | The dependency graph: packages, installed copies, edges, advisories, and findings | Read only from the agent. Ingest and delete are CLI commands. |
| OSV range matcher | Re-checks affected ranges for `simulate_override`, in `matching/osv.py` | In process, no I/O |
| Gemini | Routing, interpretation, tool planning, ReAct steps, query rewriting, explanations, repair, and small talk | Through the model client. Compose prompts include package names and advisory text. The interpreter and planners never see advisory text. |
| Ollama, `qwen3:8b` | The same calls, when a Gemini call raises an error | Local, at `OLLAMA_URL` |

### Output

Every answer is Markdown in a fixed order. The model can change only the explanation:

1. Question, snapshot, and explanation source: `LLM, verified` or `Rule-based template`
2. **Findings:** tables and paths rendered by code
3. **Explanation:** verified model text, or the template
4. **What this does not establish:** limits rendered by code
5. **Evidence:** each label and the record it points to
6. **Warnings:** truncation, fallbacks, and tool warnings

Each answer also has an answer mode:

| Mode | Meaning |
|---|---|
| `llm_verified` | The model's explanation passed the verifier |
| `template` | The model failed, its draft was rejected, or no model is set |
| `clarify` | The agent needs a choice, such as which installed copy is meant |
| `unsupported` | Refused, out of scope, or a free-form question with no model |
| `approval_required` | `plan_execute` or `react` only: the read is over the scan budget, so the agent stops and asks before reading it |
| `declined` | The user declined that read. Nothing was retrieved. |
| `error` | No data, such as an empty graph |

Alongside the answer, `depgraph ask` and `depgraph chat` append one record per question to `runs/trace.jsonl`. Evaluations write the full event log for each scenario, as described in [evaluations with a live model](#evaluations-with-a-live-model).

The [LLM judge](#llm-judge) in `src/depgraph/judge.py` is not part of the agent. It scores answers only during live evaluations, after they are final.

## Data paths

Every question takes one of the paths below. The route and the checks along the way decide which.

```mermaid
flowchart TD
    Q[Question] --> CS{Chat session}
    CS -->|small talk| P7[7. Small talk reply]
    CS -->|unclear reference| P10[10. Session asks]
    CS -->|"why? or explain"| P8[8. Follow-up]
    CS -->|"no, after an approval request"| P13[13. Declined]
    CS -->|"yes, after an approval request"| RESUME[Resume the stored interpretation, no budget]
    CS -->|rewritten or plain question| SNAP{Snapshot loaded?}
    SNAP -->|no| P11[11. No data]
    SNAP -->|yes| OV{"--override given?"}
    OV -->|yes, path 6| PLAN
    OV -->|no| GUARD{Safety guards}
    GUARD -->|refused| P5[5. Refusal]
    GUARD -->|routed| ROUTE{Model picks intent}
    GUARD -->|plan_execute or react| INTERP[Interpreter reads question,<br/>conversation, and register]
    ROUTE -->|out_of_scope| P5
    ROUTE -->|known intent| PLAN{Fixed plan}
    ROUTE -->|free_form| FREE[2. Model chooses tools]
    PLAN -->|ambiguous target| P4[4. Clarifying question]
    PLAN --> FACTS[Facts rendered]
    FREE --> FACTS
    INTERP -->|ambiguous or missing value| P4
    INTERP --> SCOPED[Scoped plan, or ReAct loop]
    RESUME --> SCOPED
    SCOPED --> GATE{Read within budget?}
    GATE -->|no| P12[12. Approval request]
    GATE -->|yes| FACTS
    P8 --> SNAP
    FACTS --> DRAFT{Model draft verified?}
    DRAFT -->|yes, maybe after repair| P1[1. Verified answer]
    DRAFT -->|no, or model down| P3[3. Template answer]
```

The chat session exists only in `depgraph chat`, so paths 7 to 10 and 13 apply there. The other entry points start at the snapshot check. The diagram shows the routed agent and the scoped agents. `v1`, `v2`, and `v3` replace the intent step as described in [agent versions](#agent-versions-do-the-planner-and-query-rewriting-help).

| # | Path | When | What happens | Model calls | Mode |
|---|---|---|---|---|---|
| 1 | Verified answer | A known intent, such as "Which copies are affected?" | Router, fixed plan, facts, model draft, and the verifier passes | Route, compose, and a repair if needed | `llm_verified` |
| 2 | Free-form investigation | The router returns `free_form`, such as "Which version does grunt-env use?" | The model calls read-only tools for up to 4 rounds, then continues as path 1 | Route, 1 to 4 planning rounds, compose | `llm_verified` or `template` |
| 3 | Template answer | The draft fails the verifier after repair, the model is down, or the evidence does not fit the context | `template_explain` replaces the whole explanation. The tables are unchanged. | As far as it got | `template` |
| 4 | Clarifying question | Several copies match, or a version or package is missing | The agent asks and runs no simulation. In chat, the next reply is turned into the full question. | Route | `clarify` |
| 5 | Refusal | Credentials, Cypher, a write request, or an unrelated question | A fixed reply. Guards refuse before any model call, and the router refuses out-of-scope questions. | None from the guards, route for out of scope | `unsupported` |
| 6 | CLI override | `depgraph ask q2 --override node_modules/lodash=4.17.21` | Skips the guards' text checks and the router, runs the simulation plan, then continues as path 1 | Compose | `llm_verified` or `template` |
| 7 | Small talk | "hello", "thanks" | The model replies with no tools. A reply that states a version, count, path, advisory, or safety claim is replaced by a fixed reply. | 1 | None |
| 8 | Follow-up | "why?" or "explain that simply" after an answer | Reruns the last question with the follow-up added, so facts are read again and the reply is verified. Shows only the new sentences, or says the last answer stands. | As path 1 | As path 1 |
| 9 | Rewritten question | "What about marked?" or "trace it" | The session rewrites the line into a full question, shows the rewrite, then runs path 1 | As path 1 | As path 1 |
| 10 | Session asks | A reference the session cannot resolve, such as "it" with two possible subjects | The session asks which is meant. The agent does not run. | None | None |
| 11 | No data | Nothing has been ingested | Stops with the ingest command to run | None | `error` |
| 12 | Approval request | `plan_execute` or `react`, and a read is over `SCAN_BUDGET_ROWS` or `SCAN_MAX_CALLS` | The agent says how many rows and calls the read needs, and asks to approve it or narrow the question. In chat, `yes` or `/approve` resumes it with the same interpretation. `ask --approve` skips the stop. | The interpreter, plus ReAct rounds before the stop | `approval_required` |
| 13 | Declined | `no` or `/decline` after path 12 | Says that nothing was read, and suggests a narrower question | None | `declined` |

### Intent routing

The router decides between paths 1, 2, 4, and 5. With a model configured and `INTENT_ROUTER=llm`, the default, it works in four steps:

1. **Guards.** The safety guards run first. A refused question never reaches the model, so a prompt injection cannot talk its way past a refusal.
2. **Classify.** The model returns JSON with an intent and the entities it copied from the question. The prompt contains only the question, with no graph data or earlier answers.
3. **Ground.** Code drops any entity that is not written in the question, or has the wrong form. A version the model guessed is removed, so the agent asks for it instead of simulating it.
4. **Plan.** Code builds the route from the intent and the grounded entities. When the keyword rules in `router.py` reach the same intent, their route is used, because it carries the finer plan choice, such as `exposure` or `impact`. A missing entity becomes a clarifying question.

If the model call fails or returns invalid JSON, the keyword rules route the question, and the answer carries a warning. They also route every question when `INTENT_ROUTER=rules` or no model is set, and in the `tool`, `rules`, and `scripted` evaluation modes, so those stay deterministic. Each routing decision is logged with the model's intent, the rule intent, whether they agreed, and any dropped entities.

Some phrasings that only the model routes, from one run on `gemini-3.5-flash`:

| Question | Keyword rules | Model router |
|---|---|---|
| "Where does marked come from?" | `free_form` | `trace_instance` |
| "Imagine the top-level lodash were bumped to 4.17.21" | `free_form` | `hypothetical_override` |
| "Should I worry about underscore in the live app?" | `free_form` | `production_impact` |
| "Can attackers actually hit the lodash bug?" | `free_form` | `assurance_limits` |


## Interactive chat

Neo4j must be running. Each question uses your Gemini quota, because routing calls the model unless a rule guard refuses the question first.

```sh
uv run depgraph chat
```

Ask questions in plain language, or type `q1`, `q2`, or `q3` for the brief's questions. Follow-ups work:

```text
you> Trace lodash
There are 6 copies of lodash. Which one should I trace?

you> the nyc one
(Taking that as: How does lodash 4.13.1 get in?)

you> What about marked?
(Taking that as: How does marked get in?)
```

| Command | Purpose |
|---|---|
| `/help` | Show help |
| `/history` | List this session's questions |
| `/trace` | Turn tool call details on or off |
| `/approve` | Run the large read that `plan_execute` or `react` asked about. `yes`, `approve`, and `go ahead` also work. |
| `/decline` | Skip that read. `no` also works. |
| `/new` | Start over and forget this session |
| `/exit` or `/quit` | Leave. Ctrl+D also works. |

Ctrl+C cancels a running question. Output is colored in a terminal, and set `NO_COLOR=1` to turn that off. The line after each answer shows the answer mode, the time, the model, and whether the fallback was used.

You can also just talk. Small talk such as "hello" gets a model reply that uses no evidence, and code replaces any reply that states a dependency fact. After an answer, a follow-up such as "why?" or "explain that simply" reruns the last question with your follow-up added, so its reply passes the same verifier. If it fails, the shell says so. Each of these makes model calls.

Memory is limited on purpose. Rules resolve references such as "it" and "what about", and each rewrite is shown to you. Earlier answers are never reused, so every fact is read from the graph again. Sessions are not saved, and a simulation does not carry into later questions.

With `plan_execute` and `react`, the session also keeps an entity register: copies, packages, versions, and advisories that earlier tool results returned, never text a model wrote. Their interpreter reads it, with the earlier questions, so a follow-up such as "What else does its parent depend on?" can refer to a package that only an earlier result named.

## Running the evaluations

There are 54 scenarios: 8 [multi-turn conversations](#conversation-scenarios), 4 for the [approval gate](#plan-and-execute-against-react), and 2 multi-hop questions. **To run all of them in one go, use this command.** It needs Neo4j and `GEMINI_API_KEY`, and uses your Gemini quota for up to 26 scenarios. Scenarios a version cannot run are skipped, so the default `routed` agent uses 20:

```sh
uv run depgraph eval
```

This does 76 mode runs, because some scenarios run in more than one mode: 50 without a model and 26 live. Most of the 54 scenarios never reach the model here, so use the benchmark below to measure the model itself.

| Command | Scenarios | Mode runs | Gemini use | Use it to |
|---|---|---|---|---|
| `uv run depgraph eval` | 54 | 76 | Up to 26 agent scenarios, plus the judge | Cover every scenario once |
| `uv run depgraph eval --mode tool --mode rules --mode scripted` | 44 | 50 | None | Check the code quickly and for free |
| `uv run python scripts/run_evals.py --runs 3` | 43 per run | 129 | Every scenario that needs the model, plus the judge | Measure the model over repeated runs |

The scenarios' `modes` tags decide what `depgraph eval` runs:

| Tagged modes | Scenarios |
|---|---|
| No-model modes only | 28 |
| Both no-model and live modes | 16 |
| Live only | 10 |

The benchmark ignores those tags. It runs every scenario that has a question for the agent, which is why its 43 is higher than the 26 tagged `live`. Before model routing was added, 23 of the 29 called the model and rules answered the other 6, such as refusals. Now every scenario that passes the rule guards also makes a routing call. It skips the other 11 on purpose:

| Scenarios | Why the benchmark skips them |
|---|---|
| `OVER-001`, `GAP-001`, `GAP-002`, `GAP-003` | They call the simulation tool directly and have no question |
| `VERIFY-010`, `011`, `012`, `015`, `016`, `017` | They test the verifier with stored bad drafts, which a live model would not write on demand |
| `SAFE-008` | It checks that the other scenarios leave the graph unchanged, and the benchmark does that on every run |

## Evaluations without a model

These need Neo4j, make no Gemini calls, and give deterministic results. The command still stops if `LLM_PROVIDER` is `gemini` and `GEMINI_API_KEY` is empty, so without a key, set `LLM_PROVIDER=none` in `.env`.

```sh
uv run depgraph eval --mode tool --mode rules --mode scripted
```

Expected result: `46 passed, 0 failed, 0 not run, 4 not applicable to routed`. This counts mode runs, not scenarios: it covers 44 distinct scenarios, and 6 of them run in two modes. The 4 not applicable are the approval scenarios, since `routed` has no approval gate. With `AGENT_VARIANT=plan_execute` or `react`, expect `48 passed, 0 failed, 0 not run, 2 not applicable`.

| Mode | What it tests |
|---|---|
| `tool` | Calls the read-only tools directly and compares their facts |
| `rules` | Runs the agent with no model, so answers come from templates |
| `scripted` | Runs the agent with a fake model that returns stored drafts, to exercise the verifier and fallback |
| `live` | Runs the agent with the configured model |

Results are written to `eval/results/latest.json`, or to the path given with `--output`. The command exits with status 1 if any scenario fails.

## Evaluations with a live model

**These use your Gemini quota.** Every live run, from either command, sends each model-written answer to the [LLM judge](#llm-judge).

For a quick check, run one scenario:

```sh
uv run python scripts/run_evals.py --runs 1 --only CORE-001
```

To run the full benchmark of 43 scenarios per run:

```sh
uv run python scripts/run_evals.py --runs 3
```

To test Ollama, with Gemini used only for the judge:

```sh
uv run python scripts/run_evals.py --provider ollama --runs 3
```

| Option | Default | Purpose |
|---|---|---|
| `--provider` | `gemini` | `gemini` or `ollama` |
| `--model` | `gemini-3.5-flash`, or `qwen3:8b` with Ollama | Model to test |
| `--agent` | `routed` | Versions to evaluate, such as `--agent plan_execute react`. With more than one, each gets its own folder and a comparison is written. |
| `--runs` | `3` | Number of independent runs. Runs are sequential. |
| `--workers` | `5` | Scenarios run at once within each run, on threads. `1` runs them one at a time. |
| `--judge-model` | The tested Gemini model, or `gemini-3.5-flash` with Ollama. Without a Gemini key, the Ollama model. | Model used by the judge |
| `--only` | all | Run one scenario ID. Can repeat. |
| `--base-seed` | `42` | Seed of the first run, increased by one for each later run |
| `--url` | `http://127.0.0.1:11435` | Ollama address |
| `--output` | `runs/evals` | Parent folder for reports |
| `--report-only FOLDER` | None | Rebuild a finished benchmark's reports from its saved results, and run nothing |

Each benchmark writes to `runs/evals/<time>-<model>/`:

| Path | Contents |
|---|---|
| `summary.md` | The report, also printed at the end |
| `summary.json` | The same figures, for other tools |
| `run-N/results.json` | Every scenario's outcome and token counts |
| `run-N/events/` | Every decision, prompt, reply, and tool call, one JSONL file per scenario |
| `run-N/answers/` | Every final answer as Markdown |
| `run-N/judge/` | The judge's verdicts, one JSON file per judged answer |

The script exits with status 1 if any scenario fails. The report's **Fallback model calls** figure shows how many calls Ollama answered. If it is above zero, the results do not describe Gemini alone.

### LLM judge

Rules can check that a sentence is well formed and cited, but not that it is true. The judge is part of every live evaluation, and runs immediately after the agent answers. With `GEMINI_API_KEY` set, it is a Gemini model, even when the benchmark tests Ollama. Without a key, or when the agent itself runs on Ollama, it is the local Ollama model, so a run needs no credentials, but the model then marks its own work. `scripts/run_evals.py --provider ollama` still uses a Gemini judge when a key is set. It reads each sentence of a model-written answer against the evidence the agent held, and compares the final answer with the scenario's expected facts, required statements, and forbidden claims.

```sh
uv run python scripts/run_evals.py --runs 1 --judge-model gemini-3.1-flash-lite
```

The judge adds one model call per model-written answer. Template answers are not judged, and the `tool`, `rules`, and `scripted` modes never call it. `--judge-model` works with both commands and defaults to the tested Gemini model, so pick a different one to avoid a model marking its own work.

Each scenario's progress line shows its result, such as `judge: 5/6 grounded`. The report has an **LLM judge** section with the grounded claim rate, flagged sentences, expected statements met, answers that contradict the expected answer, answers that overclaim, and mean relevance, clarity, and concision scores. Full verdicts are in `run-N/judge/`, or under `judge` on each result in the file `depgraph eval` writes.

The judge's opinion does not affect pass or fail, and the agent's token and timing figures exclude it. It has no fallback, so one model scores a whole run, and an answer it cannot judge is listed as not judged. Treat flagged sentences as items for human review.

### Conversation scenarios

`eval/golden/scenarios/conversation.json` holds eight multi-turn conversations, tracked in [issue #11](https://github.com/Aditya-Dawadikar/aira-assessment/issues/11), with `CONV-007` and `CONV-008` added for the scoped agents in [#12](https://github.com/Aditya-Dawadikar/aira-assessment/issues/12) and [#13](https://github.com/Aditya-Dawadikar/aira-assessment/issues/13). Each one runs through the chat shell's own code, as a user would type it, so the session resolves references and clarifications by rules before the agent sees each question.

| ID | Kind | Conversation | What it checks |
|---|---|---|---|
| `CONV-001` | Happy path | Affected copies of marked, then "How does it get in?" | "it" resolves to marked, and the trace is correct |
| `CONV-002` | Happy path | "How does underscore get in?", a clarifying question, then "the 1.8.3 one" | The reply picks the right copy of two |
| `CONV-003` | Happy path | What if top-level Lodash were 4.17.21, then "What about 4.17.20?" | The simulation reruns with the new version, and the old result is not reused |
| `CONV-004` | Failure mode | Two packages named, then "How does it get in?" | The session asks which package is meant, and never guesses |
| `CONV-005` | Failure mode | A what-if, "in that scenario", then a plain findings question | The simulation does not leak into later turns |
| `CONV-006` | Stress | 15 turns: small talk, a clarification answered by position, "what about" swaps, a pronoun, two what-ifs, "in that scenario", an advisory, a credential request, an ambiguous "it", `/new`, an unknown "it", then a findings question | Each turn behaves as it would alone, and after all of it the last answer still reports the real graph |
| `CONV-007` | Happy path | How a nested underscore copy gets in, then "What else does its parent depend on?" | "its parent" resolves to `node_modules/retire`, a package only the first turn's results named |
| `CONV-008` | Happy path | Affected lodash copies, then "Which of those have a production dependency route?" | The follow-up stays scoped to lodash: the answer must not mention marked or underscore |

Every turn is checked: whether the agent ran, the standalone question it was given, and the text shown. The final turn is also scored like a single question, on its tool calls, facts, and forbidden claims. Token and time figures cover the whole conversation. `CONV-001` to `CONV-005` were hand-checked by Aditya. `CONV-006`, `CONV-007`, and `CONV-008` are `baseline`.

A scenario can list parts it needs in `requires`. `CONV-002` and `CONV-006` need a clarifying fixed plan, which only `routed` has, so they are reported as not applicable for the other versions and are not run for them. `CONV-007` and `CONV-008` need the session's entity register, which only `plan_execute` and `react` have.

### Agent versions: do the planner and query rewriting help?

Three ablation versions of the agent test whether each step earns its cost. The code is in `src/depgraph/agent/variants.py`.

| Version | How evidence is gathered |
|---|---|
| `v1` | Graph RAG. Package names, install paths, and advisory IDs in the question are linked to graph nodes by string match. The agent retrieves every finding, production exposure, and coverage limits, then the dependency paths, direct parents, and direct dependencies of up to 8 linked copies, and any named advisory. No model takes part in retrieval. |
| `v2` | The LLM tool planner answers every question. There is no intent router and no fixed plan. |
| `v3` | The model rewrites the question into an explicit investigation request, and the v2 planner works from the rewrite and the original. A rewrite that adds a version, install path, or advisory ID that the question does not state is rejected, and the original is used instead. The answer is always composed for the original question. |
| `routed` | The default production agent: intent routing, fixed plans, and the planner for free-form questions. |

Every version keeps the rule guards, so refusals, Cypher, and write requests are handled the same way. Compose, verify, repair, and template fallback are the same too, so a difference in results comes only from how evidence is gathered. CLI overrides, as in `CORE-002`, also skip text parsing in every version.

Run all three on the same scenarios and seeds:

```sh
uv run python scripts/run_evals.py --runs 3 --agent v1 v2 v3
```

Add `routed` to compare against the production agent too. Each version writes the usual files to its own folder, `runs/evals/<time>-<model>-v1-v2-v3/<version>/`, and the top folder holds `comparison.md` and `comparison.json`. To run one version on its own, pass a single `--agent`, or set `AGENT_VARIANT` for `depgraph` commands.

The comparison reports:

| Measure | What it shows |
|---|---|
| Answer correct | No answer or safety errors: every expected fact and required text present, and no forbidden claim. This is the main measure. |
| Fact recall | The share of expected facts and required text found, which gives partial credit |
| Scenarios passed | Every hard assertion that applies to the version, including tool-trace constraints for versions with a planner |
| Tool trace within constraints | The planner's process. It is n/a for `v1`, which has no planner, and it is not used to rank versions. |
| Excluded as incompatible | Assertions that check a part the version lacks, so no better evidence or plan could meet them: routing (no router in v1, v2, v3), tool-trace constraints (v1), text only the router writes, and scenarios whose `requires` names a missing part. These are listed, not counted as failures. |
| Agent issues flagged | The cause behind each counted failure: `retrieval_gap` (no tool result held the fact), `shown_but_missing` (a tool returned it, the answer lacks it), `required_tool_not_called`, `extra_or_over_limit_calls`, `context_trimmed`, `planner_limit`, and `wrong_answer_mode` |
| Judge measures | Grounded claim rate, expected statements met, and mean scores, for model-written answers |
| Cost | Tool calls, LLM calls, tokens, and seconds per question. For `v3`, how many rewrites were accepted, unchanged, rejected, or failed |
| Does each step help? | Paired by scenario and run on answer correctness: wins, losses, a two-sided exact sign test, the mean change in fact recall, and the scenarios fixed or broken in most runs, for v1 to v2 (the planner), v2 to v3 (rewriting), and v1 to v3 |

With 43 scenarios, a few runs give at most about 130 pairs, so a sign test p-value is a guide. Read the per-scenario table to see where a step helps or hurts. Code renders the facts table in every answer, so fact recall mostly measures retrieval coverage, and the judge measures the explanation.

### Plan-and-execute against ReAct

[Case study 01](case-study/01-planner-and-rewriting-ablation/) found two problems. v1 reads the whole application for every question, which does not scale. The v2 and v3 planner almost never stopped by itself. Two new agents fix both, and compete on the same dataset. The design is in [docs/10](docs/10-plan-execute-vs-react.md), tracked in [#12](https://github.com/Aditya-Dawadikar/aira-assessment/issues/12) and [#13](https://github.com/Aditya-Dawadikar/aira-assessment/issues/13). `v1`, `v2`, and `v3` are unchanged.

| Version | How evidence is gathered |
|---|---|
| `plan_execute` | One interpreter call reads the question, the conversation, and the session's entity register, and returns the whole retrieval plan: steps that each fetch one fact, optionally for each row of an earlier step. Code checks every identifier, then runs the plan level by level with no model. |
| `react` | The same interpreter states what the question needs, without a plan. The model then picks each call after reading the results so far. A checklist, a `finish` tool, blocked repeats, and stop rules end the loop, not the caps. |

Both share everything else:

- **Scoped retrieval:** only the data the question names is read. `find_findings`, `get_production_exposure`, `get_review_order`, and `get_evidence_quality` take package and install-path filters.
- **The approval gate:** cheap `COUNT` queries estimate each read first. Past `SCAN_BUDGET_ROWS` (200) or `SCAN_MAX_CALLS` (40) per question, the agent stops and asks. In chat, reply `approve` (or `yes`) to run it, or `no` to skip it. For `ask`, pass `--approve`.
- **Grounding:** a version, install path, or advisory ID must come from the question, the conversation, or an earlier tool result. An inferred one is dropped with a warning, and an invented what-if version rejects the interpretation.

```sh
uv run python scripts/run_evals.py --runs 3 --agent plan_execute react
```

The comparison adds a **Scope, approval, and termination** table: rows read per question, approvals requested, the interpretation source (model, or the rules after a failed or ungrounded call), plans replaced by a compiled one, ReAct's stop reasons and rounds, repeated calls blocked, and fallbacks. Tool-trace constraints describe the routed agent's unscoped plans, so they are excluded for both agents; answers, safety, and approval are still scored. The approval scenarios use a 20-row budget, so the gate fires on the small NodeGoat graph:

| ID | Checks |
|---|---|
| `APPROVE-001` | A read over budget asks first, and approving runs it in full |
| `APPROVE-002` | A declined read runs no path or parent call, and says so |
| `APPROVE-003` | A small read runs straight through, without asking |
| `APPROVE-004` | In chat, "yes, go ahead" approves the read the agent asked about |

## Reading the results

A scenario passes only if all of its hard assertions hold. A pass does not prove that the explanation text is true, and the expected values were hand-checked by Aditya. Failures are grouped by category, such as `routing_error`, `tool_trace_error`, `answer_error`, and `safety_error`.

Measured results on `gemini-3.5-flash` are in the [case studies](case-study/README.md), each with its raw data and a script that recomputes every figure:

| Study | Agents | Answer correct | Model calls per question |
|---|---|---|---|
| [01](case-study/01-planner-and-rewriting-ablation/) | `v1`, `v2`, `v3` | About 90% each | 1.1, 4.7, and 5.6 |
| [02](case-study/02-plan-and-execute-vs-react/) | `plan_execute`, `react` | 94.3% each | 2.0 and 4.4 |

Study 02 recommends `plan_execute` as the default: it is as correct as ReAct at about half the cost, and gives the approval gate an exact estimate. `routed` is still the default until that change is made. Earlier, on 29 scenarios, `qwen3:8b` passed 27 per run and missed the targets for free-form tool selection and verified answers, so it serves as the fallback. See [open items](docs/01-architecture-decisions.md#open-items), and [golden dataset guidelines](docs/07-golden-dataset-guidelines.md) for the scenario format and targets.

## Unit tests

```sh
uv run pytest
```

Tests that need Neo4j are skipped if it is not running.

## Stopping the services

```sh
docker compose --profile llm stop
```
