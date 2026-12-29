# R495 · Four adaptive comparisons suffice with private randomization

**PASS** for [this synthetic feasibility question](../../research/R495.md).
Registration 6fbb2e6c, construction 37128c4d, independent replay
577f0052. [Mixture](mix.json) · [LP trace](trace.json) · [Exact counts](audit.json).

|Noise channel|Correct per attempt|Wrong among installed|
|---|---:|---:|
|Independent 5%|62.130964%|0.999984%|
|Paired, minimum correct|61.490582%|0.879450%|
|Paired, maximum linear violation|67.092886%|0.999985%|

Under uniform targets, retaining six R481 probes works. Retaining
seven cannot work by [R492](../r492/README.md). Thus four is the
minimum number of trailing strict comparisons to release for this
nested prefix family, including the unchanged eleventh tie guard.
The best feasible independent correct rate lies between 62.1309%
and [62.399%](../r494/README.md). This does not establish a need for
randomness, or bound redesigns that change earlier probes instead.

Each JSON record gives a zero-based R494 proposal index, 64 integer
weights and a complete depth-ten tree. After six replies use their
binary value (first reply most significant) as column. Draw a private
uniform integer from 0 through 9999999 and choose the first cumulative
weight strictly above it. Hold on leftover mass. All trees share
those six probes. Continue the chosen tree and check the tie guard.
No learned model is called in this rule. The audit integrates the
lottery exactly instead of sampling. The task is order acquisition,
not text understanding.

For each of 21 trees replay 48 orders and 2048 flip masks via the
existing packed executor. Each mask row stores correct, wrong and
held mass in units of one ten-millionth summed across orders.
A paired channel gives clean weight 29 and one unit to each of
11 slot pairs given by a derangement, divided by 40. Integer subset
DP separately minimizes correct mass and maximizes 99 times wrong
minus correct mass. Nonpositive maximum including clean mass proves
the 1% cap for every assignment, even if another maximizes the ratio.
The slack is tiny. Different noise, nonuniform targets or an adversary
observing private choices need new tests.

## Reproduce

Use the R493 compiler command for /tmp/r493 and the R494 archive.
Same software and host as R494, one CPU available, uncontrolled clock.
55 LP solves. Single wall observations including startup and writes
were 108.774 s for reconstruction and fitting and 40.300 s for audit.
These exclude earlier proposal discovery and compilation. No runtime
speed, peak RAM, teacher comparison or real semantic gain inferred.
An initial shell timing invocation failed before Python started.
Use a fresh directory and enable Python assertions.

    time OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r495.py /tmp/new495 /tmp/r493 four
    time python -S scripts/check_r495.py /tmp/new495
    cmp results/r495/audit.json /tmp/new495/audit.json

Next compare a deterministic continuation under the same noise
constraints and test the sensitivity of the near-binding risk margin.
