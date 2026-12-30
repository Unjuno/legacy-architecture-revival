# R413 · Unknown noise on the extra reply

[Protocol](../../research/R413.md) · [Environment](meta.json) · [Raw](tasks.jsonl.gz)
· [Independent decisions](audit.jsonl) · [Statistics](summary.json)

Run `bash scripts/replay_r413.sh /tmp/new-r413` from a full checkout.
Registration 3772194, collection 0fbd877. Synthetic R410 and R412
replay, six seeds ×128. Freeze the original 48 noisy replies,
retrieved banks and calibration. Only the last channel shifts.
Historical weights derive from 64 simulated error observations per
length per 16 tasks. No new rate labels or access to future rates
for A or G. F retains the original 1%/9% assumption even under shift.

C stops at 48. A asks whenever the R407 eligible set is ambiguous.
G applies R411's 0.05 threshold using length-specific error estimates
from archived weights for query scoring and both updates. Its early
bound uses the smallest estimated error. F is the frozen R411 gate.
All policies return a pair of 11-byte tables indexed by reply, with
identical copies when skipping. Deployment needs one table.

## Expected exact recoveries out of 768

|Policy|Extra requests|1/9%|5/20%|20/5%|30/30%|Build ms|
|---|---:|---:|---:|---:|---:|---:|
|C|0|697|697|697|697|349.51|
|A|318|713.62|708.35|698.15|685.40|999.73|
|G|105|713.03|709.15|703.60|694.30|651.64|
|F|110|713.06|709.05|702.45|692.80|673.84|

Rates refer to lengths 0–6 and 7–8 respectively. Both possible
answers are integrated exactly. G asked 85 short and 20 long words.

**Local H06 PASS relative to A.** G saved 66.98% [60.38,73.52]%
of requests. G minus A intervals in percentage points, in table
order, were [−0.470,0.082], [−0.286,0.319], [0.215,1.152] and
[0.547,1.758]. All exceed the −1 pp floor. Central 99% paired
intervals from 10000 within-seed cohort draws control five registered
comparisons by Bonferroni. Conditioning on these reused prefixes
limits transfer. No superiority test against C was registered.

## When asking hurts

Post hoc, let e be a common probability of a flipped last reply,
between zero and one, with fixed decisions and no earlier shift.
If all additional replies are correct G recovers 715 languages.
If all flip it recovers 646. By linearity the expected count is
715(1−e) + 646e = 715 − 69e. It equals C's 697 at e = 18/69
(26.09%). At 30% the prediction is 694.30, matching integration.
This is a panel-specific accuracy crossover, not an operating
threshold inferred online. The policy cannot observe the shift.
A's corresponding crossover is 19/102 (18.63%). Prefer C under
severe uncertain drift. Next test whether a small independent
calibration sample can detect drift early enough to pay for itself.

## Accounting and checks

One Xeon Platinum 8573C core 0, uncontrolled clock (2300 MHz
snapshot), Python 3.12.14, NumPy 2.3.5, GCC 14.2 -O3, integer
loss and float64 scoring. Serial batch one. Build totals sum task
medians over three shuffled repeats. Includes rescoring, selection
and both conditional outputs. Excludes prior data, calibration,
retrieval, response waits, serving, power and peak memory. No
teacher or deployment speed claim. Independent unpruned vote scoring
and product equivalence checked 9216 trials. C and original-rate F
matched archived outcomes and F request decisions. Trial records
store arm, repeat, query (−1 for skip), two concatenated tables
in hex and elapsed nanoseconds. Clean and flipped diagnostics were
added after scoring and all original audit fields rechecked.
