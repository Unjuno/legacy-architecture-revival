# R412 · Independent selective-query replication

[Registration](../../research/R412.md) · [Primary summary](gated/summary.json)
· [Gate checks](gated/audit.jsonl) · [Paired trials](gated/tasks.jsonl.gz)
· [Baseline checks](audit.jsonl) · [Supplementary controls](summary.json)

Run `bash scripts/replay_r412.sh /tmp/new-r412` from a full checkout.
[Panel](tasks.jsonl.gz) collected at 41dba33, [policies](policies.jsonl.gz)
at fa9bf27. Synthetic seeds 41201–3 ×128, after 92,045 graph
exclusions. Direct disjointness checks against R381, R385,
R388–390, R392, R395, R400, R404 and R410. Earlier exclusions
rely on generation. The catalogue can contain the target.
Transfer is within the same five-state grammar and noise process.

## Design

C stops after 48 noisy replies and returns the first minimum-loss
bank table. A adds a decision query if multiple tables remain within
one maximum weight of the minimum. G uses the [R411 bound](../r411/README.md)
and requires 0.05 predicted gain before asking. The returned 11-byte
DFA executes without model calls. No new learning. Uniform thinning
retains the same number of A requests as G in expectation over
uniform subsets of that fixed size. It is an analytic reference.

The primary comparison uses the shuffled C/A/G trials under
`gated/`. The separate C/A/T/R run checks A and C against the
R410 procedure. Its timings are not pooled. Exact recovery integrates
both possible last replies. Long-word results use sampled streams
40901–3. Central 97.5% paired intervals resample 16-task cohorts
within seed 10000 times conditional on the initial responses.

## Accounting

[Host](meta.json) · [Gate environment](gated/meta.json).
One Xeon Platinum 8573C core 0, 2300 MHz snapshot, uncontrolled
clock. Python 3.12.14, NumPy 2.3.5, GCC 14.2 -O3, AVX2 native
panel, integer costs and float64 scoring. Batch one. Each of three
panel totals combines calibration, setup, native H retrieval and
acquisition with a timed suffix including decision, simulated
reply, table emission and 128 length-70 predictions. R410 trial
layout. Serial waits add three rounds per task plus one per
request. No network measured. Excludes startup, test generation,
audit, power and maintenance. Worker peak excludes Python policy
execution. No H1/H2/H3 or teacher speed inference.

## Primary results

|Policy|Extra requests|Expected exact /384|Sampled exact|Long correct /49152|Panel seconds median [range]|
|---|---:|---:|---|---|---|
|C|0|351|351 each|48756 each|1.313 [1.312,1.335]|
|A|160|357.93|358,358,359|48767,48812,48830|1.717 [1.653,1.780]|
|G|52|358.92|359,358,359|48789,48812,48830|1.497 [1.472,1.501]|

**H06 local PASS** on this independent panel. G saved 67.50%
[58.50,76.35]% of A requests, above the 50% target. Expected
G minus A recovery was +0.258 pp [0.117,0.448], satisfying
the −1 pp margin. Uniform thinning to 52 requests gives 353.25
expected recoveries. G gained nine and lost one, two and one vs
C across the three sampled streams.

The bound suppressed 90 searches. Full scoring suppressed another
18 requests. None of these 108 skipped interventions could have
corrected a C failure here, while skipping avoided 0.99 expected
losses. This favorable composition differs from R411, where skipping
cost 2.36 net expected recoveries. Resampling observed cohorts cannot
represent an unobserved rescue on a skipped task. Do not infer that
skipping improves accuracy generally. The supplementary A vs C and
A vs R 1 pp gain tests both remained UNCERTAIN.

With modeled 3 ms per round, C/A/G took 4.769/5.653/5.109 s.
At 30 ms they took 35.873/41.077/37.617 s. G is useful when
responses are scarce and a modest compute premium over C is
acceptable. C remains fastest. Test sensitivity to unknown noise
rates before deploying the rule outside this simulator.

R177 checked all 384 banks and global solutions. Independent vote
expansion and scalar execution verified 4608 baseline trials.
The unpruned threshold audit matched every gate and all 3456 gated
trial outputs matched the corresponding audited C or A path.
Recomputed R411 summary JSON matched the published artifact.
