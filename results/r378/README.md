# R378 · Generating joint answer patterns for classical selection

[Registration](../../research/R378.md) · [Host](meta.json) · [Traces](tasks.jsonl.gz)
· [Decisions](summary.json) · [Reconstructed patterns](patterns.npz)
· [Distance audit](distance.json) · [State bounds](states.json)

Run `bash scripts/replay_r378.sh /tmp/new-r378` from a full checkout
with [R377 dependencies](../r377/README.md), R327 retry training
archives and R339 weights. Collection 736fe52. Linux, 2300 MHz snapshot,
uncontrolled clock, one pinned CPU and one OpenMP/BLAS thread.
GCC -O3 AVX2/POPCNT retrieval. Integer coverage scores and float32
neural inference. Setup and versions in meta.json.

## What is generated

Three fresh seeds 37801–3 × 128 synthetic minimal binary five-state
graphs. At 36 and 42 replies rank unused words for the next six.
All policies spend 48 answers over three requests with 3 ms injected
sleep each. Position-coupled flips at 1% through length six and 9%
above, H64 calibration per 16 tasks. All use the same weighted R367
constructor and 11-byte DFA running 128 fresh length-70 words.
There are no neural calls during deployed execution.

- M retrieves 1024 candidate tables from the R374 catalogue and
  uses likelihood-weighted pair coverage. N ranks by calibrated
  marginal variance from the R339 MLP as in R377.
- T takes the 64 closest clean signatures by unweighted disagreement
  among 4096 R327 training graphs per block. No neural scoring.
- J uses the same templates. Each of 511 columns gets as many ones
  as the rounded R339 expected count among 64. Prefer original ones,
  breaking ties with seeded uniform noise. S independently shuffles
  each adjusted column. This preserves counts on the same history.
  Later histories can diverge. T/J/S use the same equal-mass greedy
  pair coverage and calibrated factors. Only M sees the full catalogue.

The generated object is a table of predicted answers for selecting
questions. The final executable is separately reconstructed from
observations. The audit regenerates the patterns from the recorded
histories. Unpack `packed` along the last axis in NumPy's default bit
order for axes task, J/S/T, round, word, candidate. Candidate counts
are fixed across J/S/T. There is no candidate-count scaling claim.

## Cost accounting

Three randomized repeats per task and arm. Reuse sums task medians
including simulator, acquisition, solver and execution, plus calibration
and applicable catalogue, model, template and solver setup. Residuals
subtract actual waits before aggregation. Full adds historical R339
data, preparation and fitting for neural alternatives and original
training graph generation alone for T. T/J/S charge rebuilding the
4096 × 511 byte template matrix in setup. Excludes reference labels,
compilation, archive I/O beyond model and template setup, imports and
validation. The controller holds all resources. Isolated peak RAM and
energy unmeasured. Backend and system load can affect speed.

|Policy|Exact by seed|Total /384|Word %|Reuse s|Less waits s|Full s|
|---|---|---:|---:|---:|---:|---:|
|M catalogue|120,118,111|349|99.253|11.107|7.517|11.107|
|N marginal|77,79,74|230|94.226|8.352|4.759|16.273|
|J neural counts|80,74,71|225|94.246|11.399|7.807|19.320|
|S shuffled|73,80,74|227|94.261|12.118|8.524|20.039|
|T templates|80,73,74|227|95.056|10.505|6.900|13.023|

## Registered decisions

All five local H06 tests FAIL at the specified margins. Central 99%
intervals from 10000 paired cohort draws within seeds. Quality
differences are percentage points.

|Contrast|Estimate [interval]|Minimum|
|---|---|---:|
|J−S exact|−0.52 [−5.73,4.69]|5|
|J−T exact|−0.52 [−5.21,3.91]|5|
|J−N exact|−1.30 [−6.77,4.43]|5|
|J−M word accuracy|−5.01 [−6.56,−3.47]|−1|
|J savings vs M|−2.63% [−6.35,0.66]|10%|

The first three intervals include zero. They exclude the registered
improvement without establishing harm. Against M, J rescued seven
exact recoveries and lost 131. Summed acquisition medians excluding
waits rose from 1.759 to 3.327 s while search fell from 5.428 to
4.147 s. Stage medians need not sum to pipeline medians.

## Post hoc structural falsification

For one binary answer vector, take every prefix and suffix of length
zero through four. For each of the 31 prefixes form its vector of
31 answers after appending each suffix. Concatenations have length
at most eight and are covered by the 511 columns. Two prefixes leading
to the same deterministic state must agree on every continuation.
Thus the integer number of distinct vectors lower-bounds the required
state count. More than five proves incompatibility. At most five
alone cannot certify a valid five-state realization.

All 49152 J signatures exceeded five (minimum six, median 30 in both
rounds). All S signatures exceeded five too. Every T signature had
bound five. Editing individual columns to match predicted frequencies
can destroy the joint constraints of a deterministic machine. This
rejects these J rows as direct five-state outputs, even before the
shuffle. It does not invalidate the deployed DFA or establish the
cause of the selection gap. T retains valid tables yet recovers only
227 languages. Among 365 tasks with the target and a competitor in
the positive-mass M bank, 329 J tails and 327 T tails left a clean
target tie, versus 93 M tails. Next hold the 64 candidates fixed
within a comparison and change only the retrieval source from
training examples to top catalogue matches. Keep M for now.

Verified target minimality, 5760 trial records, 120 sampled global
optima, 1920 language products and 245760 labels. All 2304 independently
reconstructed matrices matched production replay bit for bit. R377
summary regenerated unchanged. No general teacher or H1–H3 claim.
