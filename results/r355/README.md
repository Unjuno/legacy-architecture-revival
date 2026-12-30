# R355 · Longer training with fixed observations

[Registration](../../research/R355.md) · [Loss curves and environment](meta.json)
· [Test logs](tasks.jsonl.gz) · [Summary](summary.json)

Run `bash scripts/replay_r355.sh /tmp/new-r355` from a complete checkout
with earlier archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy,
SciPy and scikit-learn. Collection commit 8f3bbe0. One pinned CPU,
2300 MHz snapshot, frequency uncontrolled, single BLAS/OpenMP thread.
Use `OPENBLAS_NUM_THREADS=1 python scripts/test_r355.py results/r355`
for independent verification on the collection environment. Exact
weight checks can be sensitive to changes of BLAS or processor.

S and T use the same float32 R181 network, 511 signed observations
as input coordinates, 128 hidden units and 55 output slots, trained
on R354 C's 4096 synthetic graphs with Adam for 20 and 200 epochs.
File suffixes identify evaluation blocks, subtract 100 for fit seeds.
NPZ arrays store weights then biases. BIN stores 4096 consecutive
11-byte predictions in R354 training order (ten destinations followed
by the accepting mask). Training exact counts compare canonical bytes.
Test exact counts use product traversal over all words. Word accuracy
uses 128 fresh length-70 strings per task. Each test graph receives
48 questions, flip probability 1% through length six and 9% above.
B selects from the 1024 tables already retrieved for R350 calibrated
question selection. All three consume identical answers. Once built,
only the discrete table is used for scalar word execution.

Times in ns except cpu_s. Totals include setup once, calibration per
16 tasks, shared acquisition, table construction and execution for
768 tasks. S and T add three fits plus one historical R354 C data
charge. Subtract data for corpus reuse. Excludes compilation, imports,
archive handling, validation, unused branches and generation of test
references. The independent checker trusts R350 bank selection.
Power, peak memory and a high-capacity teacher are unmeasured.

|Path|Train exact / 12288 repeated fits|Test exact / 768|Word accuracy|Test mismatches / 48|Total s|
|---|---:|---:|---:|---:|---:|
|S|15|0|60.15%|18.81|23.65|
|T|9457|0|59.66%|18.69|63.80|
|B|n/a|705|99.21%|2.50|4.14|

All three S weights reproduced R354 C exactly and the first 20 losses
matched T. All six fits reached their caps with convergence warnings.
The audit replayed 24576 training outputs and 1536 direct test outputs,
2304 language comparisons and 294912 test labels.

T minus S was −0.49 percentage points (99% interval −2.14 to +1.21),
UNCERTAIN at +1. T minus B was −39.55 points (−41.09 to −37.98),
FAIL at −1. T fits thousands of training tables per seed while missing
every unseen graph, even ignoring acceptance masks. Training examples
repeat across fits. This gap is consistent with memorization and rules
out a 200-epoch rescue here. It cannot distinguish a limited corpus
from the decoder's weak joint constraints or establish convergence.

Keep B under shared retrieval. Next compare frozen S and T as R345
search initializers against random and bank starts on fresh graphs
at fixed proposal count. A weak direct solution might still supply
useful partial structure. No project H1–H3 or novelty conclusion.
