# R267 · Real feedback helps less against a planned batch

**H07 and H06 UNCERTAIN at the registered 0.5 pp margin.** On new
voting tasks, choosing four probes adaptively again beat random
disagreements descriptively. A stronger fixed plan narrowed that gap.
[Protocol 1386589](../../research/R267.md) · [summary](summary.json) ·
[raw](runs.jsonl) · [selection](screen.jsonl) · [metadata](meta.json).

|Question policy|Uniform length-70 accuracy|Exact /384|Extra ms|
|---|---:|---:|---:|
|No extra labels|94.137%|88|0|
|Random disagreement|95.490%|131|5.314|
|Equal prior, simulated feedback|96.178%|189|4.565|
|Weighted prior, simulated feedback|96.554%|205|4.222|
|Weighted fixed batch|96.861%|231|9.779|
|Equal prior, real feedback|97.193%|242|2.693|
|Weighted prior, real feedback|97.344%|246|2.952|

|Weighted real minus control|Gain pp [98⅓% interval]|Better / tied / worse|
|---|---:|---:|
|Weighted simulated|0.790 [0.319,1.276]|79 / 271 / 34|
|Weighted fixed batch|0.482 [0.103,0.879]|67 / 284 / 33|
|Equal real|0.151 [−0.209,0.505]|49 / 292 / 43|

Both feedback contrasts were positive throughout their intervals.
Neither established the minimum gain. Weighting alone remains unclear.
The equal prior applies only to question planning. All compilers use
the true observed candidate losses. Simulated feedback plans one
trajectory from a sampled candidate before acquiring real labels.
The batch greedily splits remaining pairs by product of weights.
Its object-array arithmetic is costly. Timing differences apply to
these implementations and exclude real-world delays for labels.
If labels arrive in parallel, the fixed plan needs only one round.

## Reproduce

Run `bash scripts/replay_r267.sh /tmp/new-r267` with assertions enabled.
The first 128 voting banks in each of three seeds were drawn from
5,132 attempts excluding all R265 screened topologies. Timed builds
including rejects cost 47.744 s, index setup 0.798 s. The table
reports incremental means including simulated acquisition, rescoring
and compilation. One pinned CPU, uncontrolled clock, batch one,
GCC -O3 AVX2 POPCNT for screening, Python/NumPy integer planning.
The metadata describes screening, launched at e3e886c. The planner
and independent replay ran at d4c9d14. No deployment, memory or
energy comparison. H1/H2/H3 NOT_RUN.

Next benchmark teacher and compiled inference after the same four
probes on every selected task, including any newly collapsed banks.
Recheck speed alongside quality to detect a lost serving advantage.

Independent scalar checks reproduced selection, 2,304 compilations
and 9,216 observations. R266's corresponding archived checks also
passed after sharing its runner. The summary reproduced byte for byte.
