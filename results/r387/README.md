# R387 · Early learned tie ranking

[Registration](../../research/R387.md) · [Workers](meta.json) · [Tasks](tasks.jsonl.gz)
· [Audit](audit.json) · [Intervals](summary.json)

Run `bash scripts/replay_r387.sh /tmp/new-r387` with a full checkout.
Collection a90ce58. Synthetic R385 replay, seeds 38501–3. B uses all
1024 candidates. For questions 37–42 S keeps up to 64 positive rows
by weighted loss then bank position. H breaks boundary ties by agreement
with R339 on 475 unused words before position. All use full second
rounds and verified R383 bounds. No model calls in final DFA execution.
The model supplies predictions during construction only.

|Arm|Exact /384|Correct /49152|Selection ms|Build ms|Native s|Worker KiB range|
|---|---:|---:|---:|---:|---:|---:|
|B|353|48693|432.1|1312.0|2.466|15996–16216|
|S|351|48752|198.8|1330.3|2.280|15428–15784|
|H|354|48724|222.2|1252.8|2.213|15544–15976|

273 tasks had over 64 positive rows. Compared to S, H changed
membership in 238, questions in 130, and exact outcomes in 13
(8 gains, 5 losses, 371 unchanged). H lost 28 word answers net.
H spent more on selection but visited 1,744,146 search nodes vs
1,838,670 for S. Relative to B it gained six and lost five exact
recoveries. A substantial part of observed savings already appears
in S. Attribution to learned ranking requires new data.

## Paired decisions

All UNCERTAIN at central 98.4% confidence on 24 cohorts.

* H minus S exact +0.78 pp [−0.78, +2.86], target +1 pp.
* H minus B exact +0.26 pp [−1.82, +2.34], margin −1 pp.
* H savings vs B 10.28% [3.59, 15.96], target 10%.

Frozen [R339](../r339/meta.json) weights 33901–3 respectively,
132988 bytes each, 511–32–511 ReLU, float32 storage and double
accumulation, nonnegative logits predict acceptance. Extra synthetic
supervision with 5% noise differs from current length-dependent noise.
Archived three-fit costs total 2.518 s data, 0.951 s preparation,
4.452 s fitting. Full historical charge 7.921 s or 20.63 ms/task
spread over 384 builds. Different run conditions preclude a measured
combined wall time. No quality-qualified break-even established.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, one thread, batch one. Three shuffled
repeats, 27 workers. Sum task medians plus one median setup per seed.
Stage medians need not add. Includes raw model load for H, retrieval,
simulated responses, ranking, construction and 128 length-70 outputs.
Excludes archive unpacking, calibration, fixtures, transport, compilation
and audit. No power or external wait measurements. Independent NumPy
replay checks all first-round questions in S/H, scalar answers, product
equivalence, final bank scores and predictions. No independent proof
of optimality. Keep B pending a fresh paired replication with a direct
H versus S timing test. No teacher comparison or direct synthesis here.
