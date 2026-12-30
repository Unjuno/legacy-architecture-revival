# R333 · Reserve one reply to distinguish leaders

[Protocol](../../research/R333.md) · [Aborted check](../r333/README.md)
· [Raw](tasks.jsonl) · [Analysis](summary.json) · [Host](meta.json)

Run `bash scripts/replay_r333.sh /tmp/fresh-r333` with R332 artifacts
and the R152 panel. Join rows by key. Synthetic replay of 33201–3,
128 tasks each. Rebuild W512 using only 47 answers and freeze
each graph's majority mask. I uses the original 36-answer index
tier rescored at 47. Retain only leaders. R asks the original
last random question. T maximizes the minority vote over unused
words through length eight, falling back to R if no split exists.
All arms receive the same positional noise bit. Return the first
leader consistent with the reply, or the first leader if none.

Arm | Tied tasks | Changed questions | Exact /384 | Word % | Mean ms
---|---:|---:|---:|---:|---:
WR | 205 | 0 | 191 | 93.04 | 99.26
WT | 205 | 203 | 233 | 94.38 | 99.60
IR | 199 | 0 | 217 | 93.92 | unmeasured
IT | 199 | 198 | 251 | 95.16 | unmeasured

H06 local PASS. WT fixed 47 WR errors and introduced five.
Exact recovery rose 10.94 points. Paired 99% intervals by block
were [2.34,15.63], [3.13,20.31] and [5.47,21.88] points.
The smallest lower bound barely cleared two points. H02 local
UNCERTAIN. Against the original 48-answer W512 construction
(195 exact), WT gained 48 and lost ten. The first interval
included zero. This comparison changes construction as well as
the query. The 85 potential repairs from R332 use a different
bank and cannot serve as the denominator here.

IT descriptively gained 36 and lost two versus IR. IR differed
from original I on five model outputs with no exact status change.
Targeting helps both methods on this replay. The stronger indexed
control still leads. Next confirm the indexed effect on new graphs
with full construction costs and compare freezing leaders against
rescoring the whole tier after the targeted reply.

One pinned CPU, clock unmanaged, batch one, NumPy integer votes
and float64 partial evidence, shuffled arm order. Raw ns. W means
include shared beam construction charged once per policy, majority
refitting, regenerated local observations, selection, validation
and 128 scalar predictions. I reuses an archive and omits retrieval
and rescoring from recorded times. No comparison of total I costs.
No imports, logging, evaluation, energy or peak memory. No H1–3
claim. Independent checks verified 768 banks, 1536 replies and
product comparisons and 196608 predictions. The first 47 rows
matched the interrupted run excluding timings.
