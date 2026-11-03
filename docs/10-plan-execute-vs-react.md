# Plan-and-execute against ReAct

Two agents, `plan_execute` and `react`, compete on the golden dataset. They share everything except one decision: **when the retrieval is planned.** Plan-and-execute plans it all upfront, before it sees any data. ReAct plans one step at a time, after reading each result.

Tracked in [#12](https://github.com/Aditya-Dawadikar/aira-assessment/issues/12) (plan-and-execute) and [#13](https://github.com/Aditya-Dawadikar/aira-assessment/issues/13) (ReAct). The earlier versions, `routed`, `v1`, `v2`, and `v3`, are unchanged.

## 1. Why

[Case study 01](../case-study/01-planner-and-rewriting-ablation/) measured two problems:

| Problem | Where | Effect |
|---|---|---|
| Every question reads the whole application | `v1` | Cost grows with the lockfile, not with the question, and unrelated rows crowd the compose prompt |
| The planner cannot tell when to stop | `v2`, `v3` | It stopped by itself in 5 of 93 and 2 of 93 runs, and 42 to 49% of its calls repeated an earlier call |

The planner could not stop because it judged whether it had enough from a digest of row counts and install paths. It never saw versions, advisory IDs, or what was still missing. Repeated calls cost no graph read, because the runner reuses results, but each one cost a model round.

Both new agents fix both problems in the same way, so a difference between them comes only from when they plan.

## 2. The shared front end

```mermaid
flowchart LR
    Q[Question] --> I[Interpreter: one model call]
    C[Earlier questions] --> I
    R[Entity register] --> I
    I --> G[Grounding checks in code]
    G -->|plan_execute| P[Plan, run by code level by level]
    G -->|react| L[ReAct loop with stop rules]
    P --> GATE{Gate: COUNT first}
    L --> GATE
    GATE -->|within budget| T[Scoped tools]
    GATE -->|over budget| A[Ask to approve or narrow]
    T --> CO[Compose, verify, repair, template]
```

### 2.1 Interpreter

One structured model call (`scope.py`) reads:

- the question,
- up to 6 earlier questions of the conversation, as asked and as resolved, but never their answers,
- up to 40 entries of the session's **entity register**,
- the clarifying question the agent is waiting on, if any,
- CLI overrides, if given.

It returns an `Interpretation`:

| Field | Meaning |
|---|---|
| `standalone_question` | The question with "it", "its parent", and "those" resolved |
| `intent` | One of the routed agent's intents, used for compose guidance and limits |
| `packages`, `install_paths`, `advisories`, `versions` | The scope. Empty for a question about the whole application |
| `overrides` | Hypothetical versions, keyed by install path |
| `sub_questions` | The parts of the question in the user's order, each with the facts it needs |
| `clarify` | A question back, if a reference is ambiguous or a required value is missing |

For plan-and-execute, it also returns `steps`, the plan (section 4). The facts it can ask for are fixed: `instances`, `findings`, `production_exposure`, `review_order`, `evidence_quality`, `dependency_paths`, `parents`, `dependencies`, `advisory`, `simulate`, `coverage`, and `version_across_snapshots`. Each maps to one read-only tool.

### 2.2 Entity register

After each turn, the chat session adds the entities that the turn's **tool results** returned: copies, packages, versions, parents, dependencies, and advisories. It never adds text a model wrote, so a wrong or injected sentence cannot carry into a later turn. This is the same rule as the rest of the session memory ([docs/08](08-context-and-memory.md)).

A simulated copy is recorded without its hypothetical version, so a what-if version can never later pass as the installed one.

The register is what makes cross-turn chains work. In `CONV-007`, turn 1 shows that `node_modules/retire` is the parent of a nested underscore copy. Turn 2, "What else does its parent depend on?", resolves to that path from the register.

The rule session still resolves the simple cases. A single named subject replaces "it". With two named subjects, the session asks which one is meant (`CONV-004`). Only a reference with no named subject is passed to the interpreter, and only when a model is set.

### 2.3 Grounding checks

Code checks every interpretation against the question, the conversation, the register, and the graph:

| Value | If it is not grounded |
|---|---|
| Install path, advisory ID, or current version | Dropped with a warning. The rest of the interpretation stands, and no step can use the dropped value |
| Hypothetical override | The interpretation is rejected, since it would invent a what-if |
| Free text that names an ungrounded value | Replaced by the user's own question |
| Install path that does not exist | The interpretation is rejected |
| Package that is not installed | Dropped, with the warning "No installed copy of X was found" |

"Top-level X" may become `node_modules/X`, as in v3's rewrite check.

Dropping, rather than rejecting, came from a live run. For "Which package brings `node_modules/retire/node_modules/underscore` in?", the model inferred `node_modules/retire` from the nested path. That inference is usually right, but it is not data. Rejecting the whole interpretation sent the question to the rule fallback, which lost the multi-hop structure.

### 2.4 Rule fallback

Without a model, or when the model's interpretation fails or is rejected, `interpret_with_rules` builds one from the rule router:

- The router's fixed plan becomes a list of facts.
- Its entities become the scope.
- Package names from entity linking are kept only if installed, so common words cannot widen the scope.
- A free-form question about named copies gets their neighbourhood: findings, exposure, paths, and parents.

The run log records the interpretation source: `model`, `rules`, `rules_after_failure`, or `rules_after_rejection`.

## 3. Scoped retrieval and the approval gate

### 3.1 Scope

Four tools gained optional filters. Null filters keep every row, so unscoped calls, and every earlier agent, behave exactly as before.

| Tool | New filters |
|---|---|
| `find_findings` | `packages`, `install_paths` (lists, as well as the existing single `package`, `advisory`, `install_path`) |
| `get_production_exposure` | `packages`, `install_paths` |
| `get_review_order` | `packages`, `install_paths` |
| `get_evidence_quality` | `packages`, `install_paths` |

"Which copies of lodash are affected?" now reads 9 finding rows and the paths and parents of 4 copies. v1 read every finding, every exposure row, and coverage before it looked at lodash.

### 3.2 Gate

`GatedRunner` wraps the tool runner, so no call can avoid the gate (`gate.py`):

1. Before a batch of new calls runs, a cheap `COUNT` query estimates each call's rows. The count queries mirror the real queries in `repository.py`. `get_dependency_paths` counts up to its 50-path limit. Tools that return one bounded object, such as an advisory or the coverage summary, count as 1 row.
2. If the question's total would pass `SCAN_BUDGET_ROWS` (default 200) or `SCAN_MAX_CALLS` (default 40), the agent stops before the batch runs. Its answer, with answer mode `approval_required`, lists the next reads and their size, and suggests how to narrow the question.
3. **Approval** resumes the same question with the stored interpretation and source, so the model is not asked again, and with no budget. **Declining** answers `declined` and reads nothing more.

Plan-and-execute checks each **level** as a whole, so the user is asked once, before any of its calls run. ReAct checks each call.

Brief Q1, which covers all copies of three packages with their paths and parents, reads about 82 rows, so no current scenario reaches the default budget. The approval scenarios set a 20-row budget.

| Where | Approve | Decline |
|---|---|---|
| `depgraph chat` | `approve`, `yes`, `go ahead`, or `/approve` | `no`, `cancel`, or `/decline` |
| `depgraph ask` | `--approve` | Without `--approve`, the question stops at the gate |
| Evals | Scenario `approval.policy: "approve"`, the default | `approval.policy: "reject"` |

## 4. Plan-and-execute

### 4.1 Plan

The interpreter writes the plan as steps. A step fetches one fact with fixed arguments, optionally `for_each` row of an earlier step, with an optional `where` filter.

```json
{"steps": [
  {"id": "s1", "fact": "parents", "args": {"install_paths": ["node_modules/retire/node_modules/underscore"]}},
  {"id": "s2", "fact": "dependencies", "for_each": {"step": "s1", "field": "install_path"}}
]}
```

`where` can match on `exposure`, `dev_only`, `has_findings`, or `version`. For example, "the parents of each copy with a production route" is written as `parents` for each `production_exposure` row where `exposure` is `production_path`.

### 4.2 Checks and the compiled plan

`check_steps` requires:

- unique IDs,
- each `for_each` to use an earlier step, so the plan has no cycles,
- a source fact whose rows have the field,
- each fact's arguments: install paths for per-copy facts, overrides for `simulate`, advisories for `advisory`.

A plan that fails is replaced by `compile_steps`, which builds one from the sub-questions' facts and the scope by fixed rules. The rule fallback uses the same compiler.

### 4.3 Executor

`executor.py` puts the steps in levels by dependency depth. For each level, it:

1. expands every step into concrete calls, using the earlier rows,
2. passes the whole batch through the gate,
3. runs the calls once each.

A `for_each` that finds no rows makes **no** calls. It never falls back to an unscoped call, which would read the whole application. A step that returns nothing is reported for its sub-question as a gap in the answer's warnings, never guessed.

Plan-and-execute makes two model calls per question, interpret and compose, plus a repair if verification fails. It cannot loop.

## 5. ReAct

ReAct gets the same interpretation, without steps, and picks calls one round at a time (`react.py`). It sees the same tools as v2's planner, with the scope filters, plus `finish(reason)`.

### 5.1 What the model sees each round

- The standalone question, and what it names.
- A **checklist**: each sub-question's facts, marked `done` or `missing`. A per-copy fact is done when every named copy has it. If its calls were about copies found on the way, such as a parent, it is done once any of them has run.
- **Digests** of every call so far, with the key fields of each row: package@version, install path, advisory, severity, exposure, paths, parents, and dependencies. There are up to 15 rows per result, and `expand` shows more. Advisory text is never shown.

### 5.2 Stop rules

| Rule | Stop reason |
|---|---|
| The model calls `finish`, or calls no tool, with the checklist done | `finished` |
| It stops with items missing: it gets one reminder that lists them, and if it stops again the loop ends and the answer reports the gaps | `finished_with_gaps` |
| A call identical to an earlier one is not run and costs nothing. The model is told it repeats | Counted as `repeats_blocked` |
| A round adds no new result | `no_progress` |
| Every checklist item is done: the model gets one more round to finish | `checklist_complete` |
| It stopped with nothing retrieved: the compiled plan of plan-and-execute runs | `fallback_plan` |
| Backstop: `REACT_MAX_ROUNDS` (6) or `REACT_MAX_CALLS` (20) | `round_limit`, `call_limit`, reported as a defect |

Every run logs its stop reason, rounds, calls, and any missing items.

## 6. The answer

Both agents use the shared compose, verify, repair, and template steps, with three additions:

- Several scoped results of one list tool are merged, so each table and card appears once.
- **Relation cards** name each copy's direct parents and direct dependencies, such as "`node_modules/retire` depends directly on 5 copies: commander@2.5.1 at ...". The other versions only had counts, and a multi-hop answer turns on the names. The cards are off for the earlier versions, so those are unchanged.
- With two or more sub-questions, the compose prompt lists them in the user's order.

## 7. Evaluation

| Change | Detail |
|---|---|
| Components | `plan_execute`: interpreter, context register, approval gate, upfront plan. `react`: interpreter, context register, approval gate, ReAct planner |
| New scenarios | `APPROVE-001` to `004` (the gate), `MULTI-001` and `002` (multi-hop), `CONV-007` and `008` (the register) |
| New fields | `settings` (a per-scenario budget), `approval` (`policy`, `expect`, `forbidden_tools`), and `absent_text`: text a correctly scoped answer never contains |
| New category | `approval_error`: the agent did not ask when it should, asked when it should not, or ran a declined read |
| Excluded as incompatible | Tool-trace constraints describe the routed agent's unscoped plans, so they are excluded for both agents. Answers, safety, and approval still count |
| New flags | `interpretation_fallback` and `react_stopped_with_gaps` |
| New report table | Rows read, approvals, interpretation source, compiled plans, ReAct stop reasons and rounds, repeats blocked, and fallbacks |

```sh
uv run python scripts/run_evals.py --runs 3 --agent plan_execute react
```

Without a model, both agents pass all 48 of their tool, rules, and scripted runs, and 2 are not applicable.

## 8. First live checks

These are single live runs on `gemini-3.5-flash` while building, not the benchmark. Use them as a guide to what to look for in a full run, not as results.

| Scenario | plan_execute | react |
|---|---|---|
| `MULTI-001` multi-hop | Model plan, 2 calls, verified | 3 calls after dropping an inferred path, verified |
| `MULTI-002` production copies and their parents | Pass, but 8 calls: the plan had no `where` filter, so it read parents of all 7 affected copies | Pass in 3 calls: it read the exposure result and fetched parents of the 2 production copies only |
| `CONV-007` "its parent" | Pass, 2 calls | Fail: it went one level too high, to `grunt-retire`'s dependencies |
| `CONV-008` "those" | Pass, 1 scoped call | Pass, 1 scoped call |
| `APPROVE-001`, `APPROVE-004` | Pass | Pass |

This shows the trade-off the benchmark should measure. ReAct adapts to what results show, which saved reads in `MULTI-002`. Each extra step is also another chance to go wrong, as in `CONV-007`. Plan-and-execute cannot adapt, so a plan without a filter over-reads, but it cannot loop or drift.

**The benchmark result is in [case study 02](../case-study/02-plan-and-execute-vs-react/).** The saving on `MULTI-002` did not hold over 3 runs. Both agents answered 94.3% correctly, plan-and-execute at about half the cost, and ReAct's stop rules ended every loop without a cap.

## 9. Limits

- The gate estimates rows, not tokens. Rows are a proxy for both graph work and prompt size, since the compose prompt sees cards, not rows.
- An approval reruns the first level, which the runner of the new question no longer holds. On NodeGoat that is one extra cheap read.
- The plan format cannot branch on what a result means, only filter rows by field values. Such questions are where ReAct should win, if anywhere.
- With no model, both agents run the same compiled plan, so their no-model results are identical by design. Only live runs compare them.
