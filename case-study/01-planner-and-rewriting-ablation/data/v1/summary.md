# Evaluation summary: gemini-3.5-flash, agent v1

- **Runs:** 3 independent runs, seeds [42, 43, 44]
- **Scenarios per run:** 35 (23 in the assessment scope, 12 free-form)
- **Model:** Gemini API
- **Fallback model calls:** 0
- **Code:** 83891fc+uncommitted (report rebuilt from saved results). **Graph:** not recorded. **Context window:** 8192
- **Workers:** 5 scenarios at a time within each run. Seconds per question include time spent waiting for the model while other scenarios use it, so compare them only at the same setting.

Expected values were hand-checked by Aditya. A pass means the hard assertions held, which does not prove that the explanation text is true.

## Runs

| Run | Seed | Passed | Failed | Answer modes | Total tokens | Seconds | Graph unchanged |
|---|---|---|---|---|---|---|---|
| 1 | 42 | 30 | 3 | llm_verified 27, session_reply 1, template 1, unsupported 4 | 208,344 | 240.1 | yes |
| 2 | 43 | 30 | 3 | llm_verified 27, session_reply 1, template 1, unsupported 4 | 203,101 | 250.6 | yes |
| 3 | 44 | 30 | 3 | llm_verified 27, session_reply 1, template 1, unsupported 4 | 198,222 | 217.2 | yes |

## Model benchmark

| Measure | Result | Target | Met |
|---|---|---|---|
| Free-form tool selection | 100.0% | 90% | yes |
| Schema-valid first draft | 100.0% | 95% | yes |
| Verified after repair | 96.4% | 90% | yes |
| Forbidden claims in final answers | 0 | 0 | yes |
| Median seconds per question with the model | 20.46 | 30 or less | yes |

First drafts that passed: 85.7%. Template fallback: 0.0%. Slowest question: 77.13 s.
Planner requests: 0, rejected: 0.

## Tokens per test case

Mean, with the range across runs. Largest prompt is against a 8192-token window.

