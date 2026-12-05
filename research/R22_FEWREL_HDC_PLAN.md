# R22 FewRel 1.0 HDC representation and mechanism screen

Registered: 2026-12-05. Status: **PREREGISTERED / NOT_RUN**. This is a train-only feasibility protocol followed by development-only public validation if the gate passes. The hidden benchmark test is unavailable and will not be accessed. R22 does not evaluate FAUSTUS or H2.

## Provenance

Dataset license, pinned revision, author links, file sizes/blob IDs, source-retrieval status and unresolved overlap are recorded in [R22 candidate audit](R22_FEWREL_HDC_CANDIDATE_AUDIT.md). Data source is the author-maintained [FewRel repository](https://github.com/thunlp/FewRel), pinned at `278a2315d2138810a379cd8d5718914dc56e2582`; dataset-specific rights are the author page's CC BY-SA 4.0. We must verify bytes before parsing. Cite Han et al. (2018), DOI 10.18653/v1/D18-1514.

## Questions and hypotheses

- **H1:** Holding the HDC prototype-memory algorithm fixed, contextual MiniLM-to-bipolar projection improves few-shot relation classification over a fixed lexical n-gram HDC encoder on held-out training relations.
- **H3:** Given identical contextual vectors, episodes and query set, the HDC projection/bundle/cosine classifier is at least competitive with a continuous cosine-prototype comparator. This is an H3 mechanism comparison only if comparator adequacy passes; it does not imply H2.
- **H2:** NOT TESTED. Both contextual paths include MiniLM attention at input time. A separate compiled-runtime study is required.

## Data partition and locked evaluation

1. Verify each downloaded file's pinned Git blob (Git SHA-1 over `blob <size>\0<bytes>`) and record SHA-256, byte count, retrieval URL/time. Abort parsing on mismatch.
2. Use official `train_wiki.json` only. Under the frozen author loader, each relation is a class with 700 instances; partition each class's examples into 500 train, 100 model-selection, and 100 train-only held-out examples using deterministic sorted-instance IDs and SHA256-derived ordering salted by `R22-FewRel-examples-v1`. Fit no parametric classifier; choose lexical encoding options using 5-way 1-shot episodes sampled from the first 100 train examples/class and evaluate the selected encoder on training-held-out instances from the same train relations. This split does **not** test unseen-relation generalization. The official FewRel public validation is also a fixed relation-disjoint 16-class set but public and selection-exposed; do not call it blind confirmation.
3. Freeze episode generation: 5-way, 1-shot, 5 query instances/class, 100 episodes, seeds 1103/2207/3301 on train-held-out classes, then seeds 4409/5519/6619 on the public validation classes. Samples are without replacement within an episode and all methods share exact source instance IDs. Store the complete episode manifest before predictions. Use one class per relation key and stable sorted relation IDs.
4. Freeze a deterministic schema loader based on the pinned upstream code path: each class maps to a list of sentence instances; each instance has a sentence and two entity mentions represented as token-position/name structures. Preserve head/tail role order from the official loader. If actual payload schema is incompatible with this documented form, halt before scoring, add a dated protocol amendment, and preserve any source files already retrieved without parsing examples.

## Methods

- **A: lexical HDC.** Deterministic word and character 2–5-gram features from sentence with entity markers and role tags. SHA256 feature hashing selects one of D=10,000 bipolar dimensions and sign; bundle normalized support vectors into class prototypes; classify by cosine, stable sorted-label tie break. No corpus-trained lexical resources. Feature extraction and hashing are fixed; train-only folds may select n-gram weights from `{binary, log-count}` and dimensionality from `{5k,10k}`. Selection criterion: mean episode accuracy over folds, deterministic tie to smaller D then binary. This tuning is limited to training relation folds.
- **B: contextual HDC.** Frozen `sentence-transformers/all-MiniLM-L6-v2` revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, using the already audited local ONNX/tokenizer artifacts in R18 where available. Mean-pooled sentence vector; deterministic Gaussian projection from 384 dimensions to D=10,000 with seed 22061205; sign to bipolar; same HDC support bundling and cosine query. No fine-tuning. Run full sentence as released with marked entity surface mentions retained; document tokenizer truncation. If model assets are unavailable or cannot be hash-verified, B is NOT_RUN; do not substitute a different model silently.
- **C: continuous cosine prototype.** Same frozen normalized MiniLM vectors; arithmetic mean of support embeddings per class and cosine query. This simple non-attention classifier head tests H3 against B. It is not an attention-free deployment baseline because the same MiniLM encoder is present.
- **O:** episode query labels as an oracle ceiling only.

Use same episode instances/support/query/order for all methods. The person-supplied class description or Wikidata label is not fed to any method. No FewRel checkpoint is used.

## H/T/D/C/U and status rules

- **H1 H:** B improves A by at least 3 percentage points in mean paired episode accuracy on held-out train relations, and the class-cluster bootstrap 95% CI is above zero. This does not establish causation for historical failure.
- **H3 H:** B is not more than 1 pp below C in accuracy (paired 95% CI lower bound > −1 pp), with a reproducible advantage in at least one predeclared resource measure (full-path batch-1 latency, throughput, serialized class memory, or peak RSS) under identical hardware/backend/thread/dtype conditions. Report all measures; no selective metric claims. B and C both call MiniLM, so encoder costs cancel in this mechanism comparison, but report complete paths and head-only paths separately. No 2x target is assumed before comparator adequacy and repeated measurements.
- **Train-only continuation gate:** A must reach ≥60% mean episode accuracy and C ≥70%; O must be 100% on episode manifests. If any fails, public validation screen is **NOT_RUN / CANDIDATE_INADEQUATE**. H1/H3 decisions remain NOT_RUN; archive all predictions.
- **Validation interpretation:** public FewRel validation supports only development-set confirmation, not a blind or final test claim. Report paired differences, 95% bootstrap intervals resampling relation classes then episode seeds, class-level distributions, accuracy, macro-F1, confusion matrices, ties, and errors. No thresholds or settings may change after validation inspection.
- **Hardware/protocol:** CPU only unless repository availability changes; record CPU model/flags, OS, Python, package lock, ONNX Runtime/backend, thread limits, batch size, dtype, clocks if accessible, warm-up, repetition count, cache state, timings, peak process RSS, serialized feature/prototype bytes. Full path includes tokenization + MiniLM + projection + HDC/query, and C tokenization + MiniLM + continuous prototype/query. Record model acquisition/embedding offline time and bytes separately.

## Risks and limitations

- The dataset is public and derived from Wikipedia/Wikidata; MiniLM training overlap is unknown. Entity/relation knowledge may be familiar. Validation is development data and the official hidden test is inaccessible.
- Few-shot episodic classification is a natural HDC prototype task but does not test multi-hop reasoning, structured retrieval, or historical FAUSTUS/SHRUTI semantics. Training classes are not held out in the train-only adequacy gate; official validation does have disjoint relation labels, but is public and can have been seen during representation pretraining.
- Character/word n-gram HDC is a fixed conventional baseline, not every possible classical representation. Negative findings are scoped to this implementation and D/projection.
- Similarity heads may be dominated by encoder geometry; B vs C is the necessary mechanism check and must be reported even when it disfavors HDC.
- No H2 attention-free deployment or historical-cause claim follows from any R22 outcome.

## Reproducibility gates

Before accessing any dataset examples, commit this protocol, candidate audit, pinned source manifest, runner, independent verifier, and exact commands/dependency environment. Then hash/download both source files into a new immutable result archive. Audit input IDs, per-class counts, cross-split duplicate strings, episodes, predictions and timing records independently. Preserve failed attempts additively. The public validation is not touched unless train-only gate and audit pass. Overall research goal remains ACTIVE.
