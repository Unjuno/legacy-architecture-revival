# R645–647 | Can additional sentences expand the predicate bank?

[Short support protocol](../../research/R645.md) · [Short results](report.json) · [Long support protocol](../../research/R646.md) · [Factorial results](../r646/report.json) · [Label acquisition protocol](../../research/R647.md) · [Label results](../r647/report.json)

R642 reproduced 267/768 complete predicate sets using sparse ridge. This exploratory follow-up holds that test set fixed. We use the [R637 pinned enriched WebNLG release and attribution](../r638/README.md), CC BY-NC-SA 4.0, including for derived dataset annotations here. We added training-only English XML for one and four to seven triples. No validation or test file was opened. Support selection uses held-out first subjects, triples and normalized strings for exclusion only. Neither evaluation predicate frequencies nor the list of missing predicates determines what to add. Selection of gold rows simulates a labeled source, not automatic discovery. Results concern predicate sets, not argument binding or logical inference.

## R645 | Distinguish the size of the bank from the size of an answer

After filtering, 1,251 of 1,786 single-fact records were added. The bank grew from 190 to 216 predicates. Only four of the 31 previously unseen evaluation predicates entered the bank. The ideal coverage ceiling rose from 690 to 704 records. Of 78 records previously outside the vocabulary, the new model completely recovered three. It emitted 22 new predicate instances, eight correct. Expanding the output space is necessary for those cases, but available labels alone are insufficient.

| Ranking | Allowed IDs | Answer size source | Exact / 768 |
|---|---|---|---:|
| Original | Original | Original | 267 |
| Updated | Original | Original | 279 |
| Updated | Extended | Original | 281 |
| Updated | Extended | Updated | 295 |
| Original | Original | Updated | 269 |
| Rebuild TF-IDF too | Extended | Rebuilt | 291 |

**UNCERTAIN.** Adding short records gained 3.65 percentage points (95% paired subject bootstrap −2.07 to +9.21), 114 gains and 86 losses. Micro F1 moved from .730 to .752. The ordered decomposition assigns only two net successes to allowing additional predicate IDs at fixed updated ranking and original size. Ranking and size interact. Updating size on its own added just two successes.

The block solver factors the old regularized training Gram matrix, uses the Schur complement for the new rows and enforces zero sums on the dual coefficients to fit the intercept. Against a full centered solve, the maximum absolute score discrepancy was below 2.5e−14 with identical decoded sets. The old factor is built during the experiment. Appending still increases memory and compute. No constant-size deployment or free update claim follows.

## R646 | Effects of source length

We additionally retained 1,279 of 2,592 longer records. Each cell is the count of exact full targets. Rows supply ranking, columns supply the number of highest ranked IDs to return. Estimates are rounded sums of scores clipped to one through three.

| Ranking | Original | Short | Long | Both | Two | True size |
|---|---:|---:|---:|---:|---:|---:|
| Original | 267 | 269 | 242 | 266 | 255 | 407 |
| Short | 281 | 295 | 258 | 282 | 266 | 431 |
| Long | 264 | 262 | 233 | 260 | 247 | 387 |
| Both | 283 | 290 | 257 | 291 | 261 | 424 |

**UNCERTAIN.** Both versus short only lost 0.52 points (−4.33 to +3.15), 82 gains and 86 losses. The extra 1,279 examples increased the short bank by one type without raising its coverage ceiling. Long-only size averaged 2.71 versus 2.39 for short. At fixed short ranking this change lost 37 correct sets. With the original size fixed the combined ranking actually gained two over short. More data altered both processes, sometimes in opposite directions.

## R647 | What did the teacher contribute?

Hide all short-support labels at input. The MiniLM plus TF-IDF teacher and the sparse model were trained solely on the original 1,525 rows. Both have 190 available outputs. The single-fact prior gives one label per new sentence. A separate control retains the correct label when available and sets the rest of the training targets to zero.

| Support labels | Correct known labels / 1,251 | Complete sets / 768 | Correct size / 768 | Exact at true size |
|---|---:|---:|---:|---:|
| No extra rows | — | 267 | 500 | 407 |
| Sparse self-training | 970 | 262 | 511 | 381 |
| Fused teacher hard | 985 | 246 | 511 | 372 |
| Fused teacher soft, top label counted | 985 | 236 | 511 | 356 |
| Permuted hard labels | 29 | 165 | 511 | 245 |
| Correct where representable | 1,156 | 298 | 502 | 428 |

