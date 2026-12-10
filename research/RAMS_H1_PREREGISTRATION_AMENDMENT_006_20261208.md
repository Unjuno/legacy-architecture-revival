# RAMS H1 preregistration Amendment 006 — implementation and CPU profile details

Date: 2026-12-08. Registered before any model fitting. It specifies implementation details needed to make the planned compute-budget profile correspond to the frozen train routes; no dev/test labels were inspected.

## Classical A implementation

- Use the committed `experiments/rams_h1/pipeline.py` features exactly, including lowercased lexical tokens, event/role, width, candidate start/end and boundary tokens, signed token-distance bucket, sentence distance, and ±2 context around trigger/candidate start/end.
- Hash with `sklearn.feature_extraction.FeatureHasher(n_features=2**20, input_type="dict", alternate_sign=False, dtype=float32)`.
- Fit `SGDClassifier(loss="log_loss", penalty="l2", alpha=1e-5, class_weight={0:1, 1:n_negative/n_positive})` through `partial_fit`, chunks of 8,192 event-role-span tuples, classes `[0,1]`. `n_positive` counts representable train links (width≤16); `n_negative` is all other train candidate tuples. Ten data passes, records shuffled per pass by `random.Random(seed + epoch)`; candidate tuple order within each row remains the committed generator order. This is one binary model for all event/role/span pairs.
- No pretrained embeddings, feature selection, or feature-vocabulary fit is used. Hash collisions are part of the frozen baseline.

## Contextual B implementation

- MiniLM hidden size is 384. For each candidate-role pair concatenate contextual start, end, and mean candidate token states (3×384), mean trigger state (384), event-type embedding (32), and role embedding (32): 1,600 dimensions total.
- Head: `Linear(1600,256)`, ReLU, `Linear(256,1)`, no dropout. Event and role embedding tables are learned with the model.
- Score all width-1–16 candidate spans against the ontology role vocabulary for that event type. Binary cross entropy uses `pos_weight=n_negative/n_positive` computed from fit-only candidate counts. Process event batches of 8; score pair chunks of at most 8,192, sum chunk losses divided by the full batch's pair count, accumulate gradients across chunks, then perform one AdamW update. Encoder/head learning rates, weight decay, five epochs and seeds remain as registered.
- Use deterministic wordpiece grouping/window plans from Amendment 002 and `[UNK]` fallback from Amendment 003. Average all hidden subword states for each original source token across overlapping windows, then mean subwords. No sample or token truncation.

## Frozen budget profile

- Uniform reservoir sample **64 train records**, seed `4508`, only. No dev/test records or test labels enter the profile. A creates/hash-transforms the complete candidate set for one pass and performs one streamed SGD update pass. B performs one forward/backward/update epoch over the 64 records in batches of 8 using actual train labels; all model/profile weights are discarded afterward.
- Record route time, feature/tokenization time, candidate-pair count, peak RSS and per-record latency. Project full work as `1.5 × (A_sample_seconds/64 × 7,329 × 10 × 3 + B_sample_seconds/64 × 7,329 × 5 × 3) + 1,200 seconds` for load, dev, final evaluation and analysis. Compare with the frozen 21,600 CPU-second cap.
- If the projection exceeds the cap, or profile peak RSS exceeds 12 GiB (leaving 5 GiB for OS/runtime), record `NOT_RUN_BUDGET_EXCEEDED` and do not start the registered full fit. No epochs/seeds may be dropped to squeeze under the cap. If below both gates, preserve the profile as a budget-screen record and then perform the preregistered three-seed training; the microprofile weights never count as a run or result.

This amendment fixes engineering and resource-accounting details only. It does not use model scores, change the candidate/task condition, thresholds, seeds, H1 decision, or test-access policy.
