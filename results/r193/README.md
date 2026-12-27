# R193 · More target coverage, no additional winners

[Protocol](../../research/R193.md) 54cced9. **H06 FAIL for full refresh at 48 observations.** Rebuilding the shortlist raised target coverage from 372 to 377 of 384. None of the five returning targets won. Exact recovery fell from 307 to 303. Changing only the tie rule on the frozen shortlist reproduced all four reversals. Holding that rule fixed, refresh changed zero correctness outcomes.

|Seed|Frozen stable|Frozen catalogue|Fresh catalogue|Fresh minus stable, paired 95% interval (pp)|
|---|---:|---:|---:|---:|
|19301|104|103|103|−2.34 to 0|
|19302|98|98|98|0 to 0|
|19303|105|102|102|−5.47 to 0|

Frozen stable preserves the 40-answer loss ordering within 48-answer ties. Catalogue order uses the lexicographic transition vector then accepting mask. Bootstrap intervals use 10000 draws per 128-task block. All upper bounds fall below +1 pp under the registered rule. The second block is degenerate. Rare improvements in other draws remain possible.

An exploratory exhaustive replay of the five returning targets gave these one-based refreshed ranks and excess errors over first place. To reproduce, call scripts/prefix_replay.py full_pool with the task trace concatenated with runs.jsonl field 48.trace, locate the gold transition vector and mask in columns 1 onward and compare column zero to row zero.

|Task|Rank|Excess errors|
|---|---:|---:|
|19301012|66|1|
|19301102|883|1|
|19302119|19|2|
|19303022|131|2|
|19303036|176|2|

## Why another scan rarely helps here

For each excluded language its 40-answer error count is at least the old 1024th loss. Appending eight answers adds a nonnegative integer. If the updated minimum inside the pool is strictly smaller than that cutoff, all global minimizers are inside. Catalogue tie breaking then gives the same winner as a fresh scan. This held on 379/384 tasks, checked against exhaustive replay. The guarantee concerns the winner alone. It does not preserve the entire shortlist or future question selection.

Common scan and active acquisition took 3.414 s total. Refresh added 5.170 s (median 12.94 ms, range 4.45–115.15 ms per task). Combining measured catalogue tie selection on certified cases and refresh elsewhere estimates 0.105 s extra, excluding dispatch and cutoff checks. This is a counterfactual estimate. The original stable rule remains preferable here.

## Reproduce on Linux from root

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r193.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r193.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r193_analysis.py "$p/run"
```

[R192](../r192/README.md) sampling with fresh topologies, independent 5% flips, 3,705,306 candidate languages. Identical observations per arm. The replay-only 49–56 answers never enter the comparison. Independent enumeration verified both shortlist digests and exact language equivalence. R192 rerun matched tasks and all non-timing run fields. Single CPU thread, batch one, GCC 14.2, uncontrolled clock, uint64 masks, uint8 table and loss, one timing per task. See meta.json for host, setup and peak RSS (283124 KiB). Costs exclude setup, initial data, replay, file handling and external oracle charges. No H2/H3 claim. Next test query selection among already admitted competitors against the incumbent top-16 vote, keeping the stable tie rule.
