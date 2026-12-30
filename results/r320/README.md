# R320 · One targeted reply on ties

[Protocol](../../research/R320.md) · [Tasks](tasks.jsonl) · [Summary](summary.json)
· [Noise audit](noise.json) · [Host](meta.json)

Run `bash scripts/replay_r320.sh /tmp/fresh-r320` with the R318 input
archives plus R318 batches. Three fresh synthetic blocks 32001–3
of 384 tasks exclude 28641 prior transition graphs. N and W are
R316 narrow and full wider banks using R314 P. T and R reuse N's
eight steps and vote state. Only when multiple minima remain do
they ask one more question. T maximizes the smaller vote count
among finalists, R uses the first random word. Both allow repeats
with independent noise. They retain the first matching finalist
or the original winner if none match. No model calls or training.

|Arm|Exact /1152|Word %|Mean answers|Local ms|With 1 ms per reply|
|---|---:|---:|---:|---:|---:|
|N|942|97.83|48|7.31|55.31|
|W|953|98.04|48|10.96|58.96|
|T|971|98.20|48.115|7.42|55.54|
|R|945|97.87|48.115|7.40|55.51|

**H06 local UNCERTAIN.** T gained 29 over N and R gained three.
T minus R was +2.26 percentage points. All block 99% intervals
excluded zero but all lower bounds were below one point.
**H09 local UNCERTAIN.** At modeled 1 ms per reply all T/W time
intervals favored T. Two accuracy intervals crossed the minus
one point threshold. These are comparisons against W, which
receives fewer answers. No strong teacher or H1–3 test.

For serial nonoverlapping constant delay, mean local savings
of 3.536 ms per task divided by 132/1152 extra replies per task
gives a conditional time crossover of 30.86 ms per reply versus W.
This is an estimate from observed means, not a measured network
latency or a guarantee of equivalent accuracy. N remains cheapest.

**Post hoc noise check.** T repeated 14 previously asked words.
Six of 132 paired ninth answers flipped. Neither T nor R lost
a previously exact task on this draw. Holding all prior evidence
fixed, an incorrect last reply could displace 20 original correct
winners for T. Integrating over just that 5% flip gives 968.55
expected exact for T versus 944.80 for R. Next compare T with a
fixed 48-reply version that reserves its eighth adaptive query
for finalists, to test the value of the additional observation.

Raw ns include one setup charged per 384 tasks, 40 initial replies,
retrieval, acquisition, tie detection and extra noise setup for
T/R, output validation and 128 scalar predictions. Excludes imports,
test generation, scoring, I/O and teardown. One pinned CPU, clock
uncontrolled, GCC -O3 AVX2 integer scan, NumPy integer voting,
batch one. Shared costs counted once per arm. Independent checks
verified 1152 splits and tie decisions, 4608 product comparisons
and 589824 labels.
