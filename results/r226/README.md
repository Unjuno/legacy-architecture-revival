# R226 · Candidate coverage versus choice under matched information

[Registration cc4ae37](../../research/R226.md) · [summary](summary.json). Fresh synthetic evaluation, 384 five-state binary languages, three fits and three disjoint blocks. Exactly 40 common noisy observations per task. No active follow-up. Selection uses the first minimum in catalogue or draw order.

|Route|Exact by block /128|Target in retained set /384|Length-68 accuracy|Mean warm ms per task|Setup plus 128 tasks, s by block|Peak KiB range|
|---|---|---:|---:|---:|---|---|
|B R222|57 / 51 / 55|375|88.96%|4.878|1.529 / 1.579 / 1.260|202584–202684|
|V R225 combined|57 / 51 / 55|375|88.96%|5.595|1.250 / 1.762 / 1.539|202344–202648|
|D greedy R181|0 / 0 / 0|0|61.87%|1.184|0.162 / 0.180 / 0.127|129240|
|G learned proposals|0 / 2 / 0|4|74.36%|17.255|2.011 / 2.138 / 2.494|129240|
|U uniform proposals|0 / 0 / 0|0|71.14%|20.965|2.344 / 2.039 / 3.667|129240|

**H02 FAIL** at 10% savings. V/B summed time ratios with paired 95% intervals were 1.137 [1.052,1.228], 1.032 [0.952,1.115], 1.299 [1.172,1.438]. All rankings matched. R225 interleaved five repeats and timed the scan alone. This run changed tasks, timing scope and scheduling together. A separate process per block and route permits RSS measurement but confounds route with VM load. Bootstrap intervals omit that variability. Recheck by interleaving B/V on these inputs before attributing the reversal to code.

**H10 UNCERTAIN** under the registered degeneracy rule. G versus U had two wins, no losses and 382 ties. Block gains in points were 0 [0,0], 1.56 [0,3.91], 0 [0,0]. H08 diagnostic D emitted executable tables in all cases but recovered no language. G missed 380 targets before final selection. Even ideal selection within its retained pool could recover only four. B missed nine before selection and lost 212 at selection. Test additional discriminating observations for B. For G change proposal coverage before tuning reranking. Neither result establishes historical causes or a limit for larger generators. H1–3, teacher gates and quality-matched break-even remain open.

## Accounting and verification

One timed path includes query sampling and noisy simulation, encoding, construction, validation and serialization to 11 bytes, and 100 held-out words via the same Python byte-table interpreter. No generator calls in serving. Excludes imports, evaluation input generation, equivalence checks, hashing and logging. B/V build an 84,723,248-byte index. D/G load 290,524 bytes of float32 parameters. [Historical R181](../r181/meta.json) data generation took 2.455 s plus 5.995 / 5.276 / 5.086 s per fit. Charging a standalone fit including data adds 7.54–8.45 s once or 59–66 ms per task over 128. These historical costs are separate from current setup. G/U have equal draws. Exhaustive search has a different budget and native backend. Energy and human maintenance costs unmeasured.

Each seed JSON holds targets and order. Per-arm JSONL records timings in ns, observations, zero-based retained rank (-1 absent), predictions as executable tables and scores. Meta files include setup, shared interpreter process peak and versions. Single thread, batch one, uncontrolled clock, GCC 14.2.0 AVX2, SciPy 1.17.0. Independent partition refinement agreed with product traversal on all 1,920 outputs. Analysis checks exclusions, identical traces, coverage and timing arithmetic. Repeat analysis matched byte for byte.

## Reproduce from root

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" -o "$p/search.so"
python "$d/r226.py" "$p/run" "$p/search.so"
python scripts/r226_analysis.py "$p/run"
```
