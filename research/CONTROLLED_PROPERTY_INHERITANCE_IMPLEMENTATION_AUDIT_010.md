# Controlled Property Inheritance Implementation Audit 010

Date: 2026-12-08  
Scope: schema-v2 run-bundle integrity and synthetic mechanics only.

## Decision

Audit 009 identified a material provenance gap: the prior manifest did not separate fitting worlds from scored worlds, could accept incomplete seed/scale inventories, and did not bind the trained B/G heads to the fit recipe and run. Schema v2 closes those *bundle-integrity* gaps at the contract/verifier level. The exact study specification is also a required commit-bound source file, so inventory counts are tied to the source revision. It does not validate model quality, establish H1/H2/H3, or demonstrate a historical cause.

Amendment 015 freezes the updated contract. `fit_worlds` is train-only; `worlds` contains one evaluation partition; confirmation bundles also include the exact development-world file. The verifier derives expected per-seed/per-partition/per-scale counts from the committed study specification, independently counts JSONL records, checks partition labels and duplicate world identities, and requires the dataset audit report to bind the exact role/hash inventory. The dataset auditor now supports named input roles and emits its measured inventory. A report cannot pass with an omitted, duplicate, or extra role.

The manifest also binds fit configuration by canonical hash and enumerates one B head per registered seed and one G head per seed/scale. Each file's byte count and SHA-256 are resolved under the bundle root. Confirmation must match the development bundle's fit worlds, development worlds, recipe and learned-artifact list. F is excluded from this schema because its representation/fit path is not yet operationally frozen. Confirmation authorization remains a separate hash-bound gate.

## Falsifiable integrity checks

| Check | Expected result | Observed |
|---|---|---|
| Complete synthetic development bundle | Accept | PASS |
| Missing world / missing full seed with refreshed file and audit hashes | Reject exact inventory | PASS |
| Train record relabeled into evaluation input | Reject partition leakage | PASS |
| Dataset audit omits an input role | Reject role-scope mismatch | PASS |
| Learned head omitted or swapped at confirmation | Reject learned-artifact scope / dev mismatch | PASS |
| Confirmation fit input or recipe changes | Reject against development bundle | PASS |
| Wrong authorization hash, missing authorization, artifact/replay hash mutation | Reject | PASS |
| Generated synthetic train/dev inventory audited with named roles | Accept; wrong declared inventory rejected | PASS |

The above are temporary synthetic fixtures. `PASS_MECHANICS_ONLY` means the integrity code behaved as designed on those fixtures; it is not a task result and provides no accuracy or efficiency evidence.

## Residual limits and next work

The integrated fit→prediction→decode→timing runner is still absent. The schema does not prove that recorded predictions came from the named checkpoint or that timing instrumentation covers every runtime component; that requires implementation and independent replay. The real 2,000/200/500-per-seed worlds have not been generated, and no model was fit. H1, H2, H3 and historical failure causes remain `NOT_RUN`. The next step is implement a runner whose output contract exactly matches this schema, then run a data-free end-to-end smoke and independent bundle audit before generating registered development worlds.

Reproduction: run `python scripts/mechanics_controlled_property_dataset_audit.py`, `python scripts/mechanics_controlled_property_run_manifest.py`, `python scripts/mechanics_controlled_property_prediction_replay.py`, `python scripts/mechanics_controlled_property_timings.py`, and `python scripts/mechanics_controlled_property_confirmation_gates.py`. These commands use temporary synthetic fixtures and do not produce registered study data.
