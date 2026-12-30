# R191 · Does likelihood allocation replicate?

[Preregistration](../../research/R191.md), 9df1bb9. **H06 UNCERTAIN.** At equal calls L gained 4.04 expected exact languages out of 384 over M (+1.05 pp). No block established the required one-point improvement. The direction replicated on fresh synthetic five-state topologies. Magnitude remains uncertain.

|Seed|L expected|M expected|Difference pp|Paired 95% interval pp|
|---|---:|---:|---:|---:|
|19101|122|119.875|1.66|0.00 to 3.45|
|19102|121|119.500|1.17|−0.47 to 2.90|
|19103|117|116.581|0.33|−1.28 to 2.34|

The [R190 design](../r190/README.md) adds eight questions to 32 of each 128 tasks, starting from 48. We simulated all extensions, then switched only allocation based on the 48-answer losses. Expectations average uniform cutoff ties. Intervals rerank 10,000 paired bootstrap samples per block. The three blocks share a catalogue and acquisition policy.

|Allocation|Expected exact|Realized exact|Selection ms|Realized extension ms|
|---|---:|---:|---:|---:|
|Random|329|330|0.02|17.84|
|Ties first|351.25|353|0.80|18.23|
|M top-two gap|355.96|358|0.88|19.34|
|L competitor mass|360|360|7.12|17.41|

Stopping recovered 317. Extending everyone recovered 365 with 3,072 extra questions versus 768 for L. L fixed 45 errors and introduced two. In both reversals (19103103 and 19103116), a correct one-error lead faced flips on additional answers 2, 3 and 5. Nine of 67 initial errors had no correct candidate among the 1,024. These are distinct limits of noisy acquisition and frozen candidate supply.

At truncation depth eight, assumed allocation error rates of 2%, 5%, 10% and 20% yielded 360, 360, 361 and 362 exact languages respectively. Integer weights use the odds base raised to eight minus excess errors, excluding gaps above eight and one leader. True flips and voting stayed at 5%. The primary depth-12 result matched depth eight at 5%. This sensitivity check cannot establish an optimal rate or robustness under a change in actual noise.

Times sum three single measurements for allocation and per-task simulated extensions selected by the realized order. L used about 4.31 ms more combined than M across 384 tasks. Shared scan and first extension averaged 9.61 ms/task. Setup took 3.043 s plus index and panel preparation. Peak runner RSS was 283152 KiB. See meta.json for hardware and versions. Same single-thread Linux CPU backend as R190, uncontrolled clocks, batch one with 128-task ranking, int64 scores. No repeated timing, external oracle price, or H2/H3 inference.

## Replay from root

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r191.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r190_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r190_analysis.py results/r190 | cmp - results/r190/audit.json
```

Shared replay dispatches by task key. Independent reconstruction verified all traces, shortlist hashes, losses, output equivalence and rankings. R190 analysis reproduced byte for byte. Next compare a learned allocation rule trained only on prior blocks against L on fresh tasks with identical candidate access and count all training and ranking costs.
