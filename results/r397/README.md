# R397 · Retrieval supplies most of the usable structure

[Registration](../../research/R397.md) · [Fits](meta.json) · [Raw](tasks.jsonl.gz)
· [Audit](audit.jsonl.gz) · [Intervals and switches](summary.json)

Run `bash scripts/replay_r397.sh /tmp/new-r397` with a full checkout.
Collection 3237059. R396 split, 1920 synthetic training logs from
R385/388/389/390/392 and 384 previously studied R395 evaluation logs.
All 2304 transition graphs distinct. Acquisition policies vary across
archives. R395 questions already use classical retrieval, so R is
conditional on adaptive observations and does not bypass acquisition.

## Controlled comparison

Every fit uses the same 575–64–55 MLP (323512 bytes of float64
parameters), Adam batch 64, 40 epochs and shared seed within each
comparison. All 12 fits reached the iteration cap with convergence
warnings. The same R396 constrained decoder maps one output vector
to ten transitions and five acceptance bits, without repair.
All arms include nine length weights. R adds 511 signed observation
coordinates. M adds the 55 weighted candidate marginals from R396.
J uses both. U pairs each raw log with the preceding task's marginals
within the split, wrapping at the boundary. Unused coordinates are
zero. Nominal capacity matches but active inputs and scaling differ.

|Input|Exact languages /384 by fit|Edge %|Word %|Build ms|Serve ms|
|---|---|---:|---:|---:|---:|
|R raw|1, 0, 0|34.78|57.20|23.2|152.7|
|M marginal|353, 352, 350|97.19|98.99|316.8|157.3|
|J joint|326, 327, 329|96.83|97.57|317.5|156.8|
|U unrelated|0, 0, 0|34.77|56.49|320.8|156.8|

Central 98.4% paired intervals average fits within task first.
The three fits share evaluation tasks. U inference conditions on
the fixed shift, which induces dependence between neighboring rows.

* M minus R +91.49 pp [88.54, 94.27], PASS at +10 pp.
* J minus M −6.34 pp [−8.68, −4.17], FAIL at +1 pp.
* J minus U +85.24 pp [82.20, 88.19], PASS at +10 pp.

Adding raw coordinates to M lost 27, 25 and 21 recoveries with no
gains. This establishes harm for this training recipe. It does not
identify the cause. A useful next test scales the raw block before
training to equalize its norm with the marginal block, using training
data only. The missing retrieval prior is a major limitation for
R under this budget. M still trails R395 H (358) and the unlearned
R396 Q (353 on every repeat) on average. Retain the classical path.
This is local evidence for an input effect with retraining. It
does not establish historical causality, H2 or H3.

## Cost and verification

Times sum per-task medians over three interleaved repeats and average
across seeds 39701–3. Batch one, pinned CPU 0, Xeon Platinum 8573C,
uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 helper, Python 3.12.14,
NumPy 2.3.5, sklearn 1.8.0, one thread. Build includes block assembly,
MLP, grammar and format checks. Serving uses only the 11-byte table
on 128 length-70 strings per task. No neural serving calls. Archived
acquisition, imports, serialization, scoring and audit are excluded.
Combined archive read 0.833 s. R/M/J/U feature preparation took
0.072/1.529/1.549/1.587 s and mean fits 1.459/1.329/1.390/1.470 s.
No combined native throughput, peak RAM or energy claim.

Independent replay reconstructs marginals from all candidate votes,
checks all model outputs and 13824 trial label vectors, structure,
reachability, minimality and product equivalence. Nonminimal outputs
remain in the scores. Each NPZ contains W,V,b,c in order.
