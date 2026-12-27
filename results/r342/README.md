# R342 · One final adaptive question

[Preregistration](../../research/R342.md) · [Environment](meta.json) ·
[Raw banks and traces](tasks.jsonl.gz) · [Analysis](summary.json) ·
[Tie interventions](ties.json)

Run `bash scripts/replay_r342.sh /tmp/fresh-r342` with R341 archives
and dependencies. Collection revision 94968cd. Three seeds 34201–3,
512 new synthetic five-state minimal binary machines each. Same
36 initial replies, 1024 candidates, 12 unused questions, 5% positional
noise, 128 length-70 test words and exact product check as R341.
Deployment uses one 11-byte DFA per task, zero generator calls.

Policy | Follow-ups | Exact /1536 | Long % | Local ms | Delayed ms
---|---|---:|---:|---:|---:
D | sequential | 1348 | 98.56 | 4.92 | 74.08
Q | 4+4+4 | 1336 | 98.64 | 5.73 | unmeasured
U | 3+3+3+3 | 1352 | 98.55 | 5.66 | unmeasured
W | 4+4+3+1 | 1357 | 98.66 | 5.75 | unmeasured
T | W with tied leaders alone voting on last question if tied | 1355 | 98.67 | 5.64 | 32.72

**H09 local PASS versus D.** T gained 33 languages and lost 26.
The paired difference was +0.456 points (99% interval −0.846 to
+1.758), clearing the −1 point margin narrowly. Mean delayed ratio
0.442 (0.434–0.449) gives 2.26× speedup. D remains faster locally.
The advantage depends on simulated latency. No teacher, memory,
historical causality or H1–3 conclusion follows.

**H06 local UNCERTAIN for all three comparisons.** Holding the
first 47 replies fixed, T changed Q's last question 639 times,
gaining 24 and losing five languages. The lower bound +0.391 points
missed the +0.5 target. Q also uses one fewer round. Against equal
round U, T gained 25 and lost 22. Against W, restricting votes
changed 135 questions, gained three and lost five. Neither equal-round
interval excludes zero. Thus the data do not justify the tie-only
rule. R341's exploratory reverse ordering failed to replicate on Q,
gaining 42 and losing 44. Keep stable ordering.

One pinned Xeon core, unmanaged clock, GCC -O3 AVX2 integer voting,
Python scalar execution, batch one, randomized order. Means include
index setup per 512, retrieval, all replies, construction, table checks
and predictions. Local paths share and pay for the same prefix.
Delayed paths on the first 32 per seed repeat the prefix independently
with 5 ms sleep per round including the first, five T and thirteen D.
Raw ns, one sample per task and condition. Excludes evaluation,
logging, imports, compilation and fixtures. No bandwidth, power or
peak RAM measurement. The time ratio uses 96 pairs, quality uses
1536. The full-list audit verifies decisions conditional on the stored
candidate banks. Next compare W, T and D on a larger independent
sample with isolated memory measurement before choosing a schedule.

Independent audit passed 7680 policies and products and 983040 labels.
Updated native code reproduced 48 archived R341 paths.
