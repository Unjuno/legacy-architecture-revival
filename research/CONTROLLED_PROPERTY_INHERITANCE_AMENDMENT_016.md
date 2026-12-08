# Controlled property-inheritance Amendment 016: bind raw extraction replay

Registered 2026-12-08 before implementing the integrated runner and before any registered-data generation, model execution, or scoring. This amends only the output-integrity bundle. It changes no hypothesis, route, sample count, prompt, fit recipe, estimand, threshold, or resource cap.

## Reason

The schema-v2 verifier bound answer predictions and timings but did not require the raw B/C fact-extraction output or its independent replay. Without those artifacts a later reader could not audit malformed outputs, missing triples, or the reported graph-level quality underlying the downstream C answer path.

## Contract

Every run bundle contains `extractions` and `extraction_replay`. The replay is produced by `scripts/verify_controlled_property_extractions.py`, which parses saved raw strings independently and compares them with the world annotations. The manifest verifier requires replay status `PASS` and requires its `worlds_sha256` and `extractions_sha256` to match the bundled inputs. The statistics/adjudication report must bind the extraction replay hash alongside prediction and timing replay hashes. The replay script is added to the required commit-bound source inventory.

The extraction replay is an integrity check of saved raw output and triple metrics; it does not prove that a model generated that output, nor does it adjudicate H1/H2/H3. The integrated runner must preserve raw output for every applicable route, including parse failures as raw strings, and must never repair malformed model output before archival.

## Falsifiable verification

- **H:** If raw extraction bytes change while world and replay artifacts remain fixed, the bundle verifier rejects the run.
- **T:** Extend temporary synthetic schema-v2 bundles with raw extraction and replay records; mutate extraction bytes while refreshing only the manifest file hash; execute the independent manifest verifier.
- **D:** Valid bundle passes mechanics; changed raw extraction fails with `extraction_replay_hash_mismatch`.
- **C:** A mismatch could be missed if the manifest verifier trusts the manifest's new file hash instead of the independent report's old input hash.
- **U:** Fixture behavior does not establish extraction quality or architectural performance. Runner generation and end-to-end source audit remain outstanding.

