# R709 | When a scalar prior is insufficient

[Protocol](../../research/R709.md) · [Machine report](report.json) · [Previous study](../r707/README.md)

Synthetic exact first-choice rule recovery, 5,000 tasks per row. No perfect verifier. Columns use uniform keys with fixed noise, R707 adaptive keys with fixed noise, joint prediction, and adaptive keys with the true noise disclosed. Fixed noise means .20 for both rates.

|Miss / alarm|Uniform|R707|Joint|Disclosed|
|---|---:|---:|---:|---:|
|.20 / .20|2266|2594|2569|2594|
|.05 / .05|3845|3982|4072|4077|
|.40 / .40|741|829|932|949|
|.05 / .40|1840|1992|2409|2412|
|.40 / .05|2099|2178|2629|2630|
|Total|10791|11575|12611|12662|

H1 extension PASS. Joint minus R707 gained 4.144 percentage points (paired 95% interval 3.752 to 4.540), with 1,760 corrections, 724 regressions and 22,516 unchanged correctness outcomes. The two asymmetric cells contributed 868 of 1,036 net gains. With correctly fixed .20 rates joint lost 25 hits. At .40 symmetric error even disclosing noise left over 80% incorrect. No teacher transfer or lightweight neural comparison here (H2/H3 NOT_RUN).

For each noise pair integrate the likelihood of 32 calibration tasks over the uniform self-pair probability. Weight each regime's predictive key scores by its normalized calibration evidence before ranking. Only the selected collision rule is compiled. The generator sees no query keys. Equal symmetric errors reward each match identically. Under asymmetry a missed firing and a false alarm carry different penalties, so two keys of the same type with equal match counts can separate. R708's type offset alone cannot represent that distinction.

The joint method evaluates five likelihoods and knows the exact support. This study measures quality only. Timing, deployment RAM and performance off grid remain open. Next compare selecting the single most probable regime with averaging all five on unseen rates, including build cost. Do not infer a historical cause from this fixed grammar.

## Reproduce

Generation snapshot 7d77eb04. Same CPU and Python stack as R707, CPU 2, uncontrolled clock, NumPy binary64. Five seed files contain episode weights, targets and top two per arm. The checker regenerates observations from seeds, validates firing against unordered pairs, integrates by latent counts, checks every archived choice and computes paired intervals. Report hits are ordered as above with first-choice and top-two counts per arm.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r709.py "$D"
taskset -c 2 python scripts/check_r709.py "$D"
diff -r results/r709 "$D" --exclude README.md
```
