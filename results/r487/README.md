# R487 · The last strict question cannot repair R486

[Protocol](../../research/R487.md) bce6fabf · [Collection](meta.json)
4f286c12 · [84 contrasts](grid.json) · [Selected policy](policy.json)
· [Exact audit](audit.json) a6b6530d

**Impossibility PASS for this prefix.** Keep R481's nine strict
questions, allow any tenth comparison and installation decision,
then apply the mandatory tie guard. If conditional error must stay
at or below 1% under every R486 pair law, independent correct
adoption cannot exceed 52.358% (rounded up). This excludes 60%
even before imposing independent precision. It applies to uniform
targets and hence rules out meeting these requirements separately
for every target. It does not cover other first-nine policies.

## Certificate

The [R486](../r486/README.md) witness chooses a pair by drawing
a uniform slot and its assigned partner. Mix this pair selector
equally with a uniform unordered pair. Clean weight is 290/400.
Each pair gets 1/400 plus 5/400 for each occurrence in the assignment.
The result has 5% marginal reversal probability at each of 11 slots.

Let C and E be correct and wrong per attempt under independent 5%
reversals. B and W are the same probabilities under the mixture.
A feasible rule satisfies C ≥ 99E and B ≥ 99W. For nonnegative
prices λ and μ, maximizing C + λ(C − 99E) + μ(B − 99W) over
all rules gives an upper bound on feasible C. At λ=0 and μ=0.20
the maximum is exactly 10722867143953/20480000000000. This uses
a single allowed channel as a necessary condition. The rule that
maximizes this expression is infeasible, with C = 56.858% and
B = 70.313%. Its C exceeds the bound because it violates the
mixture precision constraint.

Each prefix chooses one of 13 nonzero comparisons modulo reversal.
For each answer take the best of 48 orders and holding, then add
the two joint masses and choose the best question. Sum over all
512 prefixes. A randomized policy cannot exceed this maximum
because its score is an average of deterministic scores. The
proof assumes fixed identities for answer slots and a mask law
independent of the rule's private randomness. A uniform change of
coordinate frame as in R482 preserves this uniform-prior result.

## Replay

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r487.py /tmp/new487
python -S scripts/check_r487.py /tmp/new487
```

Use R481/R486 archives. Python 3.12.14, NumPy 2.3.5, Xeon Platinum
8573C core 0 reported 2300 MHz unmanaged. Integer grid and rational
audit. Grid m is 100μ. One offline pass took 0.638 s excluding
imports, file I/O and audit. No speed gate. A scalar audit recomputed
all prefix maxima and replayed 48 × 2048 cells, with the packed
interpreter. Output bytes index R471 target then mask, low bit first,
zero holds and other values equal order ID plus one. Counts are
correct, wrong, held under independent and mixture laws respectively.
Exact census without sampling intervals. See [R488](../r488/README.md)
for longer suffixes.
