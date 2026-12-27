# R316 · Wider selection alone recovered one additional language

[Protocol](../../research/R316.md) · [Tasks and banks](tasks.jsonl) ·
[Summary](summary.json) · [Environment](meta.json)

Run `bash scripts/replay_r316.sh /tmp/fresh-r316` with results/r152
and results/r315. Reused synthetic seeds 31501–3, 384 tasks each.
One pinned CPU, unmanaged clock, integer AVX2 GCC -O3 and NumPy,
batch one task. R314 P supplies the first 1024 records ordered by
mismatch count then BFS table and mask. N admits loss up to minimum
plus one, W through plus two. Bank hex encodes W in 12-byte rows
(loss, ten transitions, accepting bits). Position 1024 means absent
from shortlist. The first letter selects the bank, the second the
source of the eight additional observations. Replay holds those
answers fixed. Policy times in ns include vote preparation, question
choice, local answer and loss update. Excludes shared retrieval,
cross-replay, execution, I/O and scoring. No generator or H1–3 test.

|Bank and questions|Exact /1152|Word %|Gained vs NN|Lost vs NN|
|---|---:|---:|---:|---:|
|NN|967|98.13|0|0|
|WN|968|98.17|1|0|
|NW|970|98.22|9|6|
|WW|980|98.41|19|6|

**H03 local UNCERTAIN.** Of 185 NN failures, 24 targets fell
outside the shortlist, 65 were shortlisted but excluded by tier,
51 lost strictly on observed mismatches and 45 lost on ties.
Only three of the 24 absent targets met the N loss threshold.
Thus raising the cap alone can add at most three target languages
to N coverage on these initial observations. The 89/185 combined
exclusion share did not clear the majority gate.

**H06 local UNCERTAIN.** WW gained 1.13 percentage points in exact
recovery. All three paired 99% intervals include the two-point
threshold. Of 55 newly admitted targets, ten became exact, 22 tied
and 23 were beaten. Nine original ties became exact and six exact
cases became ties. The interaction contrast is nine successes
(980 minus 968 minus 970 plus 967), descriptive on this replay.

Mean bank size rose from 67.37 to 230.58. Mean policy time rose
from 2.17 to 5.53 ms. Keep N for low latency. Next test selective
expansion using only observable vote disagreement, against a
matched random expansion schedule on fresh graphs. Neither frozen
transcript contrast measures the cost of obtaining it independently.

Checks matched all 1152 R315 digests and original transcripts,
recomputed retained losses, verified 18432 question choices,
4608 product comparisons and corresponding long-word scores.
