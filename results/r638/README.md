# R637–644 | From external sentences to predicate sets

[Source list](../../research/R637_sources.json) · [split](../../research/R638.md) · [set predictions](report.json) · [transfer](../r639/report.json) · [16-label deployment](../r640/report.json) · [coverage](../r641/report.json) · [complete targets](../r642/report.json) · [190-label benchmark](../r643/report.json) · [dual storage](../r644/report.json)

## Task and provenance

We invert a data-to-text task. Given one English verbalization, emit a finite set of predicate IDs. Membership is executable by direct lookup. Arguments, edges, direction, multiplicity and logical closure are outside this endpoint. These are externally authored descriptions of structured records. This pilot does not evaluate free-text knowledge graph construction, FAUSTUS replication or downstream factual reasoning.

Source [Castro Ferreira et al., Enriching the WebNLG Corpus, INLG 2018](https://aclanthology.org/W18-6521/) and the [enriched v1.6 release](https://github.com/ThiagoCF05/webnlg/tree/711a8ca37eff2d694d664edcaeb07b0ccf8f56c2). The pinned README specifies [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Use only for noncommercial research under those terms. Attribution and the same license apply to derived dataset annotations here. Original WebNLG project credit is retained via the release README. We selected, grouped, binarized and scored modified predicate annotations. Source text, embeddings, fitted vocabulary artifacts and training vectors remain local. The 18 English training XML files with two or three triples are verified against pinned Git blob IDs. No dev or test access. We inspected schema on a separate single-triple file before scoring. The first nonempty good text is used per record.

[R637](../../research/R637.md) stopped before scoring. Merging subjects connected by shared triples or normalized text left 17 evaluation groups against a required 30 ([failure](../r637/feasibility.json)). The separate R638 subject split kept 768 evaluation records in 66 first-subject groups and purged 264 training records sharing any evaluation triple or normalized text, leaving 1,525 training records. The verifier found 52 connected components within evaluation, largest 61 records. Other entities, topics, phrases and pretraining material can overlap. The 10,000-draw subject bootstrap conditions on one split and one author pool. It is not evidence of independent author generalization.

## R638–640 | Projected task with 16 frequent predicates

The vocabulary uses training frequency only. Within that vocabulary 173 of 768 targets are empty and only 17 projected combinations were absent from training. Exact accuracy requires equality of the entire projected set. The ridge intercept is unpenalized. All channels use the same target and threshold 0.5. The teacher concatenates word and character TF-IDF with normalized MiniLM scaled by the square root of two. The sparse student sees the same text. R639 mixes the gold target equally with clipped scores from five subject-held-out folds. The vocabulary and IDF are shared across folds. No new training examples are introduced.

| Method | Exact / 768 | Nonempty exact % | Micro F1 |
|---|---:|---:|---:|
| MiniLM ridge | 344 | 37.48 | .677 |
| Sparse ridge | 455 | 50.59 | .764 |
| Fused ridge | 458 | 52.10 | .773 |
| Sparse MLP, three seeds | 312–328 | 24.37–27.06 | .563–.580 |
| Mixed student | 425 | 44.54 | .733 |
| Pure soft student | 308 | 24.37 | .588 |

**R638 UNCERTAIN.** Sparse minus fused was −0.39 pp (95% interval −4.03 to +3.67), with 43 recoveries and 46 regressions. Component resampling gave −3.64 to +3.53 pp. Under the fixed ridge decoder sparse beat dense by 14.45 pp. Sparse ridge exceeded each tested MLP by 16.54–18.62 pp. These secondary paired contrasts are descriptive. All MLP fits reached 50 epochs with convergence warnings. They do not establish a general neural disadvantage.

**R639 UNCERTAIN.** The mixed student's difference was −4.30 pp (−9.85 to +1.79). Pure soft supervision had particularly low nonempty accuracy. Linear compilation reproduced the dual scores within 1.1e−14 maximum absolute error across all four builds. No evidence of added value from distillation here.

| R640 warm batch of 32 | Median ms | Rows/s | Payload bytes | Maximum RSS KiB |
|---|---:|---:|---:|---:|
| Fusion | 1,495.02 | 20.66 | 30,681,640 | 400,752 |
| Direct sparse | 6.45 | 4,788 | 7,107,746 | 129,632 |
| Mixed | 6.27 | 4,788 | 7,107,746 | 129,516 |

Both joint gates remain UNCERTAIN on quality. Paired speed ratios were 236.83 (222.09–251.58) direct and 238.37 (221.08–255.67) mixed. The sparse process does not import ONNX. Precomputation saves encoder calls. The fused model also contains a sparse channel, so this comparison measures the incremental cost of adding MiniLM. No inherent hardware advantage is inferred.

## R641–642 | Complete predicate sets

**R641 FAIL.** If an emitter can only return IDs from its bank, any example containing an outside predicate must fail exact match. An oracle emitting the intersection reaches this ceiling. The maxima were 100, 187, 387, 543 and 690 of 768 with the top 8, 16, 32, 64 and all 190 training predicates respectively. Thus 352 of the teacher's 458 projected successes actually omitted predicates. There were 31 unseen predicate types affecting 78 records. Exact recovery of arbitrary predicates requires expanding the output space.

| Full target, exact / 768 | Threshold | Fixed two | Estimated count | True count |
|---|---:|---:|---:|---:|
| Sparse | 214 | 255 | 267 | 407 |
| Fusion | 219 | 255 | 273 | 410 |

**R642 PASS on the reused split.** The estimated count recovered 128 records and lost 75 versus thresholding sparse scores, a net +6.90 pp (3.00–10.69). Against always taking two, the difference was +1.56 pp (−1.78 to +4.85). Sparse and fused micro F1 with estimated counts were .730 and .728. A true count is diagnostic. At fixed ranking, only a prefix of the true size can equal the target. That oracle still misses 361 sparse cases, including 78 with unseen predicates.

Each training row's cardinality is the sum of its binary indicators. Ridge with fixed features, penalty and centering is linear in the targets, so the predicted count equals the sum of all predicted scores up to floating-point error. R642 checks this numerically. R643 rounds that sum to the nearest integer, clips to one through three and emits the highest scoring distinct IDs with alphabetical tie breaks. No separate cardinality model is needed. The source's size range is privileged task information. Full target evaluation retains unknown IDs. Do not compare the 16-label scores to these as though their endpoints matched.

## R643–644 | Storage versus speed

| 190 outputs | Exact / 768 | Median ms per 32 (range) | Serialized bytes | Maximum RSS KiB |
|---|---:|---:|---:|---:|
| Fusion | 273 | 1,524.72 (1,371.34–2,670.03) | 98,312,121 | 468,892 |
| Sparse, expanded weights | 267 | 8.04 (5.98–47.05) | 74,203,699 | 199,028 |
| Sparse, dual factors | 267 | 22.73 (17.60–55.20) | 9,095,178 | 137,380 |

**R643 UNCERTAIN.** The full-target difference was −0.78 pp (−3.79 to +2.15) with 53 gains and 59 losses. The paired speed ratio was 188.47 (173.84–203.10), with aggregate rates of 3,079 and 19.43 records/s for sparse and fusion. This does not establish quality retention. Absolute complete-set accuracy is low for both.

**R644 PASS for storage and finite replay only.** Let X be the 1,525 by 48,198 sparse training matrix, A the 1,525 by 190 centered dual coefficients, b the 190 intercepts and Z a batch of 32 feature rows. All values are dimensionless float64. Expanded prediction computes Z(XᵀA) + b with the parenthesized product stored. Dual execution stores X and A and evaluates (ZXᵀ)A + b. It retained 12.26% of expanded bytes and matched all 768 decisions across all three repetitions. It costs more time here. X has 485,706 nonzeros. Dual storage grows with training size and retains individual training features. Use it only where retaining those features is permitted. Equal finite predictions do not guarantee equality at future rounding ties. The teacher was not retuned for minimal memory.

## Costs and limitations

Intel Xeon Platinum 8573C, clock uncontrolled. CPU 2 for encoder and timed deployment, CPU 3 for MLP fits and R642. Python 3.12.14, SciPy 1.17.0, [R18 requirements](../../experiments/r18_minilm_h1/requirements.txt), R621 uint8 ONNX CPU, 128-token limit, float32 pooled vectors and float64 ridge. Some preparatory work ran concurrently on other cores. Three fresh processes per deployment arm rotate order. Each warms on 32 training texts, then processes 24 shuffled batches of 32. Time includes raw text to predicate list, excludes disk, initialization and checks. RSS includes interpreter, libraries and loaded texts. The report gives per-process peaks, rows/s over all timings, and ratios averaged over paired batch medians. Ratios depend on implementation, machine, load and batching. Dual measurements followed the expanded runs.

Training MiniLM encoding cost 100.54 s once plus load, versus 0.38 s for sparse vectorization. R638 sparse train Gram construction took 0.26 s. R639 five-fold teacher predictions took 0.47 s after feature and kernel preparation. R639 primal fit and compilation took 0.17 s sparse and 0.16 s fusion. R644 packaging took 1.67 s including data preparation. MLP fits took 22.14–24.89 s. Timings come from different stages and runs and must not be added as a matched billing total. No upstream pretraining, annotation, energy, or maintenance price was inferred. Timings in raw records are ns unless named otherwise. R638 feature extraction, kernel formation, fit and scoring are separate. R639 model records store predictions and maximum dual disagreement. R641 omissions retain evaluation order. Full targets and predictions in R642 are sorted integer IDs with train vocabulary first and unseen gold IDs appended alphabetically.

Recommendation for this workload: prefer directly supervised sparse ridge over distillation, use expanded weights when latency dominates and dual factors for a smaller local footprint. The next falsifier is a held-out domain with entity and lexical shifts, an independently chosen teacher and varying cardinalities. Test candidate retrieval for unseen predicates before tuning a closed-bank decoder further.

## Reproduction

Use a fresh working directory for local artifacts. Use the [R621 pinned model](../r621/README.md) at /tmp/r621model. No remote inference. New collection needs network only for pinned XML if absent. The R637 run without the subject flag is expected to stop at its gate. R638 acquisition revision 890c6068, initial evaluator 81e40dc8, R639 ffd03255, R640 e3f762cf, R642 acb2969e, R643 ef7e26b4. Subsequent changes preserve default calls. R643 packaging checks the archived R642 decisions. Run commands from repository root with the environment's python first on PATH.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r637.py "$D/cache" /tmp/r621model "$D/r638" --subject-only
taskset -c 3 python scripts/evaluate_r638.py mlp "$D/cache" "$D/r638"
taskset -c 2 python scripts/evaluate_r638.py ridge "$D/cache" "$D/r638"
python scripts/check_r638.py "$D/cache" "$D/r638"
python scripts/r639.py "$D/cache" "$D/r638" "$D/r639" "$D/models"
python scripts/r640.py pack "$D/cache" "$D/models"
bash scripts/run_r640.sh "$D/models" /tmp/r621model "$D/r640"
python scripts/check_r640.py "$D/r638" "$D/r639" "$D/r640"
python scripts/r641.py "$D/cache" "$D/r638" "$D/r639" "$D/coverage.json"
mkdir "$D/r642"
python scripts/r642.py "$D/cache" "$D/r642/report.json"
python scripts/r643.py pack "$D/cache" "$D/full"
bash scripts/run_r643.sh "$D/full" /tmp/r621model "$D/r643"
python scripts/check_r643.py "$D/r638" "$D/r642" "$D/r643"
bash scripts/run_r644.sh "$D/cache" "$D/dual" "$D/r644" "$D/r642" "$D/r643"
```

Offline checks without data downloads or teacher weights:

```sh
python scripts/r639.py /tmp/unused results/r638 results/r639 /tmp/unused
python scripts/check_r640.py results/r638 results/r639 results/r640
python scripts/check_r643.py results/r638 results/r642 results/r643
python scripts/r644.py audit results/r642 results/r643 results/r644
```
