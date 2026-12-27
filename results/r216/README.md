# R216 · One distinguishing label replicated

**H06 PASS for R215's two-way tie intervention** under [registration 8bd3333](../../research/R216.md). Independent synthetic five-state streams, excluding historical topologies through R215. At 262 extra noisy answers the shortest separating word raised exact recovery by 5.09 percentage points over expected uniform selection. All three paired 95% lower limits exceeded the required 1 pp. No pilot tasks enter the estimates.

|Population|Tasks|No extra answer|Random draw|Expected random|Targeted|
|---|---:|---:|---:|---:|---:|
|All|1536|682|684|688.82|767|
|Two-way ties|262|94|96|100.82|179|
|Truth in pair|187|94|96|100.82|179|

The policy uses only the number of minimum-loss candidates after 40 answers. It retains structural consensus on the other 1274 tasks. A uniform word separated the two candidates with mean probability 9.60%. The targeted question corrected 89 baseline errors and introduced four. The last row is a diagnostic and cannot be selected in deployment. In 75 pairs neither candidate was correct. Eight of 187 eligible answers flipped. Even perfect extra labels would have given only 775 correct overall under this gate.

|Seed|Pairs|Targeted /512|Expected random /512|Targeted minus expected random, pp (95%)|
|---|---:|---:|---:|---:|
|21601|84|256|227.12|3.79 to 7.64|
|21602|95|257|228.85|3.61 to 7.55|
|21603|83|254|232.85|2.49 to 5.96|

See [R215](../r215/README.md) for product search and the uniform expectation conditional on observed flips. [Post hoc sensitivity](sensitivity.json) instead integrates over new independent final flips with probability p, holding the first 40 observations fixed. For eligible pairs the targeted success probability is 1−p. A random word uses that probability on separating words and otherwise retains the first candidate. Averaging this difference over all tasks gives 4.99 pp at p=0.05 and 1.13 pp at p=0.40. These are conditional calculations, not new noise trials.

Use the deterministic question when an additional label is available on these pairs. Next compare targeted allocation across larger tie sets under the same total response budget. No evidence here for teacher speed, generative assistance or H1–3.

## Verification and costs

Independent exhaustive shortlist and 511-word replay verified the original solver, initial answers, exclusions, pair decisions and all language outcomes. Four regression tests passed, including 496 mask pairs on chain machines. The generalized analysis reproduced R215 summary bytes. [Warm totals](summary.json) were 16.090 s baseline, 16.101 s random and 16.109 s targeted. Stage sums include shared scan, consensus and simulated answers. No external label latency. Setup and combined peak in [metadata](meta.json). One sequential pass, batch one, uncontrolled clock, Xeon Platinum 8573C, GCC 14.2, byte tables, integer votes, Python 3.12.14, NumPy 2.3.5. Three verification processes. From root with prior results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python scripts/test_r216.py
python "$d/r216.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r215_analysis.py "$p/run"
python scripts/r216_sensitivity.py "$p/run"
```
