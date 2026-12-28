# R409 · One targeted reply breaks the R408 ceiling on replay

[Registration](../../research/R409.md) · [Environment](meta.json) · [Trials](tasks.jsonl.gz)
· [Audit](audit.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r409.sh /tmp/new-r409` from a full checkout.
Collection 7d6d080. Synthetic R404 replay 40401–3 ×128. Hold
R407 eligibility fixed. C stops at 48 responses. Other arms ask
one more question on 167 tasks with multiple eligible tables,
a mean of 48.435 responses. No target or failure label enters
query choice. The simulated respondent alone accesses gold online.

A assigns mass proportional to exp(−loss/1000) to each eligible
table. For each unused word, multiply each mass by the probability
of a given reply and take the largest product. Sum the maxima for
the two replies. This is the probability of selecting the correct
table under the assumed normalized distribution and reply model.
Maximize it over words. T instead separates the most pairs with
R402 reliability weighting. R chooses uniformly. All three use
the same maximum-product update, with C first on ties. They know
the synthetic flip rates, 1% through length six and 9% beyond.
Truncated mass is a working assumption, not verified calibration.

|Policy|Expected exact /384|Sampled exact|Wins / losses vs C|Build ms|
|---|---:|---|---|---:|
|C original|349|349|0 / 0|173.17 historical|
|A decision|361.22|362,360,362|13 / 0, 12 / 1, 14 / 1|505.81|
|T pair|354.73|355,355,354|6 / 0, 6 / 0, 7 / 2|482.00|
|R uniform|349.134|350,349,349|1 / 0, 0 / 0, 0 / 0|200.99|

H06 local **PASS** on replay. A minus C +3.182 pp [1.383,5.188].
A minus R +3.148 pp [1.382,5.118]. Central 97.5% paired intervals
from 10000 within-seed 16-task cohort draws. Conditional on the
first 48 observations, integrate both final replies and all 463
uniform choices. The three sampled streams 40901–3 are descriptive.
The panel motivated the policy. Replicate on fresh graphs before
claiming transfer. This does not demonstrate equal-cost improvement.

## Mechanism and costs

Expected recoveries from R408's 15 collisions were 10.57, plus
2.89 from seven dominated cases. A lost 1.24 of 349 prior successes
in expectation. None of 13 absent targets was recovered. Even an
oracle choosing the word with knowledge of gold would expect 367.33
under the fixed noisy update. This diagnostic is unavailable online.
The new observation changes the information available to the scorer.

Independent vote expansion, product equivalence, exhaustive reply
integration and sampled replay checked 3456 trials. Raw records list
arm, seed, query and reply (−1 means skipped), output hex, preparation
ns and total ns. CPU 0 Xeon Platinum 8573C, uncontrolled 2300 MHz
snapshot, Python 3.12.14, NumPy 2.3.5, GCC 14.2 -O3, integer costs,
float64 probabilities, batch one. Sum of per-task median elapsed
times across streams includes bank rescoring, selection, simulated
reply and table emission. C uses the median R408 panel build.
At 3 ms per additional round, serial wait adds 501 ms per panel,
at 30 ms it adds 5010 ms. No network measured. Excludes common
acquisition, subsequent 11-byte DFA execution, audit, memory and
power. No generator, teacher comparison or H1/H2/H3 decision.
