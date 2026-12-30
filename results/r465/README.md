# R465 · The cost of the decisive prefix

[Protocol](../../research/R465.md) e095f3f · [All bounds](bounds.json)
· [Code](../../scripts/r465.py) 380f71e · [Source](../r462/README.md)

**FAIL for doubling speed by scheduling alone** relative to rounded
A on every archived synthetic lifetime. Even free computation with
perfect knowledge of when to stop cannot reach 1.247× under the
registered 40 µs additive probe price. This excludes learned and
handwritten schedules alike under the same acquisition contract.

| Regional count / 160000 | Minimum / median / maximum speed ceiling across 24 fits | Largest threshold (ns, rounded up) |
|---|---|---:|
|1600|1.24416 / 1.24547 / 1.24652|220|
|9412|1.22286 / 1.22451 / 1.22562|218|
|24000|1.19447 / 1.19607 / 1.19744|153|

## Proof and units

A tape has 80 binary replies. Output one iff at least two replies
are one. Consider exact algorithms for every tape with no side
information certifying unseen replies. Before two ones or 79 zeros,
both outcomes remain possible. A valid ordered read therefore needs
at least the prefix through the second one, or through the 79th zero
if there are fewer than two ones. It must also pay for one round.
For example, an all-zero tape requires 79 probes even though a
scheduler with foresight could request them all at once.

| Symbol | Type and meaning |
|---|---|
| d, n, r | Per-request positive integer prefix minimum, probes and rounds |
| w | Positive real round surcharge in equivalents, third coordinate / 10 |
| F, W | Lifetime equivalents, sums of d + w and n + rw respectively |
| C | Maximum of three recorded A processing totals in ns including build |
| p | Positive real ns per equivalent |

A costs at most C + pW in the recorded runs under this model.
Any eligible alternative costs at least pF. Dividing gives the
dimensionless upper bound (C/p + W)/F. Since 2F exceeds W on all
72 rows, p > C/(2F − W) suffices to exclude doubling. At lower
prices feasibility remains open. The largest threshold is below
220 ns. No external wait time was physically measured.

## Checks and scope

Run `OPENBLAS_NUM_THREADS=1 python scripts/r465.py /tmp/new-bounds.json`
with R462 inputs, Python 3.12.14 and NumPy 2.3.5. Revision metadata
tracks the executing checkout. Scalar checks passed 3241 placements
and 7200 sampled prefixes. All 11,520,000 trace rows passed outcome
and count checks and each lifetime matched A's archived work.
These are dependent replays. Bounds are census statistics with
float64 arithmetic, conditional on the recorded charges. No new
timing, memory, H2 teacher or historical failure claim.

Stop optimizing leaf schedules for the 2× target here. A new
experiment would need to change the contract, for example by
allowing independently priced group observations. Recheck quality
and cost against a classical baseline with the same access.
