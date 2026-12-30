# R222 · Faster exact search with a larger preparation peak

**H02 PASS for warm shortlist construction** ([registration 2080e3a](../../research/R222.md)). On 384 new synthetic five-state tasks, both implementations returned identical ordered 1024-row outputs, including losses and ties. The query-major index took 1.818 s versus 4.083 s summed paired task medians. It requires AVX2 and more memory during conversion. No deployed inference or H1–3 decision.

|Seed|R185 mode 2 ms|Transposed ms|Speed ratio [95%]|
|---|---:|---:|---:|
|22201|1366.8|616.7|2.22 [2.07, 2.37]|
|22202|1292.9|584.9|2.21 [2.07, 2.36]|
|22203|1423.4|616.6|2.31 [2.13, 2.49]|

Each block sums 128 task medians over three paired passes with randomized order. Percentile intervals resample tasks 10000 times within block. Both arms include output allocation, Python/native call and serialization from an int32 trace, excluding audit hashing. One warmup per arm per block. [Summary](summary.json) includes ranges and standalone totals.

## How the result stays exact

Store endpoint bytes by query within blocks of 256 topologies. For each of 32 parallel topologies accumulate five signed counts, one per endpoint state. Each count is observed zeros minus ones at that endpoint. Predicting zero everywhere incurs one error per positive observation. Accepting a state changes loss by its signed count. Adding only negative changes gives a lower bound over all masks, including masks later excluded by minimality. All partial counts fit signed bytes for 40 observations. A topology whose bound reaches a full shortlist's cutoff cannot displace an earlier tie. Evaluate retained masks in ascending catalogue order and emit by increasing loss. This changes layout, bound evaluation and vectorization together. The experiment does not isolate their individual effects.

## Construction economics

|Isolated process|R185|Transposed|
|---|---:|---:|
|Common catalogue generation s|1.645|1.140|
|Additional preparation s|0.044|0.684|
|Persistent index capacity bytes|167063684|84723248|
|Peak RSS KiB|176040|206876|
|One pass over 384 tasks s|4.026|1.581|
|Sum including setup s|5.714|3.405|

Capacity counts native containers' reserved element storage and fixed panel key, excluding allocator overhead. Peak RSS rose 17.5% despite smaller retained storage because conversion constructs both layouts. Common setup uses the same code and its timing difference is not credited. Dividing the additional 0.640 s by mean paired warm savings gives an estimated **109 tasks** for reuse, conditional on this CPU session. Prefer R185 for tight peak budgets. Next build the query-major index directly while enumerating topologies and repeat isolated peak and cold measurements. The one-pass totals do not establish a twofold cold speedup.

## Reproduction

Xeon Platinum 8573C, uncontrolled clock, GCC 14.2 C++17, AVX2 and POPCNT for both arms, single runner thread, batch one, Python 3.12.14, NumPy 2.3.5. [Metadata](meta.json) is for reference acquisition only. Compare [baseline](baseline.json) and [transpose](transpose.json) for isolated process peaks. Independent three-process NumPy enumeration verified reference digests. All timed outputs matched these digests. Six repeated-word cases including all ties matched unpruned search and four invalid inputs were rejected. Reanalysis reproduced the summary byte for byte.

From repository root with prior results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mavx2 -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/ref.so"
python "$d/r222_inputs.py" "$p/run" "$p/ref.so"
python scripts/check_r190.py "$p/run"
g++ -std=c++17 -O3 -Wall -Wextra -mavx2 -mpopcnt -shared -fPIC "$d/r222.cpp" -o "$p/search.so"
for arm in baseline transpose paired; do
  python "$d/r222.py" "$p/run" "$p/search.so" "$arm" || exit 1
done
python scripts/r222_analysis.py "$p/run"
python scripts/test_r222.py "$p/search.so"
```
