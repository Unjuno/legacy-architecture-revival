# R395 · Integrated classical construction on fresh graphs

[Registration](../../research/R395.md) · [Workers](meta.json) · [Raw](tasks.jsonl.gz)
· [Bounds](bounds.jsonl) · [Audit](audit.json) · [Intervals and seed timings](summary.json)

Run `bash scripts/replay_r395.sh /tmp/new-r395` with a full checkout.
Collection 2022a98. Fresh synthetic seeds 39501–3 ×128 after 90,509
historical graph exclusions. Direct disjointness checks against R381,
R385, R388, R389, R390 and R392. Earlier exclusions rely on generation.
The full catalogue can contain the target.

B runs R383 verified search on every task. H combines direct addressing
of the 24 fixed observations, R393 count reuse and SIMD votes, and
R392 compact certified fallback. S uses generic retrieval with the
same acquisition and fallback as H. All run in one compiled binary.

|Arm|Retrieval ms|Selection ms|Build ms|Native s|Worker peak KiB|
|---|---:|---:|---:|---:|---:|
|B always|499.3|401.2|923.3|2.012|16172–16224|
|S generic|512.3|290.9|104.1|1.083|16140–16200|
|H direct|449.7|285.3|104.4|1.019|16140–16204|

H saved 49.35% [46.23, 52.08]% vs B. Speed **UNCERTAIN** at 50%.
The measured ratio was 1.974x. Seed ratios were 2.066, 1.811 and
2.073 respectively. H retrieval was 12.2% shorter than S descriptively.
H and S skipped 368 searches and visited 75,643 nodes vs 1,637,025.
Peak **PASS** by observed maxima, with only 20 KiB separation.
Each uses a 13,505,068-byte index and emits an 11-byte DFA.

Equivalence **PASS**. Independent R177 enumeration reproduced every
ordered bank and global canonical winner. All 3456 trials matched
questions, losses, models and predictions. Each arm recovered 358/384
languages and 48833/49152 long-word labels. Matching the optimizer
does not recover all ground truths from noisy replies.

## Scope

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer costs and double vote mass.
One thread, batch one, three shuffled repeats, 27 processes. Sum
task medians plus median index setup per seed. Stage medians need
not add. Includes simulated responses through 128 length-70 outputs.
Excludes fixtures, calibration (10.68 ms common), transport,
compilation and audit. Median full worker totals with input assembly,
launch and transport were 2.154 s B and 1.125 s H across three repeats.
No external waits or energy data. Prediction alone took about 5 ms
per arm across the panel. The gain concerns construction and short
reuse. No teacher or generator comparison.

Use H as the classical cost control. Next compare learned and direct
construction against this control under identical observation budgets,
including offline charges and a separate serving-only comparison.
