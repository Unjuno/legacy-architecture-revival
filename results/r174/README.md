# R174 · Restarts improve recurrent learning — PASS

[Plan](../../research/R174.md), frozen 215c413. Synthetic development on R170 tasks. A repeats R173 training. S chooses minimum observed MSE among four 240-step fits. L uses 960 updates from A's initialization. D is the catalogue DFA and H hardens S to one successor per symbol and state. All consumed 49152 fresh length-66 strings. Only S vs A has a registered gate.

|Block|A %|S %|L %|D %|H %|S minus A pp [paired 95%]|
|---|---|---|---|---|---|---|
|17401|81.52|88.45|82.65|97.16|87.59|6.93 [5.40,8.56]|
|17402|82.50|89.44|83.31|98.53|88.81|6.95 [5.46,8.51]|
|17403|82.35|88.68|82.78|97.65|88.32|6.32 [4.79,7.94]|

All lower limits exceed three points. S improved 343 tasks, hurt 91 and tied 334. Compared with L at equal updates, S gained 5.80–6.13 points. D still led S by 8.71–9.09 points. Initialization sensitivity accounts for part of the gap. The catalogue prior and D-designed questions remain asymmetries. Even selecting by actual evaluation accuracy among these four fits gives only 90.17–91.55% per block. This retrospective oracle uses forbidden deployment information and bounds only this candidate set on these batches.

## Transfer and costs

S to H dropped 0.62 pp overall. Each secondary 95% interval permits more than a one-point drop. No H2 decision. The next test should preregister transfer from a stronger recurrent teacher using fresh tasks, compare direct hardening against classical search and measure isolated peak memory. The more accurate D remains a necessary control.

|Arm|Mean accuracy|Mean fitting ms per task across blocks|Mean µs per 64 strings across blocks|
|---|---|---|---|
|A|82.12%|11.43–13.11|28.60–30.00|
|S|88.86%|46.93–49.80|28.80–29.70|
|L|82.91%|47.40–50.10|28.69–29.97|
|D|97.78%|shared R170 acquisition|9.57–10.32|
|H|88.24%|reuse S plus conversion|10.39–10.65|

Training costs divide 256 independent vectorized fits into per-task shares. S includes selection. All share archived R170 F acquisition. Per-row conversion times are d_ns and h_ns. Batch fit and selection durations repeat in each row, count once per block. The five entries in weights, mse and batch_fit_ns are four short fits followed by L. Deployment uses one model, 144 bytes float32 for A/S/L or 9 bytes for D/H. No isolated peak RSS or energy claim.

## Verification

Every A weight array reproduced R173 exactly. The checker recovered training MSE from float32 weights to absolute tolerance 1e-6, verified selection against stored float64 losses, regenerated inputs, replayed all outputs and evaluated all candidates. Gradient error below 7e-12. Audit contrast arrays give mean, limits, task gains and losses. Xeon Platinum 8573C, uncontrolled clock, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, one CPU thread, float64 training. Five rotated orders of native ASCII to labels, 16 calls each. Wall range gives min, median and max of per-batch group means. Use R170 and R173 paired archives.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC $d/r171.c $d/r173.c -o "$tmp/lib.so"
python $d/r174.py "$tmp/run" "$tmp/lib.so"
python scripts/check_r174.py "$tmp/run" > "$tmp/audit.json"
```
