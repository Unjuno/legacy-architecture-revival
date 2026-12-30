# R712 | Does learning pay after feature caching?

[Protocol](../../research/R712.md) · [Report](report.json) · [Cached baseline](../r710/README.md)

We replaced the population estimator or the entire ranking step while keeping the same cached counts, tie priority and R694 compiler. The assisted model predicts self probability, miss and alarm from means and standard deviations of within-type counts and best match totals. Direct decoding applies one shared binary classifier to each candidate and takes the highest logit. This is constrained selection among 15 known one-rule programs. No new syntax or executor is learned. Both neural methods compress the same observed panel and have additional synthetic supervision. All deployed rules use only the classical executor.

|Method|Exact key / 15000|Unseen firing / 15000|Mean µs per episode|
|---|---:|---:|---:|
|R711 average|7404|12019|318.29|
|Assisted|6960|11828|316.76|
|Direct|6975|11827|346.64|

**FAIL** for the registered direct-decoder advantage. Direct minus classical recovery was −2.86 points (97.5% paired interval −3.42 to −2.32). Time ratio 1.089 (1.062–1.120). Switching to direct fixed 526 keys and broke 955. On unseen firing it fixed 542 and broke 734. The compiler cannot recover the lost information. Firing is evaluated on one fresh bag per rule, so agreement can mask structural differences.

Mean synthetic preparation took 1.051 s per seed including inputs for both learners. Fits cost 0.025 s assisted and 3.843 s direct. Joint development pays 4.919 s once per fit pair, or about 32.8 ms per episode over 150 uses in addition to online work. Direct has no positive mean time saving to amortize. Neither learned path clears the accuracy tolerance by point estimate. No quality-matched break-even claim. Online time includes setup divided by 150, processing 32 calibration tasks, 20 queries, compilation and 20 executions. It excludes training, weight loading, simulation and independent checks. Report stage medians exclude setup. Numeric weights are saved per seed. No peak RAM or energy test.

A pre-fit sklearn argument error was fixed before evaluation (startup.txt). Four direct fits and one assisted fit reached the epoch cap (fit.log and raw epochs). This budget-limited H3 comparison favors classical integration on this synthetic grid. Known noise support, moment compression and optimization remain confounded. No general H2, teacher or unseen structural family result. Next isolate compression by replacing moments with the full calibration evidence while holding candidate features and training draws fixed.

## Replay

Generation c96d3b3f. AMD EPYC 9V74 CPU 2, uncontrolled clock, one thread, batch one episode, NumPy 2.3.5 binary64 with uint8 counts, scikit-learn 1.8.0, CPython 3.12.14. Three rotating timings per episode, summarized by median before averaging. Seeds 71201–5, training seed offset 100000 for panels. The checker regenerates targets and dense features, reuses the summary definition, replays saved weights, verifies classical decisions via beta integrals and checks all firings via explicit pairs. Model forward paths also checked against sklearn at fit time.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r712.py "$D"
python scripts/check_r712.py "$D"
python scripts/check_r712.py results/r712
```
