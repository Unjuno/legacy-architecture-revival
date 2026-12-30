# R416 · Fast schedule generation missed the operating-cost target

[Registration](../../research/R416.md) · [Host and training](meta.json)
· [Training labels](training.npz) · [Trials](tasks.jsonl.gz)
· [Independent checks](audit.jsonl) · [Statistics](summary.json)

Run `bash scripts/replay_r416.sh /tmp/new-r416` from a full checkout.
Registration d8b5a2f, collection f95108c. Synthetic task specifications
give short and long error percentages and a price per round in tenths
of one probe. Unlike R415's latent mixture, each task has a single
known channel with independent errors. The exact teacher therefore
needs only 18 nonterminal (observations, mismatches) states. Each
output specifies the next batch size for every state. A fixed compiler
validates legality and expands to R415's 1024-byte table. All methods
use the same executor without neural calls after construction.

Train on 2048 distinct specs with short rate below long (41600).
Test on 384 new specs with the inequality reversed (41601–3 ×128).
This is parameter distribution shift, not new grammars or guaranteed
unseen optimal schedules. M maps normalized rates and price to
18 × 10 masked logits through 64 ReLU units. All three fits reached
the fixed 80-epoch cap with sklearn convergence warnings. No retuning.
H keeps M's suffix and optimizes the root over all ten first batches.
K copies the nearest training table in normalized squared distance.
F asks all remaining questions. D solves by backward induction,
accounting for zero or one further mismatch. Two or more end the
process, so their future cost is zero.

## Results

|Policy|Mean excess operating cost|Optimal cost /384|Exact table /384|Build ms per 384 median [range]|
|---|---:|---|---|---|
|D exact|0%|384 each|384 each|20.23 [20.07,22.04]|
|F fixed|15.702%|39 each|0 each|1.60 [1.53,2.26]|
|K nearest|2.374%|109 each|18 each|29.02 [27.96,29.65]|
|M direct|1.759%|85,85,86|7,6,7|7.52 [7.47,9.40]|
|H assisted|0.459%|249,241,244|7,6,7|20.80 [19.62,22.98]|

**H08/H09 local joint FAIL.** M achieved 2.556× [2.341,2.766]
construction speed but exceeded the 1% quality margin [1.509,2.029]%.
Operating cost is expected probes plus the specified price times
expected rounds, measured in probe equivalents. Excess is the
taskwise cost divided by D cost minus one. This is distinct from
construction latency and binary decision accuracy. All schedules
preserve the final decision. Different off-path actions can produce
identical cost. Root repair recovers much of the loss without making
full tables identical, but H averaged slightly more construction
time than D. Keep D. Next compare a root-specific predictor trained
on the cost of wrong actions with the uniform slot loss.

Central 97.5% paired intervals from 10000 within-seed task draws
after averaging fits. Conditional on this training set and host.
Three shuffled repeats per arm and fit, sum task medians. Single
Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
CPython 3.12.14, sklearn 1.8.0, NumPy 2.3.5, single thread, batch
one. Integer exact DP, float64 learned inference. Python loops
vs NumPy kernels confound architectural speed claims. No deployment
speed, energy, peak memory or network latency inference.

Specification preparation 8.53 ms, teacher labeling and encoding
142.40 ms, training 3.375–3.386 s per fit (95,648 parameter bytes).
Build timing includes validation and conversion with resident
weights. No demonstrated break-even at matched quality. No H1/H2/H3
decision against a high-performance teacher.

## Verification and failed check

Full integer reply-tree optimization verified 2048 training labels,
all 384 held-out optima and all root repairs. The R415 executor
matched the decision rule on every binary reply sequence for 421
distinct schedules (431104 executions). Raw records store fit seed,
repeat, arm, 18 slots and build ns. Audit tuples store relative
excess, exact table flag, optimum cost flag and median ns.

The [initial audit](initial_partial.jsonl) stopped at zero-based
task 97, [31,3,3]. Taking a square root rounded the two nearest
distances to the same float. Squared distances for rows 944 and
416 were 0.3481179138321994 and 0.3481179138321995, mathematically
tied. The checker now sums squared coordinates directly to match
the original selection arithmetic. K can depend on floating-point
tie handling. No model, output, threshold or timing was changed.
