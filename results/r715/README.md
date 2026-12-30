# Fast population inference loses the bag–label association

[R715 protocol](../../research/R715.md) · [paired report](report.json) · [R716 protocol](../../research/R716.md) · [exact witnesses](../r716/report.json)

After [R713–714](../r713/README.md), we kept analytic query scoring and replaced calibration integration with a ridge map. Its nine inputs count how many of 32 tasks had each possible total of positive observations. Its outputs estimate the ten regime and key-type masses, with flooring and normalization. Training uses synthetic posterior targets. Only calibration integration is bypassed. Query likelihoods still require probability arithmetic.

|Calibration|Correct key / 15000|Correct unseen firing / 15000|Mean µs per episode|
|---|---:|---:|---:|
|Integration|7471|12024|354.32|
|Histogram ridge|6901|11798|217.30|
|Unconditional training mean|6834|11755|172.93|

R715 FAIL. Histogram ridge reduced time by 38.7% (ratio 0.613, paired 97.5% interval 0.590–0.636) but lost 3.80 points of exact recovery (−4.32 to −3.28). It repaired 418 choices and broke 988. On firing, 494 improved and 720 regressed. Only 67 more rules were recovered than with no calibration at all. Preparation including target extraction averaged 2.059 s and fitting 4.89 ms per seed. At 150 episodes these add about 13.76 ms per episode. Quality precludes a break-even claim. No teacher, energy or RAM inference.

## R716 | What more training cannot fix

Two existence tests PASS with exact fractions. Consider an unknown population consisting entirely of self keys (repeated marker) or entirely of distinct keys. Within each type the key is uniform. Observation errors are independent.

* **Independent bags with replacement.** Enumerating ordered bags for each equally likely length 3–6 gives firing probabilities 697/3125 and 5653/15625. By symmetry these hold for each fixed key of its type. With miss probability 1/5 and respective false alarm rates 1731/6070 and 4319/24930, the probability of a positive is exactly 2/5 in either population. Thus both totals have the same binomial law over eight draws. Conditioning on bag 000 instead gives a positive-probability difference of 650375/3026502.
* **Fixed distinct bags.** A first design gave two firings per self key but only one per distinct key and failed the matching requirement. We then used binary linear feasibility over the 441 legal bags, selecting eight with exactly two incidences of every key. The archived witness can be checked without a solver. With both errors 1/5, the observed total for every key is the sum of independent binomials with two trials at 4/5 and six at 1/5. Yet on the first bag (0,1,2,3), positive probabilities are 1/5 and 14/25. This construction uses the same noise in both populations, isolating the effect of losing bag identity.

In either construction independent repetitions produce identical histogram distributions. With equal prior odds, even an unrestricted histogram decoder cannot classify the population above 50% in expectation. This concerns calibration alone. Query evidence may still help. The fixed design is legal under the rejection sampler but atypical. Neither construction proves equality for random panels without replacement or attributes all R715 errors to compression. Next retain a cross-tabulation of positives by repeated-marker pattern and test on fresh panels.

## Reproduce

R715 code c9403a98. AMD EPYC 9V74, CPU 2, uncontrolled clock, one thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, uint8 counts and binary64. Seeds 71501–5, training offset 100000. Each episode includes 32 calibration tasks, 20 queries, rule compilation and one unseen execution each. Three rotations, median per episode plus one table build per 150 episodes. Input simulation, startup and independent verification excluded. Stage medians exclude setup. The checker uses beta integrals, dense counts and pair sets. R716 is deterministic and uses rational arithmetic.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r715.py "$D"
python scripts/check_r715.py "$D"
python scripts/check_r715.py results/r715
python scripts/r716.py results/r716
```
