# R463 · Hold specialist requests fixed as background volume changes

[Protocol](../../research/R463.md) 87e1dd1 · [Collection](meta.json)
125e84c · [Analysis](summary.json) 51e2da1 · [Raw log](runs.jsonl)

## Results

Mean net savings in ms per lifetime, with adjusted intervals and
counts of positive paired medians out of 24. Both columns use
assumed external pricing, including the column based on actual traces.

| Requests | Expected work | Trace work |
|---|---|---|
| 80000 | 4.355 [1.136, 7.555] 18 PASS | 4.479 [−0.255, 9.443] 15 UNCERTAIN |
| 160000 | 4.331 [0.444, 8.497] 19 PASS | 4.455 [−0.966, 10.612] 14 UNCERTAIN |
| 320000 | 5.524 [−0.435, 11.178] 18 UNCERTAIN | 5.648 [−0.742, 12.116] 16 UNCERTAIN |
| Long minus short | 1.169 [−5.881, 8.024] 13 UNCERTAIN | Same contrast |

U saved 338.85 expected and 341.95 observed probe equivalents
on average at every length, worth 13.55 and 13.68 ms before net
processing charges. Additional background traffic supplied zero
extra work savings. Timing uncertainty prevents concluding either
endpoint equivalence or positive trace-based net savings. Even the
middle trace result from R462 did not clear this study's gate with
fresh timings and its own interval procedure. Keep A as default.
Before further deployment claims, measure interleaved paired
service in one worker to isolate timing variability.

All 432 records passed analysis. The [input audit](../../scripts/check_r463.py)
verified ordered inclusions for all 24 units. Regeneration from the
archived log reproduced the summary byte for byte.

## Mechanism and accounting

R462 middle mixes, 24 frozen pairs. A outputs rounded schedules.
U selects a schedule by expected work on training examples.
Exactly 9412 regional requests per unit see potentially different
schedules. Keep their inputs, tapes and order fixed. Randomly drop
80000 background requests for short runs. For long runs interleave
160000 new high-rate requests, preserving original order. PCG64
asset seed plus 3000. All original and added background requests
use the shared R443 grid and bypass logic.

The unit of external work is a probe equivalent. Each round adds
the third input coordinate divided by ten. Observed work comes
from trace counts, expected work from R452 scoring. For each fit
the absolute external-work difference equals the sum over regional
requests alone because all background schedules and traces agree
between arms. The regional contribution is identical at all three
lengths because each arm's regional schedules and traces agree
across lengths. This is a property of the additive model. Service
time can still change with interleaving, locality or measurement
noise. Both endpoint contrasts reduce to the same processing
difference and cannot count as independent evidence.

Positive savings favor U. Charge R462 grid, training, U selection
and conversion once per alternative per repeat. Replace only
service timing, including restore and release. Add 40000 ns per
equivalent saved to the median paired processing difference.
No external latency measured. Absolute savings only. No common
background total is needed for this contrast. Bootstrap 24 units
jointly with PCG64 46399, 20000 replicates, eight two-sided
99.375% percentile intervals targeting family 95%. At endpoints
test containment in the registered ±2 ms band. Reused data and
build times. No training replication, peak memory or global claim.

## Reproduction

Run `bash scripts/replay_r463.sh /tmp/new-r463` with R462 dependencies.
For archived statistics copy runs.jsonl into a fresh directory and
run `python scripts/report_r463.py DIR`. One Xeon 8573C core 0,
uncontrolled 2300 MHz, GCC 14.2 C++17 -O3 -mavx2 -ffp-contract=off,
Python 3.12.14, NumPy 2.3.5. Double rates and byte actions, scalar
execution in 250-row transport blocks. File transport, audit and
process launch excluded. Three paired passes per fit, randomized
horizon and arm order with PCG64 asset seed plus 4000.

Log fields follow R461 with two additional SHA-256 digests for
regional and background outputs respectively. Compute them from
policies followed by traces on the first pass. Verify full output
digests on subsequent passes and compare 160000 against R462.
Analysis reconstructs work savings independently from the R462
regional traces and expected scores. Summary times are ns.
