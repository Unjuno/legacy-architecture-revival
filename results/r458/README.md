# R458 · Leaf selection saves probes but loses after construction

[Protocol](../../research/R458.md) 9cfa3db · [Collection](meta.json)
8c774ac · [Analysis](summary.json) 0693718 · [Timing log](runs.jsonl)
· [Post hoc profile](profile.jsonl) 74f323c

**Local H1 transfer PASS for both measures. H09 full cost FAIL for
both. Selector speed FAIL.** Each unit pairs one new regional fit
with 80000 mixed requests. Positive savings favor U. Intervals
are paired 99% percentile bootstrap intervals across 24 units.

|Contrast per unit|Mean|Interval|Positive units|
|---|---:|---:|---:|
|Expected equivalents saved|182.79|166.46 to 200.46|24|
|Observed equivalents saved|209.08|135.28 to 278.24|22|
|Expected full savings, ms|−26.00|−30.67 to −21.89|0|
|Observed full savings, ms|−24.95|−29.65 to −20.07|0|
|Reference minus twice new selection, ms|−36.91|−42.37 to −32.78|0|

At an assumed 40 µs per equivalent the observed work reduction
is worth 8.36 ms on average. Median selection time across unit
medians was 30.37 ms for the new version vs 27.15 ms for R457.
Both share Python candidate assembly and tree formatting. In a
separate one-pass diagnostic the native scoring call including
packing and process overhead took median 6.24 ms. Near ties sent
median 189 of 870 evaluation rows back to Python, taking 6.05 ms
and median 18% of selection time. Eliminating fallback alone would
leave substantial overhead. Next implement a single native pass
over training leaves and emit only U. Verify selection equality
before repeating the charged test. Keep A for the tested lifetime.

## Reproduction

Run `bash scripts/replay_r458.sh /tmp/new-r458` with R457 dependencies.
Linux Xeon 8573C core 0, 2300 MHz uncontrolled snapshot, GCC 14.2
-O3 -mavx2, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0.
Double rates and byte schedules, scalar execution, 250-row transport.
PCG64 training draws 45801–24 use R455 B, CART state 45550.
R440 input seed is draw plus 50. Regional early rate <=3% routes
to A rounded or U best expected training candidate including A.
Other requests use the shared R443 packed grid and bypass logic.

All 32 archived R457 trees matched across A/T/U. Verify all three
selector repetitions against the reference per new fit. Distinct
candidates within 1e-10 of either minimum trigger R431 rescoring
of the whole leaf. Audit every regional expected value against R431,
native routing against Python and all terminal certificates. All
1920000 paired decisions matched. Unaffected policies, traces and
expected work agree. No deployment model size change.

Each NPZ stores training rows z, labels y, traces, expected values
and output digests. Log columns are seed, repeat, arm, shared grid,
drawing and labeling, fit and text packing, reference selection,
new selection, conversion, tree bytes, R444 fields and digest.
Times in ns. Shared creation measured once and assigned to both.
Charge only U for new selection including subprocess. Include
conversion, restore, processing and release. Exclude reference
audit, deployment launch, shared test inputs and pipe transport.
No physical external wait, energy or peak RAM claim. Profile fields
are seed, total ns, native rows and ns, fallback rows and ns.
Three shuffled paired timings per fit. Resample independent units
20000 times with PCG64 45899 using median paired timing contrasts.
Family target 95% over five tests. No inference about other prices,
reuse lengths, general H2/H3 or native architecture limits.
