# R525 · Group size alone does not explain the transfer failure

**UNCERTAIN.** [Protocol](../../research/R525.md) 14a6c4cc ·
[driver](../../scripts/r525.py) f2cda676 · [blocks](blocks.jsonl)
· [summary](report.json) · [host](meta.json)

The paired ratio of speed ratios (64 candidates versus 128) was
1.086 with rank interval 0.948–1.406. Neither stratum alone gives
clear evidence of the proposed sign pattern. At 64, the full-path
result differs materially from R523's 2.25× executor-only median
against vector tables. R523 specializes the loop for 64 candidates
and returns an index. R525 accepts runtime sizes, returns winner
values, includes acquisition and uses different graphs, candidate
sampling and memory layout. No single cause is identified.

|Candidates|Table / mask median|Rank interval|
|---:|---:|---:|
|2|0.947|0.904–1.063|
|4|0.929|0.823–1.015|
|6|0.925|0.874–1.120|
|12|1.066|0.898–1.108|
|16|0.887|0.774–0.953|
|32|0.949|0.897–1.101|
|64|0.999|0.876–1.102|
|128|0.906|0.834–1.015|

These eight intervals are descriptive and unadjusted. Keep the
vector tables for the mixed workload until a matched comparison
changes that decision. Next hold the R517 graphs and winner format
fixed and isolate static versus dynamic loop bounds and acquisition.

R524 software, CPU, flags, binary32 selector and tuple checks.
Each of 21 blocks has two shuffled processes. Each process warms
up on all inputs and separately times each size in matched shuffled
order, 32 passes of 512 graphs with eight groups per acquisition.
Records give elapsed ns and winner sum. Each summary array gives
min, ranks 6, 11, 16 and max. No memory gate.

    bash scripts/build_r524.sh /tmp/b525 strata
    python -S scripts/r525.py /tmp/new525 /tmp/b525
    python -S scripts/check_r525.py results/r525
