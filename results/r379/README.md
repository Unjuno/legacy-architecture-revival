# R379 · Intact candidate tables at fixed selection width

[Registration](../../research/R379.md) · [Traces and banks](tasks.jsonl.gz)
· [Environment](meta.json) · [Decisions](summary.json) · [Audited candidate IDs](selected.jsonl.gz)
· [Tail separation](distance.json)

Run `bash scripts/replay_r379.sh /tmp/new-r379` from a full checkout
with [R378 prerequisites](../r378/README.md). Collection 27d8ffc.
Linux pinned CPU, 2300 MHz snapshot, uncontrolled clock. One
BLAS/OpenMP thread, GCC -O3 with AVX2/POPCNT retrieval. R339 float32
probabilities, float64 tie scores and integer coverage gains.

## What is held fixed

Three seeds 37901–3 × 128 new synthetic minimal binary five-state
graphs. Each task starts with 36 answers, then two batches of six,
3 ms injected local sleep per request. H64 calibration per 16 tasks,
position-coupled flips at 1% through length six and 9% above.
All alternatives construct an 11-byte DFA using R367 on 48 replies,
then run 128 fresh length-70 words with no neural calls.

T, C and L fix a 1024-table shortlist after reply 36. At 36 and
42 they choose 64 intact tables minimizing unweighted disagreement
and use the same R378 equal-mass pair coverage. T takes its shortlist
from the matching R327 block of 4096 training graphs, C and L from
R364 catalogue retrieval. T uses byte-order ties and freezes the
shortlist here, unlike R378. The gold graph cannot occur in T.
The catalogue enumerates the target family independently of test
answers. Its search space is larger. The comparison measures the
combined source and retrieval effect at matched downstream width.

For L only, among equal losses prefer greater expected agreement
with R339 probabilities on unobserved words. For binary table answer
y and predicted probability p, agreement is 1−p+y(2p−1). The first
two terms are constant across candidates, leaving a dot product.
Residual ties use table bytes. M is the stronger R374 reference with
likelihood weighting over the full shortlist. It need not use 64 rows.
No arm uses the target identity in selection. The selected archive
indexes each byte-sorted shortlist from zero. T shortlist membership
uses loss then bytes. C and L remove the leading loss byte before
sorting. The independent replay records IDs and checks every resulting
question. Later answers can differ across methods.

## Accounting

Three randomized repetitions per task. Reuse sums task medians
including acquisition, simulation, solver and execution, plus solver
binding, calibration and applicable model loads, length lookup,
catalogue setup or training signature preparation. Full adds the
three historical R339 data, preparation and fit costs to L, and
training graph generation to T. Residuals subtract recorded waits
before taking medians. Exclude imports, compilation, reference labels,
validation and archive I/O beyond model or template setup. The
controller holds all resources. Isolated peak RAM and energy are
unmeasured. Native M and Python/NumPy alternatives have different
implementation costs.

|Policy|Exact by seed|Total /384|Word %|Reuse s|Residual s|Full s|
|---|---|---:|---:|---:|---:|---:|
|M weighted reference|119,118,118|355|99.239|10.846|7.238|10.846|
|C catalogue 64|108,109,99|316|98.069|13.971|10.372|13.971|
|T training 64|81,78,83|242|95.559|10.307|6.713|12.825|
|L learned ties 64|112,110,104|326|98.399|14.438|10.832|22.359|

## Local H06 decisions

Central 98.8% paired percentile intervals from 10000 resamples
of 16-task cohorts within seeds. Quality differences in points.

|Contrast|Estimate [interval]|Minimum|Decision|
|---|---|---:|---|
|C−T exact|19.27 [15.36,23.44]|5|PASS|
|L−C exact|2.60 [−1.82,7.29]|5|UNCERTAIN|
|L−M word accuracy|−0.84 [−1.49,−0.25]|−1|UNCERTAIN|
|L reuse savings vs M|−33.12% [−36.39,−29.79]|10%|FAIL|

C gained 87 exact recoveries and lost 13 versus T. At 36 replies
the best candidate averaged 1.49 mismatches for C and 5.09 for T.
C included the true table in 324 first batches, T in zero by design.
In 372 tasks with the true table and a competitor carrying positive
initial M mass, clean tail predictions left a target tie in 337 T,
208 C, 208 L and 88 M cases. These post hoc associations cannot
isolate target inclusion from near-neighbor quality.

L changed first-round membership on 380 tasks and the ordered
questions on 378. It added the target nine times and removed it
nine times. L gained 29 recoveries and lost 19 versus C. In the
second round the membership comparison on L's own history changed
381 sets. The two policies now receive different observations.
L spent 5.319 s acquiring answers excluding waits versus 4.572 s
for C and 1.428 s for M (sums of stage medians). Keep M. Next test
a diagnostic that removes the target from the C bank before selection
against a matched random removal. Gold-dependent removal must stay
outside any practical ranking or cost claim.

Verified minimality, 4608 trial records, 96 sampled global optima,
1536 language products and 196608 labels. Independently reconstructed
2304 candidate sets and verified the resulting questions. R377 and
R378 summaries reproduced unchanged. No learned teacher comparison.
