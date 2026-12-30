# R175 · Fast hardening, unresolved transfer — UNCERTAIN

[Plan](../../research/R175.md), corrected runner 7b4529f. Synthetic development, 768 fresh languages from 14101 eligible. All methods share 48 noisy calls selected by classical search. A is one recurrent fit, S the lowest observation MSE of four, H its row-argmax and threshold compilation, D the catalogue winner. The network has no catalogue access during training. D already exists when training begins. This is a strong reason to skip training on this known finite grammar.

|Block|S accuracy % [98.33%]|H minus S pp [98.33%]|H/S time [98.33%]|Median peak KiB H / S|
|---|---|---|---|---|
|17501|93.90 [92.05,95.61]|−1.47 [−2.75,−0.34]|0.338 [0.276,0.412]|620 / 652|
|17502|95.07 [93.37,96.59]|−1.28 [−2.55,−0.09]|0.319 [0.275,0.372]|620 / 652|
|17503|95.07 [93.38,96.65]|−0.07 [−1.15,1.11]|0.375 [0.304,0.457]|624 / 652|

Speed, payload and peak met their gates. No block established either 95% teacher accuracy or a loss within one point by lower bound. The aggregate 0.94 pp drop cannot override the rule. Additional calls versus R174 coincide with a different split and length. No causal comparison across cycles.

|Arm|Accuracy on 49152 length-67 inputs|Mean µs per 64 inputs across blocks|Payload bytes|
|---|---|---|---|
|A|86.23%|30.95–33.46|144|
|S|94.68%|29.41–31.35|144|
|H|93.74%|9.96–11.02|9|
|D|99.988%|9.87–10.27|9|

[Post hoc product traversal](equivalence.json) found D equivalent on 767/768 languages and H on 573/768. For H, 21 inequivalent machines passed every sampled test. Each wrong table had a witness of length at most eight. The task rewards exhaustive prior knowledge. Next test how much of D's advantage survives outside the four-state catalogue before recommending general deployment.

## Costs and checks

Mean acquisition including search 11.17–17.12 ms per task. Four fits including selection add 76.34–80.59 ms per task amortized over 256 independent fits in parallel arrays. H adds 39–55 µs conversion. The extra training cost cannot be justified against D on these observations. Dense tables and transpose use 28623154 bytes each offline. Setup through R128 exclusions took 3.712 s, panel codes 0.015 s, transpose 0.175 s, plus archived R152 selection 0.301 s. Fit durations repeat in each row, count once per block. The first attempt stopped before fitting because R173 allocated only 28 observation slots. After generalizing that dimension, all 24 archived R173 refit checks passed. No evaluation data from the failed launch.

Xeon Platinum 8573C, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, one thread, uncontrolled frequency, float64 training, float32 recurrence, byte tables. Four rotated timing orders, 16 calls each from ASCII to output. Audit wall ranges give min, median and max of group means. Isolated Linux VmHWM from three fresh native processes per arm per block includes 256 resident models and streamed inputs, excluding training. Library and page effects matter. Independent checks replayed acquisition, training losses, selection, all inference outputs and isolated process outputs. No energy measurement.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC $d/r171.c $d/r173.c -o "$tmp/lib.so"
cc -Wall -Wextra -O3 -ffp-contract=off $d/r171.c $d/r173.c $d/r175_memory.c -o "$tmp/mem"
python $d/r175.py "$tmp/run" "$tmp/lib.so"
python scripts/memory_r175.py "$tmp/run" "$tmp/mem" > "$tmp/run/memory.json"
python scripts/check_r175.py "$tmp/run" > "$tmp/run/audit.json"
python scripts/r175_equivalence.py "$tmp/run" > "$tmp/run/equivalence.json"
```
