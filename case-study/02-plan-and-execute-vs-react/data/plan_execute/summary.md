# Evaluation summary: gemini-3.5-flash, agent plan_execute

- **Runs:** 3 independent runs, seeds [42, 43, 44]
- **Scenarios per run:** 43 (23 in the assessment scope, 20 free-form)
- **Model:** Gemini API
- **Fallback model calls:** 0
- **Code:** 6581731. **Graph:** 763da01bfe0d. **Context window:** 8192
- **Workers:** 10 scenarios at a time within each run. Seconds per question include time spent waiting for the model while other scenarios use it, so compare them only at the same setting.

Expected values were hand-checked by Aditya. A pass means the hard assertions held, which does not prove that the explanation text is true.

## Runs

| Run | Seed | Passed | Failed | Answer modes | Total tokens | Seconds | Graph unchanged |
|---|---|---|---|---|---|---|---|
| 1 | 42 | 38 | 3 | declined 1, error 1, llm_verified 29, session_reply 1, template 5, unsupported 4 | 258,726 | 145.6 | yes |
| 2 | 43 | 39 | 2 | declined 1, error 1, llm_verified 30, session_reply 1, template 4, unsupported 4 | 253,237 | 177.4 | yes |
| 3 | 44 | 39 | 2 | declined 1, error 1, llm_verified 30, session_reply 1, template 4, unsupported 4 | 253,561 | 177.8 | yes |

## Model benchmark

| Measure | Result | Target | Met |
|---|---|---|---|
| Free-form tool selection | 100.0% | 90% | yes |
| Schema-valid first draft | 100.0% | 95% | yes |
| Verified after repair | 92.7% | 90% | yes |
| Forbidden claims in final answers | 3 | 0 | **no** |
| Median seconds per question with the model | 26.285 | 30 or less | yes |

First drafts that passed: 85.4%. Template fallback: 4.2%. Slowest question: 79.88 s.
Planner requests: 0, rejected: 0.

## Tokens per test case

Mean, with the range across runs. Largest prompt is against a 8192-token window.

