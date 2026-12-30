# R358 · Repeated questions with length-dependent reliability

[Protocol](../../research/R358.md) · [Raw answers and banks](tasks.jsonl.gz)
· [Host](meta.json) · [Estimates](summary.json) · [Uniform-noise predecessor](../r337/README.md)

Run `bash scripts/replay_r358.sh /tmp/new-r358` from a full checkout
with predecessor archives, Linux AVX2/POPCNT, G++, Python, NumPy,
SciPy and scikit-learn. Collection cebe859. Single pinned CPU,
2300 MHz snapshot, frequency uncontrolled, one BLAS/OpenMP thread.
Three seeds 35801–3, each 512 new synthetic minimal binary five-state
graphs. The prefix consists of 24 fixed and 12 sampled words.
All policies retrieve the same 1024 tables. Twelve further questions
and 128 fresh uniform length-70 test strings follow per task.

R350 C always asks unused questions. R and P use the R336 lazy
voter with both calibration and repeats enabled. Each graph contributes
19 votes at minimum mismatch count and one at one above minimum.
Maximize the product of yes and no mass scaled by squared reliability
from R352 calibration. A word may appear twice only if its score
strictly exceeds all unused words. A disagreement between two replies
adds equal cost to every deterministic machine. The first answer
still affects retrieval and subsequent questions.

R draws fresh flips. P returns the first reply again, consuming but
ignoring the new draw. C serves as the control in both worlds.
P deliberately treats correlated evidence as independent. Flip rates
are 1% for lengths 0–6 and 9% for 7–8. Calibration uses 64 trials per
length per 16 tasks. Final selection uses integer log odds. Pair error
matrices have first-response error as row and second-response error
as column (0 correct, 1 wrong). These pairs are adaptively selected.

Times in ns. Total includes setup, simulated calibration and conversion,
retrieval, acquisition with reply simulation, scoring and scalar execution
of 11-byte tables. Local distributions exclude setup and calibration.
Compilation, reference labels, I/O, checks and unused diagnostics are
excluded. No generator, peak RAM, power or large teacher measurement.

|Policy|Repeats|Exact / 1536|Word %|Total s|
|---|---:|---:|---:|---:|
|C unused|0|1413|99.186|18.405|
|R independent|907|1409|99.144|18.396|
|P persistent|940|1383|98.853|18.522|

R−C lost 0.26 percentage points (99% interval −0.78 to +0.26),
FAIL for a one-point gain. Three gains, seven losses, 1526 unchanged.
C−P gained 1.95 [0.977, 2.995] and R−P gained 1.69 [0.716, 2.669].
Both are UNCERTAIN at the registered one-point threshold. The tiny
timing differences do not establish an efficiency advantage.

R observed 104 wrong-to-right and six right-to-wrong pairs. These
conflicts canceled evidence without identifying the right answer.
P repeated 107 errors. [Post hoc product checks](coverage.json)
found no equivalent table in 52 banks, accounting for 52 of C's
123 failures. On the 103 tasks with R conflict and a covered answer,
C recovered 80, R 79 and P 53. This is a selected subset, not a
causal estimate. Keep C. Next test whether reliability-weighted
retrieval on the first 36 answers improves coverage and downstream
recovery with the same 1024 slots and total budget.

Verified all 96 calibrations, 55296 adaptive decisions, 4608 product
checks and 589824 labels. The extended native voter reproduced all
768 R357 archived no-repeat question sequences and winners. These
are synthetic local results only. H1–H3 remain open.
