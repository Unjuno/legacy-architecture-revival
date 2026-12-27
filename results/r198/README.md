# R198 · Word-level stopping versus batch stopping

[Protocol](../../research/R198.md) b861e51. Fresh synthetic five-state languages with 48 observations and 5% independent label flips. Same acquisition and compilation as [R197](../r197/README.md). D directly uses the minimum-error candidate. T and B use the same packed likelihood vote. T resolves each of 64 words separately. B stops only when every word is decided. C copies D given strict majority, otherwise selects one retained table minimizing disagreements with T on 256 unlabeled probes. No external inference, attention or generative model.

### Independent verification

For a given word, assigning all remaining weight to either label gives the two extreme possible vote totals. The checker applies the first-table tie rule to both and records the first position at which they agree. The native implementation instead compares the signed margin against remaining weight. A word with a fixed decision never needs subsequent tables. The maximum depth in the batch is B's stopping point. A depth of one does not imply an accurate answer, only a fixed vote. Table-word evaluations count one candidate processing one word, not machine instructions.

### Reproduction on Linux x86 with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -DR198 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR198 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so" --r198
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python scripts/check_r188.py "$p/run"
python scripts/check_r198_depths.py "$p/run" "$p/bench.so"
python scripts/r188_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r196_cost.py "$p/run"
```

Single CPU thread for measurement, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Four rotated groups of 16 calls per task from ASCII through 64 labels, length 70, including ctypes. Resident uint8 tables, signed int64 votes. Median Linux VmHWM of three fresh processes per arm and block loading 256 models. Fixed bank padding affects size. Construction peak 285380 KiB. Cost projections in cost.json exclude shared catalogue setup (3.514 s), initial data (172 ms total), file handling and independent verification. No energy measurement. H1 and H3 not tested.

## H2 FAIL on speed

|Arm|Accuracy on 49152 words|Mean µs / 64|Bytes|Median of block peak medians KiB|Construction ms/task|
|---|---:|---:|---:|---:|---:|
|D direct|97.780%|10.95|11|624|9.459|
|B batch vote|98.212%|24.17|306|696|10.636|
|T word vote|98.212%|18.46|306|696|10.636|
|C compiled|98.138%|12.81|11|624|11.409|

C lost 0.073 pp relative to T and achieved 1.44× throughput. All three blocks missed twofold speed even at the favorable interval endpoint. All passed absolute teacher quality, transfer, peak and payload gates. Only 19803 established positive teacher gain. These results reject this deployment configuration. They do not establish a universal limit on table compilation.

|Seed|T minus D pp|C minus T pp|C/T time|T/B time|
|---|---|---|---|---|
|19801|0.171 [−0.330, 0.708]|−0.098 [−0.391, 0.183]|0.715 [0.524, 0.975]|0.801 [0.671, 0.966]|
|19802|0.476 [−0.018, 1.031]|−0.116 [−0.336, 0.104]|0.691 [0.552, 0.877]|0.659 [0.556, 0.792]|
|19803|0.647 [0.092, 1.428]|−0.006 [−0.183, 0.165]|0.675 [0.516, 0.891]|0.863 [0.721, 1.046]|

Paired bootstrap, 10000 task draws per block. Central 98.75% intervals except descriptive T/B at 95%. D and C share a kernel. Their timing difference is no evidence of an architecture effect. All timing inference is conditional on one machine session.

### Work and limits

The teacher processed 69552 table-word pairs versus 104064 under batch stopping, saving 33.2% of those evaluations with identical outputs. C processed 49152. With constant cost per table-word and no overhead, eliminating all extra votes would therefore give only 1.415× on these inputs. This is a work ratio, not a wall-clock upper bound. The majority shortcut already resolves 660 of 768 tasks using just one table. Do not extrapolate historical speed differences across unmatched seeds.

On the remaining 108 tasks, D scored 90.32%, T 93.39%, C 92.87%. Their mean times were 12.58, 55.25 and 14.00 µs respectively. The descriptive C/T speedup of 3.95× in this subset does not pass the population gate, and the subset teacher falls below 95%. Across all tasks C improved sampled accuracy over D on 45 and worsened it on 23, gaining 176 words, yet recovered 625 languages exactly versus 628 for D. No ensemble equivalence claim. Prefer D for exact recovery. No qualified crossover.

Independent enumeration verified the candidate sets, adaptive traces, packed teachers, disjoint probes and tests, and 196608 output labels. Untimed native word counts agreed with every independent bound, including 510 synthetic equal-weight cases spanning one through eight votes. R188, R196 and R197 audits reproduced byte for byte. See depths.json and cost.json for work counts and cost scenarios.

Next test whether an optimized table executor can reduce the cost of each word on its own. Apply the same kernel to D, C and T so that executor improvements cannot be mistaken for transfer. Preserve the unchanged semantic and full-population gates.
