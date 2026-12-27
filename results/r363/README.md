# R363 · Frozen dispatch across all six execution orders

[Registration](../../research/R363.md) · [Raw measurements](tasks.jsonl.gz)
· [Host](meta.json) · [Contrasts](summary.json) · [Rule](../r362/rule.json)

Run `bash scripts/replay_r363.sh /tmp/new-r363` from a full checkout
with predecessor archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy,
SciPy and scikit-learn. Collection revision fbd7101. One pinned CPU,
2300 MHz snapshot, frequency uncontrolled, single BLAS/OpenMP thread.

Seeds 36301–3, each with 128 fresh synthetic minimal binary five-state
graphs. R352 H64 simulates 64 calibration flips per length per group
of 16 tasks, 1% errors through length six and 9% above. The 36 initial
responses determine a 1024-machine bank. A computes dense likelihood
votes, L defers zero-mass rows, D uses A when at least 707 machines
are within two initial errors of the minimum and L otherwise.
No new training. Each path asks 12 more questions and executes the
selected 11-byte table on 128 fresh length-70 strings.

Each JSON record stores one set of outputs. Collection asserts equality
across all six passes before writing. Each times entry records order,
shared prefix and retrieval, and per-arm ns for acquisition, selection
and execution in that order. Each arm runs twice at each position.
The analysis charges shared work to each arm, takes the median of six
full times per task, sums across tasks and adds setup, calibration
and applicable rule load once. Acquisition is also examined separately.
Mean totals are descriptive. Historical fitting and paired measurement
costs from R362 are separate. Timing excludes archive I/O, compilation,
validation, reference labels and process startup. No peak RAM, energy
or teacher comparison. The 24 cohorts are resampled within seed.
Results describe a single warm session with repeated identical tasks.

|Path|Acquisition s|Median-based total s|Mean-based total s|
|---|---:|---:|---:|
|A dense|0.508|2.608|2.751|
|L deferred|0.386|2.462|2.630|
|D frozen dispatch|0.369|2.447|2.617|

D chose dense on 76 of 384 tasks. All arms recovered 361 languages
and reached 99.325% sampled accuracy. The audit verified 2304 orders,
three scalar banks, 13824 adaptive decisions and 147456 stored labels.

L/D acquisition 1.045× (99% interval 0.986–1.103) and total
1.006× (0.989–1.023) are both UNCERTAIN. Total ratios by seed were
0.981, 1.032 and 1.005. Even reusing the rule, a reliable reduction
is unresolved. The 15.07 ms point saving excludes 178.54 ms prior
fit and 9.009 s historical pair collection. Keep L by default.

[Post hoc stage removal](budget.json) recomputes each L task median
after setting one stage to zero while preserving all other measured
durations. Free acquisition would give 1.251×, free bank retrieval
2.124×. These hypothetical ratios concern L only and do not measure
teacher speed or account for interactions. Stop tuning dispatch.
Next test a cheaper initial retrieval under fixed downstream L,
requiring coverage and exact recovery checks on independent graphs.
Project H1–H3 remain open.
