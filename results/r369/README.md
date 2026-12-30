# R369 · Query reliability and exact language recovery

[Registration](../../research/R369.md) · [Raw](tasks.jsonl.gz) · [Environment](meta.json) · [Decision data](summary.json) · [Post hoc errors](errors.json)

Run `bash scripts/replay_r369.sh /tmp/new-r369` from a full checkout
with [R368 prerequisites and cost boundaries](../r368/README.md).
Collection 8b7fd34, SciPy 1.17.0, pinned Xeon CPU, 2300 MHz snapshot,
uncontrolled clock, one BLAS/OpenMP thread. Three fresh seeds 36901–3,
128 minimal binary five-state targets each. Same 36 shared replies,
12 extra questions and 128 fresh length-70 words per target. H64
calibration shared per 16 targets. Reply errors coupled by position
at 1% through length six and 9% above. U and V remove reliability
only from fixed F and refreshed N neural question ranking. All seven
keep weighted R367 optimization and scalar 11-byte DFA execution.

|Policy|Exact /384|Word %|Long /4608|Reuse s|Full s|
|---|---:|---:|---:|---:|---:|
|A active catalogue|371|99.652|1789|12.265|12.265|
|P random|196|92.495|3483|8.758|8.758|
|H shortest|200|92.069|0|4.984|4.984|
|F fixed|232|94.259|5|7.290|15.211|
|N refreshed|237|94.436|15|7.268|15.189|
|U fixed unit|224|93.701|3263|9.771|17.692|
|V refreshed unit|232|94.216|3224|9.829|17.750|

Full column adds 7.921 s historical R339 preparation and fits to
each neural alternative. Both include acquisition, loading or bank
setup, calibration, weighting, solve and execution. Compilation,
audit, reference generation and process transport excluded. Worker
peaks 1736–1740 KiB exclude acquisition. No system RAM or energy claim.

Paired 99.2% intervals in percentage points, 10000 cohort resamples
within seeds. Long fraction rose U−F +70.70 [68.92,72.46] and V−N
+69.64 [68.14,71.09], both PASS at +25. Exact changes U−F −2.08
[−7.03,2.86] and V−N −1.30 [−6.51,4.17] both FAIL at +5.
Neither establishes harm. V−P exact +9.38 [3.39,15.36] UNCERTAIN
at +5. V−A word accuracy −5.44 [−6.89,−4.21] FAIL at −1.

V rescued 28 and lost 33 against N. Final reply flips rose 53 to
295, tied misses fell 78 to 71, and strict weighted losses rose
69 to 81. Solver time rose from 6.368 to 8.777 s. A had 187 flips
but only four tied and nine strict misses. Test A's word identity
at fixed lengths next. This intervention addresses local H06 only.
The audit checked 168 global optima, 2688 product comparisons and
344064 labels, trusting A's existing acquisition implementation.
