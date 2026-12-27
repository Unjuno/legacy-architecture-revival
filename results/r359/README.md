# R359 · Calibrating the initial retrieval

[Protocol](../../research/R359.md) · [Paired banks](tasks.jsonl.gz)
· [Environment](meta.json) · [Coverage, transfer and costs](summary.json)

Run `bash scripts/replay_r359.sh /tmp/new-r359` from a full checkout
with prior archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy, SciPy
and scikit-learn. Collection revision 11eb83a. Single pinned CPU,
2300 MHz snapshot, frequency uncontrolled, one BLAS/OpenMP thread.

Seeds 35901–3 generate 256 new synthetic minimal five-state binary
machines each. For each length simulate 64 calibration trials per 16
graphs. Error probabilities are 1% through length six and 9% above.
C retrieves by ordinary mismatches on 24 fixed and 12 random replies.
Q uses smoothed natural log odds rounded to nearest integer and
clipped to 1–3 (R352 first rounds to thousandths). Both rank by
increasing cost, canonical transitions and acceptance mask. The R222
vectorized lower bound still applies because each state's cheaper
label independently minimizes weighted error before minimality checks.
All intermediate signed counts have magnitude at most 108, below
the int8 limit even with the extra cutoff unit.

Q restores unweighted loss and canonical ordering on its retained
1024 machines. Both consumers then ask 12 unused questions by R350
calibrated disagreement, select by full R348 weights and execute an
11-byte table on 128 fresh length-70 strings. Cost totals in ns
include setup, calibration, acquisition and execution, including Q's
order restoration. Local distributions omit setup and calibration.
No compiler, reference labels, I/O, independent checks, model calls,
peak memory, energy or teacher comparison in these timings.

The first graph per seed and arm receives an independent scalar
full-catalogue cutoff check. Every retained row is checked for
prefix loss and order. Full-bank replay checks adaptive decisions,
weights, noise, final winners, product equivalence and word labels.
Coverage uses language equivalence rather than byte identity.

|Path|Covered / 768|Exact / 768|Word %|Retrieval s|Total s|
|---|---:|---:|---:|---:|---:|
|C|736|707|99.063|4.208|6.419|
|Q|745|710|99.127|5.626|7.850|

Coverage rose 1.17 points (99% interval 0.39 to 2.08), final exact
recovery 0.39 (0.00 to 1.04). Both UNCERTAIN at +1 point. All three
new successes came from the nine added languages. No baseline
success was lost. [Post hoc score gaps](misses.json) show three
remaining cases tied with an incorrect winner and three strictly
lost on weighted error. Small counts preclude stable estimates of
the transfer fraction. Q cost 22% more overall, almost entirely
from retrieval including restoration. Keep C for cost-sensitive use.
Next freeze Q and align late question priority with the weighted
final ranking to test whether it separates close rivals at fixed budget.

Initial checker c35651e used key + 959000000 for test strings.
The collection source used key + 958000000 on fresh task keys.
After correcting only the checker, the original archive passed
six scalar bank comparisons, 48 calibrations, 18432 question checks,
1536 products and 196608 labels. H1–H3 remain open.
