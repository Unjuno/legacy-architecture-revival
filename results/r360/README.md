# R360 · Likelihood voting during acquisition

[Registration](../../research/R360.md) · [Paired logs](tasks.jsonl.gz)
· [Host](meta.json) · [Analysis](summary.json)
· [Post hoc errors](misses.json)

Run `bash scripts/replay_r360.sh /tmp/new-r360` on a full checkout
with earlier result archives, Linux AVX2/POPCNT, GCC/G++, Python,
NumPy, SciPy and scikit-learn. Collection revision 9aa2141. Single
pinned CPU, 2300 MHz snapshot, frequency uncontrolled. One BLAS and
OpenMP thread. Seeds 36001–3 generate 256 fresh synthetic minimal
binary five-state targets each. Simulated reply errors are 1%
through length six and 9% above. Every 16 tasks share a calibration
of 64 flips per length. Each task shares 36 initial answers, followed
by 12 adaptive unused words with flips coupled by reply position.

C and A share the ordinary R359 bank. Q and W share the quantized
weighted bank. Each holds 1024 machines. C/Q give 19 votes to
minimum-mismatch machines and one to those one mismatch behind.
A/W instead give each machine a rounded likelihood relative to the
best, scaled by 1024. A cost gap above 7624 thousandths of a natural
log unit rounds to zero. Candidate loss is computed over all answers
so far using the same integer log odds as final selection. All four
maximize the same reliability-adjusted vote split. Maximum total mass
is 1048576. The product of yes and no mass times the reliability
factor is at most 2^38 × 10^6, safe in signed 64 bits.

Each total charges setup, calibration, initial answers, the full
applicable retrieval, question selection including simulated replies,
final scoring and 128 fresh length-70 strings per task. Local times
omit setup and calibration. Times in ns. Deployed 11-byte tables use
scalar traversal. Compiler, audit, reference labels and I/O excluded.
The dense implementation computes predictions for all 1024 tables
where the older voter uses lazy admission. Timing differences depend
on implementation. No teacher, energy or peak RAM measurement.

The audit compares six banks to independent scalar enumeration, checks
all retained prefix costs and verifies all adaptive choices, flips,
final selections, language equivalences and sampled predictions.

|Path|Covered|Exact / 768|Word %|Adaptive s|Total s|
|---|---:|---:|---:|---:|---:|
|C|741|704|98.840|0.482|6.737|
|Q|750|709|98.957|0.489|8.365|
|A|741|721|99.324|1.577|7.939|
|W|750|724|99.414|1.475|9.417|

Exact recovery differences in percentage points with paired 99% intervals:

- W−Q +1.95 [0.00, 4.17], 23 gains and eight losses.
- A−C +2.21 [0.39, 4.30], 24 gains and seven losses.
- W−A +0.39 [−0.65, 1.69], six gains and three losses.

All three are UNCERTAIN at +1 point. A improved over C on every seed.
With ordinary retrieval, losses to a tied rival fell from 14 to seven
and strict losses from 23 to 13. Retrieval still excluded 27 targets.
These counts describe the new trajectories, without identifying which
aspect of the voting change produced the gains.

A recovered 12 more languages than Q in 0.426 fewer seconds, a
descriptive comparison. W recovered three more than A at an additional
1.478 seconds. C remains cheapest. Prioritize A for replication and
test lazy admission based on the minimum possible weighted cost.
Require byte-identical traces before comparing speed. Verification
passed six scalar banks, 48 calibrations, 36864 selections, 3072
product checks and 393216 labels. Project H1–H3 remain open.
