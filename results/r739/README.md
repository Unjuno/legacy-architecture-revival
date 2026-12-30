# Does avoiding redundant probes pay?

[R739 protocol](../../research/R739.md) · [crossed results](report.json) · [R740 protocol](../../research/R740.md) · [replacement results](../r740/report.json)

Keep the [R737](../r737/README.md) first batch, trained categorical maps, analytic selection and two-round decoder. For each subsequent probe in a proposed tuple, multiply its sampling weight by the smaller of the number of agreeing and disagreeing key responses with each earlier probe. This changes proposal construction only. It consumes no additional answers. One tuple means no candidate selection.

## R739 | Broad diversity penalties

Mean exact rule recovery in percent over five proposal streams and the new 25-cell grid. Parentheses give median across seeds of median build time in ms, excluding training.

|Proposal|1 tuple|16 tuples|236 tuples|
|---|---:|---:|---:|
|Balance|46.56 (4.19)|50.85 (4.69)|52.11 (8.59)|
|Balance with diversity|46.77 (4.25)|50.83 (5.39)|52.11 (20.00)|
|Learned|47.89 (3.99)|51.40 (4.41)|52.31 (7.88)|
|Learned with diversity|47.93 (4.21)|51.47 (5.86)|52.30 (20.13)|

Both one-tuple diversity tests **FAIL**. Gains averaged 0.21 and 0.04 percentage points versus the required one point. The count of equal or complementary response pairs fell from 6 and 10 respectively to zero among 480 within-tuple comparisons per method. The learned versus balance contrast with diversity was **UNCERTAIN**. Three of five fits reached the half-point threshold.

Under 7.651 ms, a single build including training excluded both learned arms. Across 1000 builds the independent learned arm afforded 16 candidates for all seeds, the sequential learned arm only one candidate in one seed and 16 elsewhere. Balance afforded 16 in both variants. These are menu-based estimates with only three candidate budgets. Report menu order is balance, learned, balance with diversity, learned with diversity. Zero denotes infeasibility. Keep independent sampling for this workload.

## R740 | Intervene only on identical signatures

Use 200 fresh streams per arm, with one second-batch tuple per first-answer prefix. When a probe repeats an earlier response signature, redraw from the original weights excluding used signatures. In a control, redraw the same positions with the same random numbers but no exclusion. This targets repeated signatures directly. No new labels or higher candidate budget.

|Proposal|Original|Restricted redraw|Unrestricted redraw|Restricted gain, paired 97.5% interval in points|
|---|---:|---:|---:|---:|
|Balance|46.501%|46.566%|46.572%|0.065 [0.042, 0.090]|
|Learned|48.024%|48.147%|48.138%|0.124 [0.095, 0.154]|

Both **FAIL** the 0.25-point target. Only 226 and 315 of 3200 prefix tuples respectively changed (236 and 331 positions). Restricting the replacement had little observed advantage over an unrestricted redraw. This does not establish statistical equivalence, nor does it rule out deliberately repeating informative probes. Next test whether scoring a small pool of whole tuples is preferable to spending the same time reweighting individual probes. No teacher, downstream latency, or real language task evaluated here.

## Reproduction and checks

Generation snapshots 5b0ba394 and f5fcca91. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5 binary64 sampling and integer likelihoods, scikit-learn 1.8.0 imported through prior scripts. Both consume frozen R737 training records. R739 seeds 73901–5. Miss and alarm independently range over 4, 14, 24, 34, 44 percent, with all 256 histories and uniform key and tie priors. Three rotated builds per budget, times in ns for preparation, proposal, selection and compilation. Checker rebuilds training counts, proposals and all terminal masks.

R740 seeds 74001–74200, 40 per fit. Stored totals divide by 15 times 25 times 100 to the eighth power times the least common multiple of 1 through 15. The checker independently reconstructs all eight-bit signatures and likelihoods. An initial bootstrap aggregation failed before producing a report because draw batches retained an extra axis. Concatenating the batches fixed the error. Full replay passed. Intervals capture proposal variation conditional on five fixed fits and the finite grid.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/739" "$D/740"
taskset -c 2 python scripts/r739.py "$D/739"
python scripts/check_r739.py "$D/739"
taskset -c 2 python scripts/r740.py "$D/740"
python scripts/check_r740.py "$D/740"
python scripts/check_r739.py results/r739
python scripts/check_r740.py results/r740
```
