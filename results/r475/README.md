# R475 · Limit wrong rule installations across two noise laws

[Protocol](../../research/R475.md) 9548642 · [Host](meta.json)
2e9654d · [V](V.json) · [Lookahead](lookahead.json) ·
[Exact replay](summary.json) e47ee00

Both tables **PASS on average**. Percent of all attempts, including
holds. The last column counts targets above 1% wrong individually.

|Tree and law|Correct|Wrong|Held|Over cap /48|
|---|---:|---:|---:|---:|
|V independent 5%|63.301|0.996|35.703|20|
|V adjacent|75.104|0.052|24.844|1|
|Lookahead independent 5%|63.785|0.992|35.223|15|
|Lookahead adjacent|75|0|25|0|

Original [V](../r473/README.md) was 64.13% correct and 1.10%
wrong under independent errors, 75% and 0% under adjacent errors.
Original [lookahead](../r474/README.md) was 86.25% and 5.90%,
then 77.50% and 17.71%. Selective deployment trades coverage for
lower risk. Both new tables fail the independent 10% stress with
about 3.1% wrong. See [individual caps](../r476/README.md).

## Method and bound

Keep nine binary comparisons and a final tie guard fixed. Each
answer history h chooses probabilities over 48 signed orders j
with sum at most one. Leftover mass holds. For each noise law k,
let P(k,h,j) be joint probability under a uniform target prior.
An order action earns P in correct mass and incurs total history
mass minus P in wrong mass. Maximize the smaller of the two correct
rates subject to wrong rates at most 0.01. Keep only actions above
0.999999 in the exported table. The exact replay checks the rounded
result. All rates and multipliers are dimensionless.

Any convex combination of correct rates bounds their minimum
above. Subtract nonnegative prices times each wrong rate and add
back the prices times 0.01. For feasible policies this still bounds
the minimum above. Maximize each history's priced score separately
including a zero hold. The sum plus the budget term gives a valid
upper bound even for randomized policies. The audit uses solver
prices converted to rationals with normalized correct weights and
independent integer census counts. Bounds are 63.333% for V and
63.848% for lookahead (rounded up). These apply only to fixed
questions, priors and error laws. Individual constraints in R476
use conditional wrong probabilities per target in the same proof.

## Reproduction

Use R473 and R474 archives. Python 3.12.14, SciPy 1.17.0 HiGHS,
NumPy 2.3.5, sklearn 1.8.0 via R470. One Xeon 8573C core 0,
reported 2300 MHz unmanaged. Float64 solve, integer replay.
SciPy warns that the thread option is forwarded directly to HiGHS.
One offline build each. Preparation plus solve and table formation
took 248+270 ms for V and 308+128 ms for lookahead, excluding
imports, input loading, file writes and audit. No speed inference.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r475.py /tmp/new475
python scripts/report_r475.py /tmp/new475
```

The compiler derives likelihoods from answer disagreements. The
audit checks questions and replies against both prior archives,
including all 49152 cells per tree. Target counts index R471 orders
then independent 5%, adjacent mixture, independent 10%, then
correct, wrong, held. Reanalysis matched byte for byte. Exact model
census with no sampling interval or external validity claim.
