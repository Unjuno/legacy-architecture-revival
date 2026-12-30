# R528 · Single-use filtering with acquisition

**FAIL for twofold speed.** [Plan](../../research/R528.md) b0d9c76d ·
[driver](../../scripts/r528.py) fee24ba5 · [raw](blocks.jsonl) ·
[summary](report.json) · [host](meta.json).

|Selector|Table ns|Mask ns|Paired table/mask median (ranks 6–16)|
|---|---:|---:|---:|
|Binary32 MLP|1954|2012|0.971 (0.869–1.087)|
|Integer levels|1774|1815|1.094 (0.937–1.154)|

One 64-candidate group per acquired rule. Replacing both MLP and
table with levels and mask gave 1.094 (1.032–1.213), exploratory.
Ratios are computed within blocks before taking medians. The R527
kernel observation did not transfer. That test also used a fixed
bound, replacement sampling and index output. The shared acquisition
path is a candidate for improvement. This result does not isolate
which acquisition step costs most.

## Measurement conventions for R528 and R529

R517 simulated signs, 14 initial comparisons, one selected question
and answer, closure, eight-byte rule construction, optional table
build and byte winner. Three R516 fits or corresponding R513 levels,
no refitting. Single CPU thread, batch one, clock uncontrolled.
Model loading, data creation and I/O excluded. No separate memory,
energy or offline cost measurement. Levels already exceed the
binary32 payload budget (R521). No real semantic teacher comparison.

Each raw block contains four shuffled processes. Each job maps
candidate count to [elapsed ns, winner sum] for 32 passes of 512
tasks after full Python tuple replay. All answers matched, including
the selected question and rule. Summary vectors are min, ranks
6, 11, 16, max over 21 blocks. Graphs recur across blocks. Only
timing uncertainty is estimated. No new quality inference.

    bash scripts/build_r524.sh /tmp/b528 strata
    python -S scripts/r528.py /tmp/new528 /tmp/b528
    python -S scripts/check_r528.py

Last command verifies both archived runs.
