# R215 · One label can resolve a symmetric pair

[Protocol 2095d9d](../../research/R215.md). H06 **UNCERTAIN**. A shortest distinguishing word gained 4.41 pp overall against the random expectation. The second block did not clear the 1 pp lower limit. No decision from pooling.

|Population|Tasks|No question|Random draw|Random expectation|Targeted|
|---|---:|---:|---:|---:|---:|
|All|384|174|178|176.05|193|
|Two minimum-loss candidates|64|28|32|30.05|47|
|Pair contains truth|50|28|32|30.05|47|

Both active policies used 64 additional noisy answers after the same 40 per task. Only tie size was visible when deciding to ask. The truth-containing subset is diagnostic. The 320 other tasks retained structural consensus. On pairs the targeted arm corrected 21 errors and broke two successes. Three of the 50 eligible answers flipped. Neither policy can recover a missing truth on the other 14 pairs.

|Seed|Pairs|Targeted /128|Expected random /128|Targeted minus expected random pp, 95%|
|---|---:|---:|---:|---:|
|21501|25|60|53.79|1.51 to 8.71|
|21502|18|69|65.43|−0.09 to 6.08|
|21503|21|64|56.83|1.40 to 10.24|

The R214 symmetric score cannot split a pair. Here breadth-first traversal of the product of two five-state DFAs finds the first disagreement. A uniform word through length eight separated the pair with mean probability 10.48%. Conditional on the shared flip, every separating word produces the same correctness when truth is in the pair. Every other word preserves the first candidate. This gives a mixture of targeted and baseline correctness weighted by the fraction of separating words. Independent enumeration verified that identity on all pairs, as well as the first separating word, both observed labels, pool digests, exclusions and language equivalence. Intervals resample tasks, including non-pairs. Sparse switches motivate a larger independent replication before adopting the policy.

## Accounting

[Stage sums](summary.json) were 3.813 s baseline, 3.815 s random draw and 3.815 s targeted. Warm times include the shared native scan, structural consensus and any simulated additional label and selection. The expectation is offline analysis. No external oracle latency, shared setup, logging or independent verification included. One pass, fixed order, single runner thread, batch one, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5, byte tables, integer votes. See [metadata](meta.json) for setup and combined peak. Three verifier processes. No learned model or H1–3 decision.

From root with historical results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r215.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r215_analysis.py "$p/run"
```
