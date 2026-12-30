# R891 | Can a narrower supervised model reverse R890?

[Protocol](../../research/R891.md) · [Implementation](../../scripts/r891.py) · [Previous comparison](../r889/README.md)

All three tanh MLPs share R884 labels, pooled features, optimizer,
seed and 1,024 width-seven training tasks with identical supervision
available to fitted inference. Only hidden width changes. All use
R890 projected lookup. All methods compile the same 175-query bank
and process 16 new graphs with new evidence in one panel.
Each of 12 independent training blocks covers 8 panels at each of
five copy probabilities (0 through .8 by .2). This tests the uncertain
self-collision component on synthetic data. Cross-edge disjunction
remains classical. No teacher, energy or peak RAM test.

## Verification

Runner b76dbff7, Linux AMD EPYC 9V74 CPU 2, uncontrolled clock,
single BLAS thread, float64, integer masks. Versions in meta.json.
Five randomized orders per panel. Every optimized neural bit checked
against sklearn at runtime. Raw records store all trial times and
one invariant copy of each output. Independent replay enumerates
posterior masses, checks triple disjunctions and scores against gold.
Summary counts are repeated-type queries then errors in arm order.
Training fields per neural arm are generation ns, feature and fit ns,
iterations, projection ns, array bytes. Fitted fields are generation,
fit, probe compilation and panel compilation ns.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cp results/r891/{*.gz,meta.json} "$D"
python scripts/check_r891.py "$D"
cmp "$D/summary.json" results/r891/summary.json
N=$(mktemp -d)
taskset -c 2 python scripts/r891.py "$N"
python scripts/check_r891.py "$N"
```

## Outcome

Keep fitted inference for low construction cost. Width eight meets
the accuracy margin and uses fewer numerical array bytes, but neither
narrower MLP demonstrates a speed reversal. The speed ordering at
width eight remains unresolved. A 10% neural saving is outside both
narrow-width intervals. No claim of a universal classical advantage.

|Arm|Repeated accuracy %|Panel µs|Fit ms|Array bytes|Iteration cap /12|
|---|---:|---:|---:|---:|---:|
|Midpoint|97.539|173.15|—|—|—|
|Fitted|98.320|253.07|0.984|11520|—|
|MLP 4|97.970|255.54|1042|3112|4|
|MLP 8|98.241|258.38|1180|6184|5|
|MLP 16|98.195|265.56|1114|12328|5|

Average accuracy weights rates and seeds equally. Panel time is the
mean of five-trial medians including conversion and answer packing.
Fit times are medians including neural features. Generation medians
were 14.03 ms fitted and 15.15 / 15.66 / 15.19 ms neural. Fitted
probe and panel compilation took 0.131 and 0.221 ms respectively.
Neural projection medians were 0.051 / 0.054 / 0.053 ms using shared
grammar keys. Array bytes cover fitted factors and conditional CDFs
or neural weights, biases and projections, excluding dictionaries,
shared grammar, scratch space and runtime. Convergence warnings were
retained in cap counts. No test-driven retries.

Paired simultaneous 98.75% marginal intervals (Bonferroni family
coverage target 95%, 10k seed draws), neural relative to fitted:

* **4 FAIL**. Accuracy −0.349 pp [−0.413, −0.289], saving −0.97%
  [−4.96, +2.41]. Even the accuracy upper endpoint misses −0.25 pp.
* **8 UNCERTAIN**. Accuracy −0.079 pp [−0.126, −0.027], saving
  −2.10% [−5.01, +1.03]. The speed sign is unresolved.

Archived R890 and R891 replays matched byte for byte. Next isolate
whether a direct linear answer head on the same finite observation
alphabet can meet quality without the nonlinear hidden layer.
