# R530 · One-edge closure reuse

**UNCERTAIN at 1.10×.** [Plan](../../research/R530.md) fca0c601 ·
[code](../../scripts/graph_r529.hpp) a73a144c · [blocks](blocks.jsonl) ·
[summary](report.json) · [host](meta.json).

|Selector|Recompute ns|Incremental ns|Paired ratio (ranks 6–16)|
|---|---:|---:|---:|
|MLP|1327|1283|1.079 (1.015–1.110)|
|Levels|1320|1128|1.161 (1.028–1.327)|

[R528 conventions](../r528/README.md), one group of 64, R529 rows
versus delta. Keep the original observed graph for indexing the
question. Save its closure during selection. For a new edge from
node u to node v (integer IDs 0 through 7), every new path uses
that edge. Its start reaches u or is u and its end is v or reachable
from v. The prefix before the first use and suffix after the last
use are old paths, even for cycles. Union the suffix bits into
the qualifying rows. This changes the update from eight pivot
passes to one scan, with an extra saved matrix. No deletion support.

All 6400000 insertions matched recomputation, including self-loops.
All task replays matched. Both intervals include the practical
threshold. Keep R529 as the control. No new memory or quality claim.

    bash scripts/build_r529.sh /tmp/b530 delta
    python -S scripts/r528.py /tmp/new530 /tmp/b530 delta
    python -S scripts/check_r528.py
