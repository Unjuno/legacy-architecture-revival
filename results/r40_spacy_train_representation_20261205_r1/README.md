# R40 spaCy train parser parity audit

**TRAIN_ONLY_PARSER_PARITY_PASS — IMPLEMENTATION AUDIT ONLY.** On the archived CC BY 3.0 English Task 3 train split (180 stories; 13,242 fact sentences), frozen lexical A and spaCy 3.8.0 dependency/lemma parser B each extracted every event. Their canonical tuples (kind, actor, item/location, line ID) agree on all rows: zero unparsed rows and zero mismatches.

This confirms parser coverage and schema interoperability only. No model was fit; no accuracy, held-out generalization, H1/H2/H3, or latency/resource comparison is reported. No validation/test member was accessed. Raw rows are in `event_tuples.jsonl`; `profile.json` records source/code/model digests and scope.

The first environment attempt used NumPy 2.0.2 and failed to import spaCy 3.8.0 because of a binary ABI mismatch. After changing to NumPy 1.26.4, spaCy imported but its CLI dependency `click` was missing from the minimal install. The final environment pins click 8.1.8 and all installed packages in `requirements-lock.txt`; the model wheel digest matched the official release hash. Both setup failures are retained in the R40 engineering record.

Reproduce from repository root after installing exact `requirements-lock.txt` and the official model wheel:

```bash
python scripts/audit_r40_spacy_train_representation.py
(cd results/r40_spacy_train_representation_20261205_r1 && sha256sum -c SHA256SUMS)
```

See the [R40 protocol](../../research/R40_BABI_TASK03_H1_H2_H3_PLAN.md) and [active status](../../research/STATUS.md).
