# R254 | Broader questions help only with broader reranking on this panel

**H06 UNCERTAIN** under [a185d8e](../../research/R254.md). Holding
reranking at 1024, using 1024 instead of 16 candidates to choose four
questions gained 0.509 pp. All three intervals include zero. With only
16 candidates available for reranking, the same intervention lost
0.317 pp. The descriptive interaction is 0.825 pp. These are reused
synthetic tasks with one matched noise stream each.

|Question pool|Accuracy reranking 16|Accuracy reranking 1024|Exact /60 at 1024|Mean question ms|
|---|---:|---:|---:|---:|
|16|97.108%|96.916%|35|1.833|
|64|96.748%|96.523%|34|3.039|
|256|97.247%|97.412%|34|5.054|
|1024|96.791%|97.425%|34|15.213|

All cells retain up to 16 options and compile one 11-byte table.
Uniform accuracy counts all length-70 words. In the primary contrast,
58 traces changed, nine task accuracies improved, ten fell and 41 tied.
Task 24903147 alone contributed 0.271 pp to the panel mean. The target
entered the exact output on 24903180 (original rank 18), but two existing
recoveries were lost on 24901107 and 24903080. Both 24903180 and
24903080 had unchanged length-70 accuracy despite a changed exact match.
The wide question and reranking pair recovered one of the 24 initially
missing targets and 33 of the 36 originally available. None of the 11
outside the original 1024 can be recovered by this selection rule.

|Seed|Tasks|Primary difference pp [paired 95%]|
|---|---:|---:|
|24901|22|+0.229 [−0.533,1.079]|
|24902|21|−0.268 [−0.697,0.035]|
|24903|17|+1.829 [−0.086,4.327]|

Keep 16 as the low-cost default. The 256 pool came within 0.013 pp of
the widest setting at one third of its question cost. That observation
is exploratory. Next test whether blocking questions that discriminate
only on short words improves long-word utility, using a proxy computed
only from candidate predictions on independent unlabeled probes.

## Reproduce

Run `bash scripts/replay_r254.sh /tmp/new-r254`. CPU and library versions
in meta.json. Single thread, uncontrolled clock, g++ -O3 AVX2 and POPCNT,
Python integer likelihood sums after NumPy histograms by loss. Timing
includes question prediction, scoring and simulated answers. The primary
arms add 2.677 and 2.718 ms respectively for updating and compiling.
Shared reconstruction, setup and verification are separate. One timing
per cell, no deployment speed claim or H1–3 decision.

runs.jsonl is keyed by task, question width then reranking width.
The alternate scan and scalar sums verified 960 questions, 480 rankings
and all serialized banks and selected tables. Both 16-question-pool
controls reproduced R252 traces and R253 results. Per-block intervals
use 10000 paired task draws. Reanalysis reproduced summary.json byte
for byte.
