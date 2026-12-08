# Controlled property-inheritance study — Amendment 002: exact fit and budget workload

Registered 2026-12-08 **before** registered data generation, label access, model fitting, or task scoring. This amendment supersedes only the provisional world-count, H1-head, and H2-call-workload descriptions in preregistration 001. The original file and thresholds remain intact. H1, H2, and H3 remain separate; all five seeds are retained.

## Why the amendment is needed

The first model profile measured MiniLM batches of 24 and 96 fact sentences and one FLAN-T5 direct query. It passed a model-load/forward resource check but did not measure the five-seed study workload. The current development target is 2,000 worlds per seed balanced across graph sizes: 80,000 questions per seed (16,000 from small worlds plus 64,000 from large worlds), or 400,000 direct FLAN calls if every query is submitted separately. At the observed 0.185959 s median, linear arithmetic gives 74,383.6 CPU seconds before training or H2 extraction. This is a deliberately simple warning estimate, not a runtime forecast: the true per-query path, batching policy, and direct-teacher adequacy workload were not measured. Counts and call units must be fixed before the scale profile so its projection has a defined estimand.

## Frozen workload

### Data and seeds

- Keep data/model seeds `[11, 22, 33, 44, 55]` and the existing disjoint composition/surface-form rules.
- Per seed, use 5,000 training worlds (2,500 per graph scale), 400 development worlds (200 per scale), and 1,000 confirmation worlds (500 per scale). Keep each world’s complete one-query-per-entity inventory. No truncation or row dropping is permitted.
- Confirmation remains locked until all development gates pass. Its labels are not read by profile or fit code.
- The counts are chosen as the proposed study design, not a result-driven change. Before generation, the scale profile must show this full five-seed schedule, including confirmation, under the 21,600 process-CPU-second cap with a 1.5× CPU margin and 12-GiB peak RSS. If not, keep all five seeds and register another pre-data amendment; do not silently skip a lane or alter an outcome threshold.

### H1 MiniLM representation and train-only head

- Use the exact pinned MiniLM checkpoint, frozen in inference mode; do not fine-tune the encoder.
- Tokenize each fact sentence independently with the pinned fast tokenizer, `max_length=64`, offsets and padding; encode with attention-mask mean pooling of final token states only for the saved sentence representation if needed by diagnostics. The prediction head consumes each final token state directly.
- Use a single affine token classifier `384 → 7` for `O`, `B-ENTITY`, `I-ENTITY`, `B-CATEGORY`, `I-CATEGORY`, `B-VALUE`, `I-VALUE`. Align character spans to tokenizer offsets using generator annotations in training only. Relation is derived from the typed argument pair under the frozen two-relation schema; malformed/multiple/missing typed spans are counted as extraction errors, not repaired.
- Fit with token-level cross-entropy, padding excluded, all registered train facts, deterministic shuffling, batch size 256 fact sentences, 3 epochs, AdamW (`lr=1e-3`, weight decay `0.01`), model seeds `[11,22,33,44,55]`, one CPU thread per fit worker. No threshold or hyperparameter tuning. The profile measures this exact tensor/head shape and registered number of optimizer examples/steps on generated-in-memory synthetic text and labels; labels never enter the transformer resource profiles, and no correctness metric is computed.
- At inference, include tokenization, MiniLM, token head, strict tag decoding, triple serialization, marker graph construction, query parsing, marker execution, and answer decoding in full-path measurements. The frozen finite-grammar A and oracle O remain distinct controls.

### H2 FLAN-T5 paths

