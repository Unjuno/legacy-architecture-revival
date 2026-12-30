# R498 · Fragility of the fixed R495 lottery

**FAIL** for persistence. [Protocol](../../research/R498.md) 2cea0082,
[code](../../scripts/r498.py) 3cf74348, [grid](grid.json).
Moving from 5.000% to 5.001% marginal reversal probability raises
independent installed error to 1.000490% and the adverse margin
assignment's error to 1.000235%. Both are strict violations in
integer arithmetic, even though correct adoption remains above 60%.
This is a sensitivity result on the same synthetic census, with
no evidence about real reply reliability. The original point still
passes. Next reserve slack by changing only lottery weights.

    python -S scripts/r498.py /tmp/new498.json

Python 3.12.14 standard library, same host as R496, no timing test.
Grid keys are reversal probabilities in units of 1/100000.
Margins are unnormalized correct minus 99 times wrong weighted counts.
