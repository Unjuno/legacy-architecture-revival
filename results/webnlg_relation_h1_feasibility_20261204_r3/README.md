# R8 WebNLG+ relation representation feasibility — r3

**Decision: `FEASIBILITY_FAIL_CANDIDATE_ONLY`; H1 `NOT_CONFIRMED`; H2/H3 `NOT_RUN`.** The registered development screen is independently verified (attempt 3, `PASS`). DistilBERT produced no positive relation labels for any of three seeds at the frozen 0.5 threshold, while the sparse baseline retained low recall and the gold-graph diagnostic answered all eligible queries. This rejects this candidate/training setup at the feasibility gate; it does not establish a general transformer or classical-mechanism limit.

## Registered question and boundaries

- **H:** A pinned contextual relation representation, with entity mentions and candidate spans supplied, clears the registered quality gates and improves the fixed marker executor over sparse word/character features.
- **T:** Use pinned WebNLG v3.0 English `train` and `dev` only; hash-select at most 100 train and 50 dev entries per triple size, preserve entry grouping, extract unambiguous entity-linked lexicalizations, enumerate all ordered distinct entity pairs, and compare sparse TF-IDF/logistic regression (A), fine-tuned DistilBERT (B, seeds 17/23/29), and gold-graph diagnostic (O). The fixed mechanism is graph construction plus the same deterministic BFS path executor. See the full frozen [protocol](../../../research/R8_WEBNLG_SEMANTIC_PARSING_PLAN.md).
- **D:** Advance only if every B seed has seen-property positive micro-F1 ≥0.80, O query accuracy ≥0.95, and B marker-query accuracy at least A. The official test split was not accessed.
- **C:** Oracle entity inventory/spans are supplied; WebNLG is curated for RDF verbalization; pair negatives and entity overlap are artificial; backends differ (scikit-learn vs PyTorch CPU).
- **U:** This is entity-linked relation assignment, not end-to-end semantic parsing. It does not test entity discovery, coreference, open-world knowledge retrieval, H2 amortization, an H3 comparison to a competent lightweight neural model, or historical causation.

## Data and execution

Source: `shimorina/webnlg-dataset` commit `587fa698bec705efbefe72a235a6019c2b9b8b6c`, release v3.0 English, upstream CC BY-NC-SA 4.0. Full train/dev source inventory: 176 XML files, 17,883,537 bytes. The exact paths, sizes and SHA-256 digests are in [`source_manifest.json`](source_manifest.json); adapted-data attribution is in [`DATA_NOTICE.md`](DATA_NOTICE.md). No test files were fetched or opened.

- Selected entries: 700 train and 297 dev, across sizes 1–7.
- Retained lexicalizations: 498 train and 233 dev; excluded: 1,409 train and 573 dev under the frozen unambiguous-span rule.
- Candidate pairs: 5,552 train and 2,334 dev; 154 seen relation properties. The dev contains 52 unseen-property triples out of 567.
- Eligible unique-shortest-path queries: 1,052.
- Runtime: Linux x86_64, Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, scikit-learn 1.6.1; five visible CPUs, CUDA unavailable. Energy was not measured. Full metadata: [`environment.json`](environment.json).
- B: pinned `distilbert/distilbert-base-uncased` revision `12040accade4e8a0f71eabdb258fecc2e7e948be`, 66,485,147 parameters in this run, explicit subject/object markers, max length 192, batch 16, three epochs, learning rate 2e-5, sigmoid/BCE, threshold 0.5, one PyTorch thread. Each fp16 sharded checkpoint is 133,005,686 bytes; fp32 parameter bytes are 265,940,588. Exact dev-label replay passed at serialization time.

Reproduction command from repository root (after installing the pinned research environment and ensuring the source cache is present):

```bash
.venv-r7/bin/python experiments/webnlg_relation_h1/run_feasibility.py \
  --run results/webnlg_relation_h1_feasibility_20261204_r3 \
  --registered-commit 15da161a1fca78cdf57566b0b37a15dcf43e43ce \
  --reuse-source-cache results/webnlg_relation_h1_sample_profile_20261204_r4/source_cache
.venv-r7/bin/python scripts/verify_webnlg_relation_h1.py \
  --run results/webnlg_relation_h1_feasibility_20261204_r3
```

Raw selected inputs, all dev predictions, per-seed checkpoints and source cache are retained in this directory. `SHA256SUMS` covers archive files. The measured training and replay costs below are specific to this CPU environment.

## Results