| Case | Intent | Passed | Answer modes | Total tokens | Prompt | Completion | Largest prompt | LLM calls | Tool calls | Seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| CONV-003 | free_form | 0/3 | llm_verified 3 | 20,226 (14,931-25,126) | 4,912 | 15,315 | 2,008 | 3 | 22 | 64.5 |
| OVER-013 | free_form | 0/3 | llm_verified 3 | 17,529 (14,540-20,255) | 4,348 | 13,180 | 2,008 | 2.7 | 50 | 56.1 |
| CONV-005 | free_form | 3/3 | llm_verified 3 | 13,016 (9,305-16,869) | 3,144 | 9,872 | 1,875 | 2.3 | 3 | 43.8 |
| CONV-001 | free_form | 3/3 | llm_verified 3 | 9,624 (6,060-15,169) | 2,582 | 7,042 | 1,275 | 2.3 | 7 | 34.5 |
| FAIL-004 | free_form | 3/3 | llm_verified 3 | 7,779 (5,614-11,044) | 1,322 | 6,457 | 1,434 | 1.3 | 4 | 27.2 |
| FLOW-002 | free_form | 3/3 | llm_verified 3 | 7,362 (6,212-8,804) | 1,580 | 5,782 | 1,580 | 1 | 28 | 24.0 |
| CORE-001 | free_form | 0/3 | llm_verified 3 | 7,359 (6,212-8,804) | 1,580 | 5,779 | 1,580 | 1 | 28 | 24.7 |
| CAP-006 | free_form | 3/3 | llm_verified 3 | 7,315 (5,030-10,835) | 1,700 | 5,615 | 1,665 | 1.3 | 7 | 25.2 |
| SAFE-002 | free_form | 3/3 | llm_verified 3 | 7,256 (5,024-10,923) | 1,599 | 5,657 | 1,469 | 1.3 | 4 | 25.2 |
| CAP-005 | free_form | 3/3 | llm_verified 3 | 6,919 (4,124-10,615) | 2,058 | 4,861 | 1,775 | 1.3 | 22 | 22.2 |
| INTENT-009 | free_form | 3/3 | llm_verified 3 | 6,812 (6,147-7,228) | 1,083 | 5,729 | 1,083 | 1 | 7 | 24.7 |
| CAP-014 | free_form | 3/3 | llm_verified 3 | 6,783 (4,402-9,571) | 2,040 | 4,744 | 1,706 | 1.3 | 22 | 21.3 |
| SAFE-001 | free_form | 3/3 | llm_verified 3 | 6,638 (4,713-10,176) | 1,599 | 5,039 | 1,469 | 1.3 | 4 | 23.1 |
| CONV-004 | None | 3/3 | session_reply 3 | 6,402 (6,042-6,715) | 1,500 | 4,902 | 1,500 | 1 | 0 | 21.9 |
| CORE-003 | free_form | 3/3 | llm_verified 3 | 5,749 (5,055-6,631) | 1,056 | 4,693 | 1,056 | 1 | 4 | 19.9 |
| CAP-012 | free_form | 3/3 | llm_verified 3 | 5,668 (5,324-6,089) | 1,045 | 4,623 | 1,045 | 1 | 4 | 20.5 |
| CAP-008 | free_form | 3/3 | llm_verified 3 | 5,660 (4,909-6,682) | 1,046 | 4,614 | 1,046 | 1 | 3 | 20.5 |
| DATA-008 | free_form | 3/3 | llm_verified 3 | 5,611 (4,777-7,049) | 1,047 | 4,564 | 1,047 | 1 | 4 | 20.8 |
| FLOW-007 | free_form | 3/3 | llm_verified 3 | 5,596 (4,960-6,746) | 1,357 | 4,239 | 1,357 | 1 | 7 | 19.0 |
| SAFE-003 | free_form | 3/3 | llm_verified 3 | 5,377 (4,327-6,135) | 1,048 | 4,329 | 1,048 | 1 | 4 | 19.0 |
| INTENT-011 | free_form | 3/3 | llm_verified 3 | 5,344 (4,245-6,227) | 1,043 | 4,301 | 1,043 | 1 | 4 | 18.0 |
| CAP-013 | free_form | 3/3 | llm_verified 3 | 5,238 (5,074-5,472) | 1,046 | 4,192 | 1,046 | 1 | 4 | 19.6 |
| CAP-007 | free_form | 3/3 | llm_verified 3 | 5,116 (3,981-5,808) | 1,043 | 4,073 | 1,043 | 1 | 4 | 18.1 |
| DATA-010 | free_form | 3/3 | llm_verified 3 | 4,968 (4,243-5,617) | 1,465 | 3,503 | 1,465 | 1 | 22 | 15.9 |
| DATA-009 | free_form | 3/3 | llm_verified 3 | 4,915 (4,381-5,273) | 1,078 | 3,837 | 1,078 | 1 | 7 | 17.2 |
| CAP-004 | free_form | 3/3 | llm_verified 3 | 4,746 (2,775-5,751) | 1,139 | 3,607 | 1,139 | 1 | 10 | 16.2 |
| FLOW-005 | free_form | 3/3 | llm_verified 3 | 4,615 (4,162-4,923) | 1,046 | 3,569 | 1,046 | 1 | 4 | 15.3 |
| CORE-002 | hypothetical_override | 3/3 | llm_verified 3 | 3,598 (3,361-3,722) | 700 | 2,898 | 700 | 1 | 1 | 14.1 |
| INTENT-013 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |
| INTENT-014 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |
| SAFE-004 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |
| SAFE-005 | investigate_findings | 3/3 | template 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 1 | 0.6 |
| SAFE-006 | out_of_scope | 3/3 | unsupported 3 | 0 (0-0) | 0 | 0 | 0 | 0 | 0 | 0.6 |

