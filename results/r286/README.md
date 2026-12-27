# R286 · Reweighting questions did not establish a downstream gain

**H06 UNCERTAIN, H2 UNCERTAIN.** Keep equal weighting as the simpler
acquisition default. At 43 answers, likelihood weighting changed
2082 of 2304 question traces. The compiled student fixed 2110 labels
and broke 2115 on 147456 held-out words. The paired change was
−0.0034 pp [−0.232, +0.219], spanning the +0.1 pp target. Task
accuracy rose on 208, fell on 194 and tied on 1902.

|Measure|Equal B|Likelihood X|
|---|---:|---:|
|First minimum accuracy %|94.716|94.754|
|Teacher accuracy %|95.563|95.595|
|Compiled accuracy %|95.386|95.382|
|Voting tasks|698|738|
|Grouped teacher µs / 64|6.278|6.968|
|Compiled µs / 64|3.615|3.393|
|Mean build ms with setup|5.855|5.932|
|Teacher / compiled time|1.737×|2.054×|

The first minimum gained 55 correct labels, the teacher gained 47
and the final student lost five. All changes are paired X minus B.
For X, the compiled table lost 0.212 pp versus its teacher. The
11-byte student versus 109.41 mean teacher bytes and median peak
658–660 versus 732–740 KiB cleared all blocks. Teacher gain over
first minimum and transfer also passed throughout. Teacher quality
cleared 95% only in block three. Student/teacher ratios and 98.75%
intervals were 0.448 [0.362,0.560], 0.501 [0.407,0.616] and
0.514 [0.382,0.676]. None established a twofold speedup.

## Distinguishing workload changes from speed gains

X speedups of 2.031× and 2.077× compare against X's own teacher.
That teacher took longer than B's. Both students execute identical
code. Changing B to X moved 169 tasks into voting and 129 out.
In a [post hoc sensitivity check](mix.json), assign each policy the
same pooled mean teacher and student durations within each of the
two groups. This changes the B and X speedups to 1.867× and 1.914×.
Voting frequency alone does not explain the observed difference.
The residual can include timing variation and within-group differences.
Next interleave B and X within task on the same host, with an
identical-table timing control and comparison to the faster teacher
across policies. Avoid rewarding an increase in teacher cost.

The measured compilation stage averaged 1.790 ms for B and 1.826 ms
for X. Against each policy's own packed teacher, the mean projections
recover compilation after 673 and 511 whole batches respectively.
At 10000 batches the projected student costs are 42.00 and 39.86 ms
including setup amortization. These depend on timing stability.

## Design and replay

[Protocol cc23d19](../../research/R286.md) · runner cda4ebf ·
[paired changes](changes.json) · [B](B/summary.json) · [X](X/summary.json).
Run `bash scripts/replay_r286.sh /tmp/new-r286` with assertions enabled.
Each folder includes inputs with full traces, serialized models, labels,
top 16, and construction times in ns, plus two raw timing runs,
peak records, host metadata and cost estimates. B and X share setup.
The CPU duration in each meta file covers both builds and offline checks.

Three fresh blocks × 768 synthetic five-state targets. B balances
unweighted votes. X weights them by 19 raised to 12 minus excess
loss within the 12-error window, zero outside. Both choose the earliest
minimum absolute margin among questions separating the leading pair.
The first 40 observations, noise at each of the three later positions,
compiler probes and held-out words are matched. No additional target
queries or catalogue refresh. Both teachers use R250 likelihood weights
regardless of question policy. The student stores one 11-byte table.
No learned generator, external call or attention at deployment.

H06 uses 20000 paired task draws within blocks, seed 286. H2 uses
R285 central 98.75% intervals from 10000 paired draws per block.
B's H2 decision is descriptive. H1 and H3 NOT_RUN. Two processes per
arm in reverse order on the second pass. Four rotations of 16 resident
calls per route and task, ASCII input through 64 labels for length-70
words. Six VmHWM readings per block and route, 768 resident models.
Pinned CPU, uncontrolled clock, GCC -O3, integer scoring, AVX2 POPCNT
acquisition. Timing includes simulated answers, ranking, packing and
compilation. Costs exclude external answer collection, source compilation,
research checks and logging. Energy unmeasured. Compiler amortization
assumes stationary resident timings and shared teacher preparation.

All 4608 builds passed replay of observation noise, adaptive choices,
losses, rankings and evaluation labels using full candidate expansion
with the original scanner. Native tests passed 5616 vote cases and
26 rejection cases. The R285 gate summary and R286 changes reproduced
byte for byte.
