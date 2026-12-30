# R31 FIRE train-only schema and provenance preflight

Registered 2026-12-05 **before downloading or parsing FIRE train, dev, or test examples**. Status: `PREREGISTERED_NOT_RUN`. This is metadata/schema verification only, not a model experiment.

## H / T / D / C / U

- **H:** The pinned FIRE train split defines a complete single-label relation-classification problem over ordered pairs of annotated entities: each ordered pair has either exactly one annotated relation or `NO_RELATION`. If this condition holds, the task can support a scoped attention-free relation-classification study with gold entity spans supplied.
- **T:** Download only `fire/data/fire_train.json` from author repository commit `5369a3bc47f99e836c1bf2a71e7ebd3bf3de1be7`. Verify the precommitted Git blob SHA-1 and byte count; compute and commit its SHA-256 before parsing. Profile 2,117 expected records, token/entity/relation schema, span bounds, relation indices, ordered pair labels, negative pair counts, exact duplicate triples, multi-label pair count, repeated sentence hashes, per-type aggregates, and any match to the author README example fingerprint. Save only aggregate counts and hashes; no sentence text.
- **D:** Preflight PASS only if source integrity passes, expected record count and schema match, all entity spans and relation indices are valid, there are no duplicate identical relation triples, no self-relations, and no ordered entity pair has multiple relation types. Report the number of generated `NO_RELATION` pairs and pair-label class imbalance. Any structural failure is `PARKED_SCHEMA_OR_SOURCE_MISMATCH`; do not adapt the parser after seeing a failure and continue under the same registration.
- **C:** README metadata may not reflect the exact payload schema; the corpus may have multi-label pairs, incomplete annotations, or document-level edge cases. The single annotator and low reported inter-annotator agreement indicate label uncertainty. A model could exploit surface templates or source-document artifacts.
- **U:** Train split only; no model, dev, test, energy, or architecture comparison. One author annotation source. The README's documentation example has already appeared in a search-result excerpt; the preflight compares only its precommitted normalized-text hash and never stores the sentence. Any exact match is excluded from all later R31 modeling/evaluation.

## Source boundary

Author repository and dataset license, split sizes, split blob IDs and data-file hashes are recorded in `experiments/r31_fire/source_manifest.json`. FIRE is licensed CC BY 4.0 according to the author repository and paper §3.1. No sentence payload or data file is committed. The official public test remains unopened and will only be evaluated once after a complete model protocol, code, thresholds and independent audit are frozen.

## Consequence

If the train-only audit passes, write a separate R31 H2 protocol before training any teacher/student. That protocol must decide whether the target is the oracle-conditioned ordered entity-pair classifier or full NER+RE; it must state the boundary explicitly and include every runtime component it claims. Do not compare oracle-conditioned performance to the paper's end-to-end Table 3 results as if tasks were equivalent. If adequacy fails, preserve the candidate audit and move to a new source/task without opening dev/test.
