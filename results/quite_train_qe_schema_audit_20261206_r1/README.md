# R79 QUITE train-only evidence/query schema audit

**Status: PASS_SCHEMA_FEASIBILITY; no model fit, prediction, or evaluation.** This audit ran on official-train payloads from only the R56 fit networks: ALARM, ASIA, CHILD, INSURANCE, and MUNIN.

A clean-commit replay matched every archived profile field except the registration commit itself, including all source file hashes and aggregate counts; its audit note is in [`ATTEMPT_REPLAY.json`](ATTEMPT_REPLAY.json).

## Result

Across eight subnetworks, 153 evidence/query records align exactly with 153 ProbLog QE blocks. All 153 records contain a nonempty string `query` and a nonempty `evidences` array; the aggregate field-type inventory contains 391 evidence strings. The audit did not inspect, select, calculate, retain, or emit answer values. HAILFINDER, official validation/test, WEP, additional silver QE, and reserved DIABETES/HEPAR2 payloads were not requested.

This clears only the registered source-schema feasibility gate. It does not demonstrate that text semantics align with the ProbLog targets, that a parser can generalize, or that any H1/H2/H3 or resource criterion passes.

## Provenance and reproduction

The registered runner and protocol hashes, exact source file hashes, environment, and aggregate counts are in [`profile.json`](profile.json). The pinned dataset source is `boschresearch/quite-emnlp24` commit `2d5197b867452da937ab9cd44091ec962da8a0b4`; no upstream AGPL dataset reader was used.

```bash
python scripts/audit_quite_train_qe_schema.py \
  --registered-commit c3a258b3162166cf88bf02dc4ac83a905f86c3a2 \
  --output results/quite_train_qe_schema_audit_20261206_r1/profile.json
(cd results/quite_train_qe_schema_audit_20261206_r1 && sha256sum -c SHA256SUMS)
```

See the [R79 registration](../../research/R79_QUITE_TRAIN_QE_SCHEMA_AUDIT.md), [R56 group allocation](../../research/R56_QUITE_SENTINEL_AWARE_GROUP_FEASIBILITY.md), and [R78 numeric-premise schema result](../quite_train_schema_audit_20261206_r1/README.md).
