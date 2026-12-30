# R368 · Asking questions with a frozen neural predictor

[Registration](../../research/R368.md) · [Traces and outputs](tasks.jsonl.gz)
· [Host and worker peaks](meta.json) · [Decisions](summary.json)

Run `bash scripts/replay_r368.sh /tmp/new-r368` from a full checkout
with prior archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy,
SciPy and scikit-learn. Collection b30a4ed. One pinned CPU,
2300 MHz snapshot, frequency uncontrolled, single BLAS/OpenMP thread.

Three fresh blocks of 128 synthetic minimal binary five-state graphs
(seeds 36801–3). R352 H64 calibration per 16 tasks, 64 trials per
length, 1% flips through length six and 9% above. Shared initial
36 replies. Couple simulated flips by reply position. All methods
spend 12 more unused questions and pass only weighted observations
to the same standalone R367 solver. Each 11-byte result executes
128 fresh uniform length-70 strings without neural calls.

- A uses R364 retrieval and R361 L likelihood voting.
- P takes the next 12 unused shuffled words. H prioritizes shortest
  words with the same shuffle for ties.
- F and N use [R339](../r339/README.md) 33901–3 float32 MLPs,
  132988 parameter bytes per block. The 32-unit hidden layer predicts
  clean answers to 511 words. Maximize predicted Bernoulli variance
  times calibrated reliability. F commits at reply 36, N recomputes
  before every remaining query. Only question choice is learned.
  R339 used uniform 5% noise and 36 observations during training.

Cost totals in ns charge calibration, query generation, weight indexing,
solver, and Python scalar execution. A includes catalogue setup. F/N
include model loading for reuse and historical R339 data, preparation
and fitting in full totals. Excludes reference labels, interpreter
startup, imports, file I/O beyond model loading, validation and solver
transport. Worker wall times include pipes and startup. Worker VmHWM
excludes acquisition. The shared controller loads the catalogue to
run A. P/H/F/N receive no bank. Isolated whole-path peak RAM and
energy were not measured.

|Policy|Exact / 384|Word %|Length 7–8 / 4608|Reuse s|Full s|
|---|---:|---:|---:|---:|---:|
|A bank|368|99.666|1647|11.056|11.056|
|P random|206|93.675|3512|9.128|9.128|
|H shortest|212|93.998|0|4.750|4.750|
|F fixed MLP|228|95.229|2|7.439|15.360|
|N refreshed MLP|224|95.101|3|7.107|15.028|

Paired differences in percentage points with 99% intervals:

- N−P exact +4.69 [−0.52, 10.16], UNCERTAIN at +5.
- N−H exact +3.13 [−1.82, 8.85], UNCERTAIN at +1.
- N−F exact −1.04 [−3.91, 2.08], UNCERTAIN at +1.
- N−A word accuracy −4.57 [−5.62, −3.60], FAIL at −1.

Refreshing changed the set of questions on 367 tasks. It rescued
12 exact answers and lost 16 against F. The learned policies almost
never chose long words. H spent only 4.243 s in the solver vs
8.635 s for random P. Changes in construction cost exceed changes
in selection time, so query counts alone do not predict total cost.
Keep A when quality matters. Test removing only the reliability
multiplier from neural selection on fresh data to separate predictor
bias from suppression of informative but noisy long words.

Verified train/test graph separation from R327, non-bank selection,
all flip streams, 120 sampled global optima, 1920 products and 245760
labels. The audit trusts A's established question selector. No
teacher comparison or general H1–H3 conclusion.
