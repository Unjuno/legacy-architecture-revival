# Keeping evidence within a task

[R719 protocol](../../research/R719.md) · [quality and original timing](report.json) · [R720 protocol](../../research/R720.md) · [paired replay](../r720/report.json)

For each eight-bag task, score each candidate by how often its firing matches the noisy label. Keep the highest agreement among five self keys and among ten distinct keys. Count the resulting ordered pairs of integers from zero through eight across 32 tasks. Append these 81 counts to the 49 R717 features. Training uses the same 1500 synthetic panels per fit and the same posterior targets as R715. The ridge map estimates population weights only. Query scoring, rule compilation and execution remain classical.

|R719 calibration|Correct key / 15000|Correct firing / 15000|Mean µs per episode|
|---|---:|---:|---:|
|Integration|7484|12052|339.15|
|R717|7307|11933|258.45|
|With agreement|7367|11967|331.76|

Primary **UNCERTAIN**. Against R717 the gain was 0.40 percentage points (95% paired interval 0.13–0.67), straddling the 0.50 target. Key corrections and regressions numbered 269 and 209. For firing they numbered 219 and 185. Against integration the observed loss was 0.78 points. A post hoc paired interval (same strata, 10000 draws, seed 71998) spans 0.39–1.16 points. Noninferiority remains unresolved. The original 2.18% time reduction missed the descriptive speed gate.

## R720 | Same weights and decisions, one lookup per bag

Pack agreement bits in type order alongside label and pattern ID. The 882 by 17 byte array adds 14,994 bytes of numeric storage. Only agreement and label sums are used. Pattern IDs are counted directly before aggregation. All feature vectors matched and all 15,000 compiled choices and firings matched their respective archives on every repeat.

Timing **PASS**. During the same replay integration averaged 286.31 µs, original ridge 281.98 µs and fused ridge 227.10 µs per episode. Fused/integration ratios ranged from 0.765 to 0.808 by seed. Compare within replay because the absolute timings shifted across sessions. This tests implementation cost on existing inputs, with no new quality evidence.

Mean target preparation and fitting took 2.039 s and 10.88 ms. Conditional on accepting the observed quality, dividing these seed-specific sunk costs plus incremental setup by mean online savings before setup gives 27,066–38,022 episodes to parity (20 queries per episode). At 150 episodes offline work adds about 13.67 ms per episode. Prefer integration for short runs or a firm one-point tolerance. Next test the frozen fused map on independent error distributions against both integration and a matched lightweight neural map. No strong teacher, peak RAM, energy or historical failure claim.

## Replay

R719 generation e23389b8, R720 9fb116ed. AMD EPYC 9V74 CPU 2, uncontrolled clock, one thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, uint8 counts and binary64. Training streams 171501–171505, independent evaluation seeds 71901–71905, R715 noise grid. Three rotated repetitions, median per episode plus required setup over 150 episodes. Includes input encoding, calibration, 20 queries, compilation and one unseen execution each. Excludes simulation, process startup, model loading and independent audit. R719 consumes archived R717 fits. R720 uses archived R719 fits and outputs. Checkers replay via explicit pairs and beta integration or summarize timings after in-run feature and output assertions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/719" "$D/720"
taskset -c 2 python scripts/r719.py "$D/719"
python scripts/check_r719.py "$D/719"
taskset -c 2 python scripts/r720.py "$D/720"
python scripts/check_r720.py "$D/720"
python scripts/check_r717.py results/r717
python scripts/check_r719.py results/r719
python scripts/check_r720.py results/r720
```
