# R430 · Turnover reversal survives resident DP arrays

[Protocol](../../research/R430.md) f31e69d · Collection 1406503
· [All prefixes, writes and modeled totals](summary.json)

**Local H09 joint PASS** on the reused R429 workload. A retains all
exact lazy DP rows in memory. B retains only rows for early rates
1–3% and generates other schedules with CART. L and P use the same
respective rules with file snapshots. T always generates. B, P and
T still reload their tree each session. At zero turnover A saved
40.37–48.16% vs the cheaper of B and T. At 30% turnover B saved
12.86–15.55% vs A with mean relative excess below 0.10%. All three
paired blocks cleared both 5% margins. DP snapshot I/O is unnecessary
for this reversal. It does affect the intermediate ranking.

## Eight-session avoidable cost in ms

|Replaced|Seed|A exact RAM|B hybrid RAM|L exact file|P hybrid file|T|
|---:|---:|---:|---:|---:|---:|---:|
|0|42901|239.36|401.39|233.81|398.71|548.27|
|0|42902|216.88|417.80|204.48|417.66|560.91|
|0|42903|206.86|399.05|224.64|399.19|555.96|
|2000|42901|406.79|416.47|448.32|422.23|555.96|
|2000|42902|426.48|434.93|470.23|434.93|559.65|
|2000|42903|408.55|416.65|431.77|420.17|554.37|
|3000|42901|503.97|425.60|522.10|440.98|550.20|
|3000|42902|513.69|447.65|517.54|447.25|566.55|
|3000|42903|498.83|425.21|514.85|431.06|554.09|

At 2000 replacements A led B by 1.94–2.32%, while P beat L in
this collection. R429 had L ahead there. Avoid a precise crossover
claim. At 3000 replacements cumulative median write time was
12.59–13.16 ms for L and 1.95–2.29 ms for P. Keeping arrays also
changes reads, allocation and locality. The stable resident exact
arm was sometimes slower than the file arm. Timing differences
cannot be attributed to writes alone.

T always took least CPU time. R428 pricing adds 80 µs per expected
excess probe equivalent. Restoring common expected observations
reduces A's stable lead over B to 0.053–0.066% of scenario cost
and B's high-turnover lead over A to about 0.022–0.026%. External
latency is assumed. No H1/H2/H3 decision. Next test whether a
cheaper nonlearned schedule approximation can replace the tree
under the same routing and execution constraints.

## Reproduction and checks

Run `bash scripts/replay_r430.sh /tmp/new-r430` and
`python scripts/check_r430_history.py` with R429 dependencies
including scikit-learn 1.8.0. Historical checks initially raised
KeyError A on R428 because the new comparator leaked into the old
analysis branch. Fix 1a3e5a0 restored all three prior summaries.
R430 uses a separate branch and the collection was unaffected.

See [R429](../r429/README.md) for inputs and fields. Directories
[0](0/meta.json), [2000](2000/meta.json) and [3000](3000/meta.json)
hold raw runs, arrays and host records. X groups A/L traces and H
groups B/P. All arrays matched R429, with independent draw, stop
and miss checks. All 36000000 timed schedules matched references.
Five shuffled trajectory passes, median cumulative CPU wall time,
historical training plus current conversion and write where used,
setup, generation or lookup, fixed execution and snapshot writes.
Fresh arrays per trajectory. No forced sync or crash recovery.
Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2 -O3
-mavx2, scalar requests, double DP. Warm files. Fixed order 2000,
0, 3000. Excludes shared input preparation, auditing, process
startup, peak RSS and energy. Descriptive ranges only.
