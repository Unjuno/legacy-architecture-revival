# R532 · A second question transfers, with reversals

**UNCERTAIN on the 99% ceiling. PASS for the secondary 1 pp
transfer test.** [Plan](../../research/R532.md) 491b088b ·
[driver](../../scripts/r532.py) 5f18ff11 · [trees and hit counts](runs.jsonl)
· [summary and host](report.json) · [paired changes](changes.jsonl)

|Question policy|One reply %|Two replies %|Median tree build µs|
|---|---:|---:|---:|
|Closest balance|83.142|86.534|217|
|Exact extension split (subset DP)|83.098|86.443|444|
|MLP 50901|85.403|90.304|509|
|MLP 50902|85.189|89.988|490|
|MLP 50903|85.266|90.013|484|
|Group-aware unrestricted ceiling|94.502|98.916|diagnostic|

The three-fit mean at two replies was 90.102%, up 3.568 pp over
closest balance (paired 95% Hoeffding interval 1.446 to 5.690 pp).
At one reply the same policies averaged 85.286% and 83.142%.
The MLP used the R516 weights frozen before these draws. It selects
questions only. Every feasible response path ends in a classical
priority order computed from reachability. Once acquired, each
rule uses known signs and never calls a model. The second decision
uses 15 observations despite initial training at 14. Extension
split optimizes balance of possible orders, which need not maximize
agreement on the winner. The two-reply ceiling interval was
97.855–99.977%. R533 uses fresh draws to improve precision.

## What changed downstream?

The [descriptive audit](../../research/R532-transfer.md) compared
the same hidden orders and groups after replacing closest balance
with a frozen MLP. Both wrong 6.300%, newly correct 7.167%, newly
wrong 3.599%, both correct 82.935%. Raw changes are in this order
per graph and fit, summed over 32 groups and all compatible orders.
Normalize each row by its own total before averaging. Substituting
the original tree restores its original answers. Changes include
the effect of receiving different truthful answers.

## Measurement and verification

R531 conditional population. Graph index follows R509. Generate
32 signed groups per graph using independent Python streams
53201–53232, one sample without replacement from 256 bytes per
stream per graph. Integers count correct compatible orders. Divide
by the graph's n, average groups then graphs. A tree stores the
field priority rule and optional pair q. Branch order is forward
then reversed with impossible orientations removed. For each
possible first answer the oracle maximizes over the second question,
summing the largest winner vote count in each leaf. Add the two
branch values and maximize over first questions. Repeating an
answered question is equivalent to stopping. An oracle sees the
group before choosing. Its advantage includes this extra information.

Single pinned CPU, batch one tree, binary32 MLP, exact integer
posterior counts and binary64 averages. Uncontrolled sampled clock.
Timings cover complete policy trees including all possible answers,
validity checks, intermediate rules and leaf construction, one
measurement per graph per policy shuffled with seed 53200. Ranges
in report, including a 143 ms DP outlier. Oracle enumeration and
winner optimization took 7.42 s total. Tree costs exclude loading,
fitting (see R509), interaction latency and group evaluation.
No service speed, amortization, RAM or teacher gate is inferred.
MLP tree construction was more expensive here than closest balance.

    OPENBLAS_NUM_THREADS=1 python scripts/r532.py /tmp/new532
    OPENBLAS_NUM_THREADS=1 python scripts/transfer_r532.py /tmp/new532
    OPENBLAS_NUM_THREADS=1 python scripts/check_r532.py

Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 via R504.
The final command verifies the archive using direct recursive
partitions on the first draw of 32 graphs and recomputes the
aggregates. The transfer command independently replayed all
one- and two-reply policy counts from emitted trees. First choices
matched R509. This is a synthetic fixed-panel finding.
