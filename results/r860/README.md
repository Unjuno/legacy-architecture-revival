# R860–863 | When does prior identification change the answer?

[Paired designs](../../research/R860.md) · [Initial results](summary.json) ·
[Predictive check](../../research/R862.md) · [Histogram](predictive.json) ·
[Replication plan](../../research/R863.md) · [Fresh results](../r863/summary.json)

Using the two R858 priors as candidates, select requests where the
compiled policies disagree, without seeing family identity or targets.
This finds decisions worth auditing. It does not identify which answer
is right. Use a feasibility screen before paying for both policies.
Realized gains remain uncertain even on the selected requests.

## R860 | Enrichment in expectation, reversal in the sample

Only 130 of 4,096 tasks contained a disagreement. The 642 affected
requests were 0.226% of 283,955 repeated-type queries. Sample the same
number of repeated requests uniformly within each task without replacement.
The control overlaps the selected set in 57 cases. Conditioning on the
true family, probes and graph, the correct prior reduced expected error
by 6.417 pp on disagreements versus 0.622 pp on matched random requests.
The difference of 5.796 pp [4.746,6.947] passes the 1 pp gate. Across
all repeated requests the expected advantage was just 0.0145 pp.

Actual outcomes went the other way. Switching from swapped to correct
fixed 278 and broke 364 selected answers. The matched random control
had 27 fixes, 30 regressions and 585 unchanged. The realized contrast
was −12.93 pp [−28.43,+2.92], descriptive only. No claim of practical
accuracy gain from selection. Expected gain integrates the conditional
probability of the threshold being at most the observed degree. It uses
the known synthetic family for evaluation only.

## R861 | Skip provably irrelevant work

For a repeated type, if a cross edge already fires or all possible
cutoffs agree at its degree, no prior can change the answer. Distinct
triples never depend on these cutoffs. Skip both posterior computations
if every request is settled. This sufficient condition skipped 567 of
1,024 fresh tasks. Only 34 actually had disagreements. Selection masks
were identical. Mean task-median detection time fell from 308.97 to
147.13 µs, saving 52.38% [48.62,56.12], **PASS**. Includes the screen,
acquisition, binding, two lane executions and XOR when needed. Excludes
shared setup (2.61 ms), graph supply and any cost of learning the true
family. These timings concern detection, not normal inference.

## R862 | Conditional predictive check FAIL

642 selected requests depended on only 144 task-specific cutoff slots.
Draw one latent permutation per active task conditional on the probes,
then draw the relevant degree event once per type given that permutation.
Across 20,000 joint draws the mean was +6.421 pp (Monte Carlo standard
error 0.063 pp), matching analytic expectation. Observed −13.40 pp
fell outside the central 95% predictive interval [−10.90,+23.68].
The simulated lower tail was 1.335%. This post hoc check flags a rare
outcome under the assumed model. It is not a diagnosis of its cause.

## R863 | Independent realized-gain test UNCERTAIN

Fresh 512 paired seed blocks, 16,384 tasks, no pooling with R860.
Among 1,133,614 repeated queries, 2,514 disagreed across 491 tasks.
The informed prior fixed 1,360 and broke 1,154, a realized +8.19 pp
[−0.63,+16.80] versus conditional expectation +6.84 pp. The interval
includes no gain. Only 206 net fixes among all repeated requests.
A useful next comparison is one direct targeted cutoff probe versus
recovering a population from many labeled tasks, with explicit probe cost.

## Replay

Runners 9be5843a and 12398e8a. Linux AMD EPYC 9V74, CPU 2, uncontrolled
clock, CPython 3.12.14, NumPy 2.3.5, float64 posterior and integer masks.
One 175-query task per call. R860 one timing, R861 three shuffled pairs.
Intervals use 10,000 paired block resamples except the predictive check.
R858–859 replayed exactly. No neural or semantic teacher comparison.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r860.py "$D"
python scripts/check_r860.py "$D"
python scripts/check_r862.py "$D"
E=$(mktemp -d)
taskset -c 2 python scripts/r863.py "$E"
python scripts/check_r863.py "$E"
~~~

To audit only, copy the two archived gz files to D and the R863 JSONL
to E, then run checkers in order with assertions enabled. R860–862
compressed replay matched both summaries. Trials store ns, disagreement
mask and paired answers (null on skip). R860 totals are repeated count,
active tasks, selected count, then expected net fixes, fixes and breaks
for selection and control. R861 reports skipped and active counts,
mean and min/median/max ns. R863 regenerates inputs from seed, family
and task index. Counts are repeated, skipped, active, disagreements,
fixes, breaks and expected net fixes. All outcomes are synthetic.
