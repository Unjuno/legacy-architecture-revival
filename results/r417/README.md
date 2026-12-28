# R417 · Downstream costs improve direct schedule generation

[Protocol](../../research/R417.md) · [Host, losses and warnings](meta.json)
· [Training targets](training.npz) · [Trials](tasks.jsonl.gz)
· [Independent audit](audit.jsonl) · [Intervals](summary.json)

Run `bash scripts/replay_r417.sh /tmp/new-r417` from a complete checkout.
Registered 665861e. First attempt 4ef7c22 failed before fitting
([record](../r417_initial/README.md)). Collection 05bbf55 used
explicit hidden_layer_sizes. Both training archives are byte-identical.
All six regressors reached 80 epochs with convergence warnings.
No retraining or selection based on test outcomes.

## Method

Replay R416's 2048 synthetic training and 384 reversed-rate evaluation
specifications. D is the 18-state exact dynamic program. M is the
frozen R416 classifier. B and R are matched squared-error regressors,
paired initialization 41611–3, batch 64, one 64-unit ReLU layer,
180 outputs. B predicts one-hot optimal actions. R predicts the
negative natural log of one plus the extra expected cost of each
legal action followed by optimal continuation. Extra cost is divided
by the cost of one probe to make it dimensionless. For example,
one extra probe equivalent gives −log(2). The best action has target
zero. Illegal actions have zero targets and are masked before decoding.
H reoptimizes R's first batch with all later choices fixed.
All arms validate and expand to the same 1024-byte R415 format.
No model is called after construction.

## Results

|Arm|Mean operating excess|Optimal cost /384|Identical table /384|Build ms per 384 median [range]|
|---|---:|---|---|---|
|D exact|0%|384 each|384 each|18.50 [18.38,20.16]|
|M classifier|1.759%|85,85,86|7,6,7|5.90 [5.85,6.06]|
|B one-hot regression|0.972%|106,106,121|17,15,23|5.86 [5.84,6.22]|
|R cost regression|0.338%|165,157,178|39,45,43|6.07 [5.80,6.22]|
|H root repair|0.068%|287,261,296|65,59,66|17.31 [16.32,17.80]|

**H08/H09 local PASS on replay.** R construction speed ratio 3.152×
[3.012,3.267] vs D, mean relative operating excess 0.338%
[0.286,0.394]%. Operating cost counts probes plus rounds weighted
by the specified price. Changing the targets alone lowered excess
by 0.634 percentage points vs B. Comparing only to M would also
include the effect of changing loss. Predictions differ off-path
and optimal cost does not require exact structural recovery.

Paired central 97.5% intervals, 10000 within-seed task draws after
averaging fits. Three shuffled timing repeats per fit, sum task
medians. Independent integer reply trees checked all training
costs, all 17280 held-out builds and root repairs. Exhaustive
execution of 731 distinct tables on all 1024 patterns (748544 runs)
preserved decisions. Raw trials follow R416's schema. M outcomes
matched the archived R416 audit.

## Costs and limits

Single Xeon Platinum 8573C core 0, uncontrolled clock (2300 MHz
snapshot), CPython 3.12.14, NumPy 2.3.5, sklearn 1.8.0, batch one.
Integer DP and float64 network with resident weights. R uses 95648
parameter bytes during construction. Specification preparation
7.40 ms, hard labels 128.38 ms or cost labels 265.42 ms. R training
1.147, 1.138 and 1.383 s. Charging specification preparation, cost
labels and one fit in full, divide offline seconds by observed D
minus R seconds per build. At the registered 1% tolerance this
projects 39141, 43611 and 50521 uncached builds to break even.
This excludes loading, maintenance, energy, peak RAM and downstream
excess. No conversion between probe units and CPU seconds is assumed.

There are only 35 × 34 × 30 = 35700 distinct unequal-rate ordered
specifications in this grid. Even the lowest projected break-even
exceeds one traversal. Memoizing D is an important alternative.
This replay compares Python integer loops with NumPy kernels. It
does not establish an architectural or lifetime advantage. Keep D
for the bounded grid. Next test native compiled D and caching against
R on fresh tasks before considering deployment. No project-wide
H1/H2/H3 decision.
