# R280 · Earlier exits save questions but quality remains uncertain

**UNCERTAIN.** On 1536 fresh synthetic five-state targets the gap-2
policy saved 3.003 questions [2.831, 3.174] and 15.38% of construction
time [12.71%, 18.00%]. Both resource gates passed. Uniform length-70
accuracy changed by −0.078 pp [−0.184, +0.021], crossing the −0.1 pp
limit. Retain the reference for now. H1–3 NOT_RUN.

|Route|Accuracy %|Mean questions|Mean build ms|Median ms|
|---|---:|---:|---:|---:|
|Native first minimum|99.560|50.666|7.015|5.697|
|Gap 2|99.482|47.663|5.936|4.436|
|Gap 4 sensitivity|99.560|50.378|6.922|5.676|

At 40, 44 and 48 answers, compare the best cumulative mismatch count
with the smaller of the runner-up and the original 1024th loss. Emit
the leader when this difference reaches the threshold. Otherwise keep
the native reference including certified R263 stopping and extra
questions on tied minima. These earlier exits cannot guarantee the
same outcome after future noisy answers. Gap 4 showed no accuracy
changes here but saved only 0.288 questions. The zero-width empirical
accuracy interval cannot rule out rare failures.

## Where the changes occurred

|Gap-2 exit|Tasks|Better|Worse|Contribution to overall pp|
|---|---:|---:|---:|---:|
|40|116|0|3|−0.0391|
|44|472|1|1|+0.0080|
|48|430|0|6|−0.0465|
|Continue|518|0|0|0|

The groups differ in difficulty. Their comparisons cannot identify
the effect of moving an exit. Test a 44-only intervention on fresh
targets with the same resource and quality gates. The apparent gain
in that stratum depends on just two changed tasks.

## Reproduce

Run `bash scripts/replay_r280.sh /tmp/new-r280` with assertions enabled.
[Protocol 75e1937](../../research/R280.md) · [raw](runs.jsonl) ·
[summary](summary.json) · [host](meta.json) · [stage changes](changes.txt)
(stage, exits, better, worse, total pp contribution, changed keys).
Runner 3e42b6c. Arm 0 is reference. Checks record question count,
best, second and boundary. Each recorded trace is a reference prefix.

Three seeds × 512 new topologies, 5% noisy answers, cyclic order,
one build per arm and task. Intervals are central 98.33%, 20000
paired draws within seeds. Exact product counts over binary length-70
words. Build includes acquisition, validation and serialization plus
initialization divided by 1536. One pinned CPU, uncontrolled clock,
batch one, integer scores, GCC -O3 AVX2 POPCNT and NumPy. Maxima
above 330 ms retained. Instrumentation installation, compilation of
sources, logging and audit excluded. Serving, energy and peak RAM
unmeasured. No learned fit or model calls.

Python reference replay plus vectorized recomputation of every
checkpoint loss on the original scan verified all 4608 routes.
This shares the catalogue scanner. Native boundary, tie and rejection
checks passed. Summary reproduced byte for byte.
