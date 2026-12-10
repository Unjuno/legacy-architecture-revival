# R24 FewRel MiniLM-to-HDC train-only screen

Status: **INDEPENDENT AUDIT PASS; H1 TRAIN_ONLY_SCREEN PASS; H3 FAIL_NARROW.** This is a development screen using only the public FewRel training split. Public validation and hidden test remain unaccessed. It does not establish test performance, H2 deployment efficiency, or historical causation.

## Frozen comparison and data boundary

R24 used 120 fresh 5-way/5-shot episodes with 10 queries per class (6,000 query predictions total), over 7,915 unique instances. It excluded all 885 R22 and 8,165 R23 source IDs. The train payload at the pinned author commit matched Git blob `4fee283724b455bab1fcbf76bfdef02283bb44f5` and SHA-256 `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1` before parsing. The dataset is CC BY-SA 4.0; its sentence payload is not committed.

- **A:** fixed R22 hashed word/character n-gram HDC representation and prototype mechanism.
- **B:** pinned frozen MiniLM encoder, deterministic 384→10,000 random projection and bipolar threshold, same HDC prototype and cosine rule as A.
- **C:** per-episode logistic regression on the exact same bipolar hypervectors supplied to B; 25 total support examples per episode (5-way × 5-shot), `C=0.1`, lbfgs, max_iter 200. All 120 fits converge without warnings.

## Results

| Group | Mean episode accuracy | Complete task wall time (single screen) |
|---|---:|---:|
| A lexical HDC | 62.02% | 6.21 s |
| B MiniLM→HDC | 74.40% | 200.50 s |
| C logistic on same HDC vectors | 75.98% | 210.72 s |

**H1:** B−A = **+12.38 percentage points**, hierarchical 95% CI **[+9.47, +15.25]** (10,000 resamples; seed 20261206). B also exceeds the frozen 50% absolute floor. Therefore the preregistered H1 criterion **passes for this training-only screen**: changing the representation while holding the HDC prototype mechanism fixed improves episode classification. This is not confirmatory validation evidence and not an H1 claim on unseen classes or data.

**H3:** B−C = **−1.58 pp** in mean accuracy, 95% CI **[−2.58, −0.55]** (seed 20261207). The logistic head is slightly more accurate; the interval crosses the −1 pp noninferiority margin, so that quality criterion alone is **UNCERTAIN**. The preregistered full-path time ratio C/B is **1.051×**, 95% CI **[1.046, 1.055]**, below the required 2× HDC speed advantage. H3 is **FAIL_NARROW** under the joint criterion. The HDC head is not faster enough to offset the shared encoder path.

## Compute and resource profile

The full tokenization + MiniLM forward/pooling + projection/binarization path takes 200.41 s for 7,915 distinct episode instances in batches of 32 (tokenization 0.55 s, ONNX forward/pooling 198.03 s, projection/binarization 1.77 s). A's lexical representation plus prototype/query path takes 6.21 s. C's 120 logistic fits plus queries add 10.30 s to the same 200.41 s shared encoder/projection path. Therefore B improves accuracy over lexical HDC while using roughly **32× the complete compute time** on this CPU screen. That quality gain does not demonstrate lower total cost.

The pinned quantized ONNX model assets total 23.5 MB; the fixed projection is 30.72 MB; materialized bipolar vectors for all distinct instances occupy 316.6 MB; episodic prototype or logistic coefficient storage is about 200 KB per episode. Whole-process peak RSS is 2,121,148 KiB. This includes the parsed source dataset, caches and both methods in one process; it is not an isolated serving-memory estimate. The run used AMD EPYC 9V74, Linux x86_64, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, ONNX Runtime 1.32.0, tokenizers 0.23.3, one ORT thread, one BLAS/OpenMP thread, CPUExecutionProvider, int8 quantized ONNX weights and batch size 32. Clock frequency and energy were not measured.

## Audit, limitations and decisions

The independent verifier re-created the episode manifest and 7,915 input IDs, independently tokenized/re-embedded every instance from the hash-verified pinned MiniLM artifacts, rebuilt the projection, refit all 120 logistic heads, and exactly matched every A/B/C query prediction and convergence record. An audit-label sign error in the first H3 difference summary was corrected; the verifier was rerun, and the final report uses B−C (negative means logistic is higher). Audit: **PASS_R24_INDEPENDENT_REPLAY**.

FewRel classes in the training episodes are drawn from the official training relations; examples recur across episodes but no episode reuses a source instance between support and query. This is train-only development evidence, not unseen-relation generalization. MiniLM's pretraining overlap with Wikipedia/Wikidata or FewRel is unknown. Because each new input requires MiniLM attention, H2 is **NOT_TESTED**. A high-capacity teacher was not compared; this screen cannot establish full replacement quality. The complete runtime is dominated by the transformer encoder and is slower than lexical HDC despite higher accuracy. H3's narrow mechanism comparison fails its speed criterion. The overall goal remains ACTIVE.

The per-episode logistic coefficients are not stored; the independent verifier re-fits them and matches all predictions and iteration/warning records. Peak RSS is a combined-process value, not method-specific. Raw episode IDs, predictions, timings, checksums and audit are in `train_only.json` and `independent_audit.json`; no sentence text is included.

## Reproduction

Follow [`experiments/r24_fewrel_minilm_hdc/README.md`](../../experiments/r24_fewrel_minilm_hdc/README.md), the frozen [R24 plan](../../research/R24_FEWREL_MINILM_HDC_PLAN.md), and pinned source/model manifests. Preserve the validation and hidden test boundary.
