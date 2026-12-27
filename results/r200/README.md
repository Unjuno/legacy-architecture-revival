# R200 · Route by the first candidate's weight

[Protocol](../../research/R200.md) 04e32fc. Three fresh blocks of 256 five-state binary languages. The [R198](../r198/README.md) acquisition and compilation pipeline observes 40 initial and eight adaptive answers with independent 5% flips. D selects the minimum-error table. C copies D when the leader controls the vote, otherwise minimizes disagreement with the teacher on 256 unlabeled probes. The same 306-byte teacher bank feeds T (single-symbol word stopping), t (two-symbol word stopping) and A (adaptive). A reads the precomputed strict majority flag on every request and dispatches to T if set and t otherwise. No test labels inform dispatch.

## Replay from repository root

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -DR199 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so" --r200
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python scripts/check_r188.py "$p/run"
python scripts/check_r200_dispatch.py "$p/bench.so"
python scripts/r188_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r196_cost.py "$p/run"
```

Linux x86 with POPCNT, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Resident uint8 tables and int64 votes. One CPU thread for timings, five rotated groups of 16 calls per arm per task. Each call includes ctypes, 64 length-70 ASCII words, expansion where needed and 64 labels. Median VmHWM across three fresh processes per arm per block loading 256 models. Fixed padding inflates bank payload. Construction peak 285580 KiB. Cost projections in cost.json add mean construction to repeated mean execution, excluding shared catalogue setup (3.096 s), synthetic data preparation (160 ms total), file handling and auditing. No energy measurement. H1 and H3 not evaluated.

## Dispatch UNCERTAIN, H2 FAIL

|Arm|Accuracy on 49152 words|Mean µs / 64|Bytes|Median peak KiB|Construction ms|
|---|---:|---:|---:|---:|---:|
|D direct|98.157%|11.03|11|624|9.542|
|T scalar teacher|98.519%|17.51|306|696|10.768|
|t paired teacher|98.519%|14.84|306|696|10.768|
|A adaptive teacher|98.519%|13.43|306|696|10.768|
|C compiled|98.435%|11.31|11|624|11.516|

Dispatch cleared the 5% saving gate over T in every block and over t only in block two. C achieved 1.19× the throughput of A with 0.083 pp loss. Every block failed twofold speed at the favorable endpoint. Quality, accuracy retention, peak and payload passed throughout. Only block two established teacher gain over D. Observed mean costs project C recovering the additional 0.748 ms versus A after about 354 batches, conditional on accepting the quality loss. This is not a qualified adoption threshold. D and C run identical code and have small timing differences.

|Seed|A/T|A/t|C/A|
|---|---|---|---|
|20001|0.805 [0.697,0.948]|0.996 [0.851,1.169]|0.772 [0.625,0.957]|
|20002|0.718 [0.598,0.859]|0.800 [0.686,0.938]|0.931 [0.754,1.150]|
|20003|0.778 [0.642,0.949]|0.930 [0.776,1.117]|0.833 [0.666,1.034]|

Paired task bootstrap, 10000 draws per block. Central 97.5% intervals for dispatch and 98.75% for transfer. Independent replay reproduced all 245760 labels from exhaustive shortlist verification and complete votes. The dispatch test passed 378 constructed cases including both tie directions and uneven weights. R188, R196, R197 and R198 analyses reproduced archived audits byte for byte.

## Exploratory workload sensitivity

Just 101/768 tasks lacked a strict majority. On these, A took 28.379 µs and C 11.109 µs. A accuracy was 93.781%, below the 95% gate. Majority tasks took 11.162 and 11.341 µs respectively at identical 99.236% accuracy.

Let p be the dimensionless fraction of non-majority requests from zero to one, with fixed batch size, conditional means and hardware. Linear mixing gives A time 11.162 + 17.217p and C time 11.341 − 0.232p in µs per batch. Requiring A time at least twice C time gives p at least about 0.652. A accuracy in percent is 99.236 − 5.455p, so reaching 95% requires p at most about 0.777. This narrow intersection of point estimates is a hypothesis for a different workload. It excludes the observed fraction 0.132. No interval or deployment claim follows from this post hoc calculation. Do not filter the primary population to manufacture a pass.

## Cross-cycle diagnostic

Run `python scripts/r200_synthesis.py` from root to reproduce synthesis.json. Across R196, R197, R198 and R200, 2688 disjoint transition topologies received 48 observations each. R199 reused R198 and is excluded. D and C were identical on all 2323 majority tasks. On the other 365, C changed 240 tables. C gained 486 correct test words over D across 172032 inputs, but repaired 43 complete languages and broke 44. Exact recovery was 2235 versus 2236. This is descriptive aggregation across sequential research cycles. Timings are not pooled.

Prefer D for exact recovery or low reuse. Retire this fixed 48-answer setup as a route to population-wide twofold transfer unless new evidence alters the workload or executor. Next prioritize a structural comparison that learns from ambiguity while preserving direct D, with whole-language correctness as an explicit objective instead of sampled probe agreement.
