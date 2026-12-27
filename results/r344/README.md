# R344 · Majority shortcuts limit transfer savings

**H2 FAIL for this classical voting teacher. H1 and H3 NOT_RUN.**
[Protocol](../../research/R344.md) · [Raw models and outputs](inputs.jsonl) ·
[Host](meta.json) · [Intervals](summary.json) · [Costs](cost.json) ·
[Post hoc sensitivity](sensitivity.json)

Replay with `bash scripts/replay_r344.sh /tmp/new-r344` on little-endian
AVX2/POPCNT Linux with GCC/G++, Python, NumPy, SciPy, scikit-learn and
R343 archives. Collection revision 5b32656. First 256 synthetic tasks
per R343 block. D's 36+12 noisy answers, candidate bank and original
outputs were reproduced. New 64-word tests per task, keys 44401–3
times 1000 plus index. No new target families. No neural training.

Route | Word % | Build ms | µs/64 | Payload bytes | Median peak KiB by block
---|---:|---:|---:|---:|---:
First minimum d | 98.676 | 4.238 | 3.851 | 11 | 640 / 640 / 636
Grouped vote j | 98.796 | 6.365 | 3.919 | 35.73 mean | 652 / 648 / 648
Compiled c | 98.741 | 6.856 | 3.396 | 11 | 638 / 640 / 638

Stable top 16 by total errors, weight ratio 19 per error. Teacher
ties use the first prediction. A strict majority of weight on the
leader guarantees identical predictions on every word. This happened
in 710/768 tasks. Otherwise c selects one candidate minimizing expected
disagreement on 256 independent probes. No teacher calls at deployment.

Across 49152 new words the teacher corrected 182 direct errors and
introduced 123. Each block's gain interval spans zero. Compilation
retained 161 corrections, lost 65 teacher-correct labels and fixed
38 teacher errors. All blocks cleared teacher quality, one-point
transfer, model size and peak checks. All excluded twofold speedup.
Pooled speed was 1.154× (runs 1.088× and 1.226×). Even zero student
time on all 58 voting tasks gives just 1.237× holding other measured
times fixed. On those 58 alone speed was 3.397× but teacher accuracy
was only 91.95%, below the registered overall floor. This subgroup
cannot establish a successful high-quality transfer.

## End-to-end costs and sensitivity

Pinned Xeon core, unmanaged clock, GCC -O3, native integer paths,
two processes with four rotated sets of 16 calls per task and route.
Grouped beat scalar voting in all blocks. Peaks use six fresh processes
per route per block. Build includes acquisition, setup shared over 768,
and applicable rescoring, packing and compilation. Teacher also pays
the shared preparation overhead including table validation. Timing
excludes fixtures, logging, imports, compilation of C code and audit.
Raw ns. No energy or real service measurement.

Projected ms per task from measured means, including construction:

64-word batches | d | j | c
---|---:|---:|---:
100 | 4.62 | 6.76 | 7.20
10000 | 42.75 | 45.56 | 40.82
1000000 | 3855.06 | 3925.53 | 3403.23

Both d and c call single238 and have identical bytes on 729 tasks.
Do not infer an architectural advantage from their timing difference.
Charging both the same mean kernel time leaves c 2.618 ms costlier
at every reuse count. Post hoc R251 product-state counting over all
binary length-70 inputs gave d 98.6813% and c 98.7057%, improving 25
tasks and hurting 14. Whole-language matches fell from 680 to 678.
These metrics answer different questions.

Prefer d if quality suffices. Next test a teacher that can improve
coverage outside the fixed bank, with equal observations and an
independent lightweight baseline. Increasing voting work on already
settled cases would inflate the apparent speedup.

Verification included 5616 vote and 26 rejection cases, scalar
rescoring of all retained tables, reconstruction from serialized
weights, native output checks and the pre-existing R264 rotation audit.
