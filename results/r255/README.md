# R255 | Predictive question scoring did not improve the long-word result

**H06 UNCERTAIN** under [4aa21cb](../../research/R255.md). Prefer R254
balancing for now. Long probes reduced observed accuracy by 0.222 pp,
lost three exact recoveries and cost about 15 times as much to select
four questions. Across 60 tasks, ten improved, ten worsened and 40 tied.
Short probes gained 0.393 pp descriptively at about 13 times the cost.

|Question rule|Uniform length-70 accuracy|Target retained|Exact|Mean ask ms|Update and compile ms|
|---|---:|---:|---:|---:|---:|
|Balance|97.412%|43|34|5.497|3.015|
|Length 8 utility|97.805%|43|34|69.000|3.389|
|Length 70 utility|97.189%|44|31|82.320|4.225|

|Block|Tasks|Long minus balance pp [paired 95%]|
|---|---:|---:|
|24901|22|−0.465 [−2.375,0.799]|
|24902|21|+0.235 [−0.0004,0.615]|
|24903|17|−0.473 [−2.603,1.404]|

Task 24901182 lost 17.123 pp with long probes. Across the four calls
respectively, 9, 15, 17 and 26 tasks had zero best predicted gain.
In those 67 decisions balance broke the tie. Zero one-step benefit on
64 probes does not exclude information useful over multiple calls.
The score predicts teacher decisions while the final outcome depends
on truncation and selection of a single table. The experiment cannot
attribute a failure to any one of these differences.

## Score and checks

For each candidate use integer weight 19 raised to the difference
between maximum and individual loss. Let W denote total weight, M
the signed weighted sum of a probe's predictions and C the weighted
sum of their products with a question's predictions (signs ±1).
A 5% flip gives unnormalized margins 10M + 9C and 10M − 9C for the
two replies after multiplying probabilities by 20. The expected increase
in correct vote probability is max(0, 9|C| − 10|M|) divided by 20W,
using |a+b| + |a−b| = 2 max(|a|,|b|). Sum the numerators over probes.
Each scores entry holds winning numerator, absolute query margin and
number tied before the balance tiebreak. These are dimensionless and
comparable within a call. Only candidate predictions enter the score.

Run `bash scripts/replay_r255.sh /tmp/new-r255`. On the reused R251
synthetic panel, 256 candidates choose questions, 1024 are reranked,
16 retained at most. Uniform accuracy uses exact product counts. The
checker used alternate scan mode, scalar DFA walks and explicit noisy
reply probabilities in signed 128-bit arithmetic. All 480 utility choices,
720 responses and 180 artifacts matched. The balance arm reproduced
R254. Reanalysis matched summary.json byte for byte. Bootstrap uses 10000
task draws per block. See meta.json for versions. CPU single thread,
uncontrolled clocks, g++ -O3, one measurement per task and condition.
Ask time includes probe generation and scoring, excludes shared scan and
verification. No deployment timing or H1–3 decision.

Next isolate the earlier shortlist restriction. Rebuild from the full
catalogue using all 52 saved observations and compare target inclusion
and recovery with fixed-pool reranking before buying additional labels.
