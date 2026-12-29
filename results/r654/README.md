# R654–659 | Is the gain due to generating new relations or choosing a better set?

[Matched predictions](report.json) · [Decision interventions](../r655/report.json) · [Iteration sensitivity](../r656/report.json) · [Schema-free model](../r657/report.json) · [Development transfer](../r658/report.json) · [Deployment](../r659/report.json)

## What is generated

An English text maps to a set of one to three predicate IDs. The resulting set supports membership queries. It contains no entity bindings, triple direction, multiplicity, or new axioms. The neural arm emits one of 92 legal masks in one forward pass. It does not generate the executor. The classical arm maximizes a sum of membership log odds and a log probability for the answer size. Both receive identical input features and allowable sets.

We reused the [WebNLG v1.6 training split and attribution](../r638/README.md) and [R649 DBpedia ontology](../r649/README.md). Enriched WebNLG by Castro Ferreira et al., noncommercial research, CC BY-NC-SA 4.0 including derived dataset annotations here. DBpedia contributors, see R649 for license links. No texts, trained weights, ontology descriptions or embeddings are distributed. No official test files were opened. This is an exploratory inversion of data-to-text records.

## R654 | Direct generation and constrained optimization

[Protocol](../../research/R654.md). The five best R642 sparse predicate scores compete alongside three external IDs ranked by average word and character TF-IDF cosine. A fixed alphabetical tie break operates within each source. The joint bank lists 190 train IDs followed by the 2,742 external-only IDs. Gold names outside both lists receive additional IDs for evaluation only. In training we held subjects out of ridge fitting and simulated novelty by masking five folds of aligned names in turn. TF-IDF statistics are shared within training. Of 7,625 simulated rows, 4,278 had complete representable targets. All heads fit on that subset. The same 1,525 original records underlie all folds.

| Decoder | Exact sets / 768 | Exact on 78 with unseen labels | Warm decoder time for 768 |
|---|---:|---:|---:|
| Original R642 | 267 | 0 | See R643 |
| Independent logistic heads plus optimization | 328 | 2 | 2.53 ms |
| Direct linear mask classifier | 323 | 2 | 0.51 ms |
| Direct neural mask classifier, five seeds | 278–288 | 0–2 | 0.41–0.99 ms |
| Ideal selection from these eight slots | 586 | 17 | Diagnostic |

**R654 FAIL.** Neural generation averaged 280.8 exact sets, 6.15 percentage points below the optimizer (paired 95% interval −8.35 to −4.15). The registered two-point advantage failed. Neural inference over prepared slots was faster. The timings above exclude feature generation. The shared ridge scoring took 414 ms and lexical retrieval for train and evaluation together took 920 ms. The recorded quadratic training/evaluation kernels are research implementations. The 92-way vocabulary is feasible at eight slots, but the number of legal sets grows cubically in candidate count for maximum size three.

**R656 FAIL.** [Increasing the optimization cap](../../research/R656.md) from 150 to 750 iterations lowered the regularized training objective in every fit. Linear convergence occurred after 697 iterations, with one changed prediction and unchanged exact total. All five neural fits reached both limits. The longer run averaged 282.2 exact, −5.96 pp (−8.20 to −3.88) versus additive. Only 507–590 of 768 neural decisions per seed were identical across budgets. This is evidence about these budgets, not a converged neural optimum. See [training losses and agreement](../r656/comparison.json).

## R655 | Isolating the effect

[Protocol](../../research/R655.md). For a fixed size, any lower-scoring selected item can be exchanged with a higher-scoring excluded item. Thus the optimal set is the prefix of the descending log-odds ranking. Evaluate just three prefix sums plus their respective log size probabilities. The checker independently enumerates all legal masks including the 25 old-only sets.

| Ranking | R642 size | Old-only optimized size | Joint optimized size | True size |
|---|---:|---:|---:|---:|
| R642 order | 267 | 323 | 322 | 407 |
| Optimized order, old IDs only | 276 | 327 | 326 | 421 |
| Optimized order, all slots | 277 | 329 | 328 | 422 |

**R655 FAIL for the external-output gain.** Joint optimization versus R642 gained 61 net answers, including 95 repairs and 34 regressions. Keeping the R642 order but using the joint size accounts for 55 net improvements on that intervention path. Allowing external outputs versus optimizing over old slots alone fixed two novel records and broke one known record. The difference was +0.13 pp (−0.37 to +0.80), short of the one-point threshold. This holds training and features fixed. The 329 cell uses a different decoder and was not selected as the primary result.

## R657–658 | Drop ontology retrieval entirely

[R657](../../research/R657.md) fits only on total score and the top five old scores, with 1,110 fully representable cross-fitted examples. It reached 324 exact versus 328 (−0.52 pp, −2.48 to +1.38, **UNCERTAIN**). Including all 1,525 training rows gave 315. Model inputs and training exposure both changed. There is no evidence of equivalence at a one-point tolerance.

[R658](../../research/R658.md) froze the first schema-free model and required replay before opening the pinned [enriched English development files](../../research/R658_sources.json). All 322 first-good records passed normalized text and complete triple-set exclusions. R8 had already used development examples from a related release. Of 137 first subjects, the split includes repeated entities and individual triples. There are 204 records with a first subject seen in fitting. This transfer is not independent confirmation.