| Method | Positive relation micro-F1 | Micro precision | Micro recall | Pair exact accuracy | Graph exact accuracy | Marker-query accuracy | Executor µs/query |
|---|---:|---:|---:|---:|---:|---:|---:|
| A sparse TF-IDF | 0.2696 | 0.9419 | 0.1573 | 0.8136 | 0.1159 | 0.0875 | 1.110 |
| B seed 17 | 0.0000 | 0.0000 | 0.0000 | 0.7793 | 0.0601 | 0.0000 | 0.650 |
| B seed 23 | 0.0000 | 0.0000 | 0.0000 | 0.7793 | 0.0601 | 0.0000 | 0.550 |
| B seed 29 | 0.0000 | 0.0000 | 0.0000 | 0.7793 | 0.0601 | 0.0000 | 0.526 |
| O gold graph | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.838 |

B produced **0 positive labels** across the 2,334 dev pairs in every seed; the gold data contain 515 positive dev pairs. Pair exact accuracy of 0.7793 is largely the negative-pair majority and must not be read as relation quality. The O diagnostic verifies the path task and executor can attain 1.0 when given the gold graph. Its slower executor time than A/B is a small-sample implementation measurement, not an architecture comparison.

| B seed | Training seconds | End-to-end model phase seconds | Dev inference seconds | Checkpoint replay seconds | Peak RSS KiB |
|---|---:|---:|---:|---:|---:|
| 17 | 4,164.09 | 4,356.39 | 93.43 | 94.90 | 2,608,248 |
| 23 | 4,428.19 | 4,619.12 | 94.43 | 94.85 | 2,608,248 |
| 29 | 4,457.40 | 4,645.87 | 93.48 | 92.85 | 2,712,816 |

The B encoder alone took about 40.0–40.5 ms per dev pair on CPU and has 265.9 MB of fp32 parameters; the A sparse model serialized to 27.5 MB, with three-candidate dev prediction in 0.79 s. The inference backends differ, and these latency numbers are not evidence for a hardware-neutral architecture advantage. Training took 69.4–74.3 minutes per seed. The source/profile/cache preparation and training are offline costs; runtime use of the B encoder would violate the project's fully lightweight deployment target.

Paired entry-cluster bootstrap 95% intervals for marker-query accuracy difference (B − A) are `[-0.1555, -0.0284]` for each seed; O − A is `[0.8445, 0.9716]`. These describe the sampled development task only.

## H/T/D/C/U assessment

- **H:** Not supported at this feasibility stage. The fine-tuned contextual representation produced no relation positives and did not improve the fixed executor.
- **T:** Completed on the registered train/dev screen; 3 seeds and 1,052 queries evaluated.
- **D:** **FAIL** for this candidate: each B seed misses the F1 gate (0.80) and query-parity gate (A=0.0875 vs B=0); O passes its diagnostic at 1.0. H1 remains `NOT_CONFIRMED` because this was a feasibility screen without an independent confirmatory holdout.
- **C:** The class head covers 154 properties from only 5,552 candidate pairs, labels are sparse per property, and a global 0.5 threshold may suppress rare positives. Annotation-supplied entities and corpus lexical regularities also limit the result. These are plausible contributors, not proven causes.
- **U:** No evidence about other teachers, alternative calibrated losses/thresholds, distilled symbolic representations, FAUSTUS, HDC, HRR, WFA, H2, or H3. No historical failure cause has been established.

## Audit history

Attempt 1 failed because the verifier selected the lexicographically minimum among tied shortest predicted paths while the registered BFS executor returns the first path under sorted adjacency; this made saved path replay and bootstrap differ. Attempt 2 passed source/data/model replay and all route metrics after that fix but still failed bootstrap because verifier omitted O although the archive stores the paired O−A interval. Attempt 3 passed with zero errors after both verifier corrections. All three immutable records remain in [`verification_attempts.jsonl`](verification_attempts.jsonl); final output is [`verifier_output.json`](verifier_output.json). The mistakes were in audit implementation and did not alter the registered experiment, data, model, predictions, metrics, or thresholds.

## Next work

Do not tune this viewed dev set or claim the historical mechanism is limited by representation. First investigate the failure mode using a newly registered, train-only diagnostic of label support and predicted-logit distributions; separately screen label-frequency-aware objectives or per-class calibration on train-only grouped validation, with a fresh holdout reserved before any confirmatory claim. In parallel, prioritize a distinct H2/H3 experiment where modern extraction is offline and the runtime uses a structured graph plus a competent simple MLP baseline. Keep the current R8 dev set closed for model selection beyond this feasibility decision. The overall Legacy Architecture Revival goal remains active.
