# R32 FIRE multi-label target audit

Status: **PASS_R32_INDEPENDENT_TARGET_REPLAY**. This is train-only target construction, not a model experiment. Dev/test remain unopened and no sentence text was serialized.

The pinned official FIRE train payload matched the previously registered 5,445,985-byte source, Git blob `342d7f02b88a86657610bffc5f72e2c18b23b7e4`, and SHA-256 `34c4fe9b6cc59338aceda1493ddc5a3385d2f007056825329f9b00c80f8f1372`. The builder expanded all entity-array ordered pairs including self-pairs: 69,019 candidate pairs across 2,117 rows, 10,789 entity mentions, 5,928 relation annotations, and 5,927 unique positive ordered pairs. It found one multi-label pair, one self relation, no duplicate triples, no invalid references, and 2,116 normalized sentence groups (one repeated sentence group). The target table contains only source-row indices, entity-array indices, relation-label indices, and normalized sentence fingerprints.

The independently written verifier reconstructs every pair and multi-hot label vector exactly: **PASS**, 69,019/69,019 pairs matched, all group fingerprints matched. A separate fixed synthetic fixture also checks self-pairs, two labels on one ordered pair, a reversed pair with a different label, and an empty label set: **PASS_R32_MULTILABEL_PAIR_FIXTURE**.

This establishes that the registered output representation can encode the observed train schema. It does not establish annotation completeness, model adequacy, any H1/H2/H3 outcome, or an efficiency advantage. In the closed-world benchmark interpretation, an unannotated pair is represented by an empty label set; this may include genuinely missing annotations. Do not interpret it as ground-truth absence.

Artifacts: `train_targets.json` stores the text-free target table; `independent_audit.json` records the replay; `fixture_audit.txt` records the synthetic parser fixture check; `SHA256SUMS` covers those files and this report. Reproduction commands are in [`experiment README`](../../experiments/r32_fire/README.md). R32 model fitting remains blocked until the frozen model runner, dependencies, and independent model verifier are committed. Overall research goal remains active.
