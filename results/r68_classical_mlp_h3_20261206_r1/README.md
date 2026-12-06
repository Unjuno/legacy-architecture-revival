# R68 marker-passing versus MLP H3

**Status: development data audit PASS; fitting in progress.** R68 compares an extracted 16-rule marker-passing executor with a small 5,569-parameter MLP on three new synthetic one-step rule programs. Protocol: [R68 H3 preregistration](../../research/R68_CLASSICAL_VS_MLP_H3_PREREGISTRATION.md). No confirmation corpus has been generated or scored.

## Frozen design and data gate

The source/config freeze is [R68 source manifest](../../research/R68_SOURCE_SHA256SUMS.txt), committed before registered data generation. The MLP receives a 20-feature vector per query: 16 directed two-edge path indicators and four derived-relation bits; path-feature work is included in full serving time. The classical table is compiled from 16 fixed teacher probes. The MLP and teacher fit only on train rows. Development requires teacher ≥95%, marker ≥99%, MLP ≥95%, and independently audited extraction before confirmation generation.

Three independently sampled programs (6713, 6733, 6761) have 6,000 train and 1,200 development clusters each. Independent generation/closure/entity audit passed with zero errors and zero train/dev entity overlap. Train/dev corpora and auditor-only oracle tables are committed in `data/`; hashes are in `DATA_SHA256SUMS.txt`. Confirmations remain unopened and ungenerated.

## Status of inference claims

No H3 result exists yet. Training, extraction, development adequacy, and confirmation scoring remain ahead. The temporary MLP mechanics score in `../r68_classical_mlp_preflight_20261206_r1/` is not evidence and must not be substituted for R68 development. See the research agenda for the next gates.
