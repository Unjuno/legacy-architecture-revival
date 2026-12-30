# R668–670 | When to switch and what a graph cannot tell us

## R668 — Retaining the original proposal

[Protocol](../../research/R668.md) · [probabilities, decisions and timings](run.json) · [paired audit](report.json)

Both proposal heads reproduced all 535 archived WebNLG development decisions from [R660](../r660/README.md) and [R667](../r665/README.md). For training the selector we excluded each outer subject fold from the supervised fitting of both proposals, including the inner score and graph construction. Unsupervised vocabulary and training predicate inventory remain shared. The selector learned from 155 potential repairs and 381 potential regressions among 4,055 training records. Ties provide no directional supervision.

|Decision|Exact|Gains vs prefix|Losses vs prefix|
|---|---:|---:|---:|
|Keep prefix|322|0|0|
|Always use co-occurrence|310|22|34|
|Learned switch|321|2|3|
|Shuffled labels 66801|324|2|0|
|Shuffled labels 66802|322|0|0|
|Shuffled labels 66803|322|0|0|
|Oracle, diagnostic|344|22|0|

FAIL for one point of improvement. The learned gate changed eight predictions, including three changes between wrong answers. Its exact difference was −0.19 percentage points (paired first-subject 95% interval −1.02 to +0.59, 10,000 draws). The best shuffle is not a selected policy. Few decisive changes and repeated evaluation make generalization uncertain. No independent source was introduced. The 22 possible gains show headroom without showing that these features identify the right cases.

On the R660 host with one thread on CPU 2, ten additional ridge solves took 6.75 s in aggregate including slicing and prediction. Nested and final proposal preparation took 1.42 s. Selector fitting took 2.94 ms and its probability calculation and selection took 0.89 ms across development. These are segments excluding shared encoding and prior cross-fits, insufficient for an H2 cost claim.

## R669–670 — A separate information limit

[R669 construction](../../research/R669.md) · [exact tables and five samples](../r669/report.json) · [general proof](../../research/R670.md) · [independent enumeration](../r670/report.json)

R669 PASS. With balanced contexts, even perfect singleton and pair frequencies plus the entire size distribution allow at most 15% expected exact recovery in the constructed example. The full conditional table allows 20%. A classical empirical mode estimated from 1,000 observations per context found both optimal actions in all five seeds. Evaluation uses exact probability masses. No language model is involved.

R670 PASS. The proof constructs a collision for any fixed positive interaction order with two more slots than that order. The gap shrinks with order. An independent enumerator checked orders 1–10, including equality with the archived four-slot construction. A single additional conjunction distinguishes the contexts on this family. These results concern the information available to a decoder. They do not explain the measured WebNLG failure by themselves. R668 also sees text-derived scores and R667 uses a global graph. Neither is restricted to these exact conditional summaries.

**Decision.** Keep the lexical prefix. Test a size-conditioned graph against an unconditional graph with identical candidate budgets. Conditioning could retain information lost when pooling across cardinalities. Evaluate predicted size separately from a diagnostic gold size.

## Reproduction

Use the R660 environment, pinned source attribution, cache and private cross-fit file described [here](../r660/README.md). No dense features or model service required. The two synthetic checks use only the Python standard library. Run from repository root with a fresh output directory.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir "$D/668"
taskset -c 2 python scripts/r668_folds.py "$D/cache" "$D/668/pairs.npz"
taskset -c 2 python scripts/r668.py "$D/668/pairs.npz" "$D/private.npz" "$D/668/run.json"
python scripts/check_r668.py "$D/668"
# Archived checks
python scripts/check_r668.py results/r668
python -S scripts/r669.py results/r669/report.json
python -S scripts/r670.py results/r670/report.json
```
