# R432 · Ninety extra slots remove nine grid failures

[Protocol](../../research/R432.md) 8605dfd · Worker 9e0dfc9
· Analysis 0fd034c · [Host](meta.json) · [Raw](runs.jsonl)
· [Grid failures and timing decisions](summary.json)

**Local H09 PASS for W and S in the primary run.** R431 Q uses
exact DP for early rates through 3%, then rounds the late rate to
one of two representatives. W extends exact routing through 4%.
S adds exact routing only at 4% early and 1–3% late. S adds 90
slots (14220 bytes) to Q's 4980. W adds 960 net slots. Both
removed all nine failures above 1% expected relative excess in
the finite grid. The new maximum is 0.93347% at early 5%, late
1%, round price 3.0. This is an operating cost criterion. It
does not measure accuracy loss against a neural teacher.

|Arm|Allocated policy rows|Worst grid excess|CPU ms across blocks|Avoidable ms|
|---|---:|---:|---:|---:|
|Q two bins|4980|1.25894%|113.00–123.33|151.81–161.90|
|S selective|5070|0.93347%|112.40–122.06|141.95–152.29|
|W wider prefix|5940|0.93347%|128.08–131.14|152.78–156.29|
|G seven bins|9780|0.44556%|194.53–197.97|200.64–204.32|

S required 74–77 additional misses per 160000 requests vs Q.
Its mean relative excess was 0.00555–0.00566%. W achieved a lower
mean of 0.00484–0.00491% at the same worst case. S saved 64.60–67.71%
of avoidable cost vs the cheaper of A exact and B learned hybrid
(B in all blocks). At 80 µs per expected excess probe equivalent,
the corresponding full scenario saving was about 0.09–0.10% once
common operations were restored. External cost is modeled. CPU
alone did not consistently favor S over Q.

## Reproduction and limits

Run `bash scripts/replay_r432.sh /tmp/new-r432` with R431 dependencies
including scikit-learn 1.8.0. The [repeat](repeat_summary.json)
passed both gates with matching inputs and traces. S saved
65.90–66.98% vs B. S is preferred on this grid if worst excess
must stay below 1% and memory is limited. Both guards were designed
after seeing the previous grid. Fresh seeds 43201–3 vary draws,
order and observations on known support. Next test the unchanged
guard on intermediate probability and price values outside the
integer grid before extending the recommendation.

R427 raw schema and R431 NPZ fields plus S and W traces. Each
collection checked 14400000 timed schedules against R420 references.
Python checked original-rate grid costs, trace stop points, draws,
misses, and both baseline policies. The historical R431 summary
reproduced unchanged. Eight sessions with 3000 replacements per
session, five shuffled passes, median cumulative CPU wall time,
single Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double DP, scalar requests. Resident caches, B pays
R419 training, conversion and warm tree reads. All pay allocation,
online solves or prediction, validation and fixed execution.
Excludes shared data preparation, audits, cold disk, energy and
peak RSS. Three paired block ranges only. No H1/H2/H3 decision.
