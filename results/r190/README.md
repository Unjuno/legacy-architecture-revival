# R190 · Which tasks need another eight answers?

[Protocol](../../research/R190.md) at 6a0cd63. **H06 allocation contrast UNCERTAIN.** On 384 fresh synthetic five-state tasks, giving priority to narrow leads after ties recovered an expected 6.21 more languages than filling uniformly after ties (+1.62 percentage points). This falls short of the two-point target on average, with considerable variation across blocks.

|Seed|Ties|M minus T, pp|Paired 95% interval, pp|
|---|---:|---:|---:|
|19001|21|0.92|0.00 to 2.33|
|19002|16|3.02|0.97 to 5.52|
|19003|21|0.91|0.00 to 2.28|

The bootstrap recomputes the allocation on each of 10,000 task resamples per block. Expectations integrate uniform tie breaking at the cutoff. Realized counts use one shared random order per block. The intervals condition on the fixed catalogue and simulated noise protocol.

|Policy|Expected exact /384|Realized|Selection ms|Realized extension ms|
|---|---:|---:|---:|---:|
|Stop after 48|316|316|–|–|
|R random|328.50|327|0.09|16.70|
|T ties first|351.93|353|0.83|17.27|
|M smallest top-two gap|358.13|356|3.66|17.53|
|L competing likelihood mass|362|362|13.75|19.19|
|Extend all to 56|366|366|–|–|

Each budgeted policy spends 768 additional calls (32 bundles per 128 tasks), one quarter of extending all. L recovered 46 of the 50 observed recoveries. This secondary finding needs an independent test. At 48 answers, 46 of 58 ties, 21 of 77 one-error leads and one of 84 two-error leads were wrong. Extending all corrected 34, 15 and one respectively with zero reversals. All 165 wider leads were correct. Eight targets were already outside the frozen shortlist and unreachable by re-ranking. Neither the absence of reversals nor the performance of extending all is guaranteed elsewhere.

## Scope and costs

R189 sampling excludes its earlier splits plus R189 itself. The R152 panel and 16 random probes feed the R185 indexed scan, then R186 voting adds eight queries with independent 5% answer flips throughout. Only the 1,024 losses at 48 answers drive selection. For each competitor with integer excess error g from 0 through 12, L adds 19^(12−g) in int64, dropping larger gaps and excluding one leader. The dimensionless ratio 19 comes from 0.95/0.05. This score assumes the noise rate and ignores omitted languages. The output is an 11-byte DFA.

We simulated both potential outcomes for every task. Table times sum individual measurements across three blocks, excluding shared permutation and logging. Common scan plus first extension averaged 8.064 ms/task. Setup took 2.704 s plus index and panel preparation (see meta.json). Runner peak 283100 KiB includes shared setup. Single-thread CPU construction, batch one, allocation batches of 128, uncontrolled clocks, GCC 14.2, Python and NumPy versions in meta.json. No repeated latency benchmark, external oracle pricing, neural comparison or H2/H3 decision. Equal calls leave different compute costs.

## Reproduction from repository root (Linux)

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r190.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r190_analysis.py "$p/run" > "$p/run/audit.json"
```

An initial missing Path import stopped startup before task generation and was corrected. Independent three-worker replay verified shortlist digests, query traces, losses and language equivalence. Analysis checked priorities and selected IDs. Re-running R189 after extracting acquisition.py reproduced the tasks and non-timing run fields. Next compare L against M on unseen topologies and test sensitivity to misspecified noise.
