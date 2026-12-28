# R405 · Early targeting lost five exact recoveries

[Registration](../../research/R405.md) · [Environment](meta.json) · [Raw](tasks.jsonl)
· [Audit](audit.jsonl) · [Intervals](summary.json) · [Post hoc overlap](overlap.jsonl)

Run `bash scripts/replay_r405.sh /tmp/new-r405` from a full checkout.
Collection 0840348. Exploratory replay of R404 synthetic seeds 40401–3.
All arms retain 48 questions in three rounds (36+6+6). T uses the
R402 reliability-weighted separating score on all global minima after
42 answers. R samples one unused word uniformly. Both replace the
last slot only on ties. The other five planned questions are known,
their answers hidden. Global weighted refits use the same positional
noise stream. The published R404 late T uses four rounds.

|Policy|Exact /384|Gains|Losses|Unchanged|Choice ms|Final solve ms|
|---|---:|---:|---:|---:|---:|---:|
|B original|350|0|0|384|0.29|1310.60|
|T early|345|1|6|377|794.56|1214.09|
|R early|344|0|6|378|3.93|1291.40|
|R404 late T|356|7|1|376|see R404|see R404|

H06 local **FAIL**. T minus B −1.302 pp [−2.604, −0.260].
T minus R +0.260 pp [0, 0.781]. Central 97.5% intervals from
10,000 paired cohort draws within seeds. Only one discordant T/R
case makes that interval fragile. These are actual outcomes conditional
on the sampled noise and tasks. No independent replication claim.

## What the early screen missed

87 ties flagged 21 of 34 B failures, but only eight of those 21
included the gold table among the minima. Task 404010122 still
failed with 1,171 minima including gold. R177 independently verified
all prefix counts and distinct final fits. Scalar checks reproduced
question choice, canonical tables, noise and language equivalence.

Post hoc, group prefix minima by their noiseless answers to the five
retained questions. In 84/87 tasks the proposed sixth question split
no group further. This includes all six losses and the single gain.
Redundancy can still help under noise. The diagnostic ignores
near-optimal tables, so it cannot establish causality. Next compare
conditional pair separation with abstention when no further split
is possible, retaining B on those tasks. Only three tasks here could
change under a strict positive-split gate, below a 1 pp gain even
if all three improve. Broaden the candidate set before confirmation.

## Cost boundary

Add 1367.80 ms screening to each early intervention, including
520.67 ms on 297 unique cases. T construction components sum to
3376.45 ms vs 1310.89 ms B. Single pass, shuffled arm order, CPU 0,
2300 MHz snapshot, clock uncontrolled, integer costs, batch one,
GCC -O3 and Python. Excludes common retrieval and original planning,
reply simulation, serving, verification, energy and peak RAM. No
generator calls, teacher comparison or H1/H2/H3 decision.
