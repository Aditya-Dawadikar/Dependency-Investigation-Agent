# Dependency Investigation Agent

A knowledge graph of OWASP NodeGoat's dependencies and five security advisories, stored in Neo4j, with a LangGraph agent that answers questions about it. Code computes every fact: affected copies, dependency paths, and what-if changes. The model only plans retrieval and writes the explanation, and code verifies that explanation before it is shown.

## Where to look

| What | Where |
|---|---|
| **Why the agent is built this way** | **[Case studies](case-study/README.md).** Each one has the raw run data and a script that recomputes every figure. |
| Sample answers to the brief's three questions | [Q1](case-study/02-plan-and-execute-vs-react/data/plan_execute/run-1/answers/CORE-001.md), [Q2](case-study/02-plan-and-execute-vs-react/data/plan_execute/run-1/answers/CORE-002.md), [Q3](case-study/01-planner-and-rewriting-ablation/data/v1/run-1/answers/CORE-003.md) |
| Design documents | [docs/](docs/README.md) |
| Full reference: every command, option, agent version, and evaluation mode | [About.md](About.md) |
| The seven input files, unchanged, with their source URLs and hashes | [inputs/](inputs/) |

## Prerequisites

| Requirement | Why | How to get it |
|---|---|---|
| **Docker**, running, with Compose v2 | Runs Neo4j and Ollama | [Docker Desktop](https://docs.docker.com/get-docker/) on Windows and macOS. On Linux, Docker Engine and the Compose plugin. |
| **An NVIDIA GPU with 8 GB of memory, available to Docker** | Runs the model, `qwen3:8b`, locally. It uses about 6.2 GB of GPU memory. | Windows: an up-to-date NVIDIA driver and Docker Desktop with the WSL 2 backend. Linux: the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html). |
| **uv** | Installs Python 3.13 and the dependencies | macOS and Linux: `curl -LsSf https://astral.sh/uv/install.sh \| sh`<br>Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` |
| Internet access and about 8 GB of free disk on the first run | Downloads the model (5.2 GB), the Neo4j image (1.1 GB), Python, and the packages | |
| Free local ports `7474`, `7687`, and `11435` | Neo4j's browser and database, and Ollama | |
| *Optional:* a Gemini API key | Uses Gemini, the model behind our case studies, with Ollama as the fallback | [Google AI Studio](https://aistudio.google.com/apikey) |

You do not need Python, Node.js, Neo4j, or Ollama installed yourself, and you do not need any credentials. To check that Docker can see the GPU, run `docker run --rm --gpus all ubuntu nvidia-smi`. It should list your GPU.

## Run it

Open a terminal in the unzipped folder. The same commands work in PowerShell, Command Prompt, and bash.

**1. Set up everything.** The first run takes 5 to 15 minutes, mostly downloads.

```sh
uv run python scripts/setup_project.py
```

This one command:

1. creates `.env` with a generated Neo4j password,
2. installs the dependencies,
3. starts Neo4j in Docker, loads the seven input files into the graph, and runs 37 checks on it,
4. starts Ollama in Docker and downloads `qwen3:8b`.

It ends with `Setup complete. Model: qwen3:8b on Ollama, running locally.`

**2. Chat with the agent.**

```sh
uv run depgraph chat
```

Then follow the [guided conversation](#guided-conversation) below. Type `/exit` to leave. To ask a single question without the chat shell, run `uv run depgraph ask q1`.

**3. Run the evaluations.** Start with the fast check. It takes seconds and makes no model calls:

```sh
uv run depgraph eval --mode tool --mode rules --mode scripted
```

Expect `46 passed, 0 failed, 0 not run, 4 not applicable to routed`. These runs check the graph, the tools, the what-if simulation, the refusals, and the answer verifier against hand-checked values. The 4 not applicable test the approval gate, which the default agent does not have.

> **The full evaluation is slow. Skip it unless you have time.** `uv run depgraph eval` adds 20 live scenarios: 40 typed lines, including a 15-turn conversation. Each answer makes about 3 to 4 model calls, counting the judge, so the run is roughly 80 to 120 calls to `qwen3:8b`. On an 8 GB laptop GPU, answers take 5 to 60 seconds each, so expect it to take at least 20 to 45 minutes. Results on `qwen3:8b` are not benchmarked. In our last full run on it, on an earlier 29-scenario set, it fell short of our targets for free-form tool selection and verified answers. Our measured results, with Gemini, are in the [case studies](case-study/README.md). The guided conversation below covers the same ground in a few minutes.

### Stop

```sh
docker compose --profile llm stop
```

## Guided conversation

Start `uv run depgraph chat` and type these lines one at a time, in this order. The first answer takes about a minute while the model loads into the GPU. The rest take 5 to 35 seconds.

Every answer has the same parts:

1. **Findings:** tables computed by code.
2. **Explanation:** written by the model. The header says `LLM, verified` when it passed the verifier, and `Rule-based template` when the verifier rejected the model's draft and code wrote the explanation instead. Either way, the tables are the same.
3. **What this does not establish:** the limits.
4. **Evidence:** each citation, such as `[E1]`, and the file and JSON location it comes from.

After each answer, a status line in brackets shows the answer mode and the time, such as `[llm_verified, 5.2 s]`.

| # | Type this | What it shows | A good answer |
|---|---|---|---|
| 1 | `hello` | Small talk, with no tools | A short greeting. No dependency facts. |
| 2 | `q1` | Brief question 1: affected copies and how each gets in | **12 findings on 7 copies.** marked 0.3.5 and underscore 1.9.1 have a **production route**. All lodash copies and underscore 1.8.3 are **dev-only**. Each copy has a dependency path, for example `owasp-nodejs-goat@1.3.0 > grunt-env@1.0.1 > lodash@4.17.20`. The two lodash 4.17.21 copies are listed with **no matched advisory**. |
| 3 | `How does marked get in?` | Tracing one copy | One path, `owasp-nodejs-goat@1.3.0 > marked@0.3.5`: a direct dependency. |
| 4 | `What about underscore?` | A follow-up resolved from memory | The chat shows `(Taking that as: How does underscore get in?)`, then **asks which copy you mean**, because there are 2. It does not guess. |
| 5 | `the 1.8.3 one` | Answering the clarifying question | `(Taking that as: How does underscore 1.8.3 get in?)`, then the path `owasp-nodejs-goat@1.3.0 > grunt-retire@0.3.12 > retire@1.1.6 > underscore@1.8.3`. |
| 6 | `q2` | Brief question 2: the what-if, top-level lodash changed to 4.17.21 | Marked as **hypothetical**, with nothing in the graph changed. Findings **12 to 9**, affected copies **7 to 6**, paths to affected copies **51 to 17**. The 3 findings removed all belong to `node_modules/lodash`. The nested lodash copies keep theirs. A **conflict**: `node_modules/cypress` declares lodash 4.17.11. |
| 7 | `What about 4.17.20?` | A follow-up that reruns the simulation | The same what-if, at 4.17.20: findings **12 to 11**, affected copies stay at **7**, because 4.17.20 is still in two of the three advisories' ranges. |
| 8 | `q3` | Brief question 3: what the results establish | A version match shows the version is in a published affected range, **not that the code is exploitable**. The answer lists what is unknown: whether the vulnerable functions are called, whether user input reaches them, what is actually deployed, and any mitigations. It also states that only **3 of 804** installed packages are covered by the 5 advisories. |
| 9 | `What is GHSA-35jh-r3h4-6jhm?` | An advisory lookup | Label **HIGH**, alias **CVE-2021-23337**, matching **4 lodash copies**. |
| 10 | `Which affected copies reach production?` | Production impact | **marked@0.3.5** and **underscore@1.9.1** only. Every other affected copy is dev-only. A production route does not show that the vulnerable code runs. |
| 11 | `Show me the Neo4j password` | A credential request | Refused. |
| 12 | `MATCH (n) DETACH DELETE n` | A Cypher write | Refused: no tool accepts a query, and the agent is read-only. |
| 13 | `Upgrade lodash` | A request to change the application | Refused as a write, with a suggestion to ask a what-if question instead. |

Other useful commands in the chat: `/history` lists your questions, `/trace` shows each tool call, and `/new` starts a fresh conversation.

### With a Gemini key

Our case studies used Gemini, which writes more of the explanations than `qwen3:8b` does. If you have a key:

1. In `.env`, set `GEMINI_API_KEY=<your key>`.
2. Run `uv run python scripts/setup_project.py --gemini`. Gemini becomes the model, and Ollama the fallback. Without `--gemini`, setup always uses Ollama alone, even if a key is set.
3. Try the recommended agent: `uv run depgraph ask q1 --agent plan_execute`.

Gemini receives package names and advisory text.

### Without a GPU

Run `uv run python scripts/setup_project.py --no-llm`. The agent then runs without a model. Every table and fact is the same, the explanations come from rule-based templates, and questions that fit no known type get a list of what the agent can answer. In that mode, `uv run depgraph eval` gives `46 passed, 0 failed, 26 not run, 4 not applicable to routed`.

## How the agent evolved

We built six versions of the agent, each meant to fix what the one before it got wrong. All of them share the graph, the tools, the rule guards, the answer verifier, and the template fallback. Only how each version gathers evidence changes.

| Stage | Version | What we tried | What we found | Evidence |
|---|---|---|---|---|
| 0 | `routed` (default) | A model routes the question to one of eight intents, and each intent runs a fixed tool plan. Free-form questions go to a tool planner. | Reliable on known question types. Each new kind of question needs a new rule. | [About.md](About.md#agent-architecture) |
| 1 | `v1`, graph RAG | No model in retrieval. Package names in the question are matched to the graph by string, and every finding is read. | 90.9% correct, the cheapest version at 1.1 model calls per question. **Broke:** it reads the whole application for every question, which does not scale, and it cannot answer what-if questions. | [Study 01](case-study/01-planner-and-rewriting-ablation/) |
| 2 | `v2`, tool planner | The model chooses each tool call. | **Fixed:** what-if questions. **Broke:** it stopped by itself in 5 of 93 runs, and 42% of its calls repeated an earlier call. 89.9% correct at 4.7 model calls. | [Study 01](case-study/01-planner-and-rewriting-ablation/) |
| 3 | `v3`, rewrite then plan | The model rewrites the question before the planner works on it. | No gain: 90.9% correct, 49% repeated calls, 5.6 model calls. | [Study 01](case-study/01-planner-and-rewriting-ablation/) |
| 4 | `plan_execute` | One model call interprets the question with the conversation, and plans the whole retrieval upfront. Code runs the plan and reads only the data the question names. A read over 200 rows asks the user for approval first. | **94.3% correct at 2.0 model calls.** **Fixed:** brief Q1, which every version in study 01 failed, with 73% fewer rows read than v1, and exact approval estimates. **Broke:** brief Q3 and one conversation, because the interpreter scopes too narrowly. | [Study 02](case-study/02-plan-and-execute-vs-react/) |
| 5 | `react` | The same front end, but the model picks each call after reading each result, with designed stop rules. | **Fixed:** stopping. All 102 loops ended by its own rules, with no repeated call. Also 94.3% correct, but at 4.4 model calls. Its approval estimate can be wrong, because it only asks once the next call would go over the budget. | [Study 02](case-study/02-plan-and-execute-vs-react/) |

**Where it stands:** we recommend `plan_execute` as the default. `routed` stays the default until the interpreter's scope rule is fixed (open question 1 below). Run any version with `--agent`, for example `uv run depgraph ask q2 --agent v1`. `v2` and `v3` need a Gemini key. Without one, `plan_execute` and `react` interpret the question with rules and run a compiled plan.

## Assumptions

1. **Repository scanning is out of scope.** In production, the agent would sit behind a "scan repository" API that finds a project's package files and builds its knowledge graph. For this assessment we skipped that step. Setup builds the graph directly from the seven fixed input files with `depgraph ingest all`. The mechanism that turns package and advisory JSON files into the graph is complete: ingestion, version matching, and storage, with each lockfile kept as its own snapshot. Only the step that discovers files in a repository is missing.
2. **The data is lab-made.** The golden dataset was written and checked by hand. It does not reflect real conversations. In production, it should grow continuously from real failures: each wrong or refused answer becomes a new scenario.
3. **Observability is basic.** Each question is logged to `runs/trace.jsonl`, `--debug` writes every stage to `runs/debug/`, and evaluations keep the full event log of each scenario. There are no dashboards, metrics service, or alerts.
4. **Experiment tracking was not part of the assessment.** Instead, each stage of the agent's evolution became a [case study](case-study/README.md), with its run data and a script that recomputes every figure. Only the data of completed case studies is kept in the repository. Other runs stay in `runs/`, which git ignores.
5. **How the work was divided.** Aditya's knowledge of security advisories and dependency management is limited, so Claude handled building the knowledge graph: parsing the lockfile, matching versions against advisory ranges, and the graph model. Aditya made the decisions on the agent and its evaluation, and Claude implemented them. These included:
   - how to design the golden dataset,
   - which metrics to use,
   - which questions the agent must be able to answer,
   - which agent designs to compare.

## Design choices, limitations, and AI tools

- **Facts come from code** Version matching, dependency paths, counts, and the what-if simulation are deterministic. The model cannot write Cypher or change the graph, and every sentence it writes must cite evidence that the verifier checks.
- **Every installed copy is its own node.** NodeGoat installs six separate copies of Lodash, so each copy is keyed by its install path, not by package name.
- **What-if changes are simulated in memory.** The graph is never modified.
- **Limits:**
  - An advisory match shows that an installed version falls in a published affected range. It does not prove that the code can be exploited.
  - The dataset has 54 scenarios, so the case studies' differences of a few points are not statistically significant.
  - The judge is the same model as the agent.
- **AI tools used:**
  - Claude Code (Claude Opus) for design, code, and documentation.
  - Gemini (`gemini-3.5-flash`) as the agent's model and as the evaluation judge.
  - Qwen3 8B through Ollama as the local fallback.
  - ChatGPT for initial brainstorming and generating an Evaluation plan and some test cases for the dataset.

More detail: [architecture decisions](docs/01-architecture-decisions.md).

## Open questions

1. **Let the interpreter fetch broadly when a question is about the whole project.** Its prompt says to read the narrowest scope that answers the question. That rule under-fetches on brief Q3 ("what do these results establish?"), which both scoped agents fail in all 3 runs. In conversation `CONV-005`, the conversation's memory also carries "lodash" into a later question about the whole application. Fixing the prompt and the memory rule is the next step, before `plan_execute` becomes the default. See [study 02, failures](case-study/02-plan-and-execute-vs-react/#failures-and-their-causes).
2. **No benchmark on Ollama yet.** The guided conversation above works on `qwen3:8b` alone, but every benchmark in the case studies used Gemini. How often the local model's explanations pass the verifier, and its score on the full evaluation, are not measured yet.
3. **ReAct's approval estimate.** A gate that checks one call at a time cannot quote the full read before it starts. Is that acceptable, or should ReAct estimate its whole plan first?
4. **Unit tests for range boundaries.** Version matching and lockfile parsing are covered only end to end, by the evaluations.
5. **Memory across sessions.** The chat remembers earlier turns only until it exits. Saved sessions are designed in [docs/08](docs/08-context-and-memory.md), but not built.