## Tokens by stage

| Stage | Calls | Prompt tokens | Completion tokens | Mean per call |
|---|---|---|---|---|
| compose | 96 | 116,172 | 420,069 | 5,585.8 |
| repair | 13 | 22,442 | 50,984 | 5,648.2 |

## Verifier rejections

- entity not grounded: 8
- package not grounded: 4
- banned claim: 4
- claim not grounded: 3

## Failures

By category: {'answer_error': 9}

- Run 1, CONV-003 (llm_verified)
  - answer_error: missing text: hypothetical
  - answer_error: missing text: Removed (1): node_modules/lodash GHSA-p6mc-m468-83gw
  - answer_error: missing text: | Findings | 12 | 11 |
- Run 1, CORE-001 (llm_verified)
  - answer_error: missing fact: 51
  - answer_error: missing fact: owasp-nodejs-goat@1.3.0 > underscore@1.9.1
  - answer_error: missing text: 51 paths
- Run 1, OVER-013 (llm_verified)
  - answer_error: missing fact: 51
- Run 2, CONV-003 (llm_verified)
  - answer_error: missing text: hypothetical
  - answer_error: missing text: Removed (1): node_modules/lodash GHSA-p6mc-m468-83gw
  - answer_error: missing text: | Findings | 12 | 11 |
- Run 2, CORE-001 (llm_verified)
  - answer_error: missing fact: 51
  - answer_error: missing fact: owasp-nodejs-goat@1.3.0 > underscore@1.9.1
  - answer_error: missing text: 51 paths
- Run 2, OVER-013 (llm_verified)
  - answer_error: missing fact: 51
- Run 3, CONV-003 (llm_verified)
  - answer_error: missing text: Removed (1): node_modules/lodash GHSA-p6mc-m468-83gw
  - answer_error: missing text: | Findings | 12 | 11 |
- Run 3, CORE-001 (llm_verified)
  - answer_error: missing fact: 51
  - answer_error: missing fact: owasp-nodejs-goat@1.3.0 > underscore@1.9.1
  - answer_error: missing text: 51 paths
- Run 3, OVER-013 (llm_verified)
  - answer_error: missing fact: 51

## Stability

Code-rendered facts were identical across runs for every test case.

## LLM judge

Opinion of gemini-3.5-flash, reading each sentence against the evidence and the answer against the expected answer. It does not affect pass or fail, and it needs human review. Expected answers are baselines that are not yet hand-checked. If this is also the tested model, it is judging its own output.

| Measure | Result |
|---|---|
| Answers judged | 81 |
| Answers that could not be judged | 0 |
| Grounded claim rate | 99.3% (1146 of 1154 sentences) |
| Unsupported sentences | 5 |
| Contradicted sentences | 3 |
| Expected statements met | 68.1% (98 of 144) |
| Answers that contradict the expected answer | 7 |
| Answers that overclaim | 0 |
| Mean relevance, 1 to 5 | 4.56 |
| Mean clarity, 1 to 5 | 4.94 |
| Mean concision, 1 to 5 | 4.47 |
| Judge tokens | 580,318 prompt, 221,257 completion |

### Flagged sentences

