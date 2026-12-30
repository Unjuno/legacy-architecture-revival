# R544 · Locked seven-row replication

**PASS versus full classical enumeration on this panel.**
[Plan](../../research/R544.md) 5432e34f · code efe86883 ·
[blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Metric|Full|Up to seven rows per leaf|
|---|---:|---:|
|Accuracy %|99.246|98.834|
|Median ns per acquisition and eight requests|5236|2425|
|Median process peak KiB|4408|4048|
|Packed graph bytes|513030|145140|
|Requests with a live question %|38.000|36.078|

Paired speed 2.175× (2.041–2.340). Loss 0.412 pp (0.279–0.545).
68 incorrect decisions became correct and 203 correct decisions
became wrong. Of the losses 43 skipped a live question, 130
changed to another live question, 30 retained the question code.
All 32768 predictions per arm, gold labels and timing summaries
passed independent replay. See [R540 conventions](../r540/README.md)
and [R541 selection](../r541/README.md).

The representation preserves enough information here to meet the
relative margin. Absolute accuracy is below 99%. Use the full table
if that absolute threshold is required. Offline selection cost
311.84 ms versus 10.06 ms. Median native packing 0.062 versus
0.238 ms. At these medians the additional build cost is about
302 ms. Dividing by 2.811 µs saved per eight-request task gives
roughly 107000 acquisitions per panel rebuild to break even.
This is a projection from one Python build per arm. Common graph
enumeration (698 ms) and R537 calibration cancel in this comparison.
Real answer delays, updates and changed task mixes could alter it.

This repeats R543 with fresh tasks and timing order on the same
CPU and synthetic graph panel. Both arms use the same classical
backend with simulated answers. No outside model contributes at
inference. This does not test transfer from a strong teacher.
Next compare the compressed policy to a learned control observing
the same questions, charging feature preparation and live selection.

    bash scripts/build_r539.sh /tmp/b540
    OPENBLAS_NUM_THREADS=1 python scripts/r540.py /tmp/new544 /tmp/b540/bucket 544
    OPENBLAS_NUM_THREADS=1 python scripts/check_r540.py results/r544
