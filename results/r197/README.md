# R197 · Compiling only unresolved votes

[Protocol](../../research/R197.md) 9092e7e. Repeat [R196](../r196/README.md) on 768 fresh synthetic tasks, 48 observed answers and 5% independent flips. D selects the first minimum-loss table. T is a classical likelihood vote over up to 16 candidates. U evaluates every vote as a reference. C copies D if it has a strict weight majority, otherwise selects the first candidate minimizing disagreement with T on 256 random length-70 probes. C uses one 11-byte table at runtime. No external inference, attention or generative model. H1 and H3 not tested.

### Exact stopping rule

For each word, let m be the signed int64 sum of votes seen so far (yes positive), and r the remaining nonnegative int64 weight. Final margins lie in [m−r,m+r]. If |m| exceeds r, the sign is fixed. If |m| equals positive r, a tie is possible, so stopping requires that the first label agrees with the current sign. T stops only when all 64 labels are fixed. This certificate is conservative because votes may be correlated. The maximum absolute sum is bounded by 16 times 19 to the power 12. Compilation skips all probes in the majority case because that table agrees with T on every word and has first priority.

### Linux x86 replay with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -DR197 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR197 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
cc -Wall -Wextra -O3 -shared -fPIC "$d/r197_count.c" -o "$p/count.so"
python "$d/r188.py" "$p/run" "$p/search.so" --r197
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python scripts/check_r188.py "$p/run"
python scripts/check_r197_prefix.py "$p/run" "$p/count.so"
python scripts/r188_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r196_cost.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Single CPU thread for timed work, four rotated groups of 16 calls per task from ASCII input through 64 labels including ctypes, resident uint8 tables. Three fresh processes per arm per block with 256 models loaded measure median peak VmHWM. Teacher storage includes fixed padding. Construction peak 285248 KiB. Projected costs in cost.json include mean task construction and repeated mean batch latency, excluding shared catalogue setup (4.019 s), data preparation (199 ms total), file handling and separate audits. No energy measurement.

## H2 UNCERTAIN

|Arm|Accuracy on 49152 words|Mean µs / 64|Bytes|Peak KiB, median of block medians|Construction ms/task|
|---|---:|---:|---:|---:|---:|
|D direct|98.216%|12.626|11|624|13.406|
|T optimized|98.486%|24.884|306|696|14.834|
|C compiled|98.440%|12.379|11|624|15.813|
|U unconditional|98.486%|181.450|306|see audit|same bank as T|

C achieved 2.01× T throughput by ratio of means, losing 0.047 pp. All blocks met absolute teacher quality, transfer, payload and peak criteria. None established either positive teacher benefit over D or twofold speed with the required confidence. No common gate failed at the favorable endpoint in all blocks.

|Seed|T minus D pp|C minus T pp|C/T time|
|---|---|---|---|
|19701|0.092 [−0.351, 0.525]|−0.110 [−0.598, 0.195]|0.499 [0.370, 0.687]|
|19702|0.269 [−0.006, 0.580]|−0.037 [−0.189, 0.104]|0.578 [0.436, 0.782]|
|19703|0.452 [−0.092, 1.071]|0.006 [−0.287, 0.308]|0.434 [0.329, 0.587]|

Central 98.75% paired task bootstrap intervals, 10000 draws per block. Timing variation includes heterogeneous vote lengths and one hardware session. Comparing these means to R196 cannot isolate the effect of implementation changes across different tasks.

### Mechanism and cost

T used 1626 table evaluations per sweep versus 12288 for U. Of 768 tasks, 662 needed one table and skipped probe compilation. Only 14 needed all 16. On the 106 without a strict majority, sampled accuracy was 90.98% D, 92.94% T and 92.60% C. This is a descriptive subgroup identifiable at construction. D and C agreed on every majority task. C improved sampled accuracy over D on 39 tasks and worsened it on 19, gaining 110 correct words. Exact product equivalence instead favored D by 643 to 642 languages. No exact equivalence claim for T.

Given the pooled means, C spends 0.979 ms more to build than T and saves 12.505 µs per batch, crossing over at 79 batches. This projection assumes stationary cost and acceptable quality. It is not a qualified deployment decision. D and C use identical kernels so do not extrapolate their small observed timing difference. Prefer D for exact reconstruction or low reuse. For word prediction, next measure an ambiguity-only transfer policy against a teacher that resolves each word independently, with a separate full-population gate and shared input batches. Avoid credit for processing already decided words.

Independent exhaustive replay verified shortlist digests, probes, weights, selections, disjoint evaluation inputs and 196608 native output labels. The untimed instrumented build matched all 768 independently derived stopping counts and passed eight tie-boundary cases. R188 and R196 analyses reproduced their archived audits byte for byte. H1 and H3 NOT_RUN.
