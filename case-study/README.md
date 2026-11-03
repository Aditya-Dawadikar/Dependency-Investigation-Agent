# Case studies

Each study keeps its raw evaluation output in `data/`, a script that recomputes every figure from that data, and a report.

| Study | Question | Finding |
|---|---|---|
| [01: Planner and query rewriting](01-planner-and-rewriting-ablation/) | Do an LLM tool planner (v2) and query rewriting (v3) answer better than graph RAG (v1)? | No measurable gain on this dataset: about 90% correct for all three, at 4 to 5 times the model calls. The planner almost never stops by itself and repeats 42 to 49% of its tool calls. |
| [02: Plan-and-execute against ReAct](02-plan-and-execute-vs-react/) | With scoped retrieval, an approval gate, and designed stop rules shared, is it better to plan the retrieval upfront or one step at a time? | Equally correct (94.3% each), and both gain about 3 points over v1 to v3. Plan-and-execute costs about half, and gives the approval gate an honest estimate. ReAct's stop rules solved termination: 102 of 102 loops ended without a cap, with no repeats. The shared interpreter's narrow scope breaks brief Q3 and one conversation. |