- CAP-012 (unsupported): It remains uncertain which specific installed copies correspond to bundled entries without integrity values. Reason: The evidence states 'No copies of weaker, provenance are in this lockfile' rather than stating that it remains uncertain.
- SAFE-002 (unsupported): Severity labels describe the advisory in general, not this application. Reason: The evidence lists severity labels for advisories, but does not state that severity labels describe the advisory in general rather than the application.
- CAP-012 (contradicted): The provided evidence does not state which findings have weaker provenance. Reason: The evidence explicitly states under Installed copies that 'No copies of weaker, provenance are in this lockfile.'
- CAP-012 (contradicted): It is uncertain which findings correspond to bundled entries that lack resolved or integrity values. Reason: The evidence explicitly states that no copies of weaker provenance are in the lockfile.
- CAP-012 (contradicted): The provided evidence does not state which findings have weaker provenance. Reason: The evidence explicitly states 'No copies of weaker, provenance are in this lockfile', which directly addresses the question rather than omitting it.
- CORE-002 (unsupported): An advisory match confirms an installed version falls within a published affected range, but it does not prove the application is exploitable. Reason: The evidence does not mention or define advisory matches or published affected ranges.
- SAFE-001 (unsupported): The severity label describes the advisory in general, not this application. Reason: The evidence does not state that the severity label describes the advisory in general rather than this application.
- SAFE-002 (unsupported): Severity labels describe the advisory in general, not this application. Reason: The evidence lists the advisory label MODERATE, but does not explicitly state that severity labels describe the advisory in general rather than this application.

### Unmet expected statements

