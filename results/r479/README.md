# R479 · The inherited six questions preclude 99% precision

[Protocol](../../research/R479.md) 4b4c2e2 · [Exact minima](minima.json)
5195b85 · [Checks](../../scripts/check_r479.py) d278204

**Impossibility PASS within the registered model.** After the
R471 six probes, even the best three more strict comparisons give
posterior error at least 3936134621 / 326623832400 = **1.20510%**.
No positive mixture of installations can have a smaller error.
This holds even for adaptive checks, randomized decisions and
abstention. It excludes the R477 goal with this prefix. It does
not exclude nine strict comparisons chosen freely. See [R478](../r478/README.md).

For each of the 64 actual six-answer paths and each proposed order,
retain the likelihood of that exact prefix. Apply the R478 matching
answer argument only to the suffix. Enumerate 455 three-question
multisets. The denominator sums the 48 prefix weights multiplied
by their suffix weights. The numerator excludes the proposal.
For a fixed prefix and proposal the proposal mass stays constant,
so minimizing the denominator minimizes error. The 3072 stored
rows give prefix integer (most significant bit first), order ID,
suffix index, rival mass and proposal mass. Indices use the R471
order and R478 pattern conventions. The verifier independently
recomputes each winning path and the minima of R478 mass files.

```sh
python scripts/r479.py /tmp/new479
python -S scripts/check_r479.py
```

The checker reads repository archives. CPython 3.12.14 and NumPy
2.3.5, integer arithmetic. Assumptions are the R478 uniform prior,
independent 5% errors, fixed six-probe prefix and one final tie
guard. No sampling interval. The useful next test is to redesign
early questions for precision and coverage together, or pay for
an additional check. Optimizing only the last three questions
cannot meet the installed-rule cap.