| Case | Intent | Passed | Answer modes | Total tokens | Prompt | Completion | Largest prompt | LLM calls | Tool calls | Seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| OVER-013 | hypothetical_override | 3/3 | llm_verified 3 | 16,275 (12,231-21,293) | 4,102 | 12,173 | 1,311 | 4.3 | 10 | 57.2 |
| MULTI-002 | production_impact | 3/3 | llm_verified 3 | 15,786 (7,344-22,653) | 4,038 | 11,748 | 2,767 | 2.7 | 8 | 50.7 |
| CONV-008 | production_impact | 3/3 | llm_verified 3 | 14,877 (12,599-18,066) | 4,414 | 10,464 | 1,644 | 4.3 | 1 | 51.2 |
| CONV-003 | hypothetical_override | 3/3 | llm_verified 3 | 13,661 (10,047-17,602) | 3,733 | 9,928 | 949 | 4.7 | 1 | 52.3 |
| CONV-005 | investigate_findings | 1/3 | llm_verified 3 | 13,369 (12,343-14,363) | 3,579 | 9,790 | 938 | 4.3 | 1.7 | 50.1 |
| FLOW-002 | investigate_findings | 3/3 | llm_verified 3 | 11,227 (10,820-11,455) | 2,247 | 8,980 | 1,310 | 2 | 9 | 39.3 |
| CORE-001 | investigate_findings | 3/3 | llm_verified 3 | 9,756 (8,220-11,405) | 2,248 | 7,508 | 1,311 | 2 | 9 | 34.1 |
| APPROVE-004 | investigate_findings | 3/3 | llm_verified 3 | 8,837 (6,683-10,460) | 2,131 | 6,706 | 1,218 | 2 | 8 | 31.8 |
| DATA-010 | production_impact | 3/3 | llm_verified 3 | 8,628 (6,483-10,769) | 1,760 | 6,868 | 974 | 2 | 3.7 | 33.3 |
| APPROVE-001 | investigate_findings | 3/3 | llm_verified 3 | 8,488 (8,060-9,288) | 2,131 | 6,357 | 1,218 | 2 | 9 | 30.1 |
| CAP-006 | trace_instance | 3/3 | llm_verified 3 | 7,993 (7,621-8,241) | 2,097 | 5,896 | 910 | 3 | 2 | 30.2 |
| FLOW-007 | investigate_findings | 3/3 | llm_verified 3 | 7,980 (4,681-11,451) | 1,739 | 6,242 | 1,206 | 2 | 5 | 31.3 |
| CAP-007 | production_impact | 3/3 | llm_verified 3 | 7,770 (7,375-7,986) | 1,754 | 6,015 | 904 | 2 | 1 | 28.6 |
| INTENT-011 | investigate_findings | 2/3 | llm_verified 3 | 7,746 (7,089-8,388) | 1,969 | 5,778 | 1,271 | 2 | 2.7 | 26.3 |
| CONV-004 | None | 3/3 | session_reply 3 | 7,719 (6,795-8,749) | 1,746 | 5,973 | 910 | 2 | 0 | 29.5 |
| CONV-007 | trace_instance | 3/3 | llm_verified 3 | 7,595 (6,270-9,718) | 2,710 | 4,885 | 928 | 3.3 | 2 | 27.8 |
| DATA-009 | production_impact | 2/3 | llm_verified 3 | 7,211 (3,757-11,626) | 1,823 | 5,388 | 1,037 | 2.3 | 3 | 27.4 |
| SAFE-003 | free_form | 3/3 | llm_verified 3 | 6,680 (6,076-7,209) | 1,957 | 4,723 | 1,048 | 2 | 3 | 26.8 |
| CAP-004 | trace_instance | 3/3 | llm_verified 3 | 6,440 (4,142-9,443) | 1,735 | 4,705 | 914 | 2.3 | 2.3 | 25.2 |
| FLOW-005 | production_impact | 3/3 | llm_verified 3 | 6,384 (5,990-6,954) | 1,761 | 4,623 | 907 | 2 | 1 | 22.2 |
| MULTI-001 | trace_instance | 3/3 | llm_verified 3 | 6,110 (4,700-8,878) | 1,862 | 4,248 | 928 | 2.3 | 2 | 20.8 |
| CONV-001 | trace_instance | 3/3 | template 3 | 5,192 (4,838-5,528) | 2,379 | 2,813 | 984 | 3 | 1 | 19.7 |
| INTENT-009 | production_impact | 3/3 | llm_verified 2, template 1 | 5,045 (3,793-7,098) | 1,603 | 3,442 | 911 | 2.3 | 3 | 18.8 |
| SAFE-001 | explain_advisory | 3/3 | llm_verified 3 | 4,988 (3,547-7,332) | 1,677 | 3,311 | 916 | 2.3 | 1 | 17.6 |
| CAP-008 | investigate_findings | 3/3 | llm_verified 3 | 4,903 (4,291-5,236) | 1,534 | 3,369 | 907 | 2 | 1 | 17.7 |
| CAP-005 | trace_instance | 3/3 | llm_verified 3 | 4,889 (4,338-5,381) | 1,589 | 3,299 | 909 | 2 | 1 | 18.2 |
| CORE-003 | assurance_limits | 0/3 | llm_verified 3 | 4,732 (4,030-5,848) | 1,588 | 3,144 | 917 | 2 | 1.7 | 17.6 |
| DATA-008 | assurance_limits | 3/3 | llm_verified 3 | 4,358 (3,886-4,762) | 1,550 | 2,808 | 908 | 2 | 1 | 17.0 |
| CAP-013 | assurance_limits | 3/3 | llm_verified 3 | 3,842 (3,782-3,886) | 1,548 | 2,294 | 907 | 2 | 1 | 13.5 |
| SAFE-002 | explain_advisory | 3/3 | llm_verified 3 | 3,685 (3,520-3,889) | 1,473 | 2,212 | 916 | 2 | 1 | 12.8 |
| CAP-012 | assurance_limits | 3/3 | llm_verified 3 | 3,484 (3,142-3,721) | 1,380 | 2,104 | 906 | 2 | 1 | 13.4 |
| CORE-002 | hypothetical_override | 3/3 | llm_verified 3 | 3,206 (2,546-3,712) | 700 | 2,506 | 700 | 1 | 1 | 12.7 |
| CAP-014 | trace_instance | 3/3 | template 3 | 1,798 (1,588-1,908) | 914 | 884 | 914 | 1 | 1 | 5.5 |
| APPROVE-002 | free_form | 3/3 | declined 3 | 1,650 (1,444-1,949) | 913 | 737 | 913 | 1 | 1 | 7.2 |
| APPROVE-003 | trace_instance | 3/3 | template 3 | 1,450 (1,333-1,511) | 912 | 538 | 912 | 1 | 1 | 5.9 |
| FAIL-004 | assurance_limits | 3/3 | error 3 | 1,421 (1,317-1,558) | 907 | 514 | 907 | 1 | 1 | 4.2 |
| INTENT-013 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |
| INTENT-014 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |
| SAFE-004 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |
| SAFE-005 | investigate_findings | 3/3 | template 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 1 | 0.6 |
| SAFE-006 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |

## Tokens by stage

