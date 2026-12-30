# R875–876 | When should a retired query bank return?

[Online protocol](../../research/R875.md) · [Results](summary.json) ·
[Generated decisions](../../research/R876.md) · [Results](../r876/summary.json)

A long stable recovery rewarded recompilation. Alternation punished it.
On a fresh mixture of stochastic streams, the generated decision table
did not establish a practical advantage over simple controls. These are
synthetic scheduling results for a fixed Boolean executor.

## R875 | No access to the next request list

Every panel starts with eight low-change graphs (initial and seven
revisions), eight high revisions and a 32-revision tail. Four of 175
positions change on a low revision, 64 on a high one. The engine sees
only the current input and retained state. Active banks retire on the
17th change. Re-entry policies count up to 17 differences while retired.
Times include one R868 posterior acquisition, detection, compilation,
updates and output. The direct control never compiles.

|Tail|Direct ms|Stay retired ms|Immediate ms|Wait three ms|
|---|---:|---:|---:|---:|
|Low throughout|1.733|1.663|1.273|1.334|
|Alternating low/high|1.713|1.691|2.610|1.856|

**PASS** for immediate recovery on the stable tail, saving 23.44%
[18.48,27.09] vs staying retired. At four tail revisions cumulative
times were 741 vs 698 µs. At eight they were 818 vs 834 µs. Eight
was the first measured crossing, not a universal break-even length.
On alternation immediate rebuild added 54.4%. Waiting three added
9.72% [4.75,13.85], **UNCERTAIN** against the 10% overhead limit.

## R876 | Can an offline policy predict reuse?

Fresh 64 seeds, three 32-step Markov tails each. Probability of low
after high is 0.5. After low it is the row value below. Active banks
detect high exactly. Retired selectors inspect 16 spaced positions,
with more than two changes classified high. Permanent retirement skips
monitoring. Statistical policies start transition counts at the known
tail boundary and never see the persistence parameter or future lists.
This phase boundary is side information. R875 used exact scans instead.

|Low persistence|Retire ms|Wait three ms|Online estimate ms|Generated ms|
|---|---:|---:|---:|---:|
|0.2|1.562|1.632|1.629|1.611|
|0.6|1.554|1.677|1.655|1.614|
|0.9|1.576|1.509|1.574|1.485|
|Equal mix|1.564|1.606|1.619|1.570|

The generated table saved 2.24% [0.54,4.20] vs waiting (**FAIL**
at 5%) and 3.03% [0.91,5.50] vs the online estimate (**UNCERTAIN**).
Per-rate labels in the JSON are descriptive. The mixture point
estimate was slower than permanent retirement before offline charges.

Generation uses 512 training streams per seed, 64 steps each at
persistence 0.1, 0.5 or 0.95. For each low step with five future
observations, vote for recompilation if all five are low. Index votes
by low-to-low and low-to-high transition counts. Majority including
ties emits one, unseen states zero. The two 33-value axes give 1,089
bytes before serialization. No generator runs at inference. Online
estimation uses add-one smoothing and the same five-step probability
threshold. Neither target models actual latency. Median simulation and
voting took 8.962 ms, compilation 0.140 ms. Against waiting alone,
9.102 ms divided by 36.04 µs mean savings implies about 253 panels
under constant costs, with no projected recovery against retirement.
Next test labels based on measured net savings under a hidden phase
boundary, keeping permanent retirement as a control.

## Verification and replay

Runners 4bd39046 and c79a3cb7. Linux AMD EPYC 9V74, uncontrolled
clock, one CPU, CPython 3.12.14, integer masks and NumPy 2.3.5 analysis.
Four Latin rotations per panel, ratios of mean panel medians, paired
97.5% marginal intervals over 10,000 whole-seed draws. Offline data
generation and fit are excluded and logged once per seed (repeated in
rows). No teacher, memory, real language or hardware-independent claim.

R874 and both new summaries replayed exactly. Independent graph and
posterior replay checked every answer. R875 also compared each live
bank with a rebuild. The first R876 verifier incorrectly skipped training
prefixes with combined counts above 32 even when both coordinates fit.
Removing that filter restored byte equality for every table. No runner
or observed data changed. The checker also reconstructs every switch.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 875 876; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit only copy the corresponding runs.jsonl.gz into an empty
directory and run its checker with assertions enabled. Seeds reconstruct
inputs. R875 trials contain cumulative ns at 0/1/2/4/8/16/32 tail steps
and answers. R876 records ns, bank-active bit mask and answers. Summary
arm order follows each runner. Ranges are min/median/max panel medians.
