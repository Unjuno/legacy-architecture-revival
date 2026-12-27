# R199 · Two symbols per transition

[Protocol](../../research/R199.md) 3e96564. **Execution target UNCERTAIN. H2 FAIL.** On 768 frozen [R198](../r198/README.md) models and 49152 new words, grouping symbols reduced mean teacher latency by 14.2% and increased compiled latency by 4.2%. The compiled paired table achieved 1.25× teacher throughput with a 0.047 pp accuracy loss. No block supported the required twofold speed even at its favorable interval endpoint.

|Model|Accuracy|Single µs|Pair µs|Bytes|Median peak KiB, both kernels|
|---|---:|---:|---:|---:|---:|
|D direct|97.813%|11.67|14.03|11|624|
|T word-stopping teacher|98.142%|18.03|15.47|306|696|
|C compiled|98.096%|11.91|12.41|11|624|

D and C execute the same code within each method. Differences between their timings should not be interpreted as an algorithmic advantage. The new test words were disjoint from compilation and previous test words within task. This is conditional on known models. No new construction or training was performed. See R198 for historical offline costs.

### Paired time ratios

|Model block|c/C|t/T|c/t|
|---|---|---|---|
|19801|0.940 [0.796,1.107]|0.796 [0.682,0.936]|0.765 [0.636,0.921]|
|19802|1.064 [0.916,1.237]|0.842 [0.729,0.986]|0.795 [0.665,0.951]|
|19803|1.121 [0.923,1.353]|0.942 [0.787,1.138]|0.845 [0.688,1.029]|

Lowercase denotes paired execution. Central 97.5% intervals for the first two columns, 98.75% for c/t. Each uses 10000 paired task bootstrap samples seeded by block plus 100. The first c/C interval barely includes 0.8, so the registered common failure rule for the 20% engineering target did not fire. H2 quality, transfer and memory gates passed, teacher gain remained uncertain. In audit.json the speed flags track c/C and t/T. H2 flags track c/t, absolute quality, gain, transfer, peak and payload respectively. H1 and H3 not tested.

### Mechanism

A temporary 20-entry table maps each of five states and four binary pairs to the result of two successive transitions. For state h and symbols a,b in {0,1}, lookup index 4h+2a+b returns the state after a then b. Applying it 35 times processes a length-70 word. Each call includes table expansion, ASCII validation, pair encoding, transitions and labels. The teacher shares the encoded word across candidate evaluations, retaining the R198 stopping rule.

Exploratory subgroups based on a strict majority available before queries show different tradeoffs. On 660 majority tasks teacher latency rose from 12.17 to 13.35 µs. On the other 108 it fell from 53.86 to 28.44 µs. Reuse across candidates is a plausible explanation. Validation, encoding and state updates were not timed separately. Next test a dispatch policy using single-symbol execution for a single table and pairs for unresolved votes on fresh structures. Keep both fixed kernels as controls.

### Linux reproduction from root

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cc -DR199 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak" --r199
python scripts/r199_analysis.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clocks, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Single thread, resident uint8 models, int64 votes. Batch 64 including ctypes, six rotated groups of 16 calls per task. Three fresh processes per arm per block with 256 models for peak VmHWM. No energy measurement. Independent Python execution of every teacher vote and both tables reproduced all 294912 output labels. Reanalysis reproduced scores, audit and subgroup files byte for byte.