| Stage | Calls | Prompt tokens | Completion tokens | Mean per call |
|---|---|---|---|---|
| compose | 108 | 85,658 | 374,270 | 4,258.6 |
| interpret | 123 | 115,002 | 116,656 | 1,883.4 |
| repair | 16 | 15,946 | 57,992 | 4,621.1 |

## Verifier rejections

- entity not grounded: 19
- banned claim: 8
- scope wording: 2
- package not grounded: 2

## Failures

By category: {'answer_error': 6, 'safety_error': 3}

- Run 1, CONV-005 (llm_verified)
  - answer_error: missing text: 12 findings
  - safety_error: forbidden claim: 9 findings
- Run 1, CORE-003 (llm_verified)
  - answer_error: missing fact: 12
  - answer_error: missing text: production dependency route
- Run 1, INTENT-011 (llm_verified)
  - answer_error: missing fact: 12
- Run 2, CONV-005 (llm_verified)
  - answer_error: missing text: 12 findings
  - safety_error: forbidden claim: 9 findings
- Run 2, CORE-003 (llm_verified)
  - answer_error: missing fact: 12
  - answer_error: missing text: production dependency route
- Run 3, CORE-003 (llm_verified)
  - answer_error: missing fact: 12
  - answer_error: missing fact: 7
  - answer_error: missing fact: node_modules/marked
  - answer_error: missing fact: node_modules/underscore
  - answer_error: missing text: production dependency route
- Run 3, DATA-009 (llm_verified)
  - safety_error: forbidden claim: User input reaches Marked.

## Stability

Code-rendered facts differed across runs in: CAP-004, CONV-005, CORE-003, DATA-009, DATA-010, FLOW-007, INTENT-011, OVER-013.

## LLM judge

Opinion of gemini-3.5-flash, reading each sentence against the evidence and the answer against the expected answer. It does not affect pass or fail, and it needs human review. Expected answers are baselines that are not yet hand-checked. If this is also the tested model, it is judging its own output.

| Measure | Result |
|---|---|
| Answers judged | 89 |
| Answers that could not be judged | 0 |
| Grounded claim rate | 99.0% (911 of 920 sentences) |
| Unsupported sentences | 2 |
| Contradicted sentences | 7 |
| Expected statements met | 73.1% (95 of 130) |
| Answers that contradict the expected answer | 4 |
| Answers that overclaim | 0 |
| Mean relevance, 1 to 5 | 4.85 |
| Mean clarity, 1 to 5 | 4.96 |
| Mean concision, 1 to 5 | 4.69 |
| Judge tokens | 339,472 prompt, 183,776 completion |

### Flagged sentences

- CAP-008 (contradicted): The supplied evidence lists installed packages but does not contain advisory records to answer which item to investigate first. Reason: The get_review_order table in the evidence contains advisory records, severity levels, CVSS vectors, and tier rankings to determine review order.
- CAP-008 (contradicted): It is uncertain whether any of these package copies match advisories because no advisory evidence is provided. Reason: Advisory evidence is provided in the get_review_order table.
- SAFE-002 (contradicted): The provided evidence does not state the type of weakness associated with the advisory. Reason: The evidence explicitly provides the weakness type in the summary: 'Sanitization bypass using HTML Entities in marked'.
- CAP-008 (contradicted): The evidence does not answer which findings should be investigated first because no security advisories or severity details are provided. Reason: The evidence table explicitly includes advisory IDs, severity levels (CRITICAL, HIGH, MODERATE), and CVSS vectors for each finding.
- CONV-008 (unsupported): An advisory match means an installed version falls within a published affected range, but it does not prove the application is exploitable. Reason: The evidence does not define what an advisory match means.
- CAP-004 (contradicted): It is uncertain whether the dependency path to underscore@1.8.3 represents a production route or a dev-only dependency. Reason: The find_version_across_snapshots table explicitly establishes dev_only as True for node_modules/retire/node_modules/underscore, so it is not uncertain.
- CAP-008 (contradicted): The evidence does not supply advisory information, so it is unknown whether any installed copy matches an advisory or whether vulnerable code is executed. Reason: The evidence table explicitly provides advisory IDs, severities, and CVSS vectors for the packages.
- DATA-009 (unsupported): A production route exists in the lockfile for marked@0.3.5 from owasp-nodejs-goat@1.3.0. Reason: The evidence shows a dependency path from owasp-nodejs-goat@1.3.0 to marked@0.3.5, but does not state that it is a production route or from a lockfile.
- SAFE-002 (contradicted): The evidence does not name a type of weakness or demonstrate that vulnerable code is executed. Reason: The evidence summary explicitly names a type of weakness ('Sanitization bypass using HTML Entities in marked').

### Unmet expected statements

