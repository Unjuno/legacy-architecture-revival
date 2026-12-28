# R457 · Change only the schedule at each leaf

[Protocol](../../research/R457.md) 2e9ed55 · [Collection](meta.json)
d190055 · [Analysis](summary.json) 095ef24 · [Runs](runs.jsonl)
**Local H1 PASS for all four contrasts.** Both replacements reduced
training, expected test and observed test work in all 32 paired
fits. No split, node count, binary size or terminal answer changed.
This isolates a representation choice within the fixed executor.

|Arm|Training work|Expected test work|Observed test work|Changed leaves|
|---|---:|---:|---:|---:|
|A rounded mean|68.14800|68.18070|68.01465|0|
|T teacher only|68.11403|68.14761|67.98152|3547|
|U mean or teacher|68.11147|68.14369|67.97794|2445|

Means in probe equivalents per regional request. Training and test
sets differ, so compare arms within columns. U retained A at 1102
of 3547 leaves. U saved 0.0540% of observed work vs A. No direct
U vs T significance test was registered.

|Savings vs A|Expected, paired interval|Observed, paired interval|
|---|---:|---:|
|T|0.03308 [0.02967, 0.03681]|0.03313 [0.02876, 0.03775]|
|U|0.03701 [0.03382, 0.04056]|0.03671 [0.03257, 0.04085]|

Shared offline selection evaluated 852–894 candidate and training
row pairs per fit. Median time was 26.73 ms (23.30–35.02 ms).
The regional gain is small and deployment amortization remains
open. Next compare A and U on new training draws and full mixed
streams, charging selection and the common grid. Include a cheaper
native selector and verify identical choices before pricing it.

## Replay and scope

Run `bash scripts/replay_r457.sh /tmp/new-r457` using R455 dependencies.
To analyze the archive, copy the result directory without summary.json
and run `python scripts/report_r457.py DIR`. Single Xeon 8573C core 0,
uncontrolled 2300 MHz snapshot, GCC 14.2 C++17 -O3 -mavx2, Python
3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0. Scalar requests in
transport groups of 250, double rates, byte actions.

R456 confirmation B trees and labels, seeds 45651–82. A emits the
rounded mean. T takes the intact teacher schedule minimizing average
R431 expected work on the leaf's own training rows. U also considers
A. Stable tie order puts A first, then ascending training index.
Every leaf uses only its training examples. R457 generates 80000
fresh R455-law regional queries and tapes with PCG64 45700.
Work counts probes plus rounds times price index divided by ten.
All contrasts are A minus alternative, positive favoring replacement.
Intervals resample 32 paired fits 20000 times (PCG64 45799), percentile
98.75% each for four contrasts at family target 95%. Conditional on
fixed query set and CART state. No global H2/H3 or speed inference.

Per-seed JSON rows contain zero-based leaf ID, training row indices,
mean training costs by candidate (A then teachers), and selected
indices for A, T and U. TXT contains the deployed tree. NPZ contains
trace and expected work. Log fields are seed, arm, shared selection
ns recorded once on A, binary bytes and R444 worker fields. Selection
covers training routing, candidate construction, scoring and both
choices. Excludes common training, audit, serialization and loading.
Worker order fixed. Absolute timing is diagnostic only.

Verify training labels against native DP, tree structure against
R456, selected schedule identity and native output against Python
traversal. Replay all traces and check stopping certificates. R452
expected scores checked every 100th query against R431.
