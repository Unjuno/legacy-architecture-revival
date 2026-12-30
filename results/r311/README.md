# R311 · Frozen search paths rarely hide a correct graph behind a wrong mask

[Protocol](../../research/R311.md) · [Raw](tasks.jsonl) · [Summary](summary.json)
· [Environment](meta.json)

Run `bash scripts/replay_r311.sh /tmp/fresh-r311` with results/r300,
r307, r309 and r310 available. Synthetic replay of 384 R310 tasks,
one pinned CPU, unmanaged clock, integer diagnostics, one task at
a time. No generator calls, training or deployment timing.

|R310 arm|Graph absent|Mask tie only|Mask strict error|Selection tie|Lower loss beats gold|Exact|
|---|---:|---:|---:|---:|---:|---:|
|GW|224|0|2|4|11|143|
|GA|236|1|1|11|5|130|
|GI|317|1|1|4|4|57|
|BW|234|1|1|4|10|134|
|BA|261|1|0|11|6|105|
|BI|332|1|0|4|4|43|

**H03 local UNCERTAIN.** In GW, 224/226 fitted coverage misses
(99.12%) lacked the graph. Block fractions were 83/85, 79/79 and
62/62. Conditional 99% exact binomial lower bounds were 89.55%,
93.51% and 91.81%. The first misses the 90% threshold. These
intervals assume independent tasks within each reused block.

Every minimal five-state target requires isomorphic transitions for
any equivalent five-state solution. For each expanded parent count
the minimum differing slots over all 24 start-preserving renamings.
Distance zero or one means that a matching graph was scored, because
R310 scores self and every one-slot alternative. Its endpoint votes
are invariant up to the same permutation. A strict error means at
least one wrong bit won a majority. Selection compares observed
mismatch counts after fitting. Independent scalar replay checked
384 minimal targets, 73728 distances and 2304 classifications.

Even perfect mask assignment and perfect selection on GW's visited
graphs can recover only 160/384 languages. This bound applies to
the frozen paths only. Of the 224 absent graphs, 62 are two edits
from a parent and 162 require at least three. Exhaustive radius two
would therefore cover 222/384 graphs for these parents, before
mask fitting and selection. It adds 45 pairs of slots times 16
target combinations, or 720 visits per parent, on top of 41.
This is a derived diagnostic, not a measured search result.

Next compare global jumps with extra local steps at equal scoring
counts. Changing search can change which graphs are visited.
H1–3 NOT_RUN.
