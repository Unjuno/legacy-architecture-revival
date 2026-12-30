# R488 · Freeing earlier questions weakens the certificate

[Protocol](../../research/R488.md) ffc866fc · [Plans](plans.txt)
a29cf11c · [Summary and counterexamples](summary.json) b70ead44

The R487 impossibility result replicates when only the last strict
comparison is free. **Two to four free comparisons remain UNCERTAIN.**
The same upper bound then exceeds the 60% requirement and none
of its optimizing witnesses meets all constraints.

|Free strict questions|Bound on feasible independent correct %|Witness independent correct %|Wrong among installed, independent %|Wrong among installed, mixture %|Wrong among installed, adverse assignment %|
|---|---:|---:|---:|---:|---:|
|1|52.358|56.858|1.327|1.316|4.196|
|2|73.454|65.204|3.703|0.476|4.250|
|3|77.744|69.125|5.773|0.465|4.216|
|4|81.975|73.253|4.920|0.462|4.527|

Bounds rounded up. Witnesses maximize the R487 priced expression
with λ=0 and μ=0.20. It rewards independent correct adoption but
does not penalize independent error. The last three witnesses pass
the selected mixture and fail other allowed pair laws. The adverse
assignment maximizes 99W − B, not the ratio W/(W+B). The summary
also records assignments minimizing B. No monotonic improvement in
robustness follows from the increase in the priced objective.

## Verification

For k free comparisons keep 10−k strict comparisons from R481.
Track each target's reversal mask along each path. Score leaves by
maximizing the same integer reward over 48 actions and holding.
At internal nodes maximize the sum of both answer branches over
13 questions. The probabilities already enter the leaf scores.
The clean tie guard is unchanged by a reversal. Independent replay
of all four packed policies reproduced every prefix score. The
one-free scores also equal the independent R487 scalar audit.
A repeat search reproduced plans and totals byte for byte.

```sh
mkdir /tmp/new488
g++ -std=c++17 -O3 -Wall -Wextra -Werror scripts/r488.cpp -o /tmp/r488
python -S scripts/input_r488.py | taskset -c 0 /tmp/r488 > /tmp/new488/plans.txt 2> /tmp/new488/totals.txt
python -S scripts/report_r488.py /tmp/new488
```

Same host as R487. GCC 14.2.0, integer C++17 search, Python standard
library audit. Each plan row gives k, prefix, score numerator over
48 × 20^10, then preorder question and action indices (−1 holds).
Totals give k, evaluated leaves and summed numerator. Packed files
use depth ten with the R476 runtime. Compressed counts index 11-bit
mask then correct, wrong and held target counts. No deployment
timing, H2 or language generalization claim.

Next prioritize the two-free case with simultaneous prices on
independent error and multiple adverse assignments. Check the
result against an adversary excluded from policy construction.
