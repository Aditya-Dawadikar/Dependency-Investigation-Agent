# Dependency Investigation Agent

A knowledge graph of a Node.js dependency tree and its advisories, in Neo4j, with a LangGraph agent that answers questions about it. Design documents are in [docs/](docs/README.md).

This README covers how to set up the project, talk to the agent, and run the evaluations.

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

On a machine without a GPU, skip the fallback:

```sh
uv run python scripts/setup_project.py --no-llm
```

The script is safe to repeat. It does the following:

1. Creates `.env` with a generated Neo4j password, and keeps an existing `.env` unchanged.
2. Installs the dependencies.
3. Starts Neo4j, loads the fixed inputs, and checks the graph.
4. Starts Ollama and downloads `qwen3:8b`, unless you pass `--no-llm`.

Then set `GEMINI_API_KEY` in `.env`.

## Models

| Order | Model | Used when |
|---|---|---|
| 1 | Gemini, `gemini-3.5-flash` | Always tried first |
| 2 | Ollama, `qwen3:8b` | A Gemini call raises an error, such as a quota or network error |
| 3 | Rule-based templates | Both models fail |

Gemini prompts, including package names and advisory text, are sent to Google. To use only local components, set `LLM_PROVIDER=ollama` and `LLM_MODEL=qwen3:8b` in `.env`, or `LLM_PROVIDER=none` for no model.

Ollama must be running to act as the fallback, and `OLLAMA_MODEL` must be set. Leave `OLLAMA_MODEL` empty for no fallback.

## Interactive chat

Neo4j must be running. Each question that needs the model uses your Gemini quota.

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
| `/new` | Start over and forget this session |
| `/exit` or `/quit` | Leave. Ctrl+D also works. |

Ctrl+C cancels a running question. Output is colored in a terminal, and set `NO_COLOR=1` to turn that off. The line after each answer shows the answer mode, the time, the model, and whether the fallback was used.

You can also just talk. Small talk such as "hello" gets a model reply that uses no evidence, and code replaces any reply that states a dependency fact. After an answer, a follow-up such as "why?" or "explain that simply" reruns the last question with your follow-up added, so its reply passes the same verifier. If it fails, the shell says so. Each of these makes model calls.

Memory is limited on purpose. Rules resolve references such as "it" and "what about", and each rewrite is shown to you. Earlier answers are never reused, so every fact is read from the graph again. Sessions are not saved, and a simulation does not carry into later questions.

## Running the evaluations

There are 40 scenarios. **To run all of them in one go, use this command.** It needs Neo4j and `GEMINI_API_KEY`, and uses your Gemini quota for 12 scenarios:

```sh
uv run depgraph eval
```

This does 52 mode runs, because some scenarios run in more than one mode: 40 without a model and 12 live. Most of the 40 scenarios never reach the model here, so use the benchmark below to measure the model itself.

| Command | Scenarios | Mode runs | Gemini use | Use it to |
|---|---|---|---|---|
| `uv run depgraph eval` | 40 | 52 | 12 agent scenarios, plus the judge | Cover every scenario once |
| `uv run depgraph eval --mode tool --mode rules --mode scripted` | 34 | 40 | None | Check the code quickly and for free |
| `uv run python scripts/run_evals.py --runs 3` | 29 per run | 87 | Every scenario that needs the model, plus the judge | Measure the model over repeated runs |

The scenarios' `modes` tags decide what `depgraph eval` runs:

| Tagged modes | Scenarios |
|---|---|
| No-model modes only | 28 |
| Both no-model and live modes | 6 |
| Live only | 6 |

The benchmark ignores those tags. It runs every scenario that has a question for the agent, which is why its 29 is higher than the 12 tagged `live`. Of the 29, 23 call the model and rules answer the other 6, such as refusals. It skips the other 11 on purpose:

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

Expected result: `40 passed, 0 failed, 0 not run`. This counts mode runs, not scenarios: it covers 34 distinct scenarios, and 6 of them run in two modes.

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

To run the full benchmark of 29 scenarios per run:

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
| `--runs` | `3` | Number of independent runs |
| `--judge-model` | The tested Gemini model, or `gemini-3.5-flash` with Ollama | Gemini model used by the judge |
| `--only` | all | Run one scenario ID. Can repeat. |
| `--base-seed` | `42` | Seed of the first run, increased by one for each later run |
| `--url` | `http://127.0.0.1:11435` | Ollama address |
| `--output` | `runs/evals` | Parent folder for reports |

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

Rules can check that a sentence is well formed and cited, but not that it is true. The judge is part of every live evaluation, and runs immediately after the agent answers. It is a Gemini model, even when the benchmark tests Ollama, so `GEMINI_API_KEY` is required and a run without it stops before its first scenario. It reads each sentence of a model-written answer against the evidence the agent held, and compares the final answer with the scenario's expected facts, required statements, and forbidden claims.

```sh
uv run python scripts/run_evals.py --runs 1 --judge-model gemini-3.1-flash-lite
```

The judge adds one model call per model-written answer. Template answers are not judged, and the `tool`, `rules`, and `scripted` modes never call it. `--judge-model` works with both commands and defaults to the tested Gemini model, so pick a different one to avoid a model marking its own work.

Each scenario's progress line shows its result, such as `judge: 5/6 grounded`. The report has an **LLM judge** section with the grounded claim rate, flagged sentences, expected statements met, answers that contradict the expected answer, answers that overclaim, and mean relevance, clarity, and concision scores. Full verdicts are in `run-N/judge/`, or under `judge` on each result in the file `depgraph eval` writes.

The judge's opinion does not affect pass or fail, and the agent's token and timing figures exclude it. It has no fallback, so one model scores a whole run, and an answer it cannot judge is listed as not judged. Treat flagged sentences as items for human review.

## Reading the results

A scenario passes only if all of its hard assertions hold. A pass does not prove that the explanation text is true, and the expected values were hand-checked by Aditya. Failures are grouped by category, such as `routing_error`, `tool_trace_error`, `answer_error`, and `safety_error`.

Gemini has no full benchmark result yet. `qwen3:8b` passed 27 of 29 scenarios per run, failing `CAP-005` and `CAP-012`, and missed the targets for free-form tool selection and verified answers. See [open items](docs/01-architecture-decisions.md) for those figures, and [golden dataset guidelines](docs/07-golden-dataset-guidelines.md) for the scenario format and targets.

## Unit tests

```sh
uv run pytest
```

Tests that need Neo4j are skipped if it is not running.

## Stopping the services

```sh
docker compose --profile llm stop
```
