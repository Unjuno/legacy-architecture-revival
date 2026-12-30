# Preserving error direction versus retaining all candidates

[R723 protocol](../../research/R723.md) · [results](report.json) · [R724 protocol](../../research/R724.md) · [replay](../r724/report.json)

Following [R722](../r721/README.md), retain both extremes of miss count among candidates tied for fewest total errors within each type. Each extreme supplies a histogram of misses and false alarms. For integer miss count m and total error e between zero and eight with m <= e, the bin address is 9m + (e − m). The four histograms add 324 slots to R719. All ridge fits use the same 1500 training panels per seed, ten posterior targets and common analytic readout.

|R723 calibration|Exact key, asymmetric / 12000|Exact key, all / 30000|Unseen firing, all / 30000|Mean µs per episode|
|---|---:|---:|---:|---:|
|Integration|5948|13981|23676|311.87|
|Fused R719 ridge|5688|13529|23493|257.56|
|Directional ridge|5724|13565|23478|364.29|

**FAIL** for the one-point primary gain. On the two asymmetric cells, 91 keys improved and 55 regressed for +0.30 points (paired 95% interval +0.08 to +0.51). Gains split 4 and 32 between the two directions. Across all cells the 36 additional correct keys coincided with 15 fewer correct firings. The augmented implementation repeats calibration encoding and was slower than full integration. Offline preparation averaged 2.243 s plus 32.2 ms fitting. Do not adopt this augmentation. Candidates discarded before directional scoring remain a potential source of loss.

## R724 | Use the full count vector

With eight observations, three counts determine the fourth. Encode true positives, misses and false alarms as three base-nine digits. Add per-observation codes in uint16. No carry occurs because each count is at most eight. The resulting address selects five likelihoods, then the same integration and compiler as the reference. All 65,536 candidate/label mask pairs were checked for addressing and all 165 feasible count vectors for likelihood agreement. Invalid addresses contain NaNs.

All 30,000 rule choices and firings matched R723 on every repeat. In the paired replay mean time fell from 303.19 to 279.65 µs (7.8%). **UNCERTAIN** for the registered 10% speed gate. Seed ratios ranged from 0.891 to 0.941, only one <=0.90. Codes and likelihoods add 55,620 numeric bytes during replay. This is not peak RAM. The cached path also combines calibration and query gathering. A single-gather arithmetic control is needed to isolate the cache effect. This replay is neither independent quality evidence nor a teacher comparison.

## Reproduction

Generation snapshots 53ccaeb2 and 2d79c11c. AMD EPYC 9V74 CPU 2, uncontrolled clock, one thread, CPython 3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0, binary64 with integer tables. Five fits use streams 171501–171505. Each seed file pairs two evaluation streams five apart, covering 72301–72310. Three rotating repetitions per episode, medians plus required initialization divided by 150. Each episode includes calibration on 32 tasks and 20 queries through one execution each. Simulation, process startup, loading and independent audit excluded. R723 consumes archived R719 parameters. R724 consumes archived R723 decisions. The R723 checker reconstructs extrema via explicit pair membership and integrates via beta identities.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/723" "$D/724"
taskset -c 2 python scripts/r723.py "$D/723"
python scripts/check_r723.py "$D/723"
taskset -c 2 python scripts/r724.py "$D/724"
python scripts/check_r724.py "$D/724"
python scripts/check_r721.py results/r721
python scripts/check_r723.py results/r723
python scripts/check_r724.py results/r724
```
