# R302 · Exact question cutoffs reduced scoring visits by 73.0%

**H02 PASS, H09 UNCERTAIN.** Across 384 archived tasks the native
cutoff P skipped 73.0% of the weighted row visits of native exhaustive
D. Mean construction fell 6.2%. The block P/D wall ratios and 99%
intervals were 0.932 [0.858,1.017], 0.899 [0.835,0.971] and 0.977
[0.913,1.046]. None established the required 5% saving.

|Scorer|Columns|Row visits|Mean post-scan ms|Mean build ms|
|---|---:|---:|---:|---:|
|N NumPy|1242241|109832807|2.336|5.121|
|D native dense|1137754|100519951|1.909|4.736|
|P native cutoff|534313|27099612|1.645|4.444|

Counts sum one trajectory per task. All 3456 acquisitions reproduced
the R301 T questions, noisy replies and 11-byte tables. Thus the
archived 318 exact languages and 97.73% word accuracy are unchanged.
N also scores unavailable columns. Use D for the backend-matched
comparison. P still builds the full prediction matrix and updates all
rows. Visits count weighted scoring terms only, not total instructions.
The mean post-scan saving was 0.264 ms. Initial acquisition and search
still took about 2.8 ms. The shared index setup took 1.058 s separately.

## Verification and interpretation

Run `bash scripts/replay_r302.sh /tmp/new302` in the R300 Linux
environment with R300 and R301 task logs present. [Protocol](../../research/R302.md)
and meta.json record the fixed design and environment. Single pinned
thread, uncontrolled clock, one acquisition at a time, uint8 votes,
int64 weights and int32 counters. Raw initial and elapsed times are ns.
Each work pair records columns and rows per column. Build summaries
give mean, minimum, median and maximum of three-rotation task means.

Within each count of weight-19 yes votes, possible weight-one
contributions lie in an integer interval. Clamping the floor of half
the total minus the heavy contribution to this interval gives a closest
integer. The minimum imbalance over these relaxed intervals is a lower
bound even when the votes are dependent. Returning the first attained
bound preserves tie order. Zero-weight candidates still receive loss
updates because they can reenter the active tiers. Independent exhaustive
checks verified 35880 native decisions and counters for two queries
and up to four candidates.

This replay measures construction. H1–3, deployment, peak and energy
were not evaluated. Next test scalability of the underlying catalogue
before further kernel tuning. Measure how much of the five-state result
depends on fitting the index in memory, and contrast with the learned
proposal route at a fixed construction memory budget.