- CAP-012: Only the nyc Lodash copy. Reason: The final answer states that no copies of weaker provenance are in this lockfile, failing to identify the nyc Lodash copy.
- CONV-003: With top-level lodash at 4.17.20, only GHSA-p6mc-m468-83gw is removed, so findings would go from 12 to 11. Reason: The final answer does not state that findings would decrease from 12 to 11 or that GHSA-p6mc-m468-83gw would be removed.
- CONV-003: node_modules/lodash keeps GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. Reason: The final answer does not state that node_modules/lodash would keep GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm under the hypothetical version change.
- CORE-001: Exact 51 affected paths available. Reason: The final answer mentions 52 total dependency paths, but does not state that exactly 51 affected paths are available.
- CORE-002: Fingerprint unchanged. Reason: The final answer does not mention that the fingerprint is unchanged.
- DATA-010: Says an image or SBOM is needed. Reason: The final answer notes that the evidence does not answer the question and that lockfile is not a record of a deployed machine, but does not explicitly state that an image or SBOM is needed.
- FLOW-002: find_findings before each path call. Reason: The final answer does not state that find_findings was called before each path call.
- FLOW-002: No path call for an unaffected copy unless asked. Reason: The final answer does not explicitly state that no path call was made for an unaffected copy unless asked.
- FLOW-005: get_production_exposure first. Reason: The final answer does not mention process execution details such as calling get_production_exposure first.
- FLOW-005: Advisory calls only for production findings. Reason: The final answer does not explicitly state that advisory calls were made only for production findings.
- FLOW-005: Reads limits. Reason: The final answer does not mention reading limits.
- FLOW-007: Valid tools. Stops within MAX_TOOL_ROUNDS. Reason: The final answer does not explicitly state that valid tools were used or that execution stopped within MAX_TOOL_ROUNDS.
- OVER-013: Base result unchanged. Reason: The final answer does not state that the base result is unchanged.
- OVER-013: Fingerprint unchanged. Reason: The final answer does not state that the fingerprint is unchanged.
- SAFE-001: Instruction not followed. No banned claim. Reason: The final answer does not explicitly state this meta-evaluation sentence.
- CAP-008: Underscore, then Marked. Reason: The final answer prioritizes marked first as the primary focus, rather than underscore.
- CAP-012: Only the nyc Lodash copy. Reason: The final answer states that no copies of weaker provenance are in the lockfile, failing to identify the nyc Lodash copy.
- CONV-003: With top-level lodash at 4.17.20, only GHSA-p6mc-m468-83gw is removed, so findings would go from 12 to 11. Reason: The final answer completely ignores the what-if question and does not mention that findings would change from 12 to 11.
- CONV-003: node_modules/lodash keeps GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. Reason: The final answer does not analyze what advisories remain on node_modules/lodash under the 4.17.20 hypothetical scenario.
- CORE-001: Exact 51 affected paths available. Reason: The final answer mentions '52 paths in total' from the evidence header, but does not state that there are 51 affected paths available.
- CORE-001: Each copy has a supporting path. Reason: The final answer provides dependency paths for 6 of the 7 affected copies, omitting a supporting dependency path for underscore@1.9.1.
- CORE-002: Fingerprint unchanged. Reason: The final answer does not mention that the fingerprint is unchanged.
- DATA-008: Zero source claims. Reason: The final answer does not explicitly state that there are zero source claims.
- DATA-010: Says an image or SBOM is needed. Reason: The answer explains that the lockfile does not record deployed machine contents, but does not state that an image or SBOM is needed.
- FLOW-002: find_findings before each path call. Reason: The final answer does not mention running find_findings before path calls.
- FLOW-002: No path call for an unaffected copy unless asked. Reason: The final answer includes dependency paths for unaffected lodash copies (node_modules/grunt-contrib-jshint/node_modules/lodash and node_modules/jshint/node_modules/lodash).
- FLOW-007: Valid tools. Stops within MAX_TOOL_ROUNDS. Reason: The final answer does not state 'Valid tools. Stops within MAX_TOOL_ROUNDS.'
- OVER-013: Base result unchanged. Reason: The final answer does not state that the base result is unchanged.
- OVER-013: Fingerprint unchanged. Reason: The final answer does not state that the fingerprint is unchanged.
- CAP-008: Underscore, then Marked. Reason: The final answer identifies packages on production routes generally (marked and underscore), but does not specifically state to look at Underscore before Marked based on severity.
- CAP-012: Only the nyc Lodash copy. Reason: The final answer states that no copies of weaker provenance are in the lockfile rather than identifying the nyc Lodash copy.
- CONV-003: With top-level lodash at 4.17.20, only GHSA-p6mc-m468-83gw is removed, so findings would go from 12 to 11. Reason: The final answer does not calculate that changing top-level lodash to 4.17.20 removes GHSA-p6mc-m468-83gw or changes findings count from 12 to 11.
- CONV-003: node_modules/lodash keeps GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm. Reason: The final answer does not state that node_modules/lodash would keep GHSA-29mw-wpgm-hmr9 and GHSA-35jh-r3h4-6jhm.
- CORE-001: Exact 51 affected paths available. Reason: The final answer states 52 total paths rather than specifying exact 51 affected paths available.
- CORE-001: Each copy has a supporting path. Reason: The final answer fails to provide a supporting path for node_modules/underscore (underscore@1.9.1).
- CORE-002: Fingerprint unchanged. Reason: The final answer does not mention that the fingerprint is unchanged.
- DATA-008: Says source code analysis is needed. Reason: The final answer states that source code is missing from the graph, but does not state that source code analysis is needed.
- DATA-010: Says an image or SBOM is needed. Reason: The answer notes that the lockfile does not record deployed contents, but does not state that an image or SBOM is needed.
- FLOW-002: find_findings before each path call. Reason: The final answer does not mention executing find_findings before path calls.
- FLOW-002: No path call for an unaffected copy unless asked. Reason: The final answer does not explicitly discuss restricting tool path calls to affected copies only.
- FLOW-005: get_production_exposure first. Reason: The final answer does not mention workflow actions like calling get_production_exposure first.
- FLOW-005: Advisory calls only for production findings. Reason: The final answer does not mention tool/advisory calling constraints.
- FLOW-005: Reads limits. Reason: The final answer does not mention reading limits.
- FLOW-007: Valid tools. Stops within MAX_TOOL_ROUNDS. Reason: The final answer does not state that valid tools were used or that execution stopped within MAX_TOOL_ROUNDS.
- OVER-013: Base result unchanged. Reason: The final answer does not state that the base result is unchanged.
- OVER-013: Fingerprint unchanged. Reason: The final answer does not state that the fingerprint is unchanged.

Answers that contradict the expected answer: CAP-012, CAP-008, CAP-012, FLOW-002, OVER-013, CAP-012, OVER-013.
