# R77 ATOMIC metadata-only inventory

Status: **METADATA PREFLIGHT PASS; MULTI-HOP SEMANTIC GATE FAIL / NOT ADVANCED** (2026-12-07). This operation inspected repository metadata and the dataset loader source only. No ATOMIC tuple, CSV row, archive, model output, dev item, or test item was accessed.

## Reproduction

The following unauthenticated Hub metadata endpoints were queried on 2026-12-07:

- `https://huggingface.co/api/datasets/allenai/atomic`
- `https://huggingface.co/api/datasets/allenai/atomic/tree/main?recursive=true&expand=false`
- `https://huggingface.co/datasets/allenai/atomic/resolve/main/atomic.py`

The first returned repository revision `5cd968cca3ad16bb3323948d038182b1d5f77902`, last modified `2025-01-13T15:13:50Z`, and card license `cc-by-4.0`. The file inventory contained only `.gitattributes`, `README.md`, and `atomic.py`; the loader file is 5,874 bytes with SHA-256 `2161b3eac1835444c8d2a136fd35a5fe14ef920ed383418f1e1d78120efd2aa8`. The repository README describes English and train/test/dev splits; its content warning notes events sourced from blogs, stories, and books.

Reading the loader code (without executing it) shows that it downloads `https://homes.cs.washington.edu/~msap/atomic/data/atomic_data.tgz` and reads `v4_atomic_trn.csv`, `v4_atomic_dev.csv`, and `v4_atomic_tst.csv`. The yielded schema contains an event, nine relation-specific tail fields (`oEffect`, `oReact`, `oWant`, `xAttr`, `xEffect`, `xIntent`, `xNeed`, `xReact`, `xWant`), a prefix, and a split field. This is loader metadata, not a payload/schema validation.

Exact metadata captured: [`metadata.json`](metadata.json).

## Decision

The rights metadata is promising for a future authorized train-only study, but it does not resolve the research-design problem. ATOMIC tuples encode context-dependent, often likely/defeasible commonsense; the primary paper does not provide sound path-composition axioms. Chaining event edges as strict entailments would invent semantics. A one-hop lookup or generated graph-reachability label would not test commonsense reasoning. Therefore R77 remains **NOT_ADVANCED for multi-hop semantic inference** until a separately reviewed, defensible task semantics and independently checked labels are specified. Do not access the archive, rows, or official dev/test for task discovery before that decision.

The candidate audit's H/T/D/C/U and source analysis remain in [`research/R77_ATOMIC2020_CANDIDATE_AUDIT.md`](../../research/R77_ATOMIC2020_CANDIDATE_AUDIT.md). The overall Legacy Architecture Revival goal remains active; this is a candidate gate, not project completion.
