# R67 multi-program neural-to-rule transfer

**Status: CONFIRMATION PASS on all three preregistered synthetic programs.** R67 tests whether the frozen R65 query-marked R-GCN → 16-rule-table pipeline transfers across independently sampled one-step rule programs. This is H2 evidence for a small synthetic relational workload, not natural-language extraction or broad reasoning.

## Confirmatory results

All 3 programs × 3 teacher seeds passed the registered accuracy-retention, 2× end-to-end throughput, artifact-size and isolated RSS gates. Each compiled table scored 100% on 38,400 confirmation queries per program/seed. Teacher scores ranged from 99.8880% to 99.9870%. The paired graph-cluster bootstrap intervals for teacher-minus-table accuracy were all below zero; the largest upper bound was −0.0026 percentage points. Independent replay covered 43,200 program/cluster-seed graph evaluations (14,400 per program), reproduced all 345,600 saved route predictions and bootstrap draws, and reported zero mismatches.

| Measure | R67 result |
|---|---:|
| Student / teacher full-path throughput | 10.36×–11.07× |
| Rule table / teacher checkpoint | 498 B / 176,823 B per seed |
| Isolated peak RSS, table / teacher | 47,488–47,616 / 213,004–213,280 KiB |
| Independent prediction replay | PASS, 0 mismatches |
| Confirmation data / extraction / memory audits | PASS, 0 errors |
| Energy | NOT_MEASURED |

Serving timing includes per-cluster JSON deserialization, query materialization, rule traversal/model inference, and answer materialization, with table/checkpoint load measured separately. RSS workers process all 4,800 clusters (38,400 queries) and include artifact load. The corrected student RSS worker does not import PyTorch. Runtime tables contain only 16 extracted rules; oracle tables are used only by auditors.

## Scope and interpretation

This supports H2 for three independently sampled balanced, nonrecursive one-step synthetic relational programs. It shows that the R65 extraction pipeline's performance was not unique to one sampled program. It does not establish H1, H3 against a simple MLP, natural-language knowledge extraction, recursive proof scaling, open-domain/OOD generalization, or historical causes of past AI failures. The comparison is one CPU host (AMD EPYC 9V74, five visible CPUs, Python 3.12.14, Torch 2.6.0+cpu, FP32, batch 1); energy and frequency/governor were unavailable. These ratios are specific to this software/backend/workload and need replication on additional hardware and tasks.

## Reproduction and provenance

Protocol: [R67 preregistration](../../research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md). Immutable execution amendments 001–007 and all failed attempts are retained. `DEVELOPMENT_ARTIFACTS_SHA256SUMS.txt`, `DATA_SHA256SUMS.txt`, `PREREG_SOURCE_SHA256SUMS.txt`, and `AMENDMENT_*_SHA256SUMS.txt` document provenance. Corrected confirmation evidence is under `confirmation/`; the initial RSS attempt that incorrectly loaded PyTorch for both routes remains under `confirmation/memory_attempt_001/` and is excluded from adjudication. Commands are enumerated in the preregistration and run manifests; all tools use the repository Python environment at `/tmp/r65env` in this execution workspace.
