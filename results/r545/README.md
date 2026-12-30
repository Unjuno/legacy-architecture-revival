# R545 · Matched supervised live question selection

**FAIL for a 2× classical speed advantage over compiled scoring.**
[Plan](../../research/R545.md) f79f11ba · [training](../../scripts/train_r545.py)
23f33f29 · [runner](../../scripts/r545.py) 5567ac03 · [training costs](train.json)
· [blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Scoring only changed|Accuracy %|Median ns per eight requests with acquisition|Packed bytes|Peak KiB|
|---|---:|---:|---:|---:|
|Classical plurality|98.749|2471|145140|4048|
|Compiled MLP|98.727|2437|161524|4068|
|Live MLP|98.727|3110|145528|4052|

Classical minus compiled accuracy was +0.021 pp (97.5% paired
interval −0.027 to +0.069). Paired compiled/classical latency ratio
0.999 (0.879–1.215), live/classical 1.348 (1.143–1.462). All
called the simulated oracle on 34.775% of groups. The small latency
difference between the first two medians is inconclusive. Prefer
the simpler classical score here. This H3 comparison isolates a
single component inside the same compressed classical pipeline.
It does not rank independent end-to-end architectures.

Each fit changed the chosen question on 138 of 32768 requests.
All changes were ties in classical score. Each corrected 20 and
lost 27 winners. [Audit exception](audit-note.md) records a
one-question difference between fits. Within every fit all live
and table outputs matched, including the question code.

## Inputs and supervision

The R544 seven-row table and R537 initial two questions are fixed.
For each candidate question, split the retained orders by answer.
The classical score is the sum of both branch plurality counts.
The neural inputs are total voters n, smaller branch size s,
its plurality a, and the other plurality b. Sort equal-size
branches by plurality. All are nonnegative integers at most seven.
No question is represented by s=a=0. Ties favor skipping then
the first missing pair. The same decoder chooses the lowest
candidate index with maximal votes for the observed answer.

Generate supervised outcomes by sampling a compatible hidden
order for each training task. Evaluate all 15 actions, including
skip. Each label asks whether the resulting prediction would
match the true winner. The hidden answer is unavailable to
the deployed scorer. A branch with no retained votes defaults
to the first candidate for counterfactual labeling. The 491520
training action labels occupy 74 keys. counts.npy rows are
frequency and correct count at 512n+64s+8a+b. Fit weighted
means by regression. Outputs are ranking scores, not calibrated
probabilities. Sixteen test action occurrences had unseen keys.
No training group recurred within the same test graph. The
graph panel is reused and the evaluation is synthetic.

Each .net stores 97 little-endian binary32 weights (input matrix,
output weights, hidden biases, output bias). Each .table holds
4096 binary32 scores. Training examples took 4.13 s to build,
per-fit training 5–16 ms and compilation about 1 ms. R544 graph
preparation and prior prefix calibration are additional. Native
timing includes the two stored and optional live answer lookups,
all vote features, scoring and decoding. The classical path
can omit unused branch sizes. No external delay. Shared R540
archive conventions with 21 blocks, min, ranks 5/11/17 and max.
The .bin streams contain question and winner bytes, gold.bin
contains true winners. Live computation uses 16 parallel hidden
units, ordered binary32 accumulation and disabled FMA.

## Reproduction from repository root

    bash scripts/build_r545.sh /tmp/b545
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/train_r545.py /tmp/new545 /tmp/input545
    python scripts/r545.py /tmp/new545 /tmp/input545 /tmp/b545
    python scripts/check_r545.py results/r545

Use new paths for new runs. Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0, scikit-learn 1.8.0. Independent permutation,
counterfactual and squared-error replay checked all training
counts, score tables and test bytes. The checker recomputes
summary statistics from the archived timing logs.
