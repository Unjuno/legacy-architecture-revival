# R182 · Sequential search recovered 293 languages, 282 without the network

**UNCERTAIN** for the [registered three-point gain](../../research/R182.md) (ed1f507). The learned priority G improved 19 outcomes and broke eight against C, leaving 357 unchanged. The net gain was 2.86 points. Every block interval includes zero. This is an exploratory replay of the R180 split with frozen R181 weights. H2 and H3 NOT_RUN.

|Block|C exact|G exact|G minus C pp [95%]|Wins / losses|
|---|---:|---:|---|---|
|18201|91|93|1.56 [−2.34,6.25]|5 / 3|
|18202|94|99|3.91 [−0.78,9.38]|8 / 3|
|18203|97|101|3.13 [−0.78,7.81]|6 / 2|

Each block contains 128 tasks. Paired task percentile bootstrap, 10000 draws per block, conditional on the fitted model, observations and query policy. All rows below use the same initial 40 responses, 16 active calls, shared 5% flip schedule and 1024 final candidates. Adaptive words can differ.

|Construction|Target retained /384|Exact /384|Exact %|Uniform length-68 %|
|---|---:|---:|---:|---:|
|[R181 independent G](../r181/README.md)|5|5|1.30|76.00|
|C sequential classical|282|282|73.44|96.48|
|G sequential learned priority|294|293|76.30|96.59|
|[R180 exhaustive W](../r180/README.md)|375|368|95.83|99.64|

The jump from five to 293 combines sequential expansion, observation scoring and enumeration of acceptance masks. Only the C/G comparison isolates the learned priority. W remains preferable for exact recovery on this grammar. These methods generate tables for a fixed executor. No learned calls are needed to execute the resulting 11 bytes.

## Where the target disappears

Both searches expand canonical transitions in BFS order. Partial paths ending in the same state must share a label. For each resolved endpoint count the minority observations as unavoidable errors. C scores four per error plus one per unresolved path. G adds a penalty from R181 transition probabilities, with no learned acceptance bits. Keep the lowest 256 scores after each of the first nine edges. Both arms expand 1280 full topologies, then score 30 nonconstant masks each. Keep minimal tables in ascending disagreement order, breaking ties lexically. Only the independent audit uses the complete catalogue.

|First discarded edge|6|7|8|9|Lost at final selection|
|---|---:|---:|---:|---:|---:|
|C|13|67|16|6|0|
|G|8|60|15|7|1|

Every surviving true topology yielded a retained correct table. The seventh edge accounted for two thirds of G's 90 missing targets. Post hoc, freezing C's depth-six survivors and removing only the unresolved penalty at depth seven saved 52 prefixes and lost 38, with 266 surviving both and 15 failing both. These are intermediate outcomes, not final recoveries. Next test a larger beam only at this bottleneck on fresh topologies, keeping the final candidate count fixed.

## Costs and verification

Xeon Platinum 8573C, uncontrolled clock, one CPU thread, GCC 14.2, CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. One randomized-order timing per task and arm, batch one. Float32 model, integer priorities and transitions, float64 evaluation. Combined peak RSS 130568 KiB. Time from archived observations to packed table includes simulated additional replies. Excludes initial queries, loading, logging, verification and deployment. G also requires [R181 supervision and one fit](../r181/README.md) (7.54–8.45 s before amortization) and 1.09–11.17 ms loading per fit. All fits previously reached the epoch cap. No quality-qualified break-even or intrinsic speed claim.

|Arm|Mean input and priority ms|Mean beam ms|Mean active stage ms|Total ms mean [min, median, max]|
|---|---:|---:|---:|---|
|C|0.05|16.77|23.31|40.53 [28.67,38.79,105.60]|
|G|0.28|16.51|22.45|39.63 [30.69,38.84,67.40]|

The checker independently filtered full canonical prefix sets using maximum edge indices on each path. It reconstructed all 768 ordered shortlist digests, expansion counts, query choices, responses and selected tables. Product equivalence agreed with canonical equality. runs.jsonl contains traces, models, counts, timings and digests. scores.jsonl records first lost edge (zero if retained), inclusion and exact and length-68 outcomes. local.jsonl covers only the 371 C tasks reaching depth seven.

## Replay from repository root

Use archived R180 and R181 inputs. No external model or API required.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -O3 -shared -fPIC "$d/r182.cpp" -o "$p/beam.so"
python "$d/r182.py" "$p/run" "$p/beam.so"
python scripts/check_r182.py "$p/run" > "$p/run/audit.json"
python scripts/r182_penalty.py "$p/run"
```
