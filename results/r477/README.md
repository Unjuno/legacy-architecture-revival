# R477 · Precision among installed reference rules

[Protocol](../../research/R477.md) 443e312 · [Build](meta.json)
3ae3bf2 · [New policy](P.json) · [Exact audit](summary.json) b7a5505

**All three FAIL.** Under independent 5% reversals, no positive
adoption on any of these question trees can achieve 1% error among
installations. Even the best transcript has too much rival mass.
This differs from [R476](../r476/README.md), where the denominator
was all attempts. [R479](../r479/README.md) extends this result to
every possible choice of the final three checks with this prefix.

|Question tree|Correct / attempts, independent|Wrong / installed, independent|Correct / attempts, adjacent|Wrong / installed, adjacent|
|---|---:|---:|---:|---:|
|V|42.017%|1.507%|50%|0%|
|R474 lookahead|63.025%|1.398%|75%|0%|
|P likelihood checks|63.025%|1.219%|75%|1.235%|

P enumerates 455 three-check multisets per clean six-answer
prefix. It minimizes the sum of independent rival likelihoods
for the proposal's clean suffix and holds on disagreement. It
improves independent precision over lookahead and worsens adjacent
precision. Under 10% independent stress its conditional error is
5.859%. All designs assume uniform targets and the R473 channels.

## Bound and audit

For each transcript, selecting its most likely order dominates
every other action except holding under the independent law alone.
Let c and e be its correct and wrong joint probability masses.
The cap requires the sum of 99e − c to be nonpositive. Sort by
(99e − c)/c, admit negative costs first, then fractional positive
costs until the budget runs out. This fractional knapsack bounds
even randomized rules. Every row has positive cost here. A zero
ceiling means no feasible positive installation, not that holding
everything achieves a defined conditional error.

The existing byte interpreter replayed all 48 orders × 1024 masks
per tree. TSV columns give order ID, reversal mask, leaf and action
(−1 holds). All leaf likelihoods matched direct calculation and
the two archived per-target counts matched R476. Integer weights
and exact fractions, no sampling CI. Summary counts index independent
5%, adjacent and independent 10%, then order and correct/wrong/held.
The last tie check remains mandatory. Fixed synthetic channels only.

```sh
python -S scripts/r477.py /tmp/new477
python -S scripts/report_r477.py /tmp/new477
```

Standard library, CPython 3.12.14, core 0 Xeon 8573C, reported
2300 MHz unmanaged. P creation and packing took 176 ms once after
input loading. Payload 1023 bytes. No timing or H2 gate.
