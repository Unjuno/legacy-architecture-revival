# R276 · Faster acquisition survives both orders

**Output preservation PASS, 20% build saving PASS.** Mean construction
fell from 10.339 to 7.843 ms per task, a 24.14% saving (paired 97.5%
interval 22.72–25.61%). Acquisition accounts for 2.487 of the 2.495 ms
difference. Across 6,144 builds every within-task question trace,
ranking, bank and output agreed. No fallback occurred. All scalar
replays, 30 paired boundaries, constant-vote tie and three rejection
checks passed. Both summaries and transfer rows reproduced byte for byte.

|Native / reference|Ratio|
|---|---:|
|Reference first|0.735|
|Native first|0.782|
|Seed 27601|0.742|
|Seed 27602|0.763|
|Seed 27603|0.773|

The order gap persists on identical tasks. Its cause remains unresolved.
Keep the native tail for repeated builds. With full initialization
charged to one build the estimates are 977.55 and 975.37 ms respectively.
This implementation result gives no evidence of faster serving.

## Exploratory transfer

122 tasks triggered extra questions and 28 still needed voting. On those
28, compilation improved length-70 accuracy from 91.731% to 93.924%.
Across all tasks it moved from 99.544% to 99.584%, improving 11 tasks,
hurting one and leaving 1,524 unchanged. Exact recoveries rose from
1,451 to 1,455. Effects are concentrated where the majority rule cannot
already select a single table. Next compare learned selection and
one-shot generation against that inexpensive first minimum on shared
evidence, accounting for the cost of obtaining the shortlist.

## Scope and reproduction

[Protocol 3d7bf4e](../../research/R276.md) · [raw](runs.jsonl) ·
[host](meta.json) · [timings](summary.json) · [transfer](transfer.jsonl)
· [transfer summary](transfer.json). Runner eb9cb2a.

```bash
out=/tmp/new-r276
bash scripts/replay_r276.sh "$out"
python scripts/r276_transfer.py "$out" > "$out/transfer.json"
```

Use a fresh directory with assertions enabled. R273 exclusions plus R273
itself, 512 canonical targets per seed, 5% synthetic answer noise.
Each row stores shared evidence after equality checks and four arrays
of nanoseconds in execution order. Stages are acquisition, optional
additional questions and rescoring, compilation and validation.
A uses Python scoring, B the R275 exact native tail. Only the shared
library and index load are amortized across 1,536 builds, with the
additional native library charged to B. Source compilation, patch
installation, target sampling, logging and independent checks excluded.
One pinned CPU, batch one, uncontrolled clock, GCC -O3 AVX2 POPCNT,
integer scores. Paired bootstrap over tasks within seeds, 20,000
draws, conditional on this host session. No energy, per-arm peak
memory or serving benchmark. H1/H2/H3 NOT_RUN.

The independent checker regenerates targets, replays noisy answers,
recomputes losses for the final 16 candidates and any extra probes,
then reconstructs banks and compiled tables. It does not independently
search the original catalogue. The exploratory transfer calculation
counts matching words by propagation through a 25-state product
for all binary strings of length 70. A change in agreement at this
length is distinct from a change in exact structure. The first minimum
is a classical selector, not a learned generator.
