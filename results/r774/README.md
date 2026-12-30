# R774–776 | What transfers from final-probe prediction?

**Keep the final decision in a classical intersection routine.** Learning a set of correct labels had an uncertain benefit. Reusing the exact routine inside search helped, but extending it to two slots by enumeration slowed construction. A precomputed two-slot index reversed that loss on the same tasks at a memory cost.

## R774 · Isolated supervision test

First replayed R773 with byte-identical diagnostics and individual outcomes. Here the rare-pair teacher supplies the first three choices. Each training and evaluation task admits a valid fourth choice. This oracle intervention does not measure complete panel recovery. We excluded all R769–773 vocabulary orbits, then collected 256 feasible training and 100 feasible test tasks per seed and size. Rejection counts were 185 at size eight and 7707 at ten. This conditions on feasibility and equalizes positive sample counts.

The R772 conditional feature map and unit ridge stay fixed. Single targets are one-hot. Uniform targets divide unit mass among all correct IDs. Binary targets assign each correct ID one. Unused probes only. A position-triple checker independently enumerated the entire completion set for all 2136 retained tasks. There was only one correct ID on 47/300 eight-key and 217/300 ten-key tests. On average there were 12.63 and 1.50 respectively.

Method | First successes, 8 / 10 | Mean delivered µs, 8 / 10
---|---:|---:
Single |69 / 52|45.99 / 60.04
Uniform |84 / 55|47.70 / 60.52
Binary |97 / 57|43.57 / 60.39
Random unused |32 / 3|18.88 / 21.75
Scan |300 / 300|198.60 / 379.51
Intersection |300 / 300|12.83 / 15.82

**UNCERTAIN** for the preregistered five-point gain. Uniform minus single was +3.0 percentage points (paired 95% interval −0.5 to +6.5). 69 failures became successes and 51 successes became failures. Binary is secondary. Delivered times include proposal, compilation, all-key replay and exact repair of mistakes. Prefix acquisition is excluded. Scan recompiles candidate panels, so this comparison measures that implementation. Intersection was faster even before charging training, leaving no observed training break-even.

For a feasible teacher prefix, each group of keys sharing a code contains at most two members. R774 allowed assumes that precondition and sorted keys. Each unresolved pair contributes a 126-bit set of probes giving opposite answers. Intersect these sets and remove prefix IDs. Every remaining ID is a correct label. The fixed decoder still comes from R769 compile_panel.

## R775 · Transfer without oracle prefixes

On 600 fresh tasks (300 per size), independent enumeration of unions of two-column cuts confirmed all three solvers agree on 299 feasible and 301 impossible tasks. No teacher prefix is supplied. Early rare-pair branches are shared. The last-slot implementation intersects the sets for all unresolved pairs. The two-slot variant first enumerates probes covering a rare unresolved pair then applies intersection to each residual.

Method | Mean build µs | Median µs | Ratio to original [paired 95% interval]
---|---:|---:|---:
Rare exact |109.57|60.26|1
Final slot |94.50|56.60|0.862 [0.840, 0.886]
Two enumerated |153.91|66.51|1.405 [1.351, 1.461]

**FAIL** for 20% savings. Final-slot savings were positive but smaller. Its 1.04 ms additional setup amortizes at about 70 tasks on this mix. Enumeration has no observed crossover. [Results](../r775/summary.json).

## R776 · Two-slot index, exploratory reuse

For each of 595 key pairs, store a bit for each of 7875 unordered pairs of different probes. Set the bit if either probe separates the keys. Intersect rows for unresolved keys and decode any surviving bit. An indispensable probe cannot have occurred in the prefix since then it would already have separated an unresolved pair. If one member is redundant, return only the useful one and let the existing solver pad with a distinct unused ID. The first version omitted this guard. It passed the sampled tasks and is archived in [initial](../r776/initial/summary.json). We added the guard to avoid a possible duplicate on other prefixes, tested it, and reran all arms.

In the guarded run mean µs were 102.25 original, 88.55 final slot, 142.78 enumerated two, 70.37 indexed two. **UNCERTAIN** for 20% over final slot, ratio 0.795 [0.774, 0.817]. The index cost 5.40 ms vs 0.86 ms final slot, giving an estimated crossover at 250 tasks versus final slot and 170 versus original. These are incremental projections from one setup and the observed workload. Shared support construction excluded. The two-slot object graph occupied 1113276 bytes by recursive Python object sizing. A separate traced rebuild peaked at 1203916 allocated bytes. Neither is process peak RAM. No power or downstream inference-speed claim. [Results](../r776/summary.json).

## Reproduction

See research/R774.md through R776.md. CPython 3.12.14, NumPy 2.3.5, float64 fits, Python integer masks, AMD EPYC 9V74, uncontrolled clock, CPU 2, single process, batch one. Medians of three randomized repetitions per task in R774 and five in R775–776. Stratified paired bootstrap within six size/seed blocks, 10000 draws, seed equal to study number. Intervals reflect task variation conditional on fits and host. They do not capture new grammars. See [R774 summary](summary.json) for ranges. Six size_seed.json files contain task IDs, teacher and valid IDs, predictions, repaired choices and ns vectors (proposal, verification, repair). Block metadata records setup, sampling, teacher, training-label and fit times separately. R775 and R776 runs.jsonl preserve panels and timing data, with arm numbers in table order from zero. R776 reads the archived R775 task list. Run from root without Python optimization.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D"/{a,b,c}
taskset -c 2 python scripts/r774.py "$D/a"
python scripts/check_r774.py "$D/a" "$D/a/summary.json"
taskset -c 2 python scripts/r775.py "$D/b/runs.jsonl"
python scripts/check_r775.py "$D/b/runs.jsonl" "$D/b/summary.json"
taskset -c 2 python scripts/r776.py "$D/c"
python scripts/check_r776.py "$D/c"
python scripts/test_r776.py
```

Next test the indexed two-slot method on fresh tasks at varying feasible fractions, with a memory-matched alternative and setup charged to short deployments. The isolated learner intervention gives no evidence for whole-system H2 or H3.
