# R858–859 | Identifying a population versus answering queries

[Design](../../research/R858.md) · [Exact counts](laws.json) ·
[Results](summary.json) · [Follow-up](../../research/R859.md) · [Conditional risk](risk.json)

For these unequal populations, triple agreement loses its R857
identifying power. Richer training evidence distinguishes them reliably
in this panel. The downstream gain from correct identification is small.

## Exact counterexample

Assign integer weights A = (1,1,3,4,15,16) or B = (1,1,1,9,10,18)
to six cutoffs by a fresh uniform permutation per task. Divide by 40
and sample each type independently conditional on that permutation.
With baseline one unit per cutoff, four entries in A and three in B
have excess weight. Both distributions have full support.

The pair coincidence probability is 508/1600 and the triple probability
is 7564/64000 for both. Fourth probabilities differ, 116500/2560000
versus 121540/2560000. These examples were selected by searching
integer partitions for equal sums of squares and cubes before testing.
The runner counts ordered draws recursively. The checker independently
sums multinomial masses over distinct permutations of each sorted count
vector. Each integer numerator in laws.json has denominator 40 raised
to the task size. Both laws coincide through size three. Total variation
is 0.025594 at four and 0.088967 at seven (rounded).

Uniform permutation makes sequences with the same sorted counts
equiprobable. Thus with at most three labels per independently permuted
task, even unlimited such tasks cannot distinguish these populations
from labels alone. This does not extend to linked tasks or empirical
moments computed on longer sequences. No claim of universal identification
from four observations follows.

## Decision results

Each of 64 independent panels per family contains 1,024 seven-label
training tasks and 16 fresh twelve-type test tasks. Both candidate laws
are given. Compare the frequency of four equal labels among all 35
four-subsets per task with the likelihood of the full sorted counts.
A population-rate tie defaults to A. Practical decisions use three
signed degree probes per type, followed by the R852 byte-lane executor.
The correct and swapped priors are diagnostics. Counts below are
correct family selections and repeated-query accuracy.

|True family|Fourth only|Full likelihood|Informed|Swapped|Local median|
|---|---:|---:|---:|---:|---:|
|A|51/64|64/64|98.460%|98.461%|97.448%|
|B|40/64|64/64|98.459%|98.521%|97.629%|

Likelihood selection **PASS** in each family (Wilson 94.34–100%).
Swapped minus informed accuracy was +0.001 pp [−0.080,+0.088] and
+0.062 pp [−0.014,+0.139]. Both **PASS** the −0.25 pp floor. Intervals
resample panels, not individual triples. The apparent positive sign
does not establish a benefit from using the wrong prior.

R859 integrates the true conditional probability of each hit over
possible permutations given the archived probes. A present cross edge
fixes a hit. Otherwise compare the repeated type's degree with its
posterior cutoff distribution. Swapping priors changed 316 and 335
cutoff slots across A and B, respectively. Among 70,845 A requests it
fixed 74, broke 73 and left 70,698 unchanged. Among 70,870 B requests
it fixed 91, broke 47 and left 70,732 unchanged. Expected excess errors
were **0.0090 and 0.0114 pp**, both positive and within tolerance.
These are conditional on the sampled inputs. The next test should
compare decision-sensitive requests with uniform sampling before
paying for richer identification. No language, speed or teacher verdict.

## Reproduction

Runner 55b031e0, Linux AMD EPYC 9V74, uncontrolled clock, CPU 2,
CPython 3.12.14, NumPy 2.3.5, float64 posteriors and integer masks.
R857 replay matched. Independent checkers verify the selected models
with exact likelihood products, posterior decisions and graph answers.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r858.py "$D"
python scripts/check_r858.py "$D"
python scripts/check_r859.py "$D"
~~~

For audit only copy laws.json and runs.jsonl.gz into an empty directory
and run both checkers with assertions enabled. Each raw row contains
training counts, selections, test data, decisions, masks and one timing
in ns for acquisition and combined binding/execution per arm. Selection
time excludes histogram construction. Summary counts order likelihood
and fourth successes, requests, then errors by accuracy key order.
Risk counts order changed slots, requests, fixes, regressions, unchanged,
expected errors informed and swapped, and changed ties.
