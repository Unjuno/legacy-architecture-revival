# Controlled property-inheritance study — Amendment 003: budget revision

Registered 2026-12-08 after data-free scale profile attempt 001 and **before any registered dataset generation, label access, fitting, or task scoring**. It supersedes only Amendment 002's counts, H1 feature-cache schedule, H2 direct-query call unit, and H2 sample sizes. The five independent seeds, task, split rules, H1/H2/H3 separation, quality thresholds, and uncertainty rules remain unchanged.

## Reason and evidence

The first scale profile did not run task evaluation. Under Amendment 002's then-frozen workload, its measured median process-CPU times projected 54,139.2 CPU-seconds for measured H1/H2/H3 components, or 81,208.8 seconds with the registered 1.5× margin, before generation, auditors, marker/decoder paths, MLP query evaluation, or statistical replay. The result is `UNCERTAIN_FULL_BUDGET_NOT_CLEARED`, not a model-quality result. The H2 direct path also asked FLAN to answer one query per model call even when Q queries share the same KB, causing unnecessary repeated prompt encoding. The MiniLM encoder is frozen, so train token states can be computed once and cached across the three linear-head epochs.

These are pre-data resource-design corrections. No labels, task outputs, or adequacy scores were inspected. The earlier attempt remains immutable and is not replaced.

## Revised frozen workload

### Sample counts and seeds

- Retain seeds `[11,22,33,44,55]` and the registered composition/surface-form partitions.
- Per seed, generate 2,000 train worlds, 200 development worlds, and 500 confirmation worlds, balanced evenly across the two graph scales. Keep all one-query-per-entity rows. No row may be dropped.
- H1/H3 use all worlds in their permitted partition. Confirmation remains inaccessible until the development gates pass.
- H2 uses 20 small (16-entity) development KBs per seed and 50 small confirmation KBs per seed. Select without replacement using PCG64 seeded from SHA-256 of `legacy-ar:controlled-property-inheritance:v1:h2-world-sample:{study_seed}:{partition}:16`; take the first N permutation indices, then sort. These are 100 development / 250 confirmation KBs across five seeds. If the frozen CIs cannot resolve the gates, report `UNCERTAIN`; do not enlarge the sample after seeing outcomes.

### H1 frozen MiniLM token-state cache

- Use the exact pinned MiniLM checkpoint, frozen in inference mode. For each train fact, tokenize independently at max length 64 with offsets, encode once, remove padding states, and save the ragged final token states as float16 with row offsets/lengths. Record cache bytes and SHA-256; cache only the train partition and delete it after each seed's head fit. Do not save gold answer labels in the feature cache.
- The seven-class BIO head remains `384→7` with labels `O`, `B/I-ENTITY`, `B/I-CATEGORY`, `B/I-VALUE`. Train the affine head for 3 epochs from the cached token states, batch 256 fact sentences, token cross-entropy with padding excluded, AdamW (`lr=1e-3`, weight decay `0.01`), deterministic shuffle, seeds `[11,22,33,44,55]`, one CPU thread. No fine-tuning, threshold selection, or hyperparameter tuning.
- At evaluation, include raw tokenization, MiniLM encoder, head, strict BIO decode, triple serialization, query parser, marker graph/execution, and answer decode in full-path measurements. The cache is offline training state and is not part of deployed capacity.

### H2 direct D and extraction C

- **Direct D:** For each selected KB and each Q∈{1,4,16}, submit one prompt containing all Q questions after the complete story; greedy decoding; max input 2,048 tokens; max new tokens `8×Q`; request one exact value token per line in input order. No shared-prefix cache between Q calls. This creates 3 direct calls per selected KB rather than 21. Strictly require exactly Q answer lines at evaluation; do not repair outputs.
- **Extraction C:** One complete-story call per selected KB, batch one, max input 2,048, max new tokens 1,024, requesting one `relation|subject|object` line per fact. Strict parser rejects missing, extra, duplicate, or malformed lines. Build a sparse graph once and answer the same Q subsets with marker passing. Report ingestion and update costs separately from reused-query costs.
- Resource-only profiling records only token counts and digests; it discards generated text and does not score it.

### H3 MLP

Retain Amendment 002's exact two-layer, scale-specific MLP: input is concatenated entity-category adjacency, category-value adjacency, and query-entity one-hot; `input→Linear(128)→ReLU→Linear(V)`; cross-entropy; AdamW (`lr=1e-3`, weight decay `0.01`); batch 512; 20 epochs; one CPU thread; no dropout. It trains on all queries in the revised train worlds with separate 16/64 scale heads. Marker and MLP receive identical exact structured graphs and queries.

## Decision rule and next gate

Run a new immutable `attempt002` scale profile with the exact revised counts and Q-batched D path, and include measured MiniLM batch throughput, token-cache bytes, all five H1/H3 fits, FLAN direct Q∈{1,4,16}, and one-shot extraction at the selected 16-entity KB scale. Add independent generator/auditor, executor, decoder, inference, and replay costs from separately frozen smoke profiles or mark the whole-budget decision `UNCERTAIN`. `PASS_PROFILE_ONLY` requires 1.5× adjusted full-study CPU ≤21,600 seconds, peak RSS <12 GiB, and every planned component represented. If it fails, record `NOT_RUN_BUDGET_EXCEEDED` and design another pre-data amendment; do not generate registered partitions.

## H / T / D / C / U

- **H:** The revised and fully specified five-seed study may fit the resource budget while preserving separate, interpretable H1/H2/H3 tests.
- **T:** Repeat the resource profile under this exact frozen schedule, before any registered data, fitting, or scored outputs.
- **D:** Pass only if all component workload projections plus 1.5× margin remain ≤21,600 process CPU-seconds and peak RSS <12 GiB; otherwise `NOT_RUN_BUDGET_EXCEEDED` or `UNCERTAIN` if a path is missing.
- **C:** Q-batched prompting changes the direct teacher's interface and may change answer quality; the frozen all-Q prompt is evaluated as one registered direct route. Float16 feature caching may alter head scores slightly, so cache dtype and inference precision must remain fixed and reported.
- **U:** No task quality, direct teacher adequacy, extraction fidelity, H1/H2/H3, overall efficiency, or historical failure cause is established by this amendment or resource profile.
