# R145 familiar structures under observation shifts — diagnostic PASS

[Registration](../../research/R145.md), runner d6d0ea5. Equivalent language counts on the same 4096 training structures per frozen R144 model. Training replay is diagnostic only.

|Decoder|Original|New flips|New words|Both new|Fair bits|
|---|---:|---:|---:|---:|---:|
|Classical|1260|1310|1279|1268|0|
|14401|4056|2077|0|1|25|
|14402|4061|2134|0|0|33|
|14403|4071|2103|0|0|29|

New flips minus new words yielded 50.71 [49.22,52.25], 52.10 [50.56,53.64] and 51.34 [49.80,52.86] percentage points. These paired resampling intervals describe the empirical rows. All models shared training data. The pass identifies sensitivity, not deployment success. Holding structure and flip positions fixed while replacing the panel destroyed recovery. Correct answers also matter, as the fair-bit control shows. New panels have at most seven words in common with old ones. A different number of changed input coordinates could explain the contrast. Next match the number of bit changes.

Independent dense replay checked all 20480 panels, classical outputs and 61440 network predictions against saved weights and product traversal. Audit contrasts list mean, limits and negative, tied, positive counts. Raw network outputs list destinations, mask, equivalence. Runner used 20.39 process CPU seconds, Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5, float32, single thread, batch one, uncontrolled clock. No timing comparison. No fitting.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r145.py /tmp/new145
python scripts/check_r145.py /tmp/new145
```
