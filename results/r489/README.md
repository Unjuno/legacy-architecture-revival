# R489 · Multiple adverse channels with two free comparisons

[Protocol](../../research/R489.md) 2a136342 · [Collection](meta.json)
b272e779 · [Trace](log.json) · [Scalar audit](audit.json) 5df41767

**UNCERTAIN.** The best of 48 pricing iterations (47) bounded
independent correct adoption by 73.845%. Its maximizing policy
only achieved 44.000% correct with 0.666% wrong among installations.
The assignment maximizing the risk violation yielded 2.479% wrong
among installations. This witness fails and the loose bound cannot
exclude a different feasible strategy. See [R490](../r490/README.md).

Keep R481's first eight comparisons and the final tie guard.
Optimize the two intervening comparisons adaptively. For independent
5% reversals and each paired channel j let C and E denote probabilities
of correct and wrong installation per attempt, subscript 0 for
independent. A feasible rule has C_j − 99 E_j ≥ 0. Thus maximizing

    C_0 + sum_j price_j (C_j − 99 E_j)

bounds feasible C_0 from above at any nonnegative prices. Each
derangement in laws.json pairs a uniform slot with its image with
probability 27.5%, leaving 72.5% clean. Every slot has marginal
5% reversal probability. The initial five laws come from R486 and
R488. Add the assignment maximizing each policy's risk violation.
The LP minimizes the maximum of the observed policy payoffs to
propose new prices. Only fresh exact maxima certify bounds.

## Replay

From repo root with R481, R486 and R488 archives.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r489.py /tmp/new489
python -S scripts/check_r489.py /tmp/new489
```

Xeon 8573C core 0, reported 2300 MHz unmanaged, Python 3.12.14,
NumPy 2.3.5, SciPy 1.17.0. Search took 6.48 s once excluding
imports, serialization and independent audit. No speed gate.
Integer prices in hundredths. Scores have denominator 4800 × 20^10.
The scalar integer checker verifies all 256 prefix maxima, all
98304 packed executions and the worst assignment via subset recursion.
out.gz stores one byte per R471 order then 11-bit mask, zero holds,
otherwise order ID plus one. Exact model census, no sampling CI.
