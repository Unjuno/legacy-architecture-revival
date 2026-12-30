# R196 · Compiling a teacher after 48 observations

[Registration](../../research/R196.md) a4184be. Same [R188](../r188/README.md) comparison with eight active probes after 40 initial responses on 384 new synthetic binary languages. Per-call error probability 5%. D is the first minimum-loss candidate. T votes with noise likelihood weights over up to 16 shortlisted tables and dispatches directly to D when it holds a strict weight majority. U always votes, for diagnostics. C picks the first retained table minimizing disagreement with T on 256 unlabeled probes. All use the same observed answers. C and D execute one five-state table without attention or an external model.

## Replay from root on Linux x86 with POPCNT

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so" --r196
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python scripts/check_r188.py "$p/run"
python scripts/r188_analysis.py "$p/run" > "$p/run/audit.json"
python scripts/r196_cost.py "$p/run"
```

Single CPU thread, Xeon Platinum 8573C, uncontrolled clocks, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Each timed call includes ctypes and native processing of 64 ASCII words of length 70 through output labels. Four rotated groups of 16 calls per task, resident uint8 tables, signed int64 voting. Peak uses three fresh Linux processes per block per arm, 128 models each. No power measurement. Construction peaked at 283716 KiB. The cost scenarios add mean task construction to repeated mean batch latency. They exclude shared setup (3.315 s), initial synthetic preparation (104 ms across tasks), file I/O and independent verification. They are projections, not repeated long-run measurements.

## H2 UNCERTAIN despite favorable pooled means

|Arm|Accuracy on 24576 words|Mean µs per batch|Bytes|Median peak KiB across block medians|Construction ms/task|
|---|---:|---:|---:|---:|---:|
|D direct|98.254%|12.80|11|616|12.57|
|T optimized teacher|98.560%|35.47|306|656|13.90|
|C compiled|98.511%|11.94|11|616|20.36|
|U unconditional|98.560%|182.70|306|see audit|same bank as T|

C averaged 2.97× the throughput of T with a 0.049 pp accuracy loss. The registered decision requires uncertainty bounds per block. The teacher gain over D was inconclusive in all three. Only the middle block established the required speed ratio. All blocks met the teacher quality, transfer, payload and median peak gates. The teacher is a classical ensemble with padded banks. Smaller variable-length banks could narrow the memory contrast.

|Seed|T minus D pp|C minus T pp|C/T time|
|---|---|---|---|
|19601|0.281 [−0.281, 0.989]|−0.024 [−0.403, 0.220]|0.482 [0.289, 0.867]|
|19602|0.476 [−0.391, 1.514]|−0.049 [−0.330, 0.232]|0.254 [0.175, 0.396]|
|19603|0.159 [−0.415, 0.769]|−0.073 [−0.330, 0.110]|0.313 [0.211, 0.511]|

Paired task bootstrap, 10000 draws per block, central 98.75% intervals. Shared hardware session, synthetic sampling and known catalogue limit generalization. The same native function executes D and C. Their small timing difference cannot support an architectural claim.

### Where transfer matters

On 334 tasks a single candidate controlled the vote. C always returned D there. On the remaining 50, D scored 89.84%, T 92.19% and C 91.81%. This descriptive split is available at construction time. C changed 33 tables, improved sampled accuracy on 19 tasks and worsened it on eight versus D. It added 63 correct words overall yet recovered 322 complete languages versus 323 for D by product equivalence. Sampled word accuracy and exact reconstruction favor different choices. Ensemble equivalence was not assessed.

C adds 6.461 ms over T to build, including avoidable work on dominant tasks. Dividing by the observed 23.53 µs saving per batch gives a conditional crossover near 275 batches of 64, assuming stationary timings and accepting pooled quality. This is not a qualified adoption threshold. See cost.json for projections. Prefer D for exact recovery or low reuse. Next preregister a larger independent comparison that bypasses compilation on dominant tasks and tests a teacher that stops voting once the remaining weight cannot change the result. Keep the full population and D control.

Independent replay verified catalogue membership, trace, weights, disjoint probe and test inputs, compiled choices and all 98304 native predictions. R188 analysis still reproduces its archived audit byte for byte. H1 and H3 NOT_RUN.
