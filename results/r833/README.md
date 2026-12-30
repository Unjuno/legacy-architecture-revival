# R833–834 | Memory of resident reverse indexes

The [hybrid layout](../../experiments/faustus_minimal/column_queries.py) stores short predecessor sequences as tuples. On the ninth entry it switches to a list and freezes the result after the edge scan. R832 measured Python allocation during one session. This cycle checks the Linux process footprint when many compiled plans and their source caches stay resident.

## R834 · Ownership of source data

[Protocol](../../research/R834.md) e0d0d693, [results](../r834/summary.json). Same input stream in four new processes per seed. Each stream alternates degree 14/18 and cycles redirection probabilities 0/25/75% with seed-dependent phase. The table gives mean absolute RSS in KiB, in the same condition order as the arrays in the JSON summary.

Plans | Drop, list | Drop, hybrid | Keep, list | Keep, hybrid
---|---:|---:|---:|---:
0 |11361.50|11361.25|11360.50|11361.25
1 |12007.00|11932.50|12006.00|11932.50
16 |14734.50|13446.50|22537.25|21244.75
64 |22612.75|17438.25|55891.75|50721.00

**PASS** for the hypothesis that keeping originals reduces percentage savings by at least five points. At 64 plans the reduction fell from 22.88% to 9.25%, a paired difference of 13.63 percentage points (95% interval 13.58–13.68). Absolute differences stayed similar at 5174.50 and 5170.75 KiB. The denominator changed substantially. Do not count releasing originals as a benefit of the layout itself. Retain source data where needed for editing, provenance or future grammar changes. Weak-reference tests check that the compiled plan can answer new targets after releasing the graph dictionary and input edge lists. The plan still references node IDs and does not reflect later edits.

## R833 · Concentration by process

[Protocol](../../research/R833.md) 3a098750, [results](summary.json). Original graphs released. Each process has one redirection probability. Mean absolute RSS in KiB.

Plans | Redirection | List | Tuple | Hybrid
---|---|---:|---:|---:
1 | Equal mixture |12049.92|11997.58|11975.67
16 | Equal mixture |14718.42|13495.17|13439.83
64 | 0% |25550.00|18344.75|18344.50
64 | 25% |23496.75|17593.75|17527.50
64 | 75% |18812.50|16670.25|16653.25
64 | Equal mixture |22619.75|17536.25|17508.42

**PASS** for at least 10% reduction in both metrics at 64 plans. The hybrid/list RSS ratio was 0.7740 (97.5% interval 0.7738–0.7743). Mean VmHWM at the final checkpoint was 22620.33 vs 17509.67 KiB, ratio 0.7741 (0.7738–0.7743). Savings varied with concentration. At one plan the RSS difference was only 74 KiB. Tuple and hybrid resident footprints were close, consistent with identical final predecessor sequences. The reason to prefer hybrid under uncertain fan-in is the bounded copying demonstrated in R831–832.

For a static, dense-ID workload with many indexes and permission to discard input graphs, prefer hybrid over lists here. For frequently revised graphs, next measure rebuild time and peak memory while old and replacement plans coexist. This experiment did not test concurrent updates.

## Reproduction and limits

Replayed R832 summary byte-identically. R833 uses seeds 83301–83316 and R834 uses 83401–83416. Each fresh CPython 3.12.14 process holds 64 independent 384-node synthetic plans at completion. Every graph uses uniform outgoing degree 14 or 18, random R589 primitives and inverse flags, and a randomly designated destination for redirection. Every plan receives six marker origins and one batch of six Boolean probes, one per label with Reference Resolution always aimed at the designated node. The child retains plans, source caches and answers. Collection before checkpoints is explicit. The list arm uses lazy list allocation. Integer masks throughout. No scientific libraries in measured children. For the parent checks use requirements.txt scientific packages.

Linux on AMD EPYC 9V74, CPU 2 pinned, one sequential child at a time with hash seed 0, uncontrolled frequency and host load. Values are KiB from smaps_rollup Rss and process status VmHWM sampled separately. VmHWM includes import, construction and input graph lifetimes up to the checkpoint, with Linux accounting granularity. It does not isolate the transient cost of freezing. RSS includes shared pages and allocator-retained memory. All ratios use absolute means, no interpreter baseline subtraction. One process per condition per seed. JSON summaries include medians and ranges. Intervals use paired whole-seed percentile resampling, 10000 draws with study number as seed. These intervals do not quantify hardware or allocator variation. No latency, power or natural language inference test here. H1/H2/H3 relative to neural methods remain NOT_RUN.

Audit note. The R833 first launch overlapped an edit of the shared child helper adding an optional list for R834. All 144 original rows and their separate replay summary remain under [excluded](excluded/summary.json). The gate uses only the full rerun after the helper was frozen at 83d69a61. R834 used the updated helper throughout. Parent verification regenerates every graph and checks all child responses against independent path languages. The 208 included children executed 13312 plans over 4096 distinct graph instances across the two studies. No children from the excluded run contribute to estimates.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for i in 833 834; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  taskset -c 1 python scripts/check_r$i.py "$D/$i"
done
python scripts/test_resident_layouts.py
python scripts/test_byte_columns.py
```
