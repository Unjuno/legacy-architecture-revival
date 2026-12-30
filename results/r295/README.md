# R295 · Tie selection on the archived R294 pools

**H02, H06 and H10 UNCERTAIN.** Keep first minimum for exact recovery
on the extended learned beam L. No selector demonstrated the registered
gain. This replay conditions on a known synthetic sample.

|L selector|Exact /384|Word accuracy %|Mean selection µs|
|---|---:|---:|---:|
|F first minimum|146|89.722|3.18|
|S slot agreement|144|89.622|57.00|
|V behavioral agreement|142|90.135|7005.37|
|N learned score|146|89.101|78.27|

221 L tasks had multiple minimizers (maximum 576). Relative to F, S
fixed seven languages and broke nine. Relative to S, N fixed 14 and
broke 12. V raised word accuracy on 46 tasks and lowered it on 22
relative to S. Its mean gain was 0.513 pp, with all three 99% intervals
including zero. V spends extra compute on unlabeled words from the
target distribution. Its Python implementation cost is backend specific.

## Diagnostic transfer

|R294 beam|Exact F/S/V/N|Word accuracy F/S/V/N (%)|
|---|---|---|
|B empirical resolved|92/92/91/95|84.66/84.92/85.32/84.78|
|A learned resolved|109/108/106/111|86.32/86.44/86.86/85.94|
|E empirical extended|138/137/137/137|88.54/89.14/89.67/88.52|

V gave the highest observed word accuracy on all four pools.
It never increased exact recovery over F. One explanation is that
agreeing with common predictions rewards approximation. With independent
symmetric label flips, two machines with equal disagreement counts
assign equal likelihood to the observed answers. Priors can still differ.
Next compare targeted distinguishing questions against random questions
with identical answer counts and the same initial ties.

## Reproduction

Run `bash scripts/replay_r295.sh /tmp/new295` on Linux using the R291
Python dependencies and [protocol](../../research/R295.md).
See meta.json for CPU and versions. Pinned single thread, uncontrolled
clock, batch one, float32 network logits scored in float64, integer
vote counts. A tie set is concatenated 11-byte tables encoded as hex.
Labels and truth each encode 128 binary bytes. All first selections
matched R294. Raw durations are ns. Summary time vectors are mean,
minimum, median and maximum µs. L tie extraction took 5599.68 µs on
average, including rescoring. It is shared across selectors. Do not
add that time to the original R294 scoring cost without removing the
duplicated computation. Singletons bypass scoring. N includes forward
time when used. Loading, R181 training, original construction, serving
and audit are outside selection timings. No energy, peak or H1–3 test.

Independent mask enumeration and selector replay verified all 1536
tie sets and 6144 choices, including their held-out predictions.
