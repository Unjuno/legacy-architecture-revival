# R322 · Spending saved replies on tied finalists

[Protocol](../../research/R322.md) · [Raw](tasks.jsonl) · [Analysis](summary.json)
· [Host](meta.json)

Run `bash scripts/replay_r322.sh /tmp/fresh-r322` with R321 inputs
and results/r321. Fresh synthetic five-state targets, seeds
32201–3, 1024 per seed, excluding 30945 prior graphs. Keys are
10000 times seed plus zero-based position. Each starts with 40
noisy observations, using R314 P and R316's narrow bank.

N uses eight weighted adaptive replies. C stops if only one
candidate remains or if the loss gap strictly exceeds remaining
queries. Each mismatch difference can shrink by at most one per
reply. The unique bank winner is then invariant to all remaining
answers. N's extra observations are isolated from C. This guarantee
does not imply that the true language is in the bank.

T and R each start with zero credit per block. Credit increases
by the number of skipped replies and decreases by one on each
funded tie. Thus cumulative replies equal 48 times tasks completed
minus current credit. T splits the tied minima, R asks a random
word on the same tasks, with shared independent flip by position.
Repeated words are permitted. Each individual task can use 49
answers. No borrowing across blocks.

One pinned CPU, clock unmanaged, integer AVX2 GCC -O3 scan, NumPy
votes, batch one task. Raw ns include setup charged per 1024 tasks,
observations, retrieval, policy execution, T/R accounting and
resolution, validation and 128 scalar predictions. Shared costs
are counted once per arm. Excludes imports, logging, test inputs,
evaluation and external latency. Delayed times add a hypothetical
serial 1 ms per reply. No learned calls or H1–3 test.

## Results

|Arm|Replies|Exact /3072|Word %|Local ms|With delay ms|
|---|---:|---:|---:|---:|---:|
|N standard|147456|2533|98.06|6.353|54.353|
|C certified stop|143656|2533|98.06|6.388|53.151|
|T targeted|144022|2600|98.36|6.420|53.302|
|R random|144022|2541|98.10|6.430|53.312|

C stopped early on 1913 tasks and preserved every N selection.
Its 3800 saved replies funded all 366 ties, leaving 1142, 1134
and 1158 in the three blocks. T saved 3434 replies versus N and
gained 67 exact recoveries. R gained eight at the same count.

**H06 local UNCERTAIN.** The observed exact gain was 2.18 points.
All three paired 99% intervals excluded zero. The third lower
bound was 0.68 points, below the registered one-point margin.
**H09 local FAIL.** Local time increased slightly. At modeled
1 ms delay the mean reduction was 1.93%, with every interval
excluding a 5% reduction. At these measured means the limiting
saving as delay grows is only 3434/147456 (2.33%) because each
arm pays for 40 initial observations. The same fixed policy
cannot reach 5% by increasing constant serial delay alone.

[Post hoc sensitivity](noise.json) holds the first 48 answers
fixed where a ninth adaptive reply was funded. Twelve replies
flipped on this draw. T lost no prior exact solution, but an
incorrect extra answer could displace 61 prior winners. Integrating
over the final 5% risk gives 2597.4 expected T recoveries and
2540.35 for R. No guarantee of zero regressions.

Independent checks verified all 3072 splits, first safe stops,
prefix balances, 12288 products and 1572864 labels. Use C where
49 answers are disallowed. T is promising for aggregate budgets.
Next test reducing the initial observation count while retaining
the same acquisition and compare the saved replies with any loss
of candidate coverage.
