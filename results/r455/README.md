# R455 · Stratification modestly improves expected regional work

[Protocol](../../research/R455.md) cafe473 · [Collection](meta.json)
46f21e0 · [Analysis](summary.json) 2125bc0 · [Runs](runs.jsonl)

**Local H02 mean expected work PASS. Three other tests UNCERTAIN.**
Stratified B used less expected work in 24/32 training pairs,
saving 0.0119% of the iid mean. B won 16/32 on observed tapes.
Both estimated standard deviations fell, but their intervals
allow increases. No demonstrated stability or deployment gain.

|Across training draws|I iid|B stratified|I minus B, 98.75% paired interval|
|---|---:|---:|---:|
|Expected mean|68.20994|68.20180|0.00814 [0.00068, 0.01571]|
|Expected SD|0.01451|0.01087|0.00365 [−0.00254, 0.00970]|
|Observed mean|68.23961|68.23467|0.00494 [−0.00345, 0.01392]|
|Observed SD|0.01675|0.01342|0.00333 [−0.00431, 0.01048]|

Units are probe equivalents per request. Compute each fit's
mean on the same 80000 low-rate requests. SD is the sample
standard deviation of those means. Each bootstrap replicate
resamples 32 paired training draws together. Percentile intervals
target family 95% over four tests, conditional on this query set
and CART state. Small-sample dispersion inference is approximate.
Training and test draws are new. This comparison does not measure
a generator advantage. Next compare multiple grid shapes against
iid and a Latin hypercube at equal label count, freezing selection
on a separate development set before a new confirmation.

## Reproduction and files

Run `bash scripts/replay_r455.sh /tmp/fresh-r455` with R454
dependencies. For archived analysis copy the results directory
without summary.json and run `python scripts/report_r455.py DIR`.
Pinned Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC
14.2 -O3 -mavx2, Python 3.12.14, NumPy 2.3.5 and scikit-learn
1.8.0. Single thread, scalar requests, transport blocks of 250.
Double rates, byte actions. PCG64 seeds per protocol. CART uses
minimum two samples per leaf, 158 rounded schedule outputs and
the fixed threshold-two executor. No runtime generator.

Each arm receives 256 fresh exact DP labels. I uses uniform
jitter directly. B adds it within each of 8 early-rate, 4 late-rate
and 8 price bins per axis. Common row permutation. Check every cell
is represented once, shared jitter, regenerated test tape, all
stopping certificates and independent trace replay. R452 expected
scores checked every 100th query against Python. Observed work
counts probes plus rounds times the third coordinate divided by ten.

Training NPZ names combine seed and arm. test.npz contains rates
and packed tapes. Log columns are seed, CART state, arm, tree digest,
policy/trace digest, fit ns, coordinate transformation ns, label ns
and binary bytes. Digest filenames give tree text and NPZ outputs
(trace and expected work). Values in summary are ordered I then B,
ascending seed. Median binary size 40664 bytes in both arms. Timers
exclude shared random draws, serialization and deployment. I always
ran first. Do not infer end-to-end speed from these diagnostics.
