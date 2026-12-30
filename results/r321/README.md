# R321 · Replacing the final question did not reproduce the extra-reply gain

[Protocol](../../research/R321.md) · [Tasks](tasks.jsonl) · [Summary](summary.json)
· [Noise integration](noise.json) · [Host](meta.json)

Run `bash scripts/replay_r321.sh /tmp/fresh-r321` with R320 inputs
and results/r320. Fresh synthetic seeds 32101–3, excluding 29793
prior transition graphs. All methods reuse the R314 partial index,
R316 narrow candidate set, 40 initial answers and seven weighted
queries. On the 173 ties after reply 47, F asks a balanced finalist
question and R a random question. Otherwise both use the standard
weighted question N. T keeps N's question and asks an additional
balanced question on ties after reply 48. Finalist questions can
repeat words with independent noise. Exact means product equivalence.

|Method|Answers per task|Exact /1152|Word %|Local ms|
|---|---:|---:|---:|---:|
|N standard|48|956|98.09|8.56|
|F reserved|48|955|98.06|8.50|
|R random substitution|48|929|97.75|8.53|
|T conditional extra|48.115|976|98.42|8.63|

**H06 local UNCERTAIN.** F changed 150 questions, gained four
exact recoveries and lost five relative to N. Only the first
block's 99% interval included a one-point improvement.
**H09 local UNCERTAIN.** T needed 132 extra answers, gaining 21
and losing one relative to N. F trailed T by 1.82 points overall.
All three accuracy intervals crossed the minus one point margin.

Timing is descriptive. Raw ns include one measured setup charged per
384 tasks, observations, scan, common prefix, final decisions, local
oracle work, model validation and 128 scalar length-70 predictions.
Excludes imports, external latency, test generation, logging and
scoring. Single pinned CPU, uncontrolled clock, GCC -O3 AVX2
integer scan, NumPy voting, batch one. No generation or H1–3 test.

## Conditional noise sensitivity

The independent checker enumerates both remaining flip bits,
holding the first 47 replies fixed and recomputing the conditional
ninth question. Divide each stored numerator by 400 (two independent
19:1 draws). Expected exact counts were 960.15 for both N and F,
932.30 for R and 978.7075 for T. N and F had identical conditional
probability on 1140 tasks. Six gained 0.95 and six lost 0.95.
These are expectations over final noise only, not new tasks.
Checks covered 1152 splits, 18432 conditional products and 589824
observed predictions.

Retain N under a strict per-task limit. For a shared budget, next
test whether skipping provably redundant questions on unique
winners can fund additional replies on ties within the same total.
