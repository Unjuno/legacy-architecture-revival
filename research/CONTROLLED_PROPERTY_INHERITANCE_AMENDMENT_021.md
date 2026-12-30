# Controlled Property Inheritance Amendment 021: pinned-model provenance without checkpoint duplication

Registered 2026-12-08 before registered data generation or scoring. This updates only the checkpoint provenance representation and adds a hash-bound integrated runner report to schema-v2 bundles. It changes no task, route, model revision, hypothesis, threshold, estimator, or resource budget.

## Problem

Schema-v2 currently resolves every pinned model file as a repository-contained artifact for each run. The registered public checkpoints total hundreds of megabytes and are immutable public Apache-2.0 revisions already bound by the committed metadata preflight. Duplicating their binary weights in every development/confirmation bundle would bloat the repository without adding provenance: the runner independently verifies the exact local weight/config/tokenizer bytes before loading. It also increases the chance that checked-in bytes differ from the bytes actually loaded unless both are linked.

## Frozen model identity and runtime binding

`model_preflight` remains a mandatory repository-contained artifact and is bound by SHA-256. `manifest.model_artifacts` is now an exact model inventory keyed by `minilm` and/or `flan_t5_small`, with each value containing `model_id`, immutable `revision`, and `preflight_sha256`. The verifier derives the required inventory from the selected routes and checks each record against the hash-bound preflight. Model binaries are not copied into the run bundle.

The integrated `runner_report` becomes a mandatory hash-bound artifact. It records the exact model IDs/revisions actually loaded and, for every required file, filename, byte size, SHA-256 of the local bytes and Git-blob SHA-1 where the preflight supplies it. The verifier cross-checks model identity and file inventory against preflight, checks model weight size/SHA-256 exactly, and checks the reported tokenizer/config Git-blob identities. Route runners must fail before task-input access if a pinned file is absent or mismatched. The report also binds route reports, fit recipe, learned-artifact inventory, runtime environment, and output hashes.

Reproduction requires fetching the same public immutable revision and confirming its byte hashes before use. An unavailable or changed upstream snapshot yields `NOT_RUN_SOURCE_UNAVAILABLE`; no silent checkpoint substitution is allowed. This amendment does not authorize external inference APIs or inference-time network access.

## H / T / D / C / U

- **H:** Hash-binding immutable model identity and runner-measured local file hashes through the preflight and run report preserves checkpoint provenance without storing duplicate model binaries in every result bundle.
- **T:** Update schema-v2 verification and mechanics fixtures to accept a complete synthetic model inventory without local checkpoint files; reject wrong revision, preflight hash, missing model file, changed weight digest/size, tokenizer/config Git-blob mismatch, or detached runner report.
- **D:** All valid fixtures pass, every model/source/output mutation fails, and the model inventory must exactly match routes and the bound preflight.
- **C:** A report could lie about what bytes it loaded. The integrated runner's pre-access hash checks and independent source audit remain mandatory; this contract is not a remote attestation mechanism.
- **U:** This is a pre-data provenance correction only. No registered data, training, evaluation, or model-quality conclusion follows. H1/H2/H3 remain `NOT_RUN`.

## Status

The production runner and source audit remain prerequisites. The previous schema-v2 mechanics archive is preserved; an amendment-specific valid/mutation fixture must pass before registered data generation.
