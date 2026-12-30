# R772–773 | Does conditioning fix redundant panels?

**Retain rare-pair search.** Sequential generation by itself recovered 5 of 291 feasible tasks. A classical capacity check raised that to 114. Using the same check with a greedy separation score recovered 250 without backtracking. Search remains necessary for full coverage in this comparison.

## Task and controls

[R771](../r769/README.md) was replayed first. Its rare/original time ratio was 0.322 [0.281, 0.384] with matching coverage ([replay](r771_replay.json)). R772 keeps four simultaneous probes for either eight or ten possible R743 triples. All allowed keys must produce distinct four-bit strings. Training and evaluation exclude earlier R769–771 tasks and permutations of labels. Three blocks per size contain 512 training and 100 evaluation tasks each. No validation tuning. Each test task has its own distinct label-permutation orbit. This is synthetic vocabulary transfer within a single grammar.

The rare-pair solver supplies ordered training panels. A marginal ridge model predicts panel membership. The sequential model uses one unit-penalty ridge fit per position, trained on correct earlier choices. Its features are the allowed keys, pairs of keys, previous probe set and unresolved pairs. Inference takes the highest-scoring unused probe at each slot with no lookahead. Joint here means an autoregressive factorization, not simultaneous decoding. Only four IDs are generated. R769 compile_panel computes the answer table. Given the observed bits, the deployed decoder is a table lookup with no learned model. The construction algorithm invokes no external service.

## R772 | Fresh comparison

Each count is a first success before exact fallback. Time is mean µs per task including fallback, compilation and execution checks, from per-task medians. The natural sample contains 256 feasible eight-key tasks and 35 feasible ten-key tasks. The independent union-of-pairs feasibility test matched all 600 decisions. Final recovery after fallback is identical for every method.

Method | 8 keys, first | 8 keys, µs | 10 keys, first | 10 keys, µs
---|---:|---:|---:|---:
Rare exact |256|80.93|35|135.91
Rare first branch |209|88.54|14|164.64
Full greedy |226|98.60|15|197.39
Marginal shortlist + greedy |112|110.32|6|193.38
Marginal direct |4|109.01|0|176.41
Sequential direct |5|204.54|0|328.74

* Recovery **FAIL**. Equal-weight mean of size-specific feasible success differences (sequential minus marginal) was +0.20 percentage points, paired 95% interval [−0.60, 1.14], below the five-point target. At eight keys three changed to success and two to failure. All ten-key direct attempts failed.
* Construction cost **FAIL**. Sequential with fallback took 2.46 times the rare-only mean [2.34, 2.59]. Reweighting feasible and infeasible tasks equally within each size gives 294.14 vs 156.39 µs at eight and 303.38 vs 111.66 µs at ten. No observed break-even against rare search even before training. These are build costs, not deployed inference speeds.
* Offline. Marginal and sequential weights occupy 636048 and 5451264 bytes. Mean data creation, teacher labeling including validation, marginal fit and sequential fit in ms were respectively 47.84, 49.92, 27.85, 126.08 at eight keys and 55.17, 87.77, 1.46, 11.09 at ten. Per sequential model this totals about 224 or 154 ms, or 2.24 or 1.54 ms per build if shared across 100 tasks. Shared pair setup and rare indexing took 8.81 and 5.45 ms respectively. Imports excluded. Only 194/1536 ten-key training tasks had a panel vs 1327/1536 eight-key tasks. Size and positive supervision are confounded.

## R773 | Exploratory diagnosis on the same feasible families

A cell is a set of keys with identical answers so far. With d remaining binary questions, any cell larger than 2^d makes exact recovery impossible. The filter also requires progress unless the panel already separates every key. It abstains when no allowed choice remains. This is a necessary check, not a full feasibility oracle. Greedy gain counts newly separated pairs. All filtered variants emit at most one panel. No runtime comparison was made for these diagnostic variants.

Method | Success, 8 | Success, 10
---|---:|---:
Sequential |5|0
Sequential + filter |107|7
Marginal + filter |118|5
Greedy gain + filter |236|14
Teacher first three, sequential last |60|4

Filter effect on sequential **PASS** for recovery only, +29.92 points [22.85, 37.66] weighted equally across sizes. Pooled counts and equal-size rates use different denominators. In the unfiltered sequence the first irreversible choice occurred at slots 1–4 in 75,71,72,33 cases at eight keys and 19,13,3,0 cases at ten. For this diagnosis only, the verifier enumerates all remaining column unions. Supplying the first three teacher probes leaves a guaranteed valid completion, yet the learned final choice still fails on 227/291 tasks. Correcting early choices alone is insufficient. This comparison does not establish that every learned joint model has the same limitation.

## Reproduction and records

See [R772 protocol](../../research/R772.md), [R773 protocol](../../research/R773.md), [R772 summary](summary.json), [R773 summary](../r773/summary.json) and [prefix outcomes](../r773/runs.jsonl). R773 error index 0 means success, 1–4 the first prefix with no completion. Training files contain task IDs, teacher IDs or null, four offline phase times in ns and weight sizes. Test files include first proposals, final panels, tables and three timing vectors in ns (proposal, first validation, fallback including validation). Files named train and test use size and seed 7721–7723. Sampling RNG seeds are 10000 times size plus block seed.

CPython 3.12.14, NumPy 2.3.5, AMD EPYC 9V74, uncontrolled clock, CPU 2, batch one, single thread, float64 fits and integer masks. Bootstrap 10000 task resamples within size and block conditional on the fitted models. No model-seed population, energy or peak RAM inference. Run from repository root with assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r771.py "$D/replay"
python scripts/check_r771.py "$D/replay" "$D/base.json"
taskset -c 2 python scripts/r772.py "$D"
python scripts/check_r772.py "$D" "$D/summary.json"
taskset -c 2 python scripts/r773.py "$D" "$D/errors" "$D/diagnosis.json"
cmp "$D/diagnosis.json" results/r773/summary.json
```

Next vary the teacher target. Train on sets of all valid final probes rather than a single arbitrarily selected completion. Compare against exact last-slot filtering with equal supervision counts across sizes.
