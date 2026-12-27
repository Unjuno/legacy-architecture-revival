# R338 · Does a third reply resolve a disagreement?

[Protocol](../../research/R338.md) · [Raw](tasks.jsonl) · [Intervals](summary.json)
· [Post hoc](conflicts.json) · [Environment](meta.json)

Run `bash scripts/replay_r338.sh /tmp/new-r338` with R337 and its
exclusion dependencies. Fresh synthetic blocks 33801–3 of 512,
excluding 48781 canonical graphs. Same initial 36 observations
and 12 adaptive answers, independent 5% flips shared by position.
D asks only unused words. R allows two observations of each word
and prefers unused words on equal splits. After the first conflict
T spends the next slot repeating the disputed word and U asks the
best unused split. Both resume R and never intervene again.
Thus eligibility depends only on their common pre-intervention
history. Never use future outcomes for routing.

Policy | Exact /1536 | Word % | Mean ms
---|---:|---:|---:
D | 1354 | 98.76 | 4.764
R | 1353 | 98.76 | 4.601
T | 1351 | 98.73 | 4.630
U | 1353 | 98.76 | 4.572

H06 local UNCERTAIN. Only 147 tasks qualified (53, 45, 49).
Five more first conflicts occurred at the final slot. On eligible
tasks T recovered 99 and U 101. Ten gains and twelve losses gave
−1.36 points. Each 99% paired interval included both zero and the
five-point improvement threshold. H02 and H09 local UNCERTAIN.
Across all tasks T trailed R by 0.13 points. Two timing intervals
also crossed the 5% overhead margin. No demonstrated reason to
force a third reply. Prefer D when answer independence is unknown.

Post hoc, T returned a correct third answer on 137 eligible tasks.
Even there T gained eight recoveries and lost eleven versus U.
The replacement sacrifices another query and may alter subsequent
choices. This subgroup does not identify a causal effect of reply
correctness. T and U changed 49 model outputs. R and U differed
in eleven traces despite matching aggregate exact counts.
Ten eligible targets were missing from the shortlist.

One pinned CPU, unmanaged clock, batch one, GCC -O3 AVX2 scan,
integer voting and scalar execution. Raw ns, one shuffled run
per arm. Means include setup / 512, shared observation and scan,
active selection, format checks and 128 length-70 predictions.
No imports, compilation, evaluation or logging. No energy, peak
memory or H1–3 claims. Full-list independent audit verified
6144 traces and products and 786432 predictions. Next prioritize
a matched learned versus classical acquisition comparison on
fresh graphs, with D as the strong baseline. Further forced
repetition has limited opportunity under this budget.
