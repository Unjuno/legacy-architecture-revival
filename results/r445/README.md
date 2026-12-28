# R445 · Release changes the reported peak

[Protocol](../../research/R445.md) 0bd3e70 · [Measurements](samples.jsonl)
ac89068 · [Summary](summary.json) · [Paired projections](pairs.json)
· [Repeat](repeat/summary.json)

## Memory

**Sampled maximum PASS, continuous peak UNCERTAIN.** All three fits
gave median maximum RSS 2096 KiB for packed DP P vs 2152 KiB for
CART T. Before release, none of 5796 simultaneous stopped-worker
observations had VmHWM below smaps_rollup RSS. Across all 18 workers
VmHWM fell between the last live checkpoint and the checkpoint after
release. For example, seed 44401 repeat 0 T shows the two readings
in [the raw log](samples.jsonl) at steps 321 and 322. R444 read
rollup before release and VmHWM afterwards. This ordering reproduces
the inconsistency. The kernel mechanism remains unidentified.
A second execution reproduced all drops and a median advantage of
56–60 KiB. Neither run rules out peaks between checkpoints.

Run `bash scripts/replay_r445.sh /tmp/new-r445` on Linux from root
with R444 dependencies. The optional R445_SAMPLE compile flag
enables SIGSTOP. The parent reads procfs before restore (0), after
restore (1), after each block (2–321) and after release (322).
Rows give seed, repeat, arm, step, VmHWM, VmRSS, rollup RSS, private
dirty and anonymous KiB. Every schedule and trace matched R444.
Same-host native binary layout required. See [host](meta.json).
One Xeon 8573C core, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double, scalar requests, file transport in groups of 250.
No instrumented time enters the following estimates.

## H09 local robustness under reuse

At 80 µs per expected probe equivalent, P costs less for 8 of 10
timings per fit after one stream (**FAIL** for every-timing
robustness), and 10 of 10 after four (**PASS**). The first cheaper
whole stream is the first for 24 pairs and second for six. After
four streams the projected saving is just 244–431 ms or
0.0410–0.0725% including common work. No price was measured.
The repeated analysis returned byte-identical pairs.

|Lifetime|Range of parity prices in µs per equivalent|
|---|---:|
|80000 requests|56.41–105.23|
|320000 requests|37.06–55.68|
|Long-run limit|30.15–44.42|

Let k be a positive integer count of identical 80000-request
streams. F is P minus T creation and restore time in ns, including
R419 historical training for T. L is P minus T online time in ns
per stream including release. S is T minus P expected probe
equivalents per stream from R444 gaps. All three are positive in
every pair. At nonnegative price q in ns per equivalent, subtracting
the two full costs cancels common work and gives F + k(L − qS)
in ns. Hence parity q = (F/k + L)/S. At or below L/S no reuse
recovers F. The script checks this difference against full totals
and both sides of the integer crossing at 80000 ns. Repeating the
small release charge per stream is a conservative accounting
convention for each arm, not a measured retained session.

Three frozen synthetic streams with ten timing pairs each.
No new demand draws, independent training repeats, revision costs,
power data, quality threshold or global H1–3 test. Next directly
time retained execution across four fresh streams per fit to test
the constant-rate projection, including one final release.
