# R788–790 | One incorrect threshold answer

**With one possible post-sensor bit flip, exactly 31 adaptive queries or 45 fixed queries are necessary and sufficient.** This is a worst-case result on the unrestricted 15-rule support grammar of [R786](../r784/README.md), with one threshold-five bit per query. The adaptive acquisition and compilation stage was 29.2% faster in R789. A full graph workload speedup was not established.

## R788 | Proof and replay

A legal query places five distinct marker IDs at one concept, with repetitions of the five shapes allowed. It returns one if at least five distinct unordered marker pairs emitted a proposal. An adversary can invert at most e answers in the episode, e a nonnegative integer. The remaining sensor computation is correct. Empty support is a legal target. A singleton target gives a positive bit only if at least five of the ten marker pairs have its shape pair. Every bag is positive for **at most one** singleton. The [incidence census](summary.json) and checker verify this across all 126 bags.

* Fixed queries. The empty and each singleton answer string must differ at least 2e+1 times. Otherwise splitting the differing positions between the two targets gives a common transcript within both error budgets. Each query can contribute to just one of the 15 distances. Therefore at least 15(2e+1) queries are necessary. Repeat each R786 code probe 2e+1 times and take the majority.
* Adaptive lower bound. Follow negative answers for 15(e+1)−1 steps. A policy stopping earlier can be padded. Some singleton would have replied positively at most e times, so both it and the empty support are possible. Now continue for e steps with that singleton's truthful answers. The singleton needs no more inversions, and the empty support can spend up to e on the continuation. Both still explain the same transcript. Thus at least 15(e+1)+e steps are necessary.
* Adaptive upper bound. First ask each coordinate e+1 times. Resolve each unsettled coordinate until one answer reaches e+1 votes. It must be truthful. Each additional query can be charged to a false vote for that coordinate since its final length is e+1 plus its false count. The total number of extra queries is at most e. For e=1 use two simultaneous copies and one follow-up on a disagreement. This requires two rounds in the worst case.

[R788 implementation](../../scripts/r788.py) uses R786 counts checked against the actual executor. Every one of 32768 masks was replayed with a clean transcript and each padded flip position. The one-pass control failed all 491520 single flips. Triplication recovered 1507328/1507328 cases and adaptive recovered 1048576/1048576. The latter includes 32768 flips after clean stopping. These denominators differ and are not comparative estimates of noise probability. Four additional masks passed every two-flip placement in 47 slots. Gzipped JSONL files hold mask, failed-case bitset and depths (clean first, then zero-based flip slots). No statistical intervals apply to the census. The proof does not cover persistent physical sensor faults, unknown labels, variable thresholds or a restricted prior that excludes the empty support.

## R789 | Full local observation cost

[Raw](../r789/runs.jsonl) · [summary](../r789/summary.json). R594 early propagation is fixed. Inputs are prepared synthetic graph data. Include graph setup, marker probe construction, local stock teacher calls, counting distinct emitting pairs, binary inversion, support decoding, program compilation, edits, propagation, proposals and projection to unlabeled signature sets. All arms matched stock projected sets on 384 batches over 24 tapes. Only projected support is being validated, not label semantics. R787 was audited before beginning.

Arm | Calls | Build ms | Total ms, 16 batches
---|---:|---:|---:
Fixed triplication |45|0.323|21.160
Adaptive threshold |31|0.229|21.188
Isolated two-marker adaptive |31|0.163|20.866
Clean threshold |15|0.138|16.840
Full labeled demonstration |1|0.052|20.880
Supplied support |0|0.022|17.949

Robust arms share a seed-selected flip in the first 30 replies. The last four rows are descriptive controls with different access or error assumptions. If isolated probes or labeled demonstrations are available, do not assume restricted threshold queries are economical. Acquisition ratio 0.708 [0.657,0.763], **PASS** for 20% savings. Full path 1.001 [0.697,1.515], **UNCERTAIN** for 2%. Large readings included 85 ms in projection and 118 ms in propagation. These were retained. Local sequential calls impose no network barrier. One extra round costing more than the observed mean build saving of roughly 94 µs would erase that stage's gain under an additive latency model.

## R790 | Workload length

[Fresh measurements](../r790/runs.jsonl) · [analysis](../r790/summary.json). New tapes, cyclic collection disabled inside the timed calls. Reference counting remains active. This is a separate runtime condition, not evidence about the cause of earlier outliers.

Batches | Fixed ms | Adaptive ms | Ratio [97.5% interval] | Decision
---|---:|---:|---|---
1 |1.590|1.472|0.926 [0.818,1.014]|UNCERTAIN
16 |15.648|15.345|0.981 [0.941,1.019]|UNCERTAIN

Replacing only the build phase in fixed-arm timings with adaptive build medians gives projected ratios 0.926 and 0.994 respectively. This holds downstream work fixed by construction. It is not an independent end-to-end measurement. The single acquisition is spread across all batches. Next test whether a cheaper sensor can count distinct pairs without materializing teacher output, checking the cost of any additional teacher-side access separately.

## Reproduce

Protocols research/R788.md through R790.md. CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0 via existing imports. CPU 2, AMD EPYC 9V74, uncontrolled frequency, single process, integer sensor and float64 intervals. R789 seeds 78901–78912, three interleaved runs. R790 seeds 79001–79016, five runs. Each seed has both copies and dense fixtures. Ratios of means of tape medians, paired bootstrap across seeds keeping fixtures together, 10000 draws, seeds 789 and 790. R594 phases in ns are elapsed, setup, edits, propagation, proposal and propagation thread CPU. Overall total also includes projection. No power, peak RAM, learned teacher or general H2 comparison.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D"/r{788..790}
python scripts/check_r787.py results
for n in 788 789 790; do taskset -c 2 python scripts/r$n.py "$D/r$n"; done
python scripts/check_r789.py "$D"
python scripts/check_r790.py "$D/r790"
```
