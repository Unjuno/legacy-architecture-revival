# R484 · Ten probes cannot satisfy both channels in this grammar

[Protocol](../../research/R484.md) 8211474c · [Primary audit](summary.json)
4db67fa7 · [Second price](price3/summary.json) 0c9f7594

**Impossibility PASS.** Under the R483 assumptions, any policy
keeping conditional error at most 1% under both channels has
independent correct adoption at most **58.174%** (rounded up).
The target is 60%. This is an upper bound, not an achievable rate.
No change of the nine adaptive strict probes, randomized coordinate
choice or downstream abstention can remove this conflict.

## Capacity argument

Fix private randomness. There are at most 512 strict reply histories.
The final tie guard cannot distinguish targets or errors here. For a
fixed history with an installed order, compare its predictions with
the observed replies. These disagreements uniquely identify the
strict flips under that proposed target. A two-slot mask can only
complete them in one way, since there is just one tie slot.
Thus at most 512 target and pair combinations can be correct among
48 × 45. Even allowing every clean input to succeed,

C_P <= 3/4 + 512/(48 × 180) = 437/540.

Averaging over private randomness preserves this inequality. In
[R483's bound](../r483/README.md) replace the additive μ by
μ × 437/540. This leaves every maximization unchanged. At μ=0.10
the upper bound becomes 3262785355799/5529600000000 (59.006%
rounded up). At μ=0.15 it is 1340322933557/2304000000000.
Both prices independently exclude 60%. An alternative implementation
accumulates sibling scores by parent and question and verifies both
values exactly. All exported witnesses were checked for path collisions.

## Scope and replay

The proof applies to the uniform prior, hence also rules out a
guarantee for every target under these laws. It does not preclude
better performance with extra questions, informative tie handling,
other response channels, additional inputs or different goals.
These are synthetic comparisons. No R75 corpus, language model,
memory or end-to-end H2 measurement. A useful next intervention is
one more strict comparison while retaining the tie guard.

```sh
python scripts/check_r480.py results/r480
python -S scripts/r484.py /tmp/new484
python -S scripts/r484.py /tmp/new484b 3
```

Use R480 and R483 archives on the R482 environment. The first
command uses NumPy for the earlier support audit. The remaining
checks are standard-library integer and rational operations. The
primary replay reproduced summary.json byte for byte.
