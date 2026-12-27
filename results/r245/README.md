# R245 | More correct candidates, weak transfer

**H11 UNCERTAIN** under [81b8955 with count correction](../../research/R245.md).
On the 685 R244 tie-policy tasks with a strict initial teacher majority,
widening the vote changed 96 of 43,840 word predictions. Even if every
change helped, the gain could only reach 0.219 pp on this replay.
In fact 66 errors were corrected and 30 introduced (+0.082 pp).
Compiled accuracy gained just three words (+0.007 pp). The 83 remaining
tasks lost eight teacher words and gained five compiled words.

|Majority panel|Tasks|Teacher change pp [95% paired]|
|---|---:|---:|
|24201|230|−0.054 [−0.340,0.177]|
|24202|232|+0.101 [−0.007,0.249]|
|24203|223|+0.203 [0.028,0.476]|

All tasks, same observations and top-16 compilation options throughout.
Inclusion counts targets in the retained vote, using canonical tables.
Exact counts compiled target matches. Correct counts use 49,152 test words.

|Cap|Included /768|Strict majority|Teacher correct|Compiled correct|Exact /768|
|---|---:|---:|---:|---:|---:|
|16|723|685|47750|47707|590|
|64|744|648|47771|47710|588|
|256|755|638|47777|47715|588|
|1024|757|638|47778|47715|588|

The teacher gained 28 words overall, improving 20 tasks and hurting 14.
The compiled table gained eight, improving nine tasks and hurting nine.
Better candidate coverage alone cannot ensure useful vote mass or a
different best approximation. Keep 16 as the economical baseline pending
timing and independent evidence. Next hold teacher outputs fixed and
expand only the compiler's choice set to distinguish selection constraints
from noisy probe matching. No H1–3 decision or new deployment comparison.

## Reproduction

Run `bash scripts/replay_r245.sh /tmp/new-r245` from root. Uses R242
traces and R244 tie audit, CPU single thread, uncontrolled clock, g++ -O3
AVX2 and POPCNT. See meta.json for versions and collection totals.
scan_rank_ns covers original shortlist reconstruction and reranking,
excluding acquisition, vote evaluation and compilation. The nested sweep
shares predictions, so its time cannot price separate deployed arms.
Integer weights fit signed 64 bits even at 1024 times 19 to power 12.
Each vote uses the same likelihood ratio and resolves ties with the leader.
The first count check caught an R244 prose error. Both replay and archived
audit gave 685 majority tasks. No task or criterion changed.

A scalar C++ checker sharing the initial scan independently replayed
reranking, all 3,072 teacher batches and compilation choices using a fixed
weight scale and no majority shortcut. All matched. The cap-16 arm also
matched R242. Reanalysis reproduced summary.json byte for byte.
