# R63 train feasibility attempt 003

Status: **PASS_TRAIN_V3_AUDIT / TRAIN-CORPUS GATE PASS.** This is a train-only synthetic corpus and integrity/coverage screen. It is not an H1 result, model result, development evaluation, or evidence for efficiency.

## Frozen input and output

- Generator: `experiments/r63_text_to_graph/generate_train_v3.py`
- Independent verifier: `scripts/verify_r63_train_v3.py`
- Manifest: `experiments/r63_text_to_graph/template_manifest_v1.json`
- Seed: `6303`; split: `train`; graph clusters: `12,000`
- Data: [`train.jsonl`](train.jsonl), SHA-256 `9dfe6947d2336a4bd7845c85b6d5545abd347100dc158ac89d0a3c551760926c`
- Manifest SHA-256: `3b09e1bf93565b8235fab5e1d22c22eb93b93d26f76afaca144ec4b08204e19b`
- Independent replay: [`verification.json`](verification.json), zero reported errors

Each graph has eight fact sentences, one rule and a paired TRUE/UNKNOWN query. The corpus therefore contains 96,000 fact sentences and 24,000 queries. The 24 ordered relation-composition schemas each have 500 clusters; within each schema, 250 clusters use each path orientation. Each relation has 24,000 observed fact instances; each role/direction combination is crossed by construction. TRUE and UNKNOWN each occur 12,000 times. The verifier independently joins observed relation tuples to compute the complete one-step closure, checks every label and proof depth, verifies rendering and rule/schema association, and checks matched query predicate/source and target-degree bins.

The train-corpus adequacy thresholds registered in `research/R63_CONTROLLED_TEXT_TO_GRAPH_PLAN.md` are met: at least 10,000 graph clusters, at least 10,000 fact sentences, at least 1,000 observed facts per relation, at least 20% of each direction per relation, at least 500 queries per label/depth, and zero generator/verifier disagreement. The template structural audit found 96 surfaces and zero normalized exact overlaps with R18/R19/R61. The semantic review is one primary review; a second independent human review was unavailable. These controls do not prove the generator captures natural language semantics.

## Reproduction

From the repository root:

```sh
python experiments/r63_text_to_graph/generate_train_v3.py \
  --output results/r63_train_feasibility_20261205_r3/train.jsonl \
  --count 12000 --seed 6303
python scripts/verify_r63_train_v3.py \
  --input results/r63_train_feasibility_20261205_r3/train.jsonl \
  --report results/r63_train_feasibility_20261205_r3/verification.json
python scripts/audit_r63_templates.py \
  --output results/r63_train_feasibility_20261205_r3/template_audit.json
```

The generator refuses to overwrite its output. This archived run used Python 3.12.14, Linux x86_64, a virtualized AMD EPYC 9V74 host with 5 visible CPU cores, about 16 GiB available RAM, no GPU use, and no external API. Exact wall-clock benchmarking and energy are not part of this preflight. Environment inventory is recorded below; CPU clock/governor was not available.

## Bounded conclusion and next gate

R63 attempts 001 and 002 remain failures and were not reused or tuned on. Attempt 003 repairs schema-role coverage, semantic direction bookkeeping, complete one-step closure, and matched queries. This corpus supports a train-only model-fitting screen only. Before creating or scoring development examples, a dated preregistration must freeze its size, independent seed namespace, use of four held-out template lineages per family, model hyperparameters, baseline definitions, exclusions, stopping rules, metrics, bootstrap unit and adequacy thresholds. Confirmation stays closed. No H1/H2/H3 claim follows from this dataset integrity result.

Local representation assets were found in the existing R18 cache, not copied into this archive: quantized MiniLM ONNX SHA-256 `b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21`; tokenizer SHA-256 `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037`. The existing environment reports ONNX Runtime 1.32.0, NumPy 2.3.5, scikit-learn 1.8.0 and tokenizers 0.23.3. Asset provenance/version pinning and full runtime costing remain to be frozen before modeling.

## Post-run coverage correction

The original status above says the train-corpus gate passed based on `verification.json`. A later cross-tab audit found that `rule_template_id=(cluster+schema_id)%8` only produced four of eight rule templates, confounded with schema. Therefore v3's original verifier PASS establishes row/closure integrity only; the full template-crossing gate **FAILS**. This correction is additive; original input, verifier output, and initial conclusion remain preserved. Do not train models on v3. Attempt 005 supersedes it for train feasibility.
