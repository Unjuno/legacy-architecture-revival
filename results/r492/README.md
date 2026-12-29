# R492 · Three free comparisons still cannot reach 60%

[Protocol](../../research/R492.md) a11946df · [Collection](meta.json)
daba0eef · [Certificate](winner.json) · [Independent audit](audit.json)

**Impossibility PASS for this seven-question prefix.** If conditional
error is capped at 1% under independent 5% reversals and every
R486 paired law, independent correct adoption is at most **59.278%**
(rounded up). This falls 0.722 percentage points short of the goal
even with private randomization. The premises include a uniform
prior over 48 signed priorities, a fixed R481 seven-probe prefix
and a deterministic final tie guard. Earlier questions remain open.

## Certificate

Only price resolution changed from [R491](../r491/README.md),
from hundredths to units of 1/5000. This changed the LP proposal
sequence, not the deployment problem. The fifth proposal gave the
integer upper bound 1456799754313868000 / (48 × 20^10 × 5000).
For each channel, correct and wrong masses per attempt C and E
must satisfy C − 99E ≥ 0. Adding a nonnegative weighted sum of
these margins to independent correct adoption therefore upper
bounds feasible adoption. The stored integer prices sum to 2827
units. Maximizing this modified objective by backward induction
gives the reported bound. Only valid channel weights and exact
maximization are needed, not LP convergence. The scalar checker
uses arbitrary precision and verifies each of 128 prefix sums
and all terminal decisions by replay. Native code checks the
penalty against the best positive term before multiplying by 99.

The maximizing policy itself is infeasible. It obtains 67.033%
independent correct with 1.048% error among installations. The
paired assignment maximizing 99E − C yields 3.896% error among
installations. These values do not contradict the upper bound
for feasible rules. No evidence of a teacher speed advantage.

## Replay

Use R491 dependencies, compilation command and archives.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r491.py /tmp/new492 /tmp/r491 fine
python -S scripts/check_r489.py /tmp/new492 7
```

One offline search took 2.240 s under the same accounting as R491.
Repeated searches recovered both winning policies and integer
scores. This is a reused-data sensitivity study without sampling
intervals. The next relevant question is whether the earlier
prefix can be changed enough to meet the joint risk requirement.
A failure here does not rule out all eleven-probe policies.