| Development subset | R642 | Learned size only | Additive |
|---|---:|---:|---:|
| All 322 | 164 | 191 | 188 |
| No shared training triple, 118 | 43 | 49 | 48 |

**R658 PASS on its registered contrast.** Additive versus original gained 7.45 pp (3.44–11.55), 35 repairs and 11 regressions. Learning only the number to return performed slightly better here. No test of its superiority was registered. The absolute results leave many errors.

## R659 | Warm CPU deployment

[Protocol](../../research/R659.md). Independently cross-fit the additive heads on the R643 supervised ridge programs. Training eligibility was 1,110 rows for sparse and 1,100 for fusion. Additional cross-fitting and head fitting took 0.694 s and 0.651 s respectively after data and Gram preparation, excluding R643 construction. No knowledge distillation is claimed.

| Program | Exact / 322 | 16-text median ms (range) | Records/s | Payload bytes | Peak KiB |
|---|---:|---:|---:|---:|---:|
| Sparse TF-IDF | 188 | 5.86 (4.21–16.29) | 2,513 | 74,207,165 | 201,300 |
| TF-IDF plus MiniLM | 193 | 702.07 (628.15–989.28) | 22.48 | 98,315,587 | 375,880 |

**UNCERTAIN.** The ratio of summed per-batch median times was 111.81 (95% paired batch interval 100.35–123.14), including the last two-record batch. Sparse accuracy was 1.55 points lower (−4.70 to +1.49). Both payload and peak RSS were smaller. The point estimate misses the quality goal and the interval crosses the threshold. Three runs reproduced all decisions. Initialization medians after common imports were 1.44 s sparse and 1.80 s fusion. The hot path includes raw strings, tokenization or TF-IDF, optional MiniLM, projection, membership and size prediction, exact prefix decoding and output conversion to predicate names. No model loading or file I/O was timed there. Auxiliary baseline predictions used for verification are recorded in each batch. Fusion yielded 173 base and 195 size-only successes. No claim that either teacher is state of the art.

All accuracy intervals use paired first-subject resampling with 10,000 draws. For the neural comparison we average the five seed differences per record first. CPU Intel Xeon Platinum 8573C, clock uncontrolled, CPU 2 for R654, R656, R658 and R659, CPU 3 for R657. CPython 3.12.14, SciPy 1.17.0 and [R18 requirements](../../experiments/r18_minilm_h1/requirements.txt). R654 and R656 are float64 and use a single evaluation matrix of 768 rows. Head training took 0.136 s additive, 1.22 s linear and 1.81–2.01 s neural in R654. R659 uses R621 quantized ONNX CPU, float32 embeddings and float64 ridge. Three fresh workers per arm, single thread, one warmup then shuffled batches. The sparse workers asserted ONNX was absent. Speeds are specific to this implementation and batch mix.

**Recommendation.** Retain the simple sparse size model as a control. Test whether size alone transfers to a source where the record structure is not restricted to two or three triples. Use a separately held source and train on a wider size range. The neural comparison cannot be generalized to all generators. The newly seen predicates still account for only two complete repairs in the best registered eight-slot system.

## Reproduction

Use a fresh directory for derived artifacts. R654–658 need only XML, the R649 ontology and local dependencies. [R638](../r638/README.md) explains how to prepare the encoder cache and [R621](../r621/README.md) pins the model. Replaying R658 checks against archived R657 outputs. Checks that refer to earlier studies read their committed records. R658 is a separate development-only evaluation. No test data are required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
D=$(mktemp -d)
curl -fsSL https://downloads.dbpedia.org/2016-10/dbpedia_2016-10.owl -o "$D/db.owl"
mkdir "$D/654" "$D/656"
python scripts/r654.py "$D/db.owl" "$D/cache" "$D/654/runs.json"
python scripts/check_r654.py "$D/654"
python scripts/r655.py "$D/655.json"
python scripts/r656.py "$D/db.owl" "$D/cache" "$D/656/runs.json"
python scripts/check_r654.py "$D/656"
python scripts/r657.py "$D/cache" "$D/657.json"
python scripts/r658.py "$D/cache" "$D/658.json"
taskset -c 2 python scripts/r637.py "$D/cache" /tmp/r621model "$D/638" --subject-only
taskset -c 2 python scripts/r643.py pack "$D/cache" "$D/models"
bash scripts/run_r659.sh "$D/models" /tmp/r621model "$D/659" "$D/cache"
python scripts/check_r659.py "$D/659"
```

Archive checks without source downloads:

```sh
python -S scripts/verify_r654.py
python scripts/check_r654.py results/r654
python scripts/check_r654.py results/r656
python scripts/r655.py results/r655/report.json
python scripts/check_r659.py results/r659
```

R654 and R656 store masks by ascending size and then lexicographic combinations of zero-based positions. Metadata ns lists cross-fit, evaluation ridge, lexical retrieval, masked feature construction and query slot construction times. Per-head ns are fit and prediction. R655 stores hits by ranking and answer size, with transition counts ordered gains then losses. R657–659 output indices follow training-name order. R658 extends gold indices for unseen names. R659 timing rows are ns for the entire batch. Revisions f85ef90a, d0901c38, e1c57073, 22196a41, c72ec19b and c21e990f contain the R654 through R659 implementations respectively.
