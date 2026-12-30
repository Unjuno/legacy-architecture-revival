# R841 | One erased collision rule across graph sizes

[Protocol](../../research/R841.md) · [Raw](runs.jsonl) · [Summary](summary.json) · [Training](meta.json)

**FAIL** for a 1 pp direct advantage. Direct minus majority averaged
−0.055 pp on mixture hit accuracy (95% seed interval −0.116 to +0.007 pp).
This excludes the target while allowing a tie.

|Construction|Mixture exact %|Mixture hit %|Fair exact %|Fair hit %|Median µs|
|---|---:|---:|---:|---:|---:|
|Zero fill + fit|50.000|97.248|50.000|94.286|58.55|
|Observed majority + fit|78.825|97.884|50.000|94.286|65.61|
|Direct shared slots|77.742|97.830|45.254|94.286|158.28|
|Generated edge + fit|78.825|97.884|50.000|94.286|162.05|
|Additional observation + fit|100|100|100|100|62.60|

## Why majority reaches the ceiling

Each task draws density 0.2 or 0.8 with equal probability, then independent
edges. Given nine bits, density 0.8 is more likely exactly when at least
five are set. The hidden edge then favors presence. Otherwise absence
is more likely. The fitted degree threshold was two in every run, so
each completion fixes every diagonal. Each triple either agrees across
the two possible worlds or the majority world minimizes its error.
Under fair independent bits all disagreements tie. Summing the smaller
world probability times the fraction of disagreeing triples over 512
contexts gives minimum expected error. Complementing gives hit ceilings
97.884% and 94.286% (rounded). Extra observation cost is unknown.

R839 replay matched its archive. Four-type training and five-type testing
avoid selecting tasks by train support. Changes to prior and decoder
prevent attributing the difference to splitting alone. All 5,120 neural
edge choices matched majority. Direct diagonal errors reduced exact
recovery while leaving fair hit accuracy unchanged. The checker verifies
paired-world invariance, slot permutations under a cycle and transposition,
and all 35 triple hits against independent enumeration. R595 executes
invented rules, with no language, teacher, memory or energy verdict.
Next price a probe only when the two programs disagree on a requested hit.

## Cost and replay

Median common preparation 6.81 ms, threshold fit 15.95 ms, feature
expansion 7.21 ms and neural training 238.05 ms. Charge fit for classical,
expansion and training for direct, both for partial. Divide setup by
task count for amortization. No neural payback observed. Times above
are unweighted medians over all worlds from construction through
compilation and 35 queries. No decoder calls during execution.

Runner 9f1c6df4, AMD EPYC 9V74, uncontrolled clock, Linux CPython
3.12.14, float64, single CPU, sklearn 1.8.0, NumPy 2.3.5. Training ns
follow the four stages above. Each raw arm records bits, hit IDs and
three ns stages (build, compile, execute). Summary ns rows give min,
median and max with a fourth column for total. Means list exact, hit,
edge, expected fixes, regressions and unchanged queries versus majority.
A fresh retraining reproduced all predictions and non-timing summaries.
For audit alone copy runs.jsonl into an empty directory and run the checker.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r841.py "$D"
python scripts/check_r841.py "$D"
~~~
