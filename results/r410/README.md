# R410 · Independent decision-query replication

[Registration](../../research/R410.md) · [Panel](tasks.jsonl.gz) · [Trials](policies.jsonl.gz)
· [Per-task verification](audit.jsonl) · [Statistics](summary.json)

Run `bash scripts/replay_r410.sh /tmp/new-r410` from a full checkout.
[Panel environment](meta.json) 9f0f877, [policy collection](policy_meta.json)
16a2a70. Synthetic seeds 41001–3 ×128 after 91,661 exclusions.
Direct disjointness checks against R381, R385, R388–390, R392,
R395, R400 and R404. Earlier exclusions rely on generation. The
catalogue can contain the target. This tests new graphs in the
same five-state grammar and noise regime.

## Frozen design

C takes the first minimum weighted loss among 1024 retrieved
tables after 48 replies. Keep tables within one maximum weight
of the minimum. If more than one remains, ask one unused word.
A maximizes predicted probability of selecting the correct table,
T targets pair separation and R samples uniformly. All three use
R409's identical update with known flip rates. See [R409](../r409/README.md)
for the derivation. H is the native global optimizer after 48 replies.
No new training or model calls. R408 failure strata are diagnostic.

Average over both final answers and, for R, all 463 choices.
Central 97.5% intervals from 10,000 paired 16-task cohort draws
within seeds, conditioning on initial replies. Three sampled
streams 40901–3 describe transitions and timings. They do not
increase the number of independent tasks.

## Cost boundary

One Xeon Platinum 8573C core 0, uncontrolled clock (2300 MHz
snapshot), GCC 14.2 -O3 with AVX2 panel, Python 3.12.14 and
NumPy 2.3.5. Integer losses, float64 selection, serial batch one.
Each of three panel totals combines calibration, setup, native H
retrieval and acquisition, and separately timed construction and
execution on 128 length-70 words per task. H uses native kernels
throughout. Other arms use Python execution with a compiled loss
routine. Times include simulated replies. External waits are modeled
per round, with three rounds plus one on queried tasks. Excludes
process startup, test generation, audit, power and maintenance.
Worker peaks exclude Python policy execution. No speed inference
across backends or teacher comparison.

Trial fields are policy, stream seed, query and response (−1 when
skipped), emitted table hex, preparation and internal build ns,
label hex, execution ns and outer elapsed ns including wrapper costs.

## Results

|Policy|Expected exact /384|Realized exact|Long correct /49152|Panel seconds median [range]|
|---|---:|---|---|---|
|C|346|346 each|48684 each|1.287 [1.279,1.296]|
|A|356.50|357,358,357|48866,48872,48869|1.623 [1.603,1.654]|
|T|356.66|357,358,358|48835,48850,48850|1.603 [1.578,1.605]|
|R|346.46|348,346,347|48735,48670,48678|1.339 [1.315,1.342]|
|H|347|347 each|48723 each|1.092 [1.082,1.109]|

**H06 local UNCERTAIN.** A minus C +2.734 pp [1.029,4.599]
passes alone. A minus R +2.614 pp [0.961,4.433] narrowly misses
the registered lower bound of 1 pp. Both directions replicate,
but the joint R409 PASS does not. T slightly exceeded A on expected
exact recovery and trailed on sampled long queries. There is no
confirmed A advantage over T.

A spent 158 extra replies and recovered an expected 11.64 failures
while losing 1.14 successes. Of the recovered cases, 5.78 had
feature collisions, 2.89 were dominated and 2.97 were unresolved
by R408's diagnostic. This last group shows why the earlier
monotone ceiling must remain panel-specific. The gold-aware
question diagnostic reached 367.22 under the same fixed update.

Relative to C, each net additional expected recovery cost 31.9 ms
at zero external latency, 77.1 ms at 3 ms per round and 483.3 ms
at 30 ms. These ratios divide median panel cost differences by
10.50 and carry no uncertainty guarantee. Keep the 48-reply path
for low latency. Next test selective extra questions only when
predicted decision improvement warrants the delay.

R177 enumeration checked all banks and native optima. Independent
vote expansion integrated both answers over unused words, replayed
all sampled updates and checked 4608 policy trials with scalar
long-word execution. See [bounds](bounds.jsonl) for native pruning.
