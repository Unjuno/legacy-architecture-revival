# R307 · From noisy observations to executed five-state systems

[Protocol](../../research/R307.md) · [Summary](summary.json) · [Host](meta.txt)

```sh
bash scripts/replay_r307.sh /tmp/fresh-r307
```

Requires archived results/r181 and results/r300. Synthetic replay,
three separate blocks of 128 tasks. JSONL per block and arm, times
in ns, setup repeated as metadata, active within construct, peak
running process RSS in KiB including Python, common imports and
reference data. Batch one, one CPU pinned, clock uncontrolled.
C++17 GCC -O3 AVX2 POPCNT, NumPy/SciPy, float32 MLP, integer DFA,
scalar Python execution. One process per block and arm, fixed
orders in replay script. Setup includes library or weight load,
catalogue or prior construction as applicable. Total per task
includes 1/128 setup, regeneration of 40 observations, construction
with eight additional local oracle answers, validation and 128
length-70 word predictions. Excludes external latency, logging,
test creation, scoring, process startup and imports. No generator
calls after construction. Each deployed table occupies 11 payload
bytes exclusive of shared runtime.

P uses R306 depth four. R uses the full R225 index. L uses the
R181 MLP to guide R294 search. E substitutes empirical training
frequencies. These use the same 19:1 acquisition rule, with
different proposed candidate sets. D takes eight random additional
observations and emits a single greedy grammar-constrained table
without search. D changes both acquisition and input density.
Charged totals add historical R181 data creation for E/L/D and
fit time for L/D once per 128 tasks. These estimates combine two
runs and exclude artifact serialization. No monetary or power data.

## H09 UNCERTAIN

|Arm|Word %|Equivalent /384|Total ms|Charged ms|Max KiB|
|---|---:|---:|---:|---:|---:|
|P|97.73|318|55.76|55.76|139400|
|R|97.73|318|13.10|13.10|214520|
|E|92.24|215|13.84|33.02|130684|
|L|94.28|243|14.04|75.82|128564|
|D|64.36|0|1.24|63.02|123384|

L/P time intervals all fell below 0.29. Accuracy differences in
percentage points had 99% intervals [-7.46,-2.29], [-5.58,-0.96]
and [-4.48,-0.89]. Only the first excludes the -1 point boundary
adversely. Pooled L improved 23 tasks over P, tied 271 and worsened
90. The MLP added 2.04 points over prior search in aggregate.
D had 33 constant masks. The remaining failures cannot be explained
by constant masks alone. No causal attribution to directness from D.

P and R reproduced every R300 direct selection. P saved 75120 KiB
in maximum process RSS against R but spent 54.57 ms in construction
versus 6.43 ms for R. Active querying took 2.92 and 2.75 ms within
these times. At this reuse level prefer R when memory permits.
R and L timing differences are descriptive with one setup per fit.
Independent checks covered 1920 products, 15360 replies and 245760
predictions. Intervals condition on measured setups, fits and host.
H1–3 NOT_RUN. Next feed identical acquisition transcripts to direct
and search decoders to separate input quality from structural error.