- **Direct D:** one raw-story-plus-one-question input per selected query, batch size 1, greedy decoding, max input 2,048 tokens, max new tokens 8. Use the deterministic registered query order for Q={1,4,16} on every 16-entity KB. This is 21 direct calls per 16-entity KB in the H2 workload; shared prefixes are not cached. Record all-query D development predictions only after the fit/scorer freeze. No direct D run is performed during the resource-only profile beyond synthetic inputs.
- **H2 KB sampling:** Score a preregistered sample of 50 small KBs per data seed on development and 100 small KBs per seed on confirmation, selected without replacement from the full 16-entity worlds using PCG64 seeded from SHA-256 of `legacy-ar:controlled-property-inheritance:v1:h2-world-sample:{study_seed}:{partition}:16`; take the first N indices from the permutation and sort them before evaluation. Evaluate all three Q values on each selected KB. This yields 5,250 development and 10,500 confirmation D calls across five seeds, before any registered gate blocks confirmation. The H2 sample is separate from full H1/H3 evaluation; preserve per-KB paired C/D results and world-clustered intervals. If this sample cannot support the frozen CI gates, report `UNCERTAIN` rather than expanding it after seeing outcomes.
- **Extraction for C:** one call per KB, using all fact sentences in randomized order, batch size 1, max input 2,048 tokens, greedy decoding, max new tokens 1,024. Prompt requests one `relation|subject|object` line per input fact, using only `instance_of` and `has_property`; a strict parser rejects missing, extra, duplicate, or malformed lines. The runtime graph is built once per KB, then reused for Q={1,4,16} queries on 16-entity KBs and Q={1,16,64} on 64-entity KBs. Measure full raw-text ingestion/extraction/validation/graph-build cost and the fixed serving cost separately. No prompt tuning based on outputs.
- During scale profiling, output strings are discarded in the worker after token count and digest are computed. These hashes do not verify extraction quality.

### H3 lightweight MLP comparator

- Train separate scale-specific value classifiers. Input is the row-major concatenation of the exact binary entity→category adjacency matrix, category→value adjacency matrix, and queried-entity one-hot vector. Output is a value-category softmax; the marker executor receives the same exact graph/query.
- Architecture: `input → Linear(128) → ReLU → Linear(V)`, cross-entropy, AdamW (`lr=1e-3`, weight decay `0.01`), batch 512, 20 epochs, one CPU thread, no dropout. Train on every query in the five-seed training worlds (200,000 queries per seed total across both scales); use separate heads for E=16 and E=64 and the registered model seeds.
- The budget profile runs the exact dimensions, minibatch counts, optimizer steps and epochs with random in-memory binary graph/query features and synthetic answer classes; it records compute only and never fit accuracy. Evaluation and marker/MLP quality remain later study outcomes.

### H3 controls and system measurements

- Marker passing and MLP receive identical exact-oracle graph/query structures. H3 does not call either pretrained encoder.
- Profile and later measure H3 at the registered graph/query cells. Report batch-one and registered-Q costs, graph construction and artifact bytes, throughput, and RSS. Do not infer H3 from the resource profile.
- Cost projection sums generation/audit, H1 feature extraction and fits for all five seeds, the sampled D/C direct/extraction calls, H3 fit and evaluation, independent replay, and confirmation if development gates open it. Keep the 1.5× margin on projected process CPU. If confirmation is gated off, preserve that as NOT_RUN; do not charge or report hypothetical confirmation as a measured run.

## Scale-profile decision

The separate plan [`CONTROLLED_PROPERTY_INHERITANCE_SCALE_BUDGET_PLAN_001.md`](CONTROLLED_PROPERTY_INHERITANCE_SCALE_BUDGET_PLAN_001.md) now uses this amendment’s exact call units and H1 fit contract. Its output must report both raw measurements and explicit full-workload projection. `PASS_PROFILE_ONLY` means only that the frozen plan appears executable within resource caps; it is not a task-quality, teacher-adequacy, or architecture result and does not by itself authorize data generation. The code, profile configuration, and amendment must be committed and checksummed before execution.

## H / T / D / C / U

- **H:** With exact H1 and H2 workload units frozen, a scale/fit profile can determine whether the reduced five-seed candidate fits the stated CPU/RSS budget.
- **T:** Profile the exact pinned models and H1 head/optimizer using in-memory generated fixtures and no scored examples. Include the full planned train/dev/confirmation compute projection and all direct/extraction serving calls.
- **D:** Pass only if hashes match, all exact operations complete, 1.5× adjusted CPU projection ≤21,600 seconds, peak RSS <12 GiB, and every planned call is accounted for. Failure/exceedance remains visible and pre-data.
- **C:** Batch and decode cost may vary with sequence length and shared prefixes; synthetic templates understate language complexity. Fixed linear scaling may not capture optimizer cache or allocator effects.
- **U:** This amendment establishes no adequacy, accuracy, H1/H2/H3, efficiency, natural-language generalization, or historical cause. The final study remains task-specific.