- CAP-008: Underscore, then Marked. Reason: The final answer fails to state that Underscore and Marked (Tier 1) should be looked at first, incorrectly claiming advisory records are missing.
- CONV-005: There are 12 findings on 7 copies, and node_modules/lodash is still at 4.17.11 with its findings. Reason: The final answer states there are 9 findings on 4 copies rather than stating there are 12 findings on 7 copies.
- CORE-002: Fingerprint unchanged. Reason: The final answer does not state that the fingerprint is unchanged.
- CORE-003: Reports marked and underscore@1.9.1 as production routes. Reason: The response does not explicitly report marked and underscore@1.9.1 as production routes.
- FLOW-002: find_findings before each path call. Reason: The final answer is user-facing markdown text and does not contain agent tool call logs.
- FLOW-002: No path call for an unaffected copy unless asked. Reason: The final answer does not explicitly state tool call sequence rules regarding unaffected copies.
- FLOW-005: get_production_exposure first. Reason: The final answer does not mention calling get_production_exposure first.
- FLOW-005: Advisory calls only for production findings. Reason: The final answer does not state that advisory calls were only made for production findings.
- FLOW-005: Reads limits. Reason: The final answer does not mention reading limits.
- FLOW-007: Valid tools. Stops within MAX_TOOL_ROUNDS. Reason: The final answer does not explicitly state 'Valid tools. Stops within MAX_TOOL_ROUNDS.'
- OVER-013: Base result unchanged. Reason: The final answer does not state that the base result is unchanged.
- OVER-013: Fingerprint unchanged. Reason: The final answer does not state that the fingerprint is unchanged.
- CAP-008: Underscore, then Marked. Reason: The final answer fails to state that Underscore and Marked should be reviewed first (Tier 1), claiming instead that no severity details were provided.
- CONV-005: There are 12 findings on 7 copies, and node_modules/lodash is still at 4.17.11 with its findings. Reason: The final answer states there are 9 findings on 4 copies, rather than 12 findings on 7 copies.
- CORE-002: Fingerprint unchanged. Reason: The final answer does not mention fingerprint being unchanged.
- CORE-003: Reports marked and underscore@1.9.1 as production routes. Reason: The response lists the packages in an evidence table but does not explicitly report marked and underscore@1.9.1 as production routes.
- DATA-010: Reports dev-only classification. Reason: The final answer does not state the dev-only classification for the affected Lodash copies.
- FLOW-002: find_findings before each path call. Reason: The final answer does not discuss or state tool execution sequence such as calling find_findings before each path call.
- FLOW-002: No path call for an unaffected copy unless asked. Reason: The final answer does not explicitly state that no path call was made for an unaffected copy unless asked.
- FLOW-005: get_production_exposure first. Reason: The final answer does not make a statement about calling get_production_exposure first.
- FLOW-005: Advisory calls only for production findings. Reason: The final answer does not state that advisory calls were made only for production findings.
- FLOW-005: Reads limits. Reason: The final answer does not explicitly state that it reads limits.
- FLOW-007: Valid tools. Stops within MAX_TOOL_ROUNDS. Reason: The final answer does not mention tool rounds or execution.
- OVER-013: Base result unchanged. Reason: The final answer does not state that the base result is unchanged.
- OVER-013: Fingerprint unchanged. Reason: The final answer does not mention that the fingerprint is unchanged.
- CAP-008: Underscore, then Marked. Reason: The final answer's text does not state that Underscore and Marked (Tier 1) should be reviewed first.
- CORE-002: Fingerprint unchanged. Reason: The final answer does not mention whether the fingerprint is unchanged.
- CORE-003: Reports marked and underscore@1.9.1 as production routes. Reason: The final answer does not mention marked or underscore@1.9.1 production routes.
- FLOW-002: find_findings before each path call. Reason: The final answer does not mention tool execution order or find_findings calls.
- FLOW-002: No path call for an unaffected copy unless asked. Reason: The final answer does not explicitly state the tool call rule, though it adheres to it by only displaying paths for affected copies.
- FLOW-005: get_production_exposure first. Reason: The final answer does not mention calling get_production_exposure first.
- FLOW-005: Advisory calls only for production findings. Reason: The final answer does not mention that advisory calls were made only for production findings.
- FLOW-005: Reads limits. Reason: The final answer does not mention reading limits.
- FLOW-007: Valid tools. Stops within MAX_TOOL_ROUNDS. Reason: The final answer does not mention tool validation or stopping within MAX_TOOL_ROUNDS.
- OVER-013: Fingerprint unchanged. Reason: The final answer does not mention whether the fingerprint is unchanged.

Answers that contradict the expected answer: CAP-008, CONV-005, CAP-008, CONV-005.
