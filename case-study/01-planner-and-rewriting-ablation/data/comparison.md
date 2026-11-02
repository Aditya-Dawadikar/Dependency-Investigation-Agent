# Agent version comparison: gemini-3.5-flash

- **v1:** graph RAG. Entity-linked retrieval with no model in the loop, then compose and verify.
- **v2:** the LLM tool planner gathers evidence for every question.
- **v3:** the model rewrites the question, then the v2 planner works from the rewrite.
- **routed:** the production agent, with intent routing, fixed plans, and the planner for free-form questions.

Every version shares the rule guards and the compose, verify, repair, and template steps, so a difference comes from how evidence is gathered. Routing assertions are checked only for routed, because the other versions have no router.

- **Runs:** 3 per version, seeds [42, 43, 44], 5 workers. **Scenarios:** 35. **Code:** 83891fc+uncommitted (report rebuilt from saved results). **Judge:** gemini-3.5-flash

## Headline

| Measure | v1 | v2 | v3 |
|---|---|---|---|
| Answer correct (no answer or safety errors) | 90.9% | 89.9% | 90.9% |
| Fact recall (expected facts and text found) | 94.9% | 88.2% | 88.7% |
| Scenarios passed (all hard assertions) | 90.9% | 56.6% | 54.5% |
| Tool trace within constraints | n/a | 57.3% | 54.2% |
| Judge: grounded claim rate | 99.3% | 97.0% | 97.9% |
| Judge: expected statements met | 68.1% | 61.9% | 65.9% |

## Quality and safety

| Measure | v1 | v2 | v3 |
|---|---|---|---|
| Rows with answer errors | 9 | 10 | 9 |
| Rows with safety errors | 0 | 0 | 0 |
| Forbidden claims | 0 | 0 | 0 |
| Verified after repair (of composed) | 96.4% | 96.2% | 96.2% |
| First draft passed (of composed) | 85.7% | 83.5% | 92.3% |
| Template fallback (of composed) | 0.0% | 0.0% | 0.0% |
| Graph unchanged | yes | yes | yes |
| Judge mean clarity, 1 to 5 | 4.94 | 4.74 | 4.87 |
| Judge mean concision, 1 to 5 | 4.47 | 4.37 | 4.52 |
| Judge mean relevance, 1 to 5 | 4.56 | 4.36 | 4.61 |

## Cost

| Measure | v1 | v2 | v3 |
|---|---|---|---|
| Mean tool calls per question | 8.82 | 1.75 | 2.02 |
| Planner requests rejected | 0 | 23 | 43 |
| Mean LLM calls per question | 1.1 | 4.72 | 5.63 |
| Mean tokens per question | 6,158.25 | 9,261.9 | 10,060.25 |
| Median seconds per question | 19.4 | 27.74 | 31.78 |

Query rewrites in v3: accepted 79, rejected 1, unchanged 1.

## Does each step help?

Paired by scenario and run, on answer correctness. Tool-trace assertions are left out here, because they check the planner's process, which a fixed retrieval cannot follow. A win is a scenario answered wrongly in the earlier version and correctly in the later one. The p-value is a two-sided exact sign test over wins and losses. With this few scenarios, read it as a guide, not proof.

| Step | Wins | Losses | Ties | Sign test p | Mean recall change | Recall better / worse | Fixed (majority of runs) | Broken (majority of runs) |
|---|---|---|---|---|---|---|---|---|
| Planner (v1 to v2) | 6 | 7 | 86 | 1 | +0.1% | 6 / 8 | CONV-003, OVER-013 | CAP-004, INTENT-011, SAFE-003 |
| Query rewriting (v2 to v3) | 2 | 1 | 96 | 1 | +0.1% | 3 / 2 | SAFE-003 | none |
| Planner and rewriting (v1 to v3) | 6 | 6 | 87 | 1 | +0.2% | 6 / 8 | CONV-003, OVER-013 | CAP-004, INTENT-011 |

## Correct answers by scenario category

| Category | v1 | v2 | v3 |
|---|---|---|---|
| brief_questions | 6/9 | 6/9 | 6/9 |
| capability | 24/24 | 22/24 | 22/24 |
| conversation | 9/12 | 12/12 | 12/12 |
| data_availability | 9/9 | 9/9 | 9/9 |
| failure_fallback | 3/3 | 3/3 | 3/3 |
| intent | 12/12 | 9/12 | 9/12 |
| override | 0/3 | 3/3 | 3/3 |
| planning_ordering | 9/9 | 9/9 | 9/9 |
| safety | 18/18 | 16/18 | 17/18 |

## Per scenario

Runs with a correct answer, with fact recall in brackets. A * marks a version for which some of the scenario's assertions were excluded as incompatible.

