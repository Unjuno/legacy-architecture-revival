# Learned probe proposals face a strong untrained control

[R737 protocol](../../research/R737.md) · [quality and timing](report.json) · [R738 protocol](../../research/R738.md) · [cost audit](../r738/report.json)

Keep the [R735](../r735/README.md) terminal scorer, budgets and two-round executor fixed. Replace only the sampler of four-probe continuations. Uniform samples from all 126 bags. Balance weights bags by p(1−p), where p is the posterior mass of keys that fire on the bag. The fitted categorical model groups probes by the number of firing keys and the decile of p. It normalizes the smoothed selected/offered count ratios over the catalog. Each tuple draws four bags independently with replacement.

Per seed we trained on 128 nonidentifying first batches, keeping the best of 64 continuations per answer prefix (131072 evaluations). All first batches equivalent to the identifying evaluation design under renaming are excluded by the injectivity test. This split does not hold out the pair grammar. The learner sees extra offline synthetic search results. At one tuple the sampler directly supplies the second batch, with no selection. The first batch, terminal decoder and compiler remain hand-specified. All arms deploy the same fixed classical acquisition mechanism without generator calls.

## R737 | Equal candidates

Mean exact recovery across five search seeds and 25 equally weighted error pairs. Parentheses give median of per-seed median build times in milliseconds, excluding fitting.

|Candidates per prefix|Uniform|Balance|Learned|
|---|---:|---:|---:|
|1|40.31% (3.78)|42.49% (3.60)|43.78% (3.66)|
|16|44.98% (3.99)|46.28% (4.08)|46.59% (4.32)|
|236|47.04% (6.67)|47.41% (7.79)|47.55% (7.80)|

**UNCERTAIN** at 16. Learned gained 1.61 points over uniform but only 0.31 over balance. Gains against balance ranged from −0.15 to +0.76 points. Two of five fits met both half-point thresholds. The largest observed advantage over balance was at one candidate on average. This exploratory result needs confirmation. Independent replay verified training counts, candidate selection and tie masks before enumerating answer paths.

## R738 | Offline-inclusive budget

**FAIL** at 1000 builds. Average training cost was 183.29 ms. Under the historical 7.651 ms cap per build, uniform afforded 236 candidates in every run. With training spread over 1000 builds, learned afforded 236 once and 16 four times. Its best gain over the stronger affordable control was 0.425 points. At 100 builds it afforded only 16 and lost in every run. At one build training alone exceeded the budget. The comparator envelope uses evaluated quality as a diagnostic, not a deployable selector.

For this measured menu and time cap prefer uniform proposals with cached terminal selection. With only one proposal and no training budget, balance improved on uniform. The three-point menu skips intermediate budgets. Timing drift may change which count fits. Reuse models distinct search requests under a fixed grammar. Repeated execution of the same compiled policy needs no reconstruction. No new evidence for teacher parity, memory, or deployment latency. Next test whether conditioning later probes on earlier ones reduces redundant combinations at equal full cost.

## Replay

R737 generation 88f19600, R738 analysis 49dad853. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5 binary64 probabilities and integer likelihoods, scikit-learn 1.8.0 imported through prior modules. Seeds 73701–5, training offset 100000. Three rotations. Raw timing columns in ns cover setup, proposals, selection and compilation. Training counts and first batches regenerate the weights. Report grid order is miss then alarm in {6,16,26,36,46} percent. R738 reads the committed R737 report, uses uniform, balance, learned order and denotes infeasibility by zero candidates.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r737.py "$D"
python scripts/check_r737.py "$D"
python scripts/check_r737.py results/r737
python scripts/r738.py results/r738
```
