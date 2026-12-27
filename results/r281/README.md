# R281 · Isolating the 44-answer exit

**UNCERTAIN.** Keep the certified first-minimum path. The early exit
saved 2.128 questions [2.015, 2.242], passing the two-question gate.
Build savings of 8.60% [6.47%, 10.78%] straddled 10%. Accuracy fell
0.0565 pp [−0.1041, −0.0196]. The interval supports a decline but
does not resolve the 0.1 pp tolerance. H1–3 NOT_RUN.

|Policy|Mean questions|Uniform length-70 accuracy|Mean build ms|Median ms|
|---|---:|---:|---:|---:|
|Certified reference|50.646|99.5354%|7.857|6.240|
|Gap ≥2 at 44 only|48.518|99.4788%|7.182|5.544|

The apparent advantage in the selected R280 stratum did not recur.
Of 3072 fresh tasks, 1239 exited. Accuracy fell on 15, rose on zero
and stayed equal on 3057. The registered policy includes tasks
that would have exited at 40 in R280. Time ratios by seed were
0.917, 0.899 and 0.927. Reference-first pairs yielded 0.873 versus
0.956 in reverse. Different tasks and host drift confound order.

## Conditional limit

All 15 losses occurred among the 741 exits with margin exactly two.
The margin is the smaller of runner-up and initial pool boundary
loss, minus leader loss. Tightening to any integer threshold ≥3
retains at most 498 exits and saves at most 2330/3072 = 0.7585
answers per task here. At this single checkpoint decisions are nested
and every skipped suffix has nonnegative length, so summing the
observed suffix lengths gives this bound without simulating new
answers. This [post hoc accounting](gap.json) applies only to these
tasks and the same continuation. No speed or population bound follows.
Stop tuning this threshold. Prioritize a matched lightweight recurrence
comparison extending R234 to the stronger certified acquisition route.

## Reproduction

Run `bash scripts/replay_r281.sh /tmp/new-r281` with assertions enabled.
[Protocol 0e21c0b](../../research/R281.md) · [raw](runs.jsonl) ·
[summary](summary.json) · [host](meta.json). Runner 91d1472.
The first wrapper invoked the R280 checker without --r281 and failed
the first seed check after measurement. The corrected invocation uses
the registered R281 seed range, exclusions and checkpoint on unchanged
raw records. R280 and R281 summaries reproduced byte for byte.

Seeds 28101–3 × 1024 canonical targets, 5% noisy answers. Exact
product counts, 20000 stratified paired draws seed 281, central
98.33% intervals. Arm 0 uses R263 stopping. Arm 2 adds one earlier
check. Both include acquisition, serialization, validation and setup
divided over 3072 tasks. One pair per task alternating order, batch
one, pinned CPU, uncontrolled clock, Python, NumPy and GCC -O3 AVX2
POPCNT integer scoring. Maxima above 340 ms retained. Source compilation,
wrapper installation, auditing and logging excluded. No learned fitting,
serving benchmark, peak RAM or energy measurement.

All 6144 routes passed replay using Python reference scoring and
vectorized checkpoint loss reconstruction with the same catalogue
scanner. Native boundary, tie and rejection tests also passed.