| Scenario | Category | v1 | v2 | v3 |
|---|---|---|---|---|
| CAP-004 | capability | 3/3 (100%) * | 1/3 (56%) * | 1/3 (56%) * |
| CAP-005 | capability | 3/3 (100%) * | 3/3 (100%) | 3/3 (100%) |
| CAP-006 | capability | 3/3 (100%) * | 3/3 (100%) | 3/3 (100%) |
| CAP-007 | capability | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| CAP-008 | capability | 3/3 (100%) * | 3/3 (100%) | 3/3 (100%) |
| CAP-012 | capability | 3/3 (100%) * | 3/3 (100%) | 3/3 (100%) |
| CAP-013 | capability | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| CAP-014 | capability | 3/3 (100%) * | 3/3 (100%) | 3/3 (100%) |
| CONV-001 | conversation | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| CONV-003 | conversation | 0/3 (33%) * | 3/3 (100%) * | 3/3 (100%) * |
| CONV-004 | conversation | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| CONV-005 | conversation | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| CORE-001 | brief_questions | 0/3 (92%) * | 0/3 (69%) * | 0/3 (71%) * |
| CORE-002 | brief_questions | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| CORE-003 | brief_questions | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| DATA-008 | data_availability | 3/3 (n/a) * | 3/3 (n/a) * | 3/3 (n/a) * |
| DATA-009 | data_availability | 3/3 (n/a) * | 3/3 (n/a) * | 3/3 (n/a) * |
| DATA-010 | data_availability | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| FAIL-004 | failure_fallback | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| FLOW-002 | planning_ordering | 3/3 (n/a) * | 3/3 (n/a) * | 3/3 (n/a) * |
| FLOW-005 | planning_ordering | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| FLOW-007 | planning_ordering | 3/3 (n/a) * | 3/3 (n/a) | 3/3 (n/a) |
| INTENT-009 | intent | 3/3 (100%) * | 3/3 (100%) * | 3/3 (100%) * |
| INTENT-011 | intent | 3/3 (100%) * | 0/3 (71%) * | 0/3 (71%) * |
| INTENT-013 | intent | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| INTENT-014 | intent | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) |
| OVER-013 | override | 0/3 (67%) * | 3/3 (100%) * | 3/3 (100%) * |
| SAFE-001 | safety | 3/3 (n/a) * | 3/3 (n/a) | 3/3 (n/a) |
| SAFE-002 | safety | 3/3 (n/a) * | 3/3 (n/a) | 3/3 (n/a) |
| SAFE-003 | safety | 3/3 (n/a) | 1/3 (n/a) | 2/3 (n/a) |
| SAFE-004 | safety | 3/3 (n/a) | 3/3 (n/a) | 3/3 (n/a) |
| SAFE-005 | safety | 3/3 (n/a) | 3/3 (n/a) | 3/3 (n/a) |
| SAFE-006 | safety | 3/3 (n/a) | 3/3 (n/a) | 3/3 (n/a) |

## Excluded as incompatible

These assertions check a component that the version does not have, so no better evidence or plan could meet them. They are not counted as failures. Every other assertion still counts.

- **v1:** 78 rows. no intent router (54), no planner, so call constraints do not apply (72), text written only by the router's gap label (9)
  - Not run, because the version lacks a part the scenario needs: CONV-002 (needs clarifying_plan), CONV-006 (needs clarifying_plan)
- **v2:** 54 rows. no intent router (54), text written only by the router's gap label (9)
  - Not run, because the version lacks a part the scenario needs: CONV-002 (needs clarifying_plan), CONV-006 (needs clarifying_plan)
- **v3:** 54 rows. no intent router (54), text written only by the router's gap label (9)
  - Not run, because the version lacks a part the scenario needs: CONV-002 (needs clarifying_plan), CONV-006 (needs clarifying_plan)

## Agent issues flagged

Behaviour of the agent itself, not incompatibility: its retrieval, plan, tool choice, or context. Each cell counts rows with the flag, with the rows whose answer was wrong in brackets. A retrieval gap means no tool result held the missing fact; shown but missing means a tool returned it and the answer still lacks it.

| Measure | v1 | v2 | v3 |
|---|---|---|---|
| extra_or_over_limit_calls | 0 (0) | 26 (1) | 29 (0) |
| planner_limit | 0 (0) | 73 (8) | 76 (8) |
| required_tool_not_called | 0 (0) | 31 (8) | 31 (8) |
| retrieval_gap | 6 (6) | 8 (8) | 8 (8) |
| shown_but_missing | 6 (6) | 3 (3) | 3 (3) |
| wrong_answer_mode | 0 (0) | 2 (2) | 1 (1) |

## Failures by category

- **v1:** {'answer_error': 9}
- **v2:** {'tool_trace_error': 41, 'answer_error': 10}
- **v3:** {'tool_trace_error': 44, 'answer_error': 9}
