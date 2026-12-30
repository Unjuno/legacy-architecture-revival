# R185 · Reusing 24 common probes reduced warm build time by 18.1%

**PASS for Z versus P** under the [preregistered H02 rule](../../research/R185.md) (f93fcc5). All 1152 builds matched the independently checked [R183 W](../r183/README.md) ordered shortlist digest, 16 active responses and queries, winning rank and exported table. Each route retained 376 targets and recovered 365/384 exactly. Accuracy and the deployed 11-byte table are unchanged. This is an offline construction result. H2 and H3 NOT_RUN.

|Arm|Mean ranking ms|Mean active ms|Mean total ms|Total ms min / median / max|384 builds with setup, s|
|---|---:|---:|---:|---|---:|
|P original R184 bound|18.44|15.48|33.93|20.59 / 32.66 / 69.79|16.444|
|M precomputed masks|12.68|15.59|28.28|18.21 / 26.82 / 72.14|14.298|
|Z masks and early bound|12.33|15.45|27.79|15.08 / 26.62 / 78.63|14.107|

|Block|Z / P total [95%]|Z faster /128|M / P total [95%]|Z / M ranking [95%]|
|---|---|---:|---|---|
|18501|0.828 [0.806,0.852]|118|0.831 [0.811,0.853]|0.979 [0.933,1.029]|
|18502|0.834 [0.810,0.859]|115|0.843 [0.821,0.866]|0.980 [0.923,1.039]|
|18503|0.794 [0.764,0.826]|120|0.826 [0.791,0.863]|0.957 [0.888,1.030]|

Each primary upper bound is below 0.90. Paired percentile intervals use 10000 resamples of 128 tasks within each block, conditional on the trace set and a single hardware session. The other contrasts are descriptive. Most of the gain was present with masks alone. All three Z / M ranking intervals include one. The evidence supports retaining the masks on recurring panels. It does not establish that testing the bound twice is necessary.

## Mechanism and limits

Each five-state topology gets five uint32 masks. Bit i marks whether common probe i ends at that state, for positions 0 through 23. M copies these masks into the low bits of the existing 64-bit observation sets and gathers positions 24 through 39 normally. Z first checks the [R184 minority count](../r184/README.md) on those 24 bits. Adding observations cannot decrease either label count at any endpoint, so the partial bound cannot exceed the complete bound. Lexical traversal and the filled-list rule preserve ties. Cached modes reject a different panel order. Duplicate words still have separate observation positions.

Z avoided suffix reads on an average 34253 of 106618 visited topologies, replacing some reads with extra population counts. All routes scored the same 116659 languages on average. The common catalogue took 3388.71 ms to prepare and the group index 27.72 ms. The mask vector reserved another 3213500 bytes (160675 topologies times five 4-byte masks), plus a fixed 24-element key. Mask setup took 20.04 ms. Dividing by the mean saving per task and rounding up gives four tasks for either M or Z. This is an estimate for reuse with an unchanged panel and catalogue, excluding memory cost. Batch totals add each required setup once. Combined process peak RSS was 271804 KiB. The high-water mark cannot resolve per-arm memory differences.

## Reproducibility

Use the archived R183 traces, R184 counters and R152 panel. One timing per task and arm, randomized by task key, single thread, batch one, Intel Xeon Platinum 8573C, uncontrolled frequency, GCC 14.2 with POPCNT, CPython 3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0. Integer masks and tables. Timing starts with the 40 stored observations and covers ranking, array conversion, active selection including simulated replies and table packing. It excludes initial acquisition, setup, audit, logging and deployment. No power measurement. P is rerun in this session. Cross-cycle timing ratios would mix sessions.

runs.jsonl and meta.json follow R184. Counter six is the number of early topology rejections. The checker verified the first five counters against R184 P on every task. audit.json contains the warm build, scan and active times in that order in mean_ms and range_ms (minimum, median and maximum rows). The additional tests matched independent full rankings for repeated and conflicting observations in all three modes, rejected invalid panel bindings and labels, and passed the R184 edge suite.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" -o "$p/lib.so"
python "$d/r185.py" "$p/run" "$p/lib.so"
python scripts/check_r185.py "$p/run" > "$p/run/audit.json"
python scripts/r185_edges.py "$p/lib.so"
python scripts/r184_edges.py "$p/lib.so"
```

Active selection now takes more time than ranking. Next isolate the value of computing only the top voters' response vectors, with an equally optimized full-vector control and identical tie handling.
