# R454 · Training draws explain most regional variation

[Protocol](../../research/R454.md) f402808 · [Collection](meta.json)
369a55a · [Analysis](summary.json) e5738b4 · [Runs](runs.jsonl)

**Expected contrast PASS, realized contrast UNCERTAIN.** Sample
45022 increased S's expected disadvantage vs L relative to the
average of the other two draws under each CART state. These are
low-rate queries only. Positive means S needs more work.

|Training sample|State 45021|State 45022|State 45023|
|---|---:|---:|---:|
|45021|0.00063|0.01420|−0.00012|
|45022|0.03301|0.03417|0.03114|
|45023|0.01671|0.00620|0.00214|

Mean S minus L in probe equivalents per request. For each column,
subtract the average of rows one and three from row two. Conditional
simultaneous intervals at family 95% across six paired contrasts:

|State|Expected contrast|Realized contrast|
|---|---:|---:|
|45021|0.02434 [0.02127, 0.02741]|0.03481 [0.00428, 0.06534]|
|45022|0.02397 [0.02076, 0.02719]|0.02811 [−0.00302, 0.05924]|
|45023|0.03013 [0.02686, 0.03341]|0.03856 [0.00784, 0.06929]|

For the nine expected differences, training draw accounts for
84.83% of variation, CART state 5.25% and interaction 9.92%.
For S alone the training fraction was 79.69% on the three selected
draws and 99.35% on 12 new draws. Every fixed sample produced three
distinct tree texts and three distinct policy/trace digests across
states. Each fraction divides the mean squared component by the
mean squared deviation of cell means from the grand mean. Components
are centered row means, centered column means and the remaining
interaction. They are orthogonal in this balanced table. These are
descriptive fractions for the tested draws and states. They cannot
identify a missing training region or estimate population shares.

## Replay and audit

Run `bash scripts/replay_r454.sh /tmp/new-r454` with R450 dependencies.
To recompute statistics copy the archive without summary.json and run
`python scripts/report_r454.py DIR`. Pinned Xeon 8573C core 0,
uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2 C++17, Python
3.12.14, scikit-learn 1.8.0, NumPy 2.3.5. Scalar execution,
transport groups of 250, double rates and byte actions.

54 fits share 80000 fresh synthetic queries and tapes. PCG64
45400 generates test.npz. Training files named by draw seed hold
256 specifications and exact DP labels. L prepends the verified
R451 grid. Both use R451 settings. Check all six original diagonal
tree texts against R451. Log columns are draw, state, arm, tree
text digest, policy/trace digest and fit ns. Digest-named TXT and
NPZ files store trees and traces with expected scores respectively.
Recompute schedules by native traversal. Replay every trace and
verify stopping certificates. R452 expected scorer checked against
Python every 100th query. Realized work counts probes plus rounds
times price index divided by ten. No timing or deployment claim.

Next compare randomized stratification of the 256 teacher draws
against iid sampling at equal solve count, using new train and test
seeds. Test both mean excess work and variation across draws.
