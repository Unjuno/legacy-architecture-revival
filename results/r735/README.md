# Precompute the search objective, deploy the same two-round executor

[R735 protocol](../../research/R735.md) · [profiles](report.json) · [R736 protocol](../../research/R736.md) · [transfer](../r736/report.json)

[R734](../r733/README.md) found that scoring complete batches lost to specialized greedy when charged for construction. For a given hidden key, any four probes have only 16 possible noiseless answer patterns. Precompute the joint likelihood summed over five training regimes for each first answer prefix, key, noiseless pattern and second answer pattern. Each candidate now indexes those rows before maximizing over keys and summing over answers. Shared denominators cancel. The cached and uncached integer kernels selected identical probes and tie masks at every budget. A separate implementation checked every candidate using four-bit signatures.

## R735 | Profiled construction

|Preparation charge and time limit|Uncached candidates per prefix|Cached candidates per prefix|Cached recovery gain vs greedy|
|---|---:|---:|---:|
|Full, historical 7.651 ms|16–32|236|1.34–1.63 pp|
|Full, current greedy|16|128–236|1.25–1.62 pp|
|1/100, historical|32|236–504|1.63–1.84 pp|
|1/100, current greedy|16|236|1.34–1.63 pp|

**PASS** for both registered cache scenarios across five seeds. Uncached failed both. The current greedy cap with full preparation ranged from 6.31 to 6.93 ms. At 236 candidates the median of per-seed median full times was 31.35 ms uncached versus 6.52 ms cached. This speed comparison concerns construction alone. Across all measured configurations the summed profiling time was 3.28 s. Time-only selection used medians, not a deadline guarantee. Sharing assumes 100 independent builds with unchanged preparation inputs. If the desired policy is unchanged, reuse the finished policy directly.

The additional mass and truth arrays occupy 493,410 numeric bytes during search. Temporary gathers and Python objects are extra. This is not peak RAM. The deployed table still needs only 580 packed bytes under the R731 convention, excluding the common bag catalog, decoder and executor. The R733 evaluation grid is reused. The profile report orders candidates as 1, 4, 8, 16, 32, 64, 128, 236, 504 with greedy prepended only in the quality vector. Each timing triple is minimum, median and maximum in ns.

## R736 | Fresh graph evidence

Freeze the five 236-tuple selections. Draw miss and alarm independently uniformly from zero to one half per episode. Each episode contains all 15 keys, shared draws across policies and new 32-marker graphs with 16 possible destination concepts. Both policies receive eight binary observations in two rounds. No learned model or search runs during acquisition.

|Outcome|Greedy|Terminal search|Gain and paired 97.5% interval|
|---|---:|---:|---:|
|Exact rule / 37500|17894|18512|1.65 pp [1.20, 2.07]|
|Exact evidence on nonempty targets / 29728|14218|14694|1.60 pp [1.12, 2.08]|
|Exact evidence on all graphs / 37500|18735|19326|descriptive|

**PASS** for both transfer endpoints. On nonempty targets 2362 failures became successes and 1886 successes became failures. Integrating all answer histories over the continuous error distribution gives expected recovery 47.80% versus 49.49%. The checker integrates each error monomial by expanding the correct-response factors and averaging each power over the half interval. Bootstrap resampling preserves whole episodes within each frozen policy. Report arrays use rule success, nonempty indicator, nonempty success and all-graph success.

Prefer cached terminal search when the four-probe grammar and noise prior are stable and search workspace is available. This is a non-generative improvement in a finite synthetic grammar. Absolute recovery remains below 50% on average. No new structural families, strong teacher, peak memory or deployment speed gate were tested. Next compare a learned proposal generator against this stronger random-search baseline with the same scorer, construction cost and held-out grammar.

## Replay

R735 generation d6f8d3cc and R736 generation 3dd89e63. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5 int64 and uint8, scikit-learn 1.8.0 imported through shared modules. Three rotated builds per budget per seed 73501–5. R736 uses archived R735 policies and seeds 73601–5. Raw trials store target, nonempty flag and per-policy leaf, selection and evidence match. Timing selections can differ across hosts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/735" "$D/736"
taskset -c 2 python scripts/r735.py "$D/735"
python scripts/check_r735.py "$D/735"
taskset -c 2 python scripts/r736.py "$D/736"
python scripts/check_r736.py "$D/736"
python scripts/check_r735.py results/r735
python scripts/check_r736.py results/r736
```
