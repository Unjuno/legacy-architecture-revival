# R32 FIRE multi-label HDC and attention-free transfer study

Status: **PREREGISTERED_BEFORE_R32_MODEL_FIT_AND_DEV/TEST_ACCESS**. R32 follows the parked R31 schema preflight. The FIRE train payload was integrity-checked and aggregate-profiled under R31; no example text was stored. Therefore this protocol is train-informed by aggregate counts, not a blind candidate registration. R31's single-label gate is not altered. Train examples may be used only after this protocol, code, and verifier are committed. Dev may be opened for the one registered model-selection stage. Public test remains unopened until all selected model artifacts, thresholds, code, and audits are frozen.

## Question and scope

Can a simple attention-free HDC relation-label executor reproduce the benchmark performance of a frozen MiniLM teacher on FIRE while reducing complete-path cost? Separately, does changing the input representation improve the fixed HDC executor, and does HDC outperform an equally informed small MLP?

The task is **oracle-entity-pair multi-label relation classification**. Each input is one sentence and one ordered pair of annotated entities, with their provided spans/types. The output is a set of zero or more of 18 relation labels. Include all ordered pairs, including self-pairs; a pair with no listed annotation maps to the empty set. Do not map self-pairs to `NO_RELATION`. This is closed-world agreement with the source annotations, not a claim that unannotated relations are false. It excludes entity detection and cannot support an end-to-end NER+RE efficiency claim.

## H / T / D / C / U

- **H1:** With the HDC executor and training procedure fixed, contextual MiniLM features improve relation-set prediction over lexical features on the same grouped split. H1 only concerns the registered feature intervention; it does not establish a light runtime because the contextual feature path invokes attention.
- **H2:** A lexical, attention-free HDC student trained on direct gold labels or frozen teacher soft targets retains teacher micro-F1 within 1 absolute percentage point and runs at least 2× faster end-to-end, with serialized model size and isolated peak RSS no greater than the teacher.
- **H3:** On identical lexical features, the HDC multi-label executor is noninferior within 1 pp to an adequately converged small MLP and is at least 2× faster end-to-end. If the MLP fails its predeclared adequacy floor, H3 is `NOT_RUN`, not a classical win.
- **T:** Train one frozen MiniLM teacher from pinned base encoder features plus a multi-label logistic head; train lexical HDC gold-label and teacher-soft-target students; compare contextual MiniLM features with the same HDC mechanism for H1; and train the fixed-feature MLP comparator. Split by sentence/source row group, never by pair, to prevent within-sentence leakage. Fix the model dimensions, feature generation, losses, thresholds, seeds, and commands in the implementation manifest before opening dev.
- **D:** For H2, pass only if the teacher's test micro-F1 meets a train/dev-only adequacy floor of 0.50, student minus teacher is at least −1.0 pp with the lower bound of a paired sentence-cluster 95% CI above −1.0 pp, and the complete cold path is at least 2× faster with size and isolated RSS ceilings met. Any test failure is `FAIL`; confidence interval crossing a gate is `UNCERTAIN`. For H1, the test paired sentence-cluster CI for contextual-minus-lexical HDC must be strictly above zero to pass; intervals containing zero are `UNCERTAIN`, below zero `FAIL`. For H3, use the same −1 pp quality margin and ≥2× latency gate after MLP train/dev adequacy; intervals crossing either margin are `UNCERTAIN`.
- **C:** FIRE is small, single-annotator and label-ambiguous; pairwise relation annotations may be incomplete. HDC may lose because lexical features are insufficient, while soft-target transfer may fail because the teacher's logits are poorly calibrated or the student lacks capacity. A matched MLP may have better optimized kernels even if its asymptotic operation count is larger. Dataset performance is not real-world relation truth.
- **U:** English financial text only; oracle entity spans/types supplied; one public test of 454 sentences; pretraining overlap is unknown. The R31 aggregate preflight exposed one repeated normalized train sentence, one multi-label pair, one self-relation and per-type/count structure. It did not expose text or dev/test labels. No hidden-test tuning, test threshold choice, or paper-table equivalence claim. Published FIRE end-to-end scores are not directly comparable to this oracle-pair task.

