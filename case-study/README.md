# Case studies

Each study keeps its raw evaluation output in `data/`, a script that recomputes every figure from that data, and a report.

| Study | Question | Finding |
|---|---|---|
| [01: Planner and query rewriting](01-planner-and-rewriting-ablation/) | Do an LLM tool planner (v2) and query rewriting (v3) answer better than graph RAG (v1)? | No measurable gain on this dataset: about 90% correct for all three, at 4 to 5 times the model calls. The planner almost never stops by itself and repeats 42 to 49% of its tool calls. |
| 02: Planner termination | Can a better stopping rule and digest cut the planner's cost and fix its misses? | Planned |
