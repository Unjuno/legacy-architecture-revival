# R365 · Sparse suffix execution after panel pruning

[Registration](../../research/R365.md) · [Raw logs](tasks.jsonl.gz)
· [Host](meta.json) · [Survival and timing](summary.json)

Run `bash scripts/replay_r365.sh /tmp/new-r365` with the full checkout,
prior archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy, SciPy and
scikit-learn. Collection 68fdd25. One pinned CPU, 2300 MHz snapshot,
frequency uncontrolled, single BLAS/OpenMP thread.

R364 P processes 32 transition graphs at a time. It skips the last
12 prefix answers only if every lane is excluded by the first 24.
S also handles one or two survivors individually. For these lanes
recover the fifth state's signed counts by conservation at 24,
then add the final 12 contributions using scalar R314 endpoint
lookups. The complete counts give the same minimum mismatch bound
and acceptance-mask scores as P. Keep the original lane order and
cutoff. Padding is excluded from the histogram. Counts include every
real lane before the bank fills. A passing graph need not admit a
valid mask. The number of suffix slots avoided is a logical work
count, not an instruction count or measured time saving.

Seeds 36501–3 each supply 128 fresh synthetic binary five-state
minimal machines. H64 calibrates with 64 trials per length per
16 tasks, simulated flips at 1% up to length six and 9% above.
After retrieval R361 L asks 12 unused questions then selects the
11-byte table for 128 length-70 strings. Each task runs PS and SP
in shuffled pair order. Collection asserts full ordered bank,
trace, winner and prediction equality and stores one copy. A fifth
untimed scan saves a histogram of surviving lanes per block.

Timings in ns include setup once, calibration per cohort, and means
of the two passes per task and arm, including common prefix, retrieval,
question acquisition, scoring and execution. Local distributions
exclude setup and calibration. Compilation, archive I/O, reference
labels, profiling and verification excluded. No peak memory, energy
or teacher comparison. One hardware session limits generalization.

|Path|Retrieval s|Charged s|Median retrieval ms|Maximum retrieval ms|
|---|---:|---:|---:|---:|
|P block only|1.073|2.342|2.552|9.152|
|S scalar sparse|1.098|2.385|2.528|79.198|

Only 40.74% of individual graphs passed, but 78.02% of blocks had
survivors. One or two survived on 10.16% of blocks, saving 12.44%
of P's suffix slots. S had a slightly lower median and a much larger
maximum. All observations were retained. P/S retrieval was 0.978×
(99% interval 0.885–1.058), charged 0.982× (0.920–1.034). Both FAIL
at 1.10× and 1.05×. Both intervals include parity. The measurements
cannot attribute a slowdown specifically to branching or scalar loads.

Both banks covered 374/384 languages and recovered 368. Sampled
accuracy was 99.552%. All outputs matched. Audit checked 1536
timing records, 4608 adaptive choices and 49152 labels. Independent
scalar enumeration checked the bank and block histogram on the first
task per seed. Retain P over S. Further single-lane tuning has limited
scope. Next evaluate the shared catalogue's memory and construction
burden relative to the 11-byte deployed artifact and neural controls.
H1–H3 remain open.
