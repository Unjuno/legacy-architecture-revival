# Does fused calibration transfer to new error rates?

[R721 protocol](../../research/R721.md) · [paired report](report.json) · [R722 protocol](../../research/R722.md) · [confirmation](../r722/report.json)

We froze the [R719](../r719/README.md) ridge maps and supplied the same 130 summary features to a standardized 32-unit ReLU MLP. Both fit the same ten posterior masses from the same 1500 synthetic panels per seed. Refit predictions matched the archived ridge. All arms use the same analytic query scorer and classical compiler. This compares calibration components only. No model calls occur after compilation.

|R721 method|Correct key / 15000|Correct firing / 15000|Mean µs per episode|
|---|---:|---:|---:|
|Integration|6962|11829|315.91|
|Ridge|6748|11742|259.91|
|MLP|6635|11702|264.85|

**UNCERTAIN** on the joint criterion. Ridge minus integration was −1.43 percentage points (−1.87 to −0.98) and ridge minus MLP +0.75 (+0.34 to +1.15). Ridge time divided by integration time was 0.823 (0.798–0.853). Intervals are paired and Bonferroni adjusted. Against integration, ridge corrected 327 choices and broke 541. Against MLP it corrected 395 and broke 282. MLP timing is descriptive. The preprocessing and model classes differ. No inference about strong teacher transfer, peak RAM or energy.

Shared panel generation and target extraction averaged 1.942 s per fit. Ridge fitting added 8.27 ms and MLP standardization plus fitting 275.30 ms. At 150 uses standalone ridge preparation and fitting add about 13 ms per episode. No break-even claim without demonstrated quality. All MLPs stopped before the 200 epoch cap.

## Independent confirmation R722

**FAIL** for one-point noninferiority. On 60,000 fresh queries, integration recovered 27,916 keys versus 27,078 with ridge. Ridge lost 1.397 points (paired 95% loss interval 1.187–1.607). It corrected 1,386 keys and broke 2,224. Correct unseen firing fell from 47,504 to 47,071. No pooling with R721. No additional timing or MLP evaluation.

|Miss / alarm|Ridge loss in points, 12000 queries each|
|---|---:|
|.15 / .15|0.69|
|.37 / .37|1.21|
|.03 / .43|2.26|
|.43 / .03|2.04|
|.24 / .16|0.78|

The two most asymmetric cells account for 516 of 838 net losses. These subgroups are descriptive. Use integration on this grid. Next test whether retaining separate miss and false alarm counts for the best candidates helps more than total agreement on fresh asymmetric panels. The failure applies to the frozen maps and grid, not all compact representations.

## Reproduction

R721 generation f934201a, R722 8ae82e12. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0. uint8 counts and binary64. R721 seeds 72101–5, model seeds 71501–5, training streams 171501–5. R722 seeds 72201–20 cycle the same five fits. Both read the archived R719 maps. R721 times 32 calibration tasks and 20 queries through compilation and unseen firing. Median of three rotations plus required setup over 150 episodes, excluding input simulation, startup, weight loading and audit. Both checkers independently reconstruct feature counts via pairs, integrate via beta identities and verify all selected keys and firing decisions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/721" "$D/722"
taskset -c 2 python scripts/r721.py "$D/721"
python scripts/check_r721.py "$D/721"
taskset -c 2 python scripts/r722.py "$D/722"
python scripts/check_r722.py "$D/722"
python scripts/check_r721.py results/r721
python scripts/check_r722.py results/r722
```
