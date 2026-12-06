# R63 train feasibility attempt 005

Status: **PASS_TRAIN_V5_AUDIT / TRAIN-CORPUS GATE PASS.** This is a train-only synthetic corpus and integrity/coverage screen. It is not an H1 result, model result, development evaluation, or efficiency result.

## Frozen inputs and archive

- Generator: `experiments/r63_text_to_graph/generate_train_v5.py`
- Independent verifier: `scripts/verify_r63_train_v5.py`
- Manifest: `experiments/r63_text_to_graph/template_manifest_v1.json`
- Seed: `6306`; split: `train`; graph clusters: `12,000`
- Data: [`train.jsonl`](train.jsonl), SHA-256 `056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777`
- Manifest SHA-256: `3b09e1bf93565b8235fab5e1d22c22eb93b93d26f76afaca144ec4b08204e19b`
- Final independent audit: [`verification_v2.json`](verification_v2.json), zero integrity and coverage errors
- Initial v4 verifier output is retained as [`verification.json`](verification.json); it exposed a too-strict expectation for schema × rule-template totals and was superseded by the corrected verifier bounds. The data itself was not changed.

Each graph has eight fact sentences, one rule, and a paired TRUE/UNKNOWN query. Totals: 96,000 fact sentences; 24,000 observed facts per relation; 24,000 queries (12,000 per answer and proof-depth stratum). All 24 ordered rule schemas have 500 clusters; each schema × orientation cell has 250. Each relation has 12,000 forward and 12,000 reverse tagged fact instances. For rules, all eight training templates are used exactly 1,500 times each; within each schema × orientation, every rule template occurs 31 or 32 times. Each relation uses all eight fact templates, and all eight query templates are used. The verifier checks entity inventory and membership, rendering, schema identity, role-to-relation association, semantic direction tags, independent complete one-step closure, labels, proof depths, paired query matching and template cross-tabs.

The registered train-corpus minima are met: ≥10,000 fact sentences, ≥4,000 graph clusters, ≥1,000 facts per relation, ≥20% of both directions per relation, ≥500 queries per answer/depth stratum, zero independent row mismatches, all specified train lineages exercised, and no rule-template/schema/orientation confound. The normalized exact template audit found zero overlaps with R18/R19/R61. A primary semantic review covered all 96 surfaces; independent human agreement is unavailable. These checks establish integrity within the stipulated synthetic task, not validity as ordinary language or real-world inference.

## Reproduction

```sh
python experiments/r63_text_to_graph/generate_train_v5.py \
  --output results/r63_train_feasibility_20261205_r5/train.jsonl \
  --count 12000 --seed 6306
python scripts/verify_r63_train_v5.py \
  --input results/r63_train_feasibility_20261205_r5/train.jsonl \
  --report results/r63_train_feasibility_20261205_r5/verification_v2.json
python scripts/audit_r63_templates.py \
  --output results/r63_train_feasibility_20261205_r5/template_audit.json
```

The generator refuses to overwrite an output. Run environment: Python 3.12.14, Linux x86_64, virtualized AMD EPYC 9V74 with 5 visible CPU cores, about 16 GiB available RAM, CPU only, no external API or compute. CPU clock/governor was unavailable. This is not a benchmark run; energy and serving latency are not measured.

## Preserved failed iterations and next gate

Attempts 001/002 remain immutable semantic/coverage failures. Attempt 003's row audit passed but its later cross-tab found that only four of eight rule templates occurred and rule template was schema-confounded; therefore its original `PASS_TRAIN_V3_AUDIT` did not clear the full corpus gate. Attempt 004 had correct per-schema total template coverage but its first verifier expected 62–63 rather than the correct 62/64 aggregate counts, so that verifier rejected an otherwise covered corpus; both the data and initial report are retained. Attempt 005 fixes the design by assigning rule template across schema and orientation, and its corrected independent verifier passes with zero integrity and coverage errors.

Only a train-only modeling screen is now authorized by the project protocol. The development protocol must be committed before generating or scoring held-out development data. Confirmation remains closed. No H1/H2/H3 claim follows from this corpus-integrity result.

Local model assets were found in the existing R18 cache and are not duplicated here: quantized MiniLM ONNX SHA-256 `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`; tokenizer SHA-256 `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`. ONNX Runtime 1.32.0, NumPy 2.3.5, scikit-learn 1.8.0 and tokenizers 0.23.3 were present in the local R18 environment. Asset, processing, model and full-path costs will be frozen and reported separately before modeling.
