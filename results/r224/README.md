# R224 · Reuse reduces setup but misses the twofold job target

**H02 FAIL** for compact reuse versus [R223 D](../r223/README.md) on 128-task jobs under [registration f64f02a](../../research/R224.md). Reuse was faster in all three block medians. All upper bounds fell below 2×. Prefer compact files when several jobs reuse this exact catalogue and storage matters. For a single job, building directly avoids the offline generation charge.

|Method|File bytes|Setup s|First scan ms|128 scans s|Cold job s [range]|Peak KiB|
|---|---:|---:|---:|---:|---:|---:|
|D direct|0|0.544|6.32|0.609|1.149 [0.984, 1.630]|105072|
|C compact|2249459|0.259|7.41|0.557|0.916 [0.724, 1.214]|105060|
|F full|84401907|0.226|7.91|0.617|0.906 [0.731, 1.326]|107160|

Separate medians over nine isolated jobs per method. First scan is included in the scan sum. All three use the same 84723248-byte in-memory layout. The 37.5-fold file size difference does not translate to a comparable RAM difference. The small C versus F time difference is descriptive only.

|R222 block|D / C job time [95%]|Estimated jobs to recover C / F creation|
|---|---:|---:|
|22201|1.218 [1.126, 1.317]|5 / 7|
|22202|1.204 [1.162, 1.316]|5 / 3|
|22203|1.507 [1.411, 1.601]|3 / 4|

[Offline generation](manifest.json) took 0.808 s plus 0.038 s compact or 0.218 s full for packing, hashing, writing and fsync. Each estimate charges this full one-time cost divided by the block median saving versus direct and rounds up. It assumes unchanged files, repeated 128-task jobs and similar cache conditions. Cold means fresh processes. File system cache was uncontrolled and files were created immediately before the experiment. No disk-cold or deployment inference claim. The intervals resample paired tasks, conditional on the observed setups. See [job summaries](summary.json) and [randomized sequence](sequence.jsonl).

## Format and checks

Nine-byte version and format header followed by 160675 ordered records of ten byte transitions and one little-endian uint32 validity mask. F appends the R222 blocked endpoint bytes including padding. C expands from parent states in blocks of 256. Timed setup includes reading the local manifest and checking file size, header, payload SHA-256 against that manifest, transition bounds and mask sentinel bits. Use a trusted manifest. All 3456 results matched independent R222 shortlist digests. [Separate audit](audit.json) verified every topology, endpoint and mask in both loaded indexes against R177 and rejected compact copies with size, header and payload changes. Reaggregation was byte-identical.

Scanning remains the largest median stage. Next compare blocked traversal against a layout that stores only endpoints needed for the task, charging any extra gathers. No H1–3 decision.

## Reproduction

One thread, batch one, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2 AVX2 and POPCNT, Python 3.12.14, NumPy 2.3.5. Same byte and integer precision as R223. No warmup. Process launch, imports, historical task loading and output audit hashes excluded. Files are regenerated outside the repository. From root with R222 traces:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mavx2 -mpopcnt -shared -fPIC "$d/r224.cpp" -o "$p/search.so"
python "$d/r224.py" "$p/run" "$p/search.so" "$p/cache"
python scripts/test_r224.py "$p/run" "$p/search.so" "$p/cache"
python scripts/r224_analysis.py "$p/run"
```
