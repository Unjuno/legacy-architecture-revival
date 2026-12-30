# R705–706 | Should a rejected proposal be replaced?

[Policy protocol](../../research/R705.md) · [audit and penalty sensitivity](report.json) · [conditional fallback](../../research/R706.md) · [replay](../r706/report.json)

Synthetic single-rule collision induction, continuing [R703](../r702/README.md). Each task has eight observations and one perfect check on its first proposal. Utility gives one point for a correct answer, zero for abstention and minus one for an error. This is an assumed loss. It includes every task, even those declined. Five new streams each have 100 calibration episodes and 20 tasks per regime per episode. Regimes share evidence draws. The primary comparison averages the five known regimes before resampling episodes within seed.

## R705 — Empirical policy

For each prior fit, replay R703 and estimate mean utility by regime for four actions combining frozen or regenerated scoring with abstention or unchecked fallback. Compile the posterior-weighted best action to 4225 bytes using the known training noise parameters. The most likely regime alone is an information-matched control. Use the R704 table bank for regenerated scores. No test regime label goes into the policy. R705 records first and second candidate outcomes for both rankings. Code 2 means first correct, 1 means only second correct, 0 means neither. Evaluation of alternatives reuses these counterfactual outcomes.

|Five known regimes|Correct|Wrong|Abstain|Mean utility|
|---|---:|---:|---:|---:|
|R703 drift routing|26520|23480|0|.06080|
|Empirical policy|18537|0|31463|.37074|
|Most likely regime|18537|0|31463|.37074|
|Always regenerate, verified only|18412|0|31588|.36824|
|Frozen, verified only|15609|0|34391|.31218|

Joint FAIL. The policy gained .30994 over drift routing [ .30134, .31848 ] but only .00250 over regeneration with abstention [ .00142, .00360 ], below .02. Its zero errors rely on perfect verification and declining most tasks. At an error penalty of .25, drift routing reaches .413 and outranks the policy under frozen decisions. On 40000 off-grid tasks the policy answered 12615 correctly versus 12535 for regeneration with abstention. Both made zero errors.

Median replay and policy compilation across fits took 285.5 and 19.3 ms respectively. Median action indexing took 330 ns excluding calibration, scoring and verification. These segments cannot establish a serving advantage.

## R706 — Decide after observing rejection

After the first check fails, accept the second rule only if its fitted likelihood exceeds the sum of all other remaining likelihoods. This assumes a uniform prior. The one-check budget is unchanged. The archived codes are +1 correct, −1 wrong and 0 abstain.

With all 15 keys available the fallback yielded 20136 correct, 1151 wrong and 28713 abstentions. The 2875 additional answers produced 1724 extra correct and 1151 extra errors. The error interval [ .02116, .02494 ] met the 5% cap, but utility gain .01146 [ .00876, .01420 ] missed .02. FAIL. Off grid it yielded 13565 correct and 605 errors. Intervals are paired 97.5% bootstrap intervals conditional on these fits.

Privileged restriction to the five same-shape keys raised verified-only correct answers to 28202 and conditional fallback to 33562 with 2297 errors. This reveals the held family to the selector. It is a diagnostic, never a fair operational winner. Next test whether structural priors can be estimated without revealing the held family, using a mixture of both kinds and separate calibration data.

## Replay

Use the R696 environment, Python 3.12.14, NumPy and scikit-learn, single CPU 2. R705 reads archived R696–704 inputs. R706 reads the published R705 tapes. No external teacher or network required. The initial R706 import failure is archived.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/705" "$D/706"
taskset -c 2 python scripts/r705.py "$D/705"
python scripts/check_r705.py "$D/705"
taskset -c 2 python scripts/r706.py "$D/706"
python scripts/check_r706.py "$D/706"
python scripts/check_r705.py results/r705
python scripts/check_r706.py results/r706
```
