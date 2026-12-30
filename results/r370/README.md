# R370 · What survives a change of words at fixed lengths?

[Protocol](../../research/R370.md) · [Raw](tasks.jsonl.gz) · [Worker runs](meta.json) · [Statistics](summary.json)

Run `bash scripts/replay_r370.sh /tmp/new-r370` with the
[R369 environment and archives](../r369/README.md). Collected at
c9e525b. Replay uses the same 384 tasks, 36 initial replies,
length sequence for the last 12 positions, 187 realized tail flips,
calibration, solver and evaluation strings as archived active A.
R takes uniformly shuffled unused words within each length.
M refreshes R339 on its own replies and maximizes variance within
each length. Both get privileged access to A's schedule. A values
are copied from R369. All use the same classical executor.

|Policy|Exact by seed|Total /384|Word %|Supply s|Solver s|
|---|---|---:|---:|---:|---:|
|A active|124,122,125|371|99.652|1.912|9.838|
|R random|66,75,73|214|93.972|0.247|4.637|
|M neural|77,74,78|229|94.175|0.440|5.083|

Stage times exclude obtaining the borrowed schedule, model setup,
training, calibration, weighting and execution. Different collection
runs preclude speed conclusions. R and M cannot replace A at these
reported costs.

Paired 98.4% cohort intervals in percentage points. A−R exact
+40.89 [35.42,46.88] PASS at +5, 157 gains, zero losses.
A−R word accuracy +5.68 [4.73,6.64] PASS at +1, 156 improved,
three worse. M−R exact +3.91 [−1.56,9.64] UNCERTAIN at +5,
48 gains and 33 losses. The identity of the queries matters even
after matching lengths and noise. This local H06 diagnostic leaves
the contribution of feedback versus fixed word choice unresolved.
Next compare committing to all twelve questions from the initial
catalogue posterior against refreshing after each response on new
graphs. No independent replication or H2/H3 decision here.

Audited source identity, length and selection rules, noise, 72
sampled global optima, 1152 language products and 147456 labels.
