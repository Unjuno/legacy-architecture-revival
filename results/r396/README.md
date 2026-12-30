# R396 · Does the learned decoder add to retrieval?

[Registration](../../research/R396.md) · [Training](meta.json) · [Trials](tasks.jsonl.gz)
· [Audit](audit.jsonl.gz) · [Intervals](summary.json) · [Post hoc membership](membership.jsonl)

Run `bash scripts/replay_r396.sh /tmp/new-r396` with a full checkout.
Collection 6eb1a01. See the script for dependencies and flags. Linux,
Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot, GCC 14.2,
Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0, one thread. Weights
39601–3 are saved as NPZ in layer order W,V,b,c. Adam batch 64,
float64, 40 epochs. All three fits warned about nonconvergence at
the fixed limit. No extension or selection.

## Matched intervention

Train on 1920 synthetic B logs from R385,388,389,390,392. Evaluate on
384 previously studied R395 H logs. All 2304 canonical transition
tuples are distinct. The historical acquisition policies differ.
All test constructors receive identical 48 replies, calibrated
weights and 1024 ordered candidates. C selects first minimum weighted
loss. Q summarizes each edge by five destination probabilities
and each acceptance bit by one probability, with candidate mass
proportional to exp(−loss/1000). Q uses these directly. The MLP
learns 55 binary targets for the known canonical machine from the
55 marginals. A ranks existing tables by the product of selected
edge probabilities and binary mask likelihoods. D emits all slot
probabilities at once. Q and D greedily choose legal destinations
in discovery order, reserving enough edges to reach all five states,
and threshold bits at 0.5. No repair or post-generation fitting.
All use the same 11-byte DFA and scalar executor. No model calls
occur in the serving loop. D still needs a catalogue upstream.

|Constructor|Exact per fit /384|Mean word %|Build ms|Execute ms|
|---|---|---:|---:|---:|
|C minimum loss|355 / 355 / 355|99.22|185.6|156.9|
|Q marginal grammar|353 / 353 / 353|99.20|315.3|163.9|
|A learned selection|353 / 351 / 351|99.00|332.7|161.6|
|D direct slots|352 / 351 / 350|99.05|319.3|162.0|

R395 H recovered 358. Structural and functional exact counts
coincided. All outputs were executable. D produced 2, 2 and 4
nonminimal machines. Independent audit recomputed all bank losses,
marginals, decisions, language equivalence and held-out labels.
Post hoc, ten targets were absent from their bank. D emitted 7, 6
and 7 tables outside the bank. None recovered a target. This limits
the case for synthesis here. The 20 outputs share evaluation tasks.

## Decisions and costs

Central 98.4% intervals average the three fits within each task
before paired cohort resampling. Local claims only.

* H08 D minus R395 exact −1.82 pp [−3.56, −0.17], UNCERTAIN at −1 pp.
* H04 A minus C exact −0.87 pp [−2.69, +0.78], FAIL at +1 pp.
* H09 D vs C construction savings −71.97% [−75.54, −67.84], FAIL at +10%.

Times are sums of task medians over three shuffled repeats averaged
across fits, batch one. Include exhaustive C++ loss evaluation,
Python/NumPy construction, format checks and 128 length-70 predictions.
These are conditional costs after retrieval. R395 recorded shared
setup 162 ms, retrieval 450 ms and selection 285 ms. Its optimized
native final build took 104 ms and execution 5 ms. Runs and backends
differ. Do not add those times as a measured integrated comparison.
Offline archive reading took 0.762 s, features 1.511 s and fitting
0.506–0.914 s per head. Each head adds 57272 bytes. Charging common
read and preparation to one fit costs 2.779–3.187 s before reuse
(7.24–8.30 ms per build across 384). Historical log creation,
imports, serialization, scoring, peak RAM and energy excluded.
No observed per-build saving to amortize. No teacher speed claim.

Keep R395. Next compare raw observations with bank marginals under
identical training tasks and executable grammar to isolate how much
of D's accuracy comes from retrieval.
