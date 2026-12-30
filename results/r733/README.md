# The ranking reverses under a construction time cap

[R733 protocol](../../research/R733.md) · [scores](report.json) · [R734 protocol](../../research/R734.md) · [profile](../r734/report.json)

Keep the [R731](../r731/README.md) 4+4 interface. For each of the 16 initial answer histories, sample four-probe tuples with replacement. Evaluate each complete tuple by summing over the 16 possible continuations the largest joint mass of a key and that answer history, marginalizing over training noise regimes. Take the first maximizer. The greedy baseline extends the batch one probe at a time, evaluating 126 choices per step. Both use the same fixed compiler, marginal decoder and tie policy. Neither needs a model call during deployment.

## R733 | Equal candidate counts

|Construction per prefix|Mean exact recovery|Search and compilation ms|
|---|---:|---:|
|Greedy, 4 × 126|43.21%|38.39|
|First random tuple|38.67%|2.02|
|Best of 236|44.69%|32.73|
|Best of 504|44.97%|82.23|

Times exclude common preparation and are medians of the five per-seed medians. The table uses the general integer kernel for both search methods. Equal candidate count **PASS** with gains of 1.62–1.85 points across seeds. Matched continuation count **PASS** with gains of 1.41–1.61 points. Greedy scores 126 × (2 + 4 + 8 + 16) = 3780 continuations per prefix. The 236-tuple search scores 3776. These counts do not equalize memory traffic or wall time. The search changes both proposal strategy and objective, so causal attribution to lookahead alone is unwarranted.

## R734 | Optimized baseline

The specialized R729 implementation avoids expanding candidate likelihood tensors by grouping keys by binary outcome. Its tree exactly matched the general greedy implementation. Seven complete warm builds ranged from 6.93 to 10.16 ms with median 7.65 ms including common preparation. A separate profile on five new seeds tested 1, 4, 8, 16 and 32 tuples. Selecting the largest count within the median cap chose 16 in every run. Recovery fell by 0.11–1.16 points versus greedy (mean loss 0.54 points). **FAIL** for a one-point gain. Timing selection used medians and excluded profiling expense. This is not a guaranteed deadline.

The initial profile accidentally tested 2 instead of 32. The checker stopped on the missing 32 entry before quality selection. [Rejected data](../r734/invalid/profile.json) are excluded. The corrected profile reran the full registered schedule.

Prefer specialized greedy under this short construction budget. For reusable policies with a larger offline budget, 236 complete tuples recovered most of the measured 504-tuple gain. All arms use eight labels in two rounds and the same 580-byte packed payload convention, excluding the shared catalog and executor. No downstream timing, memory peak or teacher claim. Next test whether precomputed continuation likelihoods improve search under the same time cap.

## Replay

R733 generation 37ae97fd, R734 corrected generation 072033b5. CPU 2 on AMD EPYC 9V74, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5 int64, scikit-learn 1.8.0 imported by shared modules. Seeds 73301–5 and 73401–5. Each prefix has an independent NumPy stream shared across candidate budgets. Three rotated builds per search arm. Archived times are ns. R733 report axes are seed then greedy, 1, 236, 504. The independent checker scores every sampled tuple with four-bit incidence signatures, checks all leaf masks and enumerates recovery on the Cartesian product of 7, 17, 27, 37 and 47 percent miss and alarm rates, equally weighted. Expectations are exact conditional on the frozen policy and finite grid. R734 reuses that grid. No inference to arbitrary tasks or machines.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/733" "$D/734"
taskset -c 2 python scripts/r733.py "$D/733"
python scripts/check_r733.py "$D/733"
taskset -c 2 python scripts/r734.py "$D/734"
python scripts/check_r734.py "$D/734"
python scripts/check_r733.py results/r733
python scripts/check_r734.py results/r734
```
