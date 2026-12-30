# R176 · Search access and capacity

[Protocol](../../research/R176.md) frozen with runner at 8ab5b87. Synthetic stress test. Each block has 128 withheld four-state languages and 128 minimal five-state languages. One shared trace per task, 12 fixed then 36 adaptive queries with independent 5% flips. Only 27880 retained candidates vote. R minimizes discrepancies among those candidates. D restores all four-state candidates at final selection. S fits four soft recurrent models and selects by observation MSE. H compiles the selected weights into a deterministic table. No generator at deployment. This tests a lightweight control against restricted search, not a new meta-generator.

|Seed|States|R %|D %|S %|H %|S minus R pp [paired 95%]|D minus R wins/losses/ties|
|---|---:|---:|---:|---:|---:|---|---|
|17601|4|83.19|99.48|93.95|94.81|10.75 [8.08,13.48]|98/2/28|
|17602|4|81.60|99.04|94.89|94.79|13.28 [10.10,16.38]|102/0/26|
|17603|4|81.34|99.51|92.35|93.51|11.01 [7.93,14.06]|103/0/25|
|17601|5|78.81|79.82|79.71|75.54|0.90 [−1.89,3.61]|35/24/69|
|17602|5|78.16|79.77|81.41|75.39|3.25 [1.15,5.35]|34/28/66|
|17603|5|77.33|78.99|82.35|76.17|5.02 [2.88,7.23]|33/22/73|

**PASS for S beating R** by at least three points on withheld four-state tasks in every block. This is evidence against restricting classical search when the correct topology is excluded. D beats S on average in all three four-state blocks. Five-state differences are secondary and distributions differ. H1/H2 NOT_RUN here. No efficiency superiority claim under H3. Intervals resample tasks within each block 10000 times, conditional on panel, split, training seeds and query policy.

## Error analysis

The replay recovered all splits, traces, winners, MSEs within tolerance, hardening and all 196608 output bits from saved models. Maximum finite difference gradient discrepancy 6.55e-12 or less. It reuses catalogue construction and the product equivalence routine. A separate post hoc integer path count starts with one path at the start pair and propagates both symbols once per step. Counts sum to two raised to the length. A shortest distinguishing word needs fewer symbols than there are product states, since a repeated pair could be removed. Thus depth 68 also suffices for an independent equivalence check here. Each agreement.ndjson arm stores shortest distinguishing length (null if equivalent) and decimal error count at 68.

|States|Arm|Equivalent /384|Uniform accuracy over all length-68 words %|Perfect at 68 but inequivalent|
|---|---|---:|---:|---:|
|4|R|0|82.058|18|
|4|D|367|99.326|4|
|4|H|299|94.393|5|
|5|R|0|78.233|5|
|5|D|0|79.727|9|
|5|H|0|76.180|5|

Five reachable states with pairwise distinct suffix responses require five distinct deterministic states. Extra four-state candidates cannot fix this. The argument does not cover S with continuous hidden activations. R's zero exact four-state count follows from deliberate exclusion. Neither manipulation identifies historical failure causes.

## Costs and reproduction

Xeon Platinum 8573C, uncontrolled frequency, GCC 14.2, CPython 3.12.14, NumPy 2.3.5, single thread. Setup through initial exclusions 3.988 s. Retained table and transpose each 14246680 bytes plus full catalogue in this research process. Across size/block means, shared acquisition including simulated replies 6.19–7.28 ms/task, D adds 23.15–24.65 ms for exhaustive rescoring, S adds 82.65–99.50 ms for batched float64 fitting and selection (256 tasks), H further adds 26–77 µs for conversion rounded to nearest µs. D rescoring is not optimized. R packing, orchestration, independent audit, peak memory, energy and human costs excluded from these stage estimates. No matched wall-budget or lifecycle break-even claim.

Native raw ASCII to 64 labels, four rotated groups of 16 calls per task. Mean per batch across cells 10.04–14.42 µs R, 10.10–11.64 D, 9.55–12.06 H (9 bytes each), 32.02–33.91 S (144 bytes float32). See audit.json for medians and ranges. Timing variation among identical indexed kernels cautions against ranking them. Next isolate the value of a fifth state at fixed observations.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cc -Wall -Wextra -O3 -ffp-contract=off -shared -fPIC $d/r171.c $d/r173.c -o "$p/lib.so"
python $d/r176.py "$p/run" "$p/lib.so"
python scripts/check_r176.py "$p/run"
python scripts/r176_agreement.py "$p/run" | diff results/r176/agreement.ndjson -
```
