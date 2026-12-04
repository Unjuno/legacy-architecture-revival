# R7b REBEL extraction H1 — candidate gate failure

Status: **FAIL_TEACHER_ADEQUACY; confirmatory H1 NOT_RUN**. The protocol in [R7B_REBEL_EXTRACTION_H1_PLAN.md](../../research/R7B_REBEL_EXTRACTION_H1_PLAN.md) was committed as `dfbdab5` before the fresh validation generation/inference. Its 1,000-example test file is hash-pinned and remains unscored.

## Registered validation outcome

- Fresh validation: seed `20261208`, 200 examples, 1,377 fact sentences, train/demo surface templates only. Validation input SHA-256: `1a17f2bfb4317e8844b4016d247ec1b77b503c77147cc9ce26cfd4151e6b4a9b`.
- Independent audit: **PASS**, zero audit errors. All 200 IDs and raw fact outputs match; the standalone verifier recomputes each structured marker sequence, canonical triple mapping, graph and path answer.
- REBEL structured-output parse validity: **1.000** (1,377/1,377).
- Mapped triple micro precision: **0.7957**; recall: **0.8627**. Both miss the frozen ≥0.90 adequacy gate.
- Exact graph match: **0.05**. Fixed marker executor answer accuracy: A rule parser **1.000** on these train-template validation examples, REBEL graph **0.680**, gold oracle **1.000**. This accuracy contrast is validation-only and is not an H1 decision.
- Model inference time: **2,163.36 s** (36 min 3 s) for 1,377 sentences = **0.6365 sentences/s**, batch 1, one CPU thread. Model load was 2.05 s. Peak RSS: **1,972,105,216 bytes**. There were 186 predicted relations outside the frozen four-relation mapping.
- Registered decision: do not run test. H1 status remains **NOT_RUN**, not H1 FAIL, because the teacher failed its prerequisite extraction adequacy gate. Do not change the mapping and score the existing test under this run. A new candidate needs a fresh preregistration and must not inspect this test output.

## Why the candidate stopped

The output format parsed perfectly, but the semantic relation graph was not adequate. Low exact graph match and sub-threshold precision/recall indicate relation errors and extra mapped relations propagated through the fixed executor. The one-seed validation accuracy comparison is not evidence about H1 on held-out templates. It shows only that the registered REBEL representation was not ready for the confirmatory H1 gate. This does not establish a general limitation of marker passing, learned extraction, REBEL, or historical architectures.

## Reproduction and archive

- Inputs and manifest: `inputs/`; test SHA matches the registered value `adbb13eecc1888d6b6d87a7313ef70494da4da5be543a6d2798b8be82e33e5cf`.
- Raw validation predictions: `validation/predictions.jsonl`.
- Measurements: `validation/environment.json`.
- Independent analysis: `validation/analysis.json`; reproduce with `python scripts/verify_r7b_rebel_h1.py --mode validation --examples results/r7b_rebel_h1_20261204_r1/inputs/validation.jsonl --predictions results/r7b_rebel_h1_20261204_r1/validation/predictions.jsonl --environment results/r7b_rebel_h1_20261204_r1/validation/environment.json --out /tmp/r7b_rebel_validation_analysis.json`.
- Exact resolved packages are copied from the archived CPU environment in `requirements_resolved.txt`. The pinned REBEL weight file is not included in Git; see the model/license audit in `research/R7_TEACHER_CANDIDATE_AUDIT.md`.
- `sha256sum -c SHA256SUMS` verifies all run and input artifacts.
