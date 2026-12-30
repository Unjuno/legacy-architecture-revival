# R31 FIRE train-only preflight

Status: **PARKED_SCHEMA_OR_SOURCE_MISMATCH** under the preregistered single-label relation-pair gate. This is an audited train-only data-mechanics result, not a model result. Development and test payloads remain unopened.

## H / T / D / C / U

- **H:** Every directed pair of annotated entities has either exactly one relation label or `NO_RELATION`, permitting a single-label relation classifier.
- **T:** Parse only the pinned author train payload after verifying its registered Git blob, byte count, and precommitted SHA-256; profile schema and pair structure without retaining sentence text.
- **D:** Pass only with 2,117 records, 13 entity types, 18 relation types, valid spans/references, and zero duplicate triples, self-relations, or multi-label directed pairs.
- **C:** The data may contain multi-label or self relations, or the source schema may not fit the planned closed-world pair classification.
- **U:** Train-only aggregate profile. No model, dev, test, historical-cause claim, or efficiency result.

## Result

Source integrity passed: 5,445,985 bytes, Git blob `342d7f02b88a86657610bffc5f72e2c18b23b7e4`, SHA-256 `34c4fe9b6cc59338aceda1493ddc5a3385d2f007056825329f9b00c80f8f1372`. The profile contains 2,117 rows, 13 entity types, 18 relation types, 10,789 entity mentions, and 5,928 relation annotations. Spans and relation indices are valid; there are no duplicate identical triples. The preregistered gate fails because at least one directed entity pair has multiple relation types and one annotation is a self relation. The documentation-example fingerprint had zero matches. One normalized train sentence is repeated.

The provisional pair counter yields 58,230 non-self ordered candidates and 52,303 `NO_RELATION` candidates. This derived negative count is **not valid as a definitive denominator**: the profile counts the self relation among positive pairs while excluding self pairs from candidates. It is retained as an audit output, not used to claim closed-world completeness or as a modeling target. This denominator issue does not alter the preregistered park decision.

The independent verifier separately recomputed the entire aggregate profile and matches it exactly: `PASS_R31_INDEPENDENT_TRAIN_PREFLIGHT_REPLAY`. The runner and verifier hashes, source digests, access boundary, and complete aggregate counts are in `train_profile.json` and `independent_audit.json`; neither stores sentence text. The source runner intentionally exits nonzero for the registered park decision after writing its archive.

## Decision and next step

R31's registered single-label experiment is parked without accessing dev/test. Do not retrofit its parser or gate. A fresh protocol may separately assess a multi-label or triple-prediction task using the already inspected train split, with a corrected candidate universe and explicit annotation-completeness caveat. Such work would be a new experiment, not evidence that R31 passed. Preserve the public test until a full protocol and independent audit are frozen.

## Reproduction

Fetch only the pinned train file described in `experiments/r31_fire/source_manifest.json`, verify all three digests, then run the commands in that experiment README. Python standard library only. The raw dataset is not stored in this repository.

`SHA256SUMS` covers the archived JSON outputs and this report.
