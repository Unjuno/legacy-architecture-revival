# R67 multi-program neural-to-rule transfer

**Status: confirmation data audit PASS; confirmatory scoring in progress.** R67 asks whether R65's frozen query-marked R-GCN-to-16-rule-table compilation pipeline transfers across three independently sampled one-step rule programs. The protocol is [R67 preregistration](../../research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md). H2 is tested on synthetic relational programs; this is not evidence for natural-language extraction or general reasoning.

## Development gate

All three registered programs (6673, 6689, 6701) passed the preregistered development gate. Across three teacher seeds each, compiled tables scored 100% on 3,600 balanced development queries per program; teacher accuracy ranged from 99.8438% to 99.8958%. Independent extraction audits passed. The frozen dev-gate reports authorize confirmation data generation for all three programs.

## Confirmation data

The confirmation corpora contain 4,800 clusters per program (14,400 total), with 8 balanced queries per cluster and fresh graph entities. The independent auditor passed with zero errors, verifying data labels against the independently reconstructed rule programs, split separation, identities, schema, and hashes. Confirmation outcomes have not yet been scored. See `confirmation/data/confirmation_audit.json` and `confirmation/data/manifest.json`.

## Registered method and limits

Each program has six thousand train and 1,200 development clusters. Three teacher seeds are trained independently per program; each extracted 16-rule table is separately audited. Runtime loads compact per-seed tables only; oracle tables are auditor-only. The confirmatory outcome requires full per-query replay, paired graph-cluster bootstrap, isolated RSS measurements, frozen per-program and family adjudication. Synthetic one-step programs do not settle H1, H3, natural-language knowledge extraction, OOD language generalization, or historical causes of past failures.

See [R67 preregistration](../../research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md), immutable amendments, `DEVELOPMENT_ARTIFACTS_SHA256SUMS.txt`, `DATA_SHA256SUMS.txt`, and attempt archives for full provenance.
