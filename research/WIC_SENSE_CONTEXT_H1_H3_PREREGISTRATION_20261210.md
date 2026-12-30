# WiC sense-context representation and HDC mechanism study

Date: 2026-12-10. Status: **PREREGISTERED; NO WiC ROWS ACCESSED; NO MODEL FIT**.

## Research question and limits

WiC asks whether two contexts of the same target word express the same meaning. It is a bounded, independent stress test for the polysemy problem found in the WordNet all-senses census. It is **not** NatLog sentence entailment, a lexical-hypernym benchmark, or a full FAUSTUS evaluation. Its labels are binary same/different meaning, and its contexts were compiled from WordNet, VerbNet and Wiktionary examples; therefore it is related to, but not independent of, WordNet's sense inventory. Results cannot establish NatLog accuracy or explain any historical system failure.

## Primary questions

### H1 — modern representation with fixed classical readout

- **H:** Replacing a local-token context representation with a frozen MiniLM target-in-context representation improves WiC accuracy while holding the HDC pair code and prototype classifier fixed.
- **T:** Compare A (local token-context hypervectors → pair XOR → two class prototypes) with B (MiniLM target-context vectors → seeded random hypervector projection → the same pair XOR and prototype classifier). Both use identical official train/dev/test splits, five paired random seeds, and the same fixed 10,000-bit HDC prototype readout.
- **D:** `PASS_H1_REPRESENTATION_GAIN` requires the mean B−A test accuracy gain across seeds to be at least 3 percentage points **and** the 95% paired hierarchical bootstrap interval to have lower bound greater than 0. The hierarchy resamples seeds and target-word clusters, with 10,000 draws. If the interval spans 0, label `UNCERTAIN`; if the upper bound is at or below 0, `FAIL`; otherwise apply the practical +3 pp gate.
- **C:** MiniLM pretraining contamination is unknown; WiC is constructed from lexical-resource examples; the task measures same/different-sense agreement rather than lexical entailment. The comparison changes the context representation only, but B also incurs a runtime Transformer cost that disqualifies it as an attention-free serving result.
- **U:** No claim about NatLog composition, hypernym direction, historical causes, H2 transfer, or attention-free efficiency.

### H3 — HDC execution versus a small MLP on the same classical feature map

- **H:** For local context hypervector pair features, the prototype HDC readout is noninferior to a small MLP and at least 2× faster end-to-end on CPU.
- **T:** Compare A with F (same deterministic local-context encoding and same 10,000-bit XOR pair features; only readout differs). F is a one-hidden-layer 32-unit MLP. Measure complete text-to-prediction route at batch 1 and 32; the primary speed gate uses warmed batch-1 median latency and includes token parsing, local hypervector construction and readout. Also report cold process start, batch-32 throughput, peak RSS and serialized model/feature-map bytes. CPU, FP32 MLP, five paired seeds.
- **D:** `PASS_H3_LOCAL_HDC_ADVANTAGE` requires (i) the lower 95% paired hierarchical bootstrap bound for A−F accuracy to exceed −1 pp, (ii) F/A end-to-end batch-1 median latency ratio ≥2, and (iii) A serialized model bytes and peak RSS no greater than F. Failure of any gate is `FAIL`; unavailable or unstable confidence intervals are `UNCERTAIN`.
- **C:** WiC is only one task; a local window may be poorly suited to long-range contextual cues; MLP optimization and shared runtime libraries affect measured speed. A pass is task- and hardware-specific.
- **U:** No general architecture claim, no power result, and no evidence that HDC beats neural models outside the registered feature/task interface.

H2 is **NOT_RUN**. Arms B and D use attention at inference and cannot be presented as a lightweight deployment. B−D will be retained only as a diagnostic readout comparison on shared MiniLM features, not as a separate confirmatory H3 claim.

## Frozen arms and mechanisms

All arms take the official target word, POS, token indices, and two tokenized contexts. The official package README says the index pair identifies target positions but does not state the base. A secondary GrainWiC dataset card says the original WiC positions are zero-based whitespace-token indices. The initial exact-lemma validation failed on train row 1 because the indexed surface form is `carries` for target lemma `carry`; a train/dev audit found this mismatch commonly in the second context (3,590/5,428 exact matches in train and 388/638 in dev), consistent with inflection rather than an index-base error. Therefore the registered implementation validates zero-based bounds, uses the indexed surface token without trying to lemmatize or shift it, and aborts only on out-of-bounds indices or punctuation-only target tokens. This amendment was made before test access. No silent index repair or fallback to one-based positions is allowed.

The indexed target surface may be an inflected form of the target lemma; its exact token is taken from the official zero-based whitespace position. Contexts are reconstructed from their already whitespace-tokenized form with single spaces, so target character offsets are deterministic. MLP labels are `F=0` and `T=1`; `argmax` ties resolve to `F`.

