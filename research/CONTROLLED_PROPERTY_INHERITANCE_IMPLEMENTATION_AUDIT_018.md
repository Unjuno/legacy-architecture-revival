# Controlled Property Inheritance Implementation Audit 018

Date: 2026-12-08
Scope: schema-v2 model-asset provenance without per-run checkpoint copies; synthetic mechanics only.

## H / T / D / C / U

- **H:** Binding the metadata preflight plus exact local checkpoint-file hashes in the integrated runner report lets a result identify the immutable public checkpoint without copying hundreds of megabytes of model weights into every run archive.
- **T:** Require a hash-bound `runner_report` artifact; compare model inventory against the exact metadata-preflight SHA/revision; compare runner-loaded file names, byte sizes, LFS weight SHA-256 and tokenizer/config Git-blob IDs. Probe valid metadata-only inventory, wrong identity, weight digest tamper, tokenizer blob tamper, missing file, and detached report.
- **D:** The manifest mechanics suite returns `PASS_MECHANICS_ONLY`. A synthetic model run bundle verifies without local checkpoint binaries; wrong identity, weight bytes/hash, tokenizer identity, and omitted files fail with named errors. Confirmation/hash binding fixtures still pass. Separate actual loader smokes on the archived H1/H2 mechanics worlds report the pinned MiniLM and FLAN weight hashes and tokenizer/config Git-blob IDs matching preflight; both route reports are archived.
- **C:** This is not remote attestation: an unreviewed runner report could misstate which bytes were loaded. The integrated runner must hash local assets before opening task inputs, record the hashes, and pass an independent source audit. Public upstream availability may change; only the exact immutable revision/hash is admissible.
- **U:** This did not download or load models or run task data. Actual integrated runner report generation, source review, five-seed temporary bundle, budget gate, and registered H1/H2/H3 remain outstanding.

## Implementation

[Amendment 021](CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_021.md) updates schema-v2 provenance. The manifest now contains `runner_report` as a mandatory artifact. Its `models_loaded` inventory must match the route-selected model IDs, exact immutable revisions and every preflight file. Model weight SHA-256 and byte size are checked directly; tokenizer/config files are checked by size and Git-blob SHA-1. The `model_artifacts` manifest field records the exact preflight hash/revision rather than repository paths to duplicate binaries. H1 and H2 route reports now expose file hashes collected after their existing local integrity checks.

The amendment-specific valid and mutation mechanics are included in the run-manifest fixture suite. Actual H1/H2 local loader reports are also archived without copying either checkpoint. See [mechanics archive](../results/controlled_property_model_provenance_mechanics_20261208_r1/README.md).
