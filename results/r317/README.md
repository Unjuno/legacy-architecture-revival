# R317 · Initial disagreement was expensive and weakly informative

[Protocol](../../research/R317.md) · [Raw](batches.jsonl) · [Analysis](summary.json)
· [Randomization sensitivity](random_sensitivity.json) · [Host](meta.json)

Run `bash scripts/replay_r317.sh /tmp/fresh-r317` with the R315
archives and R315 tasks. Fresh five-state synthetic blocks 31701–3,
excluding 26337 prior transition graphs. R314 P shortlist, R316
narrow N and wide W loss tiers. Before further answers, route
eight eligible tasks per 32 by high disagreement H, low disagreement
L or uniform random sampling R. The score sums minority vote
fractions over 471 unused words, with initial weights 19 and 1.
All five arms independently ask eight questions per task with
paired noise. Wide adds no rows on 56 tasks.

|Policy|Expanded|Mean rows|Exact /1152|Word %|Routing ms|Total ms|
|---|---:|---:|---:|---:|---:|---:|
|N|0|73.05|967|98.01|0.0003|6.81|
|W|1096|235.72|983|98.24|0.0002|9.79|
|H|288|149.97|972|98.03|0.6073|8.84|
|R|288|118.13|976|98.11|0.0009|7.63|
|L|288|76.52|970|98.04|0.5837|7.51|

**H06 local FAIL under the registered rule.** H gained one exact
language and lost five against the sampled R. All three 99% upper
bounds were zero, below the requested +0.5 points. The first
interval collapsed to zero. With six discordant tasks and only
12 batches per block, this bootstrap cannot represent unseen
effects or variation across randomized controls.

**Post hoc sensitivity.** Conditional on these tasks and the verified
N/W outcomes, enumerate draws of eight from each batch's eligible
gains, losses and unchanged cases by multivariate hypergeometric
probabilities. Convolve independent batch gains. Expected random
recovery was 971.22. Only 2.13% of schedules reach 976 or more.
H's 972 is close to that expectation. The recorded comparison
does not establish general random superiority.

**H09 local FAIL.** H took 15.78% longer than R. All block ratio
lower bounds exceeded 1.05. Besides scoring overhead, H selected
larger banks. Keep N for latency, W when the additional 16 net
recoveries justify the cost. Next test a cheap gate on initial
loss counts against the random allocation distribution and
explicit row budgets. H1–3 NOT_RUN.

Raw times in ns. One pinned CPU, unmanaged clock, GCC -O3 AVX2
POPCNT integer scan and NumPy voting, scalar DFA execution.
Routing batch 32, per-task execution. Means include one measured
setup charged per 384 tasks, shared observations and retrieval,
routing, acquisition, validation and 128 length-70 predictions.
Exclude batch queueing, test generation, scoring, imports and I/O.
No learned calls. Independent checks verified 36 allocations,
1152 splits, 5760 product comparisons and 737280 predictions.
