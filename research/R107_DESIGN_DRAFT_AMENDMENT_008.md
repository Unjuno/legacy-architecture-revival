# R107 design draft amendment 008: auditor provenance replay and duplicate-cost screen

Status: **pre-data implementation and resource note; not preregistered; no graph or labels generated.** This amendment records a new independent auditor helper and a shape-only WL prefilter profile. It does not authorize generation or clear the independent review gate.

## Independent generator-manifest audit helper

The separate auditor now contains `audit_generated_record(record, manifest)`, which reconstructs the SHA-counter draws, witness path lengths, noise indices, node permutation, graph hashes, and planted candidate outputs from the written contract. A hand-authored, non-registered 80-node sparse record and manifest now pass the complete helper (`generated_record_provenance_replay_executed: true`); the generator was not imported or called. The fixture uses a fit-range seed only to satisfy the shape validator and is not a generator output or registered row. This validates auditor mechanics only, not generator implementation, semantic gold, or an external source review.

## Shape-only WL profile

Attempt 003 measured the independent auditor's role-colored WL prefilter on deterministic 80-node shape records with 160/640 facts, 12 origins, and 16 targets. Seven timed repetitions after two warmups produced 2.368 ms and 3.823 ms medians, respectively; process HWM was 36,636 KiB. The naive homogeneous 1,500-record projections are 3.55 s and 5.73 s, but these do not represent the actual 500-record split (250 sparse, 250 dense) or three-split collection, and no batch collection run was performed. WL buckets were not populated from generated data; realistic VF2 costs remain unknown. The synthetic topology is an artificial modular stride, and a replay produced different timing values while preserving shape fields and WL keys.

Follow-up temporary mechanics profiles add an all-isomorphic stress case (24 records, one WL bucket, 276/276 exact VF2 duplicates, 2.429 s complete scan) and a mixed fixture (18 records: six bases, six relabelled copies, six changed-label controls; 81/153 duplicate pairs, median 663 ms over five complete scans). These measurements confirm the exact checker is invoked and reacts to constructed isomorphism, but fixture reuse and tiny size make them unfit for corpus-cost projection. No registered records or labels were created. See attempts [004](../results/r107_duplicate_hash_profile_20261208_attempt004/README.md) and [005](../results/r107_duplicate_hash_profile_20261208_attempt005/README.md).

## Hypothesis accounting

- **H:** The role-colored WL prefilter's per-record cost is small enough to permit collection-scale duplicate screening within the available budget.
- **T:** Shape-only one-record profiles at two densities, with a simple size projection; follow-up must profile temporary collection-level records and exact VF2 bucket occupancy. Separately run `audit_generated_record` against a hand-authored non-registered record+manifest fixture.
- **D:** The independent audit helper mechanics pass on that hand-authored fixture. The WL resource question remains exploratory with no preregistered threshold or collection-scale decision: `UNCERTAIN`, not PASS/FAIL.
- **C:** Artificial topology and single-record timing may understate graph-construction cost, hash bucket collisions, or exact isomorphism checks. Runtime variance is visible across immediate reruns.
- **U:** One machine/software stack, seven repeats, no generated data, no realistic degree distribution, and no independent exact-commit review.

The registered-data gate remains closed. Before preregistration: measure complete collection-level hashing and realistic exact-VF2 bucket cost on varied temporary topologies and the full 500-record split shape; update the total resource budget; and bind exact current source in an independent review. See [profile attempts 003](../results/r107_duplicate_hash_profile_20261208_attempt003/README.md), [004](../results/r107_duplicate_hash_profile_20261208_attempt004/README.md), and [005](../results/r107_duplicate_hash_profile_20261208_attempt005/README.md). Overall objective remains **ACTIVE / NOT COMPLETE**.
