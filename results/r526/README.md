# R526 · What did the index adapter cost?

[Plan](../../research/R526.md) 12949396 · [driver](../../scripts/r526.py)
3232b690 · [blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

**PASS for adapter overhead.** Median paired time ratios with rank
6–16 bounds where shown. Larger means the numerator took longer.

|Rule / bound|Table rescan / direct index|Rescan / mask index|Direct table / mask index|Table / mask byte|
|---|---:|---:|---:|---:|
|Given / fixed|3.165 (2.233–4.938)|2.841|0.861 (0.635–1.037)|1.037|
|Given / runtime|2.485|2.064|0.746|0.761|
|Full / fixed|1.146|1.124|1.027 (0.749–1.143)|1.004|
|Full / runtime|0.945|1.025|1.075|1.057|

Each block shares the same task order across 20 shuffled jobs.
For each of 512 tasks, the R517 Python tuple evaluator supplies
the expected rule, question and eight winners. Each group has 64
distinct bytes. All warmups matched the relevant fields and all
timed checksums agreed. Given jobs read only the rule and groups.
Full jobs acquire the rule with the binary32 MLP and simulated
answers. No file I/O or model loading is timed. One thread,
batch one, eight passes. Clock sampled, uncontrolled. Each job
uses one chunk even for runtime lengths. The measurement excludes
general multi-chunk dispatch. No separate RAM or energy claim.

Job suffixes tb/ti and mb/mi denote table and mask byte/index.
find converts the table winner back to its position by scanning.
Raw pairs are elapsed ns and sum. Summary arrays give minimum,
interval endpoints around median, maximum. Median full fixed
direct table time was 2215 ns per task versus 143 ns supplied.
The difference includes all acquisition and associated memory
effects. Static specialization alone did not restore a robust
twofold advantage. Timing noise precludes ranking near ties.

[Regression replay](regression/report.json) also passed all R525
output checks. The timing interaction changed from UNCERTAIN to
nominal PASS (1.151, 1.051–1.305) with the same seeds after
refactoring. This unplanned run is sensitive to host and build,
and cannot replace the original test.

    g++ -O3 -ffp-contract=off -mpopcnt -mssse3 -mavx512f -mavx512bw -std=c++17 -Wall -Wextra -Werror scripts/r526.cpp -o /tmp/r526
    python -S scripts/r526.py /tmp/new526 /tmp/r526
    bash scripts/build_r524.sh /tmp/verify526 strata
    python -S scripts/r525.py /tmp/new525check /tmp/verify526
