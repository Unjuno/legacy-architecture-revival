# R294 · Conflicts before the transition table is complete

**H02, H06 and H10 UNCERTAIN** at the registered +5 pp exact
threshold. The enhanced empirical beam improved exact recovery
in every block, but block 29403 had a 99% lower limit of +1.56 pp.
Keep catalogue consensus when the index is available. It recovered
the most languages and used the least local time in this run.

|Beam or reference|Target present /384|Exact /384|Word %|Mean local ms|
|---|---:|---:|---:|---:|
|B empirical resolved|144|92|84.66|11.25|
|E empirical extended|232|138|88.54|12.32|
|A learned resolved|174|109|86.32|11.32|
|L learned extended|256|146|89.72|12.40|
|C catalogue consensus|unmeasured|156|90.77|7.34|

E versus B fixed 49 and broke 3. L versus A fixed 41 and broke 4.
L versus E fixed 17 and broke 9 (+2.08 pp). No learned advantage
of five points was established. E and L each incurred about 1.08 ms
more local time than their resolved controls. Average expansions
including final rows were B 4687, E 4728, A 4672, L 4720. Each beam
scored 1020 unique transitions plus four repeated rows under 30 masks.

## Error mechanism

For each observed word, use the terminal state if resolved. Otherwise
use the first missing transition slot and the suffix after that slot.
Identical keys imply identical answers under every deterministic
completion. For each disjoint group at least the smaller of its positive
and negative counts must be wrong. Summing yields a lower bound in
errors. Discarding all unresolved groups recovers the old bound.
Finite beam width still permits pruning the target.

Post hoc [loss decomposition](losses.json) found 128 absent L targets.
Of 110 covered misses, 67 tied the chosen table on observed errors and
43 scored strictly worse. Even perfect tie handling with these pools
and this loss could recover at most 213/384. Next compare first minimum
against consensus on identical minimum-error sets, with the same
observations and no extra queries. Test downstream word accuracy as
well as language recovery.

## Reproduction

Run `bash scripts/replay_r294.sh /tmp/new294` with the R291 environment.
See [registration](../../research/R294.md), meta.json and the replay
script. The [first attempt](../r294_attempt1/README.md) stopped after
one task on a missing timer import. The fresh run used unchanged seeds.
R293 beam ordering was checked on one task per fit alongside independent
scalar replay for all four arms. Direct scoring checked 1572864 rows
and 1536 decisions. Separate tests passed 18432 bound comparisons.

Single pinned CPU, uncontrolled clock, batch one, int8 group balances
(max magnitude 40), int32 bounds, float32 network and float64 log scores.
Raw timings are ns. Cost arrays list mean, minimum, median, maximum ms
from acquisition through checked selection. Pool records retain R293
11-byte format with unused last byte. J denotes joint mask scoring.
C uses a different search budget and 714 ms index setup. Separate setup
and archived R181 training are excluded from local timing. No serving,
energy, peak memory, semantic or H1–3 evaluation in this synthetic cycle.