| Arm | Context representation | Pair features / readout | Role |
|---|---|---|---|
| A | Local token hypervector per context: 5 tokens on each side of the indexed target, target excluded; token item vector is deterministic SHAKE256(seed, casefolded token); relative position binds by circular bit shift; context bundles by sign of bit sum (ties 0) | 10,000-bit XOR between context hypervectors; class prototypes by bitwise majority over training rows; nearest Hamming prototype, tie→different | Classical HDC reference |
| B | Mean last-layer subword state over MiniLM fast-tokenizer offsets covering exactly the indexed target token; model frozen at `all-MiniLM-L6-v2@1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; normalized 384-d context vector; fixed-seed dense Rademacher projection to 10,000 bits | Same pair XOR and same HDC prototype rule as A | H1 representation intervention |
| F | Exactly A's local-context pair hypervectors | One-hidden-layer MLP `10000→32→2`, ReLU, AdamW, learning rate 1e−3, weight decay 1e−4, batch 64, up to 30 epochs; best dev-accuracy checkpoint, patience 5; ties select earliest epoch | H3 lightweight neural readout control |
| D | Exactly B's frozen MiniLM target vectors; no fine-tuning | Pair vector `[abs(u−v), u*v]` (768-d); one-hidden-layer MLP `768→32→2`, same optimizer/schedule/selection | Diagnostic contextual-model readout |

Fixed seeds: `17, 29, 43, 71, 101`. HDC dimension: 10,000. All model execution is CPU-only, FP32 for MiniLM/MLP, no external inference API. Training uses only official train; dev selects MLP epoch. No feature, threshold, dimension or window tuning on test. No WordNet queries or senses are supplied to any arm.

## Data and access protocol

- Source: official WiC v1.0 package, `https://pilehvar.github.io/wic/package/WiC_dataset.zip`; official package README describes `.data.txt` and aligned `.gold.txt`. Official landing page states **CC BY-NC 4.0**. Use only for noncommercial research, preserve attribution, and do not commit data rows or model artifacts that may expose them. Record downloaded package size/hash and complete license notice before processing.
- Primary paper: Mohammad Taher Pilehvar and Jose Camacho-Collados (2019), “WiC: the Word-in-Context Dataset for Evaluating Context-Sensitive Meaning Representations,” NAACL-HLT, pp. 1267–1273, DOI `10.18653/v1/N19-1128`, arXiv `1808.09121`. Construction and pruning: §2.1; task definition: §2; human check: §2.2. The primary paper reports contexts sourced from WordNet, VerbNet and Wiktionary, and expert-curated same-sense labels.
- Index-base cross-check (secondary): CardiffNLP GrainWiC dataset card states `target_index` is 0-based and counts whitespace-separated tokens “following the original WiC data format”: <https://huggingface.co/datasets/cardiffnlp/GrainWiC>. The original package README does not define the base; the runner validates bounds and uses the listed surface form, including inflection.
- Stage 1 may read **only** `train.data/gold` and `dev.data/gold` from the official ZIP. The archive may be downloaded and hashed, but `test.data` and `test.gold` members remain unopened. Fit A/B/F/D, select only MLP epochs on dev, and save checksummed model states, seeds and a fit manifest.
- Before opening test members, write a separate committed freeze addendum containing model-state hashes, training/dev results, all fixed hyperparameters, data archive hash, code hash and test-scoring command. Then a distinct score stage opens official test once.
- Leakage rule: normalize each context by casefolding and collapsing whitespace. Within each split, collapse repeated records by the unordered pair key `(target_word, POS, sorted(context1, context2))`, retaining first file occurrence. Across splits, priority is train > dev > test: drop a lower-priority row if either target-context key `(target_word, POS, context)` appears in a higher-priority split. Report duplicate/overlap counts by split, no text. Target-word overlap alone is not leakage for this standard WiC score; report it and a target-disjoint diagnostic only if enough words remain, without changing the primary score.
- The official test labels are publicly bundled; this protocol still keeps them sealed until the committed fit freeze. No test tuning. Publish only aggregate metrics, hashes and code; never publish rows.

## Measurements and inference path

Primary metric: accuracy. Also report per-seed accuracy, balanced accuracy, per-class recall, confusion matrices as aggregate counts, paired per-example deltas and 95% hierarchical cluster-bootstrap intervals. Use 10,000 bootstrap replicates, resampling five seeds with replacement and target-word clusters with replacement, shared draws across arms. Keep all raw predictions outside Git; archive only aggregate sufficient statistics or hashes plus per-row-free summaries.

Measure offline feature extraction and fit cost separately. For B/D report end-to-end test-context encoding plus projection/readout/MLP; do not omit MiniLM. For A/F report complete text-to-decision path. Record exact hardware, visible CPU count, BLAS/PyTorch threads, tokenizer/model revisions, batch size, precision, backend, cold load, warmed batch-1 p50/p95, batch-32 throughput, peak RSS and serialized model bytes. Power is omitted unless directly available. HDC working projection for B is counted in runtime memory and size; report its exact serialization rather than counting only the prototype bits.

Environment available at preregistration: Python 3.12.14, CPU AMD EPYC 9V74, five visible CPUs; model bytes are already locally cached outside Git and hash-verified under the prior MiniLM resource profile. Runtime libraries previously profiled: PyTorch 2.6.0+cpu, Transformers 4.46.3, safetensors 0.8.0, tokenizers 0.20.3, NumPy 2.3.5. Re-record actual versions at each stage. Budget: CPU-only, maximum 60 minutes per phase; if exceeded, preserve partial artifacts and mark `NOT_RUN_BUDGET` without shortening the registered test or seeds.

## Interpretation gates

- H1 result answers whether the fixed HDC prototype computation benefits from contextual representation on WiC; it is not evidence for H2 or a lightweight serving win.
- H3 result answers whether this HDC readout has an accuracy/latency/space advantage over the specified MLP on the same local HDC features for WiC on this CPU.
- Attention-free status applies only to A/F; B/D use MiniLM attention at runtime and cannot pass the project's attention-free overall criterion.
- WordNet-derived source contexts and unknown MiniLM pretraining contamination remain explicit limitations. No result establishes that historical NatLog/FAUSTUS failures were caused by representation quality.
- Preserve all failures, partial runs and code versions. Overall research objective remains **ACTIVE / NOT COMPLETE**.