## Conditions and cost accounting

| Arm | Representation/training | Executor |
|---|---|---|
| A | Lexical hashed n-gram bipolar features; gold multi-hot labels | Fixed HDC prototypes and relation thresholds |
| B | Frozen MiniLM contextual pair features, sign-projected to the same HDC dimension; gold multi-hot labels | Same HDC prototypes and thresholds |
| C | Same lexical vectors as A; out-of-fold teacher probabilities | Same HDC prototypes fitted to soft targets |
| D | Frozen MiniLM features | Multi-label logistic teacher |
| E | Same lexical vectors as A; gold multi-hot labels | Small one-hidden-layer MLP; identical inputs and split |

The HDC dimension is 2,048; lexical n-grams hash directly into signed bipolar dimensions. MiniLM's 384-dimensional pooled representation is multiplied by a fixed-seed Gaussian projection and sign-binarized to the same 2,048 dimensions. Pair inputs insert deterministic head/tail boundary and type markers at the provided token spans; same-position marker order is fixed and archived. The HDC executor sums one prototype per relation from positive training pairs, averages soft-target-weighted pair vectors for C, scores by cosine similarity, and emits labels above one global threshold. The threshold is chosen by maximizing micro-F1 across a fixed grid on out-of-fold predictions from five sentence-hash-grouped train folds; ties choose the largest threshold. No per-relation threshold or dev/test threshold tuning is allowed. Teacher/student direct/soft arms share sentence-group splits. Generate teacher soft targets out-of-fold within train; dev/test predictions come from a teacher fitted only on the corresponding permitted training portion. Use official dev exactly once for adequacy and to choose which of A or C is the single H2 primary student if either clears all pretest process/capacity prerequisites; choose higher dev micro-F1, tie to A. This selection is frozen before public-test access. Document all other dev scores, but do not change features or hyperparameters after reading dev.

Measure cold end-to-end runtime from serialized artifact loading and raw sentence/span input to relation-set output, including tokenization/feature generation, retrieval/projection, thresholding, and decoding. For D/B, include MiniLM; for A/C/E, include all lexical processing. Also report model and feature-table bytes, method-isolated peak RSS in fresh subprocesses, per-sentence latency, throughput at batch 1 and batch 32, and complexity/operation counts. Record offline encoder extraction/training costs separately. No energy unless a calibrated meter is available. Report CPU/GPU, clocks if available, precision, backend, batch size, thread count, and repeated process/seed conditions.

## Minimum verification and safeguards

1. Pin source commit, source file hashes, model artifact revision and licenses. Use only train first; do not open dev/test until R32 train runner and independent verifier are committed.
2. Add a parser test fixture containing a self relation, multiple labels on one directed pair, a reversed ordered pair, and an empty-label pair. Independently reconstruct the complete pair universe and exact multi-hot targets. Save hashes/IDs/predictions, not sentence text.
3. Fix grouped train/dev/test IDs, seed list, thresholds and stopping rules before opening test. Evaluate test once, after an independent replay passes on dev and artifacts are frozen.
4. Bootstrap by sentence cluster, paired across methods; report micro-F1 and per-relation precision/recall/F1, exact-set accuracy, false-positive/negative counts and class prevalence. Multiple seeds and independent saved-prediction audit are required.
5. Keep R31's output unchanged. R32 cannot establish historical failure causes; results apply to this implementation/task only.

## Execution order

Commit this plan first. Then implement and independently verify target construction using the already authorized train split. If annotation mechanics or compute adequacy fail, preserve the failure and park. Otherwise freeze the model implementation and thresholds, train on train only, open dev once for the registered selection stage, freeze artifacts, and use the public test once. Do not claim program completion at any individual R32 outcome; use it to select the next distinct useful research cycle.
