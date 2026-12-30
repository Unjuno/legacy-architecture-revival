# Controlled property-inheritance Amendment 015: complete run-bundle schema v2

Registered 2026-12-08 before registered-data generation or model execution. This amends only provenance, completeness verification, and the set of confirmatory route artifacts. It does not change hypotheses, sample counts, labels, estimands, quality/speed thresholds, or resource cap.

## Purpose

Implementation Audit 009 found that manifest v1 could not bind training inputs separately from evaluation worlds, did not identify learned route heads, and allowed incomplete seed/partition/scale subsets through the structural auditor. Schema v2 closes these gaps before a runner exists.

## Partitioned data artifacts

Every run has:

- `fit_worlds`: all five seeds' train worlds, exactly 2,000 per seed, 1,000 per scale.
- `worlds`: exactly the run's evaluation partition, specified by manifest `partition`: development is 200 per seed (100 per scale); confirmation is 500 per seed (250 per scale).
- For confirmation, `development_worlds`: all five seeds' development worlds, exactly 200 per seed (100 per scale), so the independent audit can jointly check train/development/confirmation composition disjointness.

The dataset auditor receives all applicable files in one call. It reports their individual hashes and actual `(seed, partition, entity_scale)` counts. The manifest's `expected_world_inventory` is the complete sorted inventory implied by the frozen study spec for exactly those partitions. The study spec itself is required in the commit-bound source file list, tying these counts to the exact source revision. The manifest verifier independently counts JSONL metadata in each file, verifies partition isolation and exact inventories, and requires the auditor report inventory/hash list to match. Prediction and timing replay consume only the evaluation `worlds` file; training rows cannot silently expand prediction coverage.

## Learned artifact and fit-provenance binding

`learned_artifacts` is a sorted list of `{route, seed, scale_entities, path, bytes, sha256}` records. Safetensors are required for learned model weights; pickle-based weight loading is not permitted. Exact inventory is route-dependent:

- Route B: one affine 384→7 BIO head per seed, `scale_entities=null` (5 files).
- Route G: one registered MLP head per seed and scale 16/64 (10 files).
- Routes without learned weights have no learned artifact entries.

`fit_configuration` contains the frozen route-specific architecture, optimizer, epochs, batch size, precision, and deterministic seed policy. It must list exactly the routes with learned artifacts and is hash-bound canonically in the run report. For confirmation, both `fit_configuration` and the complete learned artifact list must be byte-for-byte/canonically identical to the verified development manifest; no confirmation refitting is allowed. The development manifest and authorization still bind the exact fit input, pinned checkpoints, lane eligibility, and run ID.

Route F remains excluded from confirmatory manifests until its input representation, encoder, training procedure, hyperparameters, and complete-path boundary are separately frozen. Its preregistration label “lightweight text MLP” does not define an executable model. The other lanes remain independently selectable under Amendment 011.

## Independent completeness controls

The dataset auditor and manifest verifier fail on missing/extra seed, partition, scale, or worlds; duplicate or cross-file world IDs; wrong per-seed counts; fit/evaluation partition leakage; missing learned heads; extra heads; changed learned bytes; fit-configuration mismatch; or confirmation artifacts that differ from development. Synthetic mechanics must include both full valid bundles and each mutation before any registered data are generated.

## H / T / D / C / U

- **H:** Schema v2 prevents incomplete data coverage, ambiguous train/evaluation boundaries, and untraceable or swapped learned heads from yielding a valid run bundle.
- **T:** Build temporary bundles for development and confirmation, then independently omit a seed/world/head, alter fit input, swap a head, add a leaked partition, and alter fit config. All mutations fail; the full bundle passes.
- **D:** No production manifest is `PASS` unless exact inventory, auditor input hashes, prediction scope, learned artifact scope and confirmation equality all pass.
- **C:** Inventory and hashes do not establish semantic correctness or prove a trainer obeyed the declared fit config; independent source review and prediction replay remain required.
- **U:** No task outcomes or architecture claims result. H1/H2/H3 remain `NOT_RUN`; the integrated runner is not yet implemented.
