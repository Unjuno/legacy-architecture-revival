# Preserving coarse marker structure

[R717 protocol](../../research/R717.md) · [report](report.json) · [R718 protocol](../../research/R718.md) · [exact witness](../r718/report.json)

R717 adds 40 bins indexed by distinct marker count (1–5), number of marker types appearing at least twice (0–3) and noisy binary label to the nine R715 bins. Some bins are unreachable. The new bins pool across tasks. We replayed the R715 training draws with the same ridge penalty and targets. Evaluation used fresh panels from the same five corruption settings. Only calibration changes. Analytic query scoring and compiled execution remain fixed.

|Calibration|Correct rule / 15000|Correct unseen firing / 15000|Mean µs per episode|
|---|---:|---:|---:|
|Full integration|7490|11990|302.90|
|R715 counts|6965|11721|184.69|
|Counts plus structure|7284|11896|229.91|

Primary PASS. The augmentation gained 2.13 points (paired 95% interval 1.75–2.49), correcting 534 keys and breaking 215. It fixed 396 firing decisions and broke 221. The secondary engineering gate failed. Relative to integration, mean time fell 24.1% but recovery lost 1.37 points, beyond the one-point tolerance. Mean preparation and fitting took 1.943 s and 6.56 ms. At 150 uses this adds about 13 ms per episode. No quality-matched break-even claim. Prefer integration for the stated tolerance. No teacher or peak RAM comparison.

## R718 | Exact arithmetic versus runtime ties

All eight bags have three distinct markers. Each calibration task has three positives and five negatives. Thus both feature vectors are identical across the two panels even though their label assignments differ. With the same query, exact R709 prediction selects pair (1,2) in one case and (3,4) in the other. Any deterministic decoder seeing only these summaries and that query must miss at least one exact choice.

We used exact integers throughout the search instead of the planned floating prefilter. Each likelihood has common denominator 20 to the eighth power. Let A and B be the means of the five self and ten distinct likelihoods, scaled by the same factor. For 32 identical tasks the integrated mass at latent self count i is proportional to A^i B^(32−i), for integer i from 0 through 32. The binomial coefficient cancels with the uniform-prior beta integral. The next self probability is (i+1)/34. Dividing by the number of keys in each type gives relative per-key factors 2(i+1) and 33−i. Summing over counts and regimes permits exact comparison. Archived margins divided by total score are dimensionless probability differences.

**Mathematical PASS only.** The first winning margin was about 1.13e−19. R715 log rounding to ten decimals ties keys 6 and 13 there. The second panel has a unique rounded winner of 13. Thus the exact witness does not force distinct deployed decisions under every tie priority. Post hoc searches requiring both normalized margins >=1e−4 and then >=1e−9 found no qualifying pair in this restricted family ([replay](../r718/replay.json), [sensitivity](../r718/sensitivity.json)). Practical significance remains UNCERTAIN. No attribution of the observed R717 deficit to this rare case. Next retain within-task pair co-occurrence and test the cost of that richer encoding.

## Reproduction

Generation 49e2bd39, AMD EPYC 9V74 CPU 2, uncontrolled clock, one thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, uint8 counts and binary64. Training seeds 171501–171505, evaluation 71701–71705. Timings cover 32 calibration tasks and 20 queries through compilation and one unseen execution each. Median of three rotations plus setup per 150 episodes, excluding simulation, startup, training and audit. The checker uses pair sets for multiplicities and firing, dense query likelihoods and independent beta integration. Archived R715 weights required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r717.py "$D"
python scripts/check_r717.py "$D"
python scripts/check_r715.py results/r715
python scripts/check_r717.py results/r717
python scripts/r718.py results/r718
```
