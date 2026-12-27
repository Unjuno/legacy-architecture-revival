# R219 · Exactly one balanced partition creates an adaptive advantage in capacity

[Protocol b23c62d](../../research/R219.md). Structural claim **PASS** by exhaustive enumeration and the argument below. Exact recovery **H06 UNCERTAIN**. Only 58 of 768 new synthetic five-state tasks had four tied minima after 40 noisy observations. Adaptive selection gained one correct answer over the jointly optimized fixed pair, with no reversals. This gain occurred in the predicted structural class.

## Two binary questions on four distinct candidates

Assume the available words separate every pair of tables. Capacity is the number of different noiseless answer sequences realized by the four tables. Ignore constant questions and identify complementary cuts. There are four singleton cuts and three distinct balanced (2+2) cuts.

* Two fixed questions identify all four exactly when both are balanced and their partitions differ. Four different two-bit codes require this, and two distinct balanced cuts intersect in four singleton cells.
* An adaptive tree needs a balanced root to reach four leaves. One balanced cut suffices because each remaining pair admits some separator.
* If either optimum falls short of four it reaches three. Start with any nonconstant cut and split two objects on its larger side using a second word.

Thus the capacity gap is exactly one when there is exactly one balanced partition and zero otherwise. For equal masses the R218 adaptive rule realizes the optimum: when there is no balanced cut the singleton branch is already resolved and the triple can be split. This result concerns noiseless codes, not expected accuracy under label noise.

|Distinct balanced cuts|Separating systems|Fixed / adaptive capacity|Observed tasks|Truth in tie|Joint / adaptive exact|
|---|---:|---:|---:|---:|---:|
|0|5|3 / 3|2|2|2 / 2|
|1|27|3 / 4|11|9|8 / 9|
|2|48|4 / 4|30|22|17 / 17|
|3|16|4 / 4|15|9|9 / 9|

[Enumeration](cuts.json) screened all 128 subsets and retained 96 separating systems. These are combinatorial counts, not sampling probabilities. The remaining 710 tasks were screened out by tie size alone. The four-way experiment has 116 extra answers per policy. Structural consensus without queries recovered 10, R218 fixed 35, joint fixed 36, adaptive 37. Integrating over the two independent 5% flips conditional on the first 40 observations gives 36.24, 37.34 and 37.95 expected recoveries for the three active arms respectively.

|Seed|Tasks|Joint|Adaptive|Paired 95% difference pp|
|---|---:|---:|---:|---:|
|21901|19|9|10|0 to 15.79|
|21902|20|11|11|0 to 0|
|21903|19|16|16|0 to 0|

Only one switch limits bootstrap resolution. Next test a compiled lookup from a seven-bit cut mask to a fixed pair or adaptive tree. Compare it with online joint search and a learned structure proposer, including word encoding cost. No deployment speed or H1–3 finding.

## Costs and verification

Scanning all 768 tasks cost 9.613 s. Warm totals on the 58 selected tasks including their scans were 0.883 s joint, 0.741 s fixed and 0.741 s adaptive. Python scalar joint encoding and vectorized R218 controls differ, so timings cannot isolate architecture. No external label latency. [Stage summaries](summary.json) exclude shared setup and independent audit. See [metadata](meta.json) for process peak. Single runner thread, batch one, uncontrolled clock, Xeon Platinum 8573C, GCC 14.2, byte tables, integer votes, Python 3.12.14 and NumPy 2.3.5.

Three verifier processes independently checked shortlist digests, all 130305 increasing word pairs per selected task, label noise, exact language equivalence and all four possible flip patterns. Summary replay matched byte for byte. From root with historical results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r219.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r219_cuts.py "$p/run"
python scripts/r219_analysis.py "$p/run"
```
