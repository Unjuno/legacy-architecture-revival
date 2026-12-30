# R411 · Selective requests on R410 replay

[Registration](../../research/R411.md) · [Host](meta.json) · [Trials](tasks.jsonl.gz)
· [Unpruned audit](audit.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r411.sh /tmp/new-r411` from a full checkout.
Registration 8e823f1, collection ab98f51. Synthetic R410 seeds
41001–3 ×128. C stops after 48 replies. A asks R409's decision
question on every ambiguous eligible bank. G asks only if its
predicted increase in correct-decision probability reaches 0.05.
All emit one 11-byte DFA. No generator or teacher in this comparison.

## Why early stopping is possible

Let p and r be the largest and second largest normalized candidate
masses (dimensionless probabilities). The most likely candidate
always wins on the reply it predicts. If a competitor wins on the
other reply, its joint probability is at most 0.99r. The leader's
joint probability for its favored reply is at most 0.99p. Since
the initial success estimate is p, the predicted gain cannot exceed
max(0, 0.99r − 0.01p). This uses the minimum 1% reply error and
bounds the model estimate only. It does not bound actual improvement.
Singletons require no comparison. R409 rounds the optimized success
estimate to 12 decimals. The independent unpruned audit found no
threshold discrepancies on this panel.

## Outcomes

|Policy|Extra requests|Expected exact /384|Realized exact|Long correct /49152|Panel seconds median [range]|
|---|---:|---:|---|---|---|
|C|0|346|346 each|48684 each|1.292 [1.290,1.305]|
|A|158|356.50|357,358,357|48866,48872,48869|1.640 [1.632,1.644]|
|G|58|354.14|355,355,354|48818,48818,48815|1.467 [1.459,1.477]|

Local H06 **UNCERTAIN**. G saved 63.29% of extra requests
[55.48,71.14]% (PASS at 50%). Expected recovery G minus A was
−0.615 pp [−1.635,+0.156] (UNCERTAIN at −1 pp). Central 97.5%
intervals use 10000 paired within-seed draws of 16-task cohorts.
Expectations integrate the last noisy answer. Sampled streams
40901–3 do not supply additional independent tasks. Retaining a
uniform random 58 of A's 158 interventions would yield 349.85
expected successes by linearity. This is an analytic reference.

The bound eliminated 90 searches. Full scoring suppressed ten more
requests. The two subsets account for 1.64 and 0.72 net expected
recoveries forgone respectively. Three skipped cases would benefit
from asking. G gained 9,9,8 successes vs C with no sampled losses.
Keep A when a 1 pp guarantee relative to A matters. Test G on new
graphs with the threshold frozen before adopting it for scarce replies.

## Cost and checks

Serial panel seconds at modeled 3 ms/round were C 4.748, A 5.570
and G 5.097. At 30 ms they were 35.852, 40.940 and 37.767.
These estimates add three rounds per task and one per request to
median totals. Calibration, setup, retrieval and acquisition reuse
R410 H measurements. Remeasured shuffled suffixes include scoring,
gating, simulated replies and 128 length-70 predictions per task.
Single Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
Python 3.12.14, NumPy 2.3.5, GCC 14.2 -O3, batch one, integer loss
and float64 scoring. No actual network waits, peak RAM, power or
maintenance measured. No H1/H2/H3 inference.

Trial layout follows R410. Independent exhaustive vote scoring
checked the bound and decision on every task. All 3456 trials'
questions, replies, models and label bytes matched the corresponding
audited R410 A or C paths. No tuning or independent transfer claim.
