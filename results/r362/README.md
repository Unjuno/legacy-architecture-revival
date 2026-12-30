# R362 · Can prefix losses route likelihood voting?

[Registration](../../research/R362.md) · [Frozen split](rule.json)
· [Measurements](tasks.jsonl.gz) · [Environment](meta.json)
· [Charged and reuse costs](summary.json)

Run `bash scripts/replay_r362.sh /tmp/new-r362` from a full checkout
with predecessor archives, Linux AVX2/POPCNT, G++, Python, NumPy,
SciPy and scikit-learn. Collection revision ca077f6. A name collision
at 538f1c1 stopped before fitting. No evaluation data were collected
in that attempt. One pinned CPU, 2300 MHz snapshot, uncontrolled
frequency, one BLAS/OpenMP thread.

R361 A computes dense likelihood votes and L defers zero-mass rows.
D learns one decision from the 768 archived R361 acquisition timing
pairs. For each task clip dense minus deferred acquisition time to
±500000 ns, then minimize summed incremental time over 5120 cutoffs
and always-L. Fitting favored dense when at least 707 of 1024 prefix
losses were within two mismatches of the minimum. Since the bank
is already sorted, compare entries 707 and 1 (one-based) before any
adaptive reply. No teacher, later questions or realized density enter
this decision. The training objective predicted a clipped saving of
15.100 ms over the training set. Fitting took 178.538 ms.

Fresh synthetic five-state minimal binary machines, seeds 36201–3
with 256 graphs each. R352 H64 calibration per 16 tasks, 64 simulated
flips per length. Noise 1% through length six, 9% above. R360 likelihood
voting uses 36 prefix replies and 12 unused adaptive queries, then
R348 selects one 11-byte table for 128 fresh length-70 test strings.
All three paths share initial replies and retrieval. Arm order is
shuffled per graph. Dispatch time is inside D acquisition.

Totals in ns include setup once, calibration per group, common prefix,
retrieval, acquisition, selection and execution. D adds one fit on
archived data. Reuse excludes fitting. The separate historical charge
counts R361 setup, calibration, shared retrieval and both measured A/L
paths, excluding the unrelated C control. Excludes compiler, process
startup, archive I/O, validation and reference labels. No energy,
peak RAM or teacher measurements. Intervals are conditional on one
frozen fit and one session. They do not cover machine variation.

|Path|Acquisition s|Total s|
|---|---:|---:|
|A dense|1.232|6.750|
|L deferred|0.948|6.415|
|D dispatched with fit|0.872|6.542|
|D reuse|0.872|6.363|

All traces, winners and predictions matched. All paths recovered
730/768 languages and reached 99.410% sampled accuracy. Independent
histogram aggregation reproduced the rule. Verification passed three
scalar banks, 48 calibrations, 27648 adaptive decisions, 2304 products
and 294912 labels.

L/D acquisition was 1.088× (99% interval 1.0001–1.1875), UNCERTAIN
at 1.02×. Including fit, L/D total was 0.981× (0.968–0.994), FAIL
at 1.005×. D chose A on 143 tasks averaging 846 positive-mass rows,
L on 625 averaging 243. Summing fixed-arm acquisition times on those
subsets predicts only 20.7 ms saved before routing overhead, versus
76.5 ms observed. Timing variation can account for part of the gap.

Exploratory reuse saved 51.82 ms per 768 (99% paired interval
−30.06 to +137.97 ms). If that point saving scales linearly, ceiling
of upfront ns times 768 divided by 51816598 ns gives 2647 tasks
to repay fitting or 136172 including 9.009 s of historical paired
measurements. The interval permits no payback. Keep L by default.
Next repeat interleaved measurements of the frozen rule on fresh
tasks to separate route effects from timing noise. H1–H3 remain open.