**FAIL for the registered two-point gain.** Hard transfer produced 71 gains and 92 regressions relative to no new rows, a difference of −2.73 points (−6.38 to +0.50). This does not rule out a small positive effect. The teacher improved support accuracy relative to the sparse model but lost 16 downstream successes. All unit-sum targets induce the same size regression with fixed features. Their ranking differs. The 190-output model with projected gold scored three more complete sets than the unrestricted 216-output update, but cannot recover any of the 78 sets containing new relations.

## R648 | Which disagreements matter?

[Plan](../../research/R648.md) · [Interventions and individual transitions](../r648/report.json)

The two predictors agreed on 1,158 short inputs, including 204 shared failures. Failure includes predicting a known label for an unrepresentable predicate. Among 93 disagreements only the fused teacher was correct on 31, only the sparse model on 16, and neither on 46. In the archived factorial data, bits 1, 2 and 4 switch those respective groups from teacher to self labels.

| Change from fused teacher labels | Changed labels | Exact | Gains | Losses |
|---|---:|---:|---:|---:|
| Replace only teacher-correct disagreements | 31 | 255 | 18 | 9 |
| Replace only self-correct disagreements | 16 | 255 | 14 | 5 |
| Replace neither-correct disagreements | 46 | 253 | 11 | 4 |
| Replace every disagreement | 93 | 262 | 27 | 11 |
| Perfectly review shared failures | 204 | 278 | 57 | 25 |
| Perfectly review all disagreements | 62 | 270 | 34 | 10 |
| Perfectly review every row | 266 | 298 | 79 | 27 |

Correcting a training label does not guarantee correct downstream ranking. The interventions establish a reversal on this fixed design. They do not justify deliberately corrupting labels or selecting by test results. Effects interact because ranking, rounding and exact set scoring are nonlinear even though the score response is linear.

**UNCERTAIN at 63 reviews.** Disagreement-first review corrected 42.08 labels on average versus 13.92 uniformly, reaching 263.58 versus 250.25 exact sets. The paired difference was +1.74 points (+0.65 to +2.92), below the prespecified two-point threshold at the lower bound. The bootstrap averages twelve paired seeds before subject resampling. Review is simulated with author truth and equal item counts, without a human time estimate. Shared failures are invisible to disagreement alone.

## Cost and reproduction

Intel Xeon Platinum 8573C, clock uncontrolled, CPU 2, one thread, Python 3.12.14, SciPy 1.17.0, [R18 environment](../../experiments/r18_minilm_h1/requirements.txt), R621 quantized ONNX CPU with batches up to 32, float32 pooled embeddings, float64 sparse ridge. All costs are single-run stage observations. R645 used 0.119 s for the original factor and initial solve, 0.371 s for the update and 0.017 s for scoring, excluding feature and Gram construction. The full centered solve took 0.961 s plus 0.037 s scoring. R646 both-source solve and scoring took 2.49 s after kernel preparation. R647 extra encoding took 59.89 s plus 0.480 s initialization and requires the cached original R638 embeddings. Incremental fused teacher fitting and scoring after sparse kernels cost 0.259 s. The shared solve for five label controls took 1.215 s. R648 built the response operator in 2.64 s including features, then evaluated the interventions in 0.43 s. This excludes annotation, data collection, offline verification, serialization and machine contention. No inference timing or memory gate for the expanded models. Cost arrays use ns in code order.

Use the R638 environment and [R621 pinned model](../r621/README.md). The R638 cache needs the original normalized training vectors for R647. If absent, run the first collection command. Reuse an existing R638 cache by skipping that command. The data loader retrieves missing XML by the archived blob manifest. Keep source data and derived text features private. R647 and R648 verify upstream identities against repository results. For repeat encoding use a new cache without r647_ files.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r637.py "$D/cache" /tmp/r621model "$D/r638" --subject-only
taskset -c 2 python scripts/r645.py "$D/cache" "$D/short.json"
taskset -c 2 python scripts/r646.py "$D/cache" "$D/long.json"
taskset -c 2 python scripts/encode_r647.py "$D/cache" /tmp/r621model "$D/r647"
taskset -c 2 python scripts/r647.py "$D/cache" "$D/r647/report.json"
taskset -c 2 python scripts/r648.py "$D/cache" "$D/review.json"
python -S scripts/check_r645.py
taskset -c 2 python scripts/check_r648.py "$D/cache"
```

The standard-library check recomputes R645–647 scores from numeric IDs alone. The R648 check refits every intervention with a shared Cholesky factor and independent primal prediction, including reconstruction of review choices. Replacing fresh report paths with archived files in the scoring commands checks equality without replacing timings. Training support IDs and all full-target indicators are retained. For a fresh-source test, the priority is a teacher able to propose unseen predicates from an independently supplied schema. Compare against matching predicate descriptions directly. Separate discovery from accurate assignment and complete recovery.
