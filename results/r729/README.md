# When should the next collision probe depend on the answer?

[R729 protocol](../../research/R729.md) · [trial report](report.json) · [compiled trees](policies.json) · [R730 protocol](../../research/R730.md) · [finite grid](../r730/report.json)

All arms start with [R728](../r727/README.md)'s four designed probes. Spend four additional labels repeating them, choosing a fixed sequence greedily or branching on observed answers. The last two policies evaluate the same 126 bags per history. For each proposed bag sum the largest joint mass over keys for each of its two possible answers, after marginalizing over the five R709 error regimes. Fixed selection sums this objective across histories before maximizing. Adaptive selection maximizes separately. This is one-step optimization, without an optimality claim. Neither policy receives the true error rates.

|Eight-label policy|Exact key / 37500|Exact on nonempty / 29722|All exact / 37500|Enumerated key accuracy|
|---|---:|---:|---:|---:|
|Repeat|16525|13331|17384|43.82%|
|Fixed greedy|18286|14549|19113|48.53%|
|Adaptive greedy|19183|15187|19923|50.75%|

**R729 UNCERTAIN** at the two-point threshold. Adaptive corrected 4155 keys and broke 3258 versus fixed, gaining 2.392 points (paired 95% interval 1.955–2.827). Nonempty exact evidence gained 638 cases on the same graphs. Enumeration of all 256 answer histories, 15 keys and uniform tie breaking gives a 2.220-point expected improvement on this particular five-rate distribution. The registered decision uses the sampled interval. No change to that rule.

Construction took 3.78 ms for shared firing data and 1.92, 15.10 and 4.92 ms for the three trees in one run. No repeated timing inference. The adaptive tree used 9, 16, 15 and 22 distinct actions at the four additional depths. Each full tree needs 255 one-byte bag indices and 256 two-byte tie masks (767 packed bytes excluding common catalog, decoder and priority). Archived JSON is uncompressed. A fixed sequence can instead store eight indices and the masks. Adaptive queries require feedback whereas fixed probes can be batched. No external model calls. Label latency, maintenance, peak memory and deployment timing were not measured.

## R730 | Finite regime analysis

**PASS** for the post hoc contrast. Among 81 equally enumerated error pairs the adaptive policy beat fixed in 57. When miss and alarm differed by at most five points (25 cells), adaptive lost 0.289 points on average. With at least 25 points of asymmetry (20 cells), it gained 2.972 points. The contrast was 3.261 points. These are conditional exact expectations for the frozen policies. They do not establish a causal effect of asymmetry independent of mean noise. Next compare mirrored rates at fixed mean noise and account for extra feedback rounds before selecting a policy.

The independent calculation groups paths by true negatives, false alarms, misses and true positives. Each correct key contributes inverse tie size times its path probability divided by 15. Integer arithmetic with common denominators reproduced every R729 rate-specific expectation. Grid rows give miss and alarm in percent, then repeat, fixed and adaptive recovery probabilities and adaptive minus fixed as fractions of one.

## Reproduction

Generation 4df20a15 and d9d397e8. AMD EPYC 9V74 CPU 2, uncontrolled clock, one thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 imported by existing modules. Integer likelihood numerators, binary64 random draws. Seeds 72901–5 regenerate common noise, priority, shapes and endpoints. Each trial stores target, nonempty flag and per-arm leaf, selection and exact evidence. Checker reconstructs probe choices and graph agreement by direct pair sets. Report details contain distinct probes per depth and expected success in R721 SHIFT order. R730 reads committed R729 policies and report.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r729.py "$D"
python scripts/check_r729.py "$D"
python scripts/check_r729.py results/r729
python scripts/r730.py results/r730
```
