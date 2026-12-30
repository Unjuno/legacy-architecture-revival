# Controlled property-inheritance Amendment 012: hash-bound run manifest

Registered 2026-12-08 before registered evaluation. This freezes a provenance contract for independently replayed run bundles; it does not change task, hypotheses, sample counts, thresholds or estimator.

## Manifest schema and verification

Every run bundle must include a JSON manifest with `schema_version=1`, the study/run IDs, partition, exact route list, explicit H2 seed/partition groups when C/D run, exact repository commit, and a file inventory containing relative repository paths, byte sizes and SHA-256 values. Paths must remain within the repository. The verifier checks the file bytes and hashes, source-file inventory, environment fields (Python, platform, CPU, device, backend, precision, thread count, clock policy), and pinned artifact inventories for both registered checkpoints against the metadata preflight.

The manifest binds these separately hashed artifacts: worlds JSONL; passing independent dataset-audit report; predictions JSONL; passing independent prediction-replay report; raw timing JSONL; passing independent timing-replay report; and passing statistical/adjudication report. Cross-reference checks require the dataset audit's input hash to match worlds, prediction replay's world/prediction hashes to match, timing replay's world/timing hashes to match, and adjudication hashes to match both replay reports. All paths are interpreted relative to repository root; no symlinks or path traversal are accepted.

`PASS` on replay/statistics artifacts means integrity and calculations completed correctly; it does not mean H1/H2/H3 passed. Separate hypothesis fields preserve `PASS`, `FAIL`, `UNCERTAIN`, and `NOT_RUN`. The model inventory must exactly match routes that invoke pinned checkpoints (MiniLM for B; FLAN-T5 for C/D); extra model dependencies reject the manifest.

For confirmation, the manifest additionally binds the complete development manifest and the development authorization report. The authorization must carry the development manifest SHA-256 and run ID; the verifier checks both links, requires confirmation generation permission, and checks lane-specific eligibility under Amendment 011 for every scored route lane. A failed or absent development authorization rejects the confirmation bundle. This verifier only checks consistency and hash binding; the independent adjudicator must compute the authorization from replayed development rows.

## H / T / D / C / U

- **H:** A hash-bound manifest can prevent a report from being detached from the exact inputs, predictions, timings, model artifacts, code and environment that produced it.
- **T:** Verify a complete temporary development bundle and reject byte changes, audit/replay cross-hash mismatches, wrong checkpoint identity, missing environment/source fields and an unauthorized confirmation bundle.
- **D:** The valid bundle passes; every single-field or single-byte mutation fails with a named error. Confirmation cannot pass without an eligible, hash-matched development authorization.
- **C:** Hash binding proves file identity, not that upstream measurements or gates are scientifically valid; independent source review and replay remain mandatory.
- **U:** No experiment result follows. No registered data were generated or scored.

## Status

Implementation and synthetic bundle evidence are archived at `results/controlled_property_run_manifest_mechanics_20261208_r1/`. The manifest verifier is a provenance gate, not the result adjudicator or model runner.
