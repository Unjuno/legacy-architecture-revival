# R537 · Calibrated two-question prefix reaches 99%

**PASS for the conditional quality test.** [Plan](../../research/R537.md)
d9132b85 · [driver](../../scripts/r537.py) 95ef15da ·
[trees](trees.jsonl) · [held-out counts](test.jsonl) · [host and summary](report.json)

Mean winner accuracy **99.242%** (95% empirical Bernstein interval
99.194–99.290%) across 65536 fresh groups. After two initial replies,
38.109% of requests require a further comparison in expectation.
Skip the final question when it cannot improve the plurality hit
count. No cache is used. For 16 requests this implies 2 + 16 ×
0.38109 = 8.10 expected comparisons before caching. This trades
additional interactions for quality. The R535 blind limit excludes
access to this extra request-specific information.

## Construction

For each known graph independently sample 128 synthetic groups
without seeing future requests. Enumerate compatible orders using
only edges and signs. For every possible first split, choose the
second split separately in each branch to maximize the sum of
R536 live scores on calibration groups. Store just the prefix tree
before drawing test groups. A node stores the index of a missing
pair in the original lexicographic list followed by forward and
reverse children. Null means stop and invoke the live optimizer.
The live action depends on the current group and the two answers.
No hidden order, learned weights or external model is required.
This is classical per-graph search under a known prior. The graph
panel is reused. There is no inference to unseen graph families.

## Cost and limitations

Pinned CPU, R536 numerical conventions. Across 512 graphs, build
time including extension enumeration and prefix optimization was
35.264 s total, median 60.43 ms per graph (1.57–327.22). Evaluation
took 6.792 s total, median 11.74 ms per graph batch (1.74–118.00).
Batches vary in size. Timers exclude group sampling, disk I/O and
communication. Evaluation reuses rank matrices and partitions and
scores all possible answers. It counts hits without serializing
predicted winners. These are diagnostic costs. Online latency,
memory, teacher comparisons and amortization remain open. R536
used separate draws so cross-study gaps are descriptive.

## Verification

    OPENBLAS_NUM_THREADS=1 python scripts/r537.py /tmp/new537
    OPENBLAS_NUM_THREADS=1 python scripts/check_r537.py results/r537

No training subset recurred in the same graph's test draws. The
independent permutation audit reproduced the first eight optimal
trees and calibration counts and each graph's first held-out hit
and ask counts. All sample sizes, bounds and summaries checked.
Each test row stores per-draw order counts for hits and live asks.
Normalize by the corresponding tree's n. The interval conditions
on these fitted trees. Next benchmark an executable implementation
that emits actual winner bytes and charges all live selection work.
