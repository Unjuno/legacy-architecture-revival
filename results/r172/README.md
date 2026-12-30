# R172 · A fast suffix predictor loses accuracy — FAIL

[Registered H3 pilot](../../research/R172.md), runner 89db8d8. Reuse R170's 768 tasks with 49152 fresh length-64 strings. D runs the recovered DFA. M learns independently from its 28 noisy observations. L tabulates M over all 256 suffixes. M and L use only the last eight characters. D uses the whole string and a known four-state grammar. D's acquisition policy selected the shared observations. No independently trained recurrent predictor or H2 teacher comparison here.

|Seed|D accuracy|M = L accuracy|D minus L pp [97.5%]|Mean µs D / M / L per 64|D/L time [97.5%]|
|---|---|---|---|---|---|
|17201|97.34%|67.65%|29.70 [27.45,31.88]|10.55 / 5.10 / 1.32|7.96 [5.80,10.95]|
|17202|98.35%|70.23%|28.12 [25.92,30.22]|8.00 / 3.33 / 1.17|6.85 [5.13,9.16]|
|17203|97.57%|68.70%|28.88 [26.68,30.96]|8.60 / 3.68 / 0.92|9.30 [7.17,11.39]|

D cleared the quality gate but missed the speed gate in every block. Even uncompiled M was faster. The suffix models skip 56 symbols. They cannot replace D at equal quality. No quality-matched payback claim. D uses 9 bytes of parameters, M 289 float64 values (2312 bytes), L 256 bytes. The lookup is valid only for inputs at least eight characters long.

## Separating lost context from training error

519/768 fits reached 300 iterations with ConvergenceWarning (177,165,177). All retained. Under uniform independent binary strings, count paths to each target state after 56 symbols, starting with one path at state zero and adding each state's count to both successors each round. For each eight-symbol suffix, sum counts ending accepted after that suffix. Call this integer c between 0 and 2^56. The optimal suffix-only decision gets max(c, 2^56 − c) correct. Sum over suffixes and divide by 2^64. This post hoc oracle uses target structure solely for diagnosis.

Mean oracle accuracy by block was 89.29%, 90.48%, 90.28%. Exact uniform M accuracy was 67.96%, 69.79%, 68.76%. Optimization, data and model choice can affect the latter gap. Even perfect suffix training leaves a context limit for this distribution. Next compare a learned recurrent control that can read every symbol.

## Costs and reproduction

Mean conversion for D was 9–17 µs. Fitting M including feature construction took 56–76 ms and fitting plus compiling L took 57–77 ms. Audit projections add shared archived R170 F construction (including selection) and 1, 100 or 10000 execution batches, excluding common preprocessing. At 100 batches D projects 2.71–2.97 ms and L 59.22–78.89 ms. At 10000 batches L projects 70.78–92.00 ms versus D 81.94–107.39 ms. These combine runs with uncontrolled clocks.

Xeon Platinum 8573C, GCC 14.2.0 -O3, Python 3.12.14, sklearn 1.8.0, NumPy 2.3.5. Single CPU thread. All six orders shuffled per task, 16 native calls per timed group using the same ASCII input, output checked after each group. Times include ctypes, encoding and writing labels. Audit mean_ns gives wall and thread CPU per batch, wall_ns gives min, median and max. Combined runner peak RSS 126204 KiB, no isolated peaks or energy. Independent checker regenerated disjoint inputs, verified all M logits' classifications against L and replayed all predictions. Its first invocation incorrectly unpacked catalogue metadata. Corrected to read the first two fields and reran without changing results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -O3 -Wall -Wextra -shared -fPIC $d/r171.c $d/r172.c -o "$tmp/lib.so"
python $d/r172.py "$tmp/run" "$tmp/lib.so"
python scripts/check_r172.py "$tmp/run" > "$tmp/audit.json"
```
