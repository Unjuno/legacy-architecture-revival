# HRR zero-shot composition paper source audit — attempt 001

**Status: `SOURCE_PROTOCOL_CONCERN`; not a model result.** The paper and two author-code files were inspected at a fixed repository commit. The finite logic check passed. No benchmark payload, checkpoint, saved model result, external compute, or paid service was accessed or run.

Paper: Kumar (2026), “Holographic Memory for Zero-Shot Compositional Reasoning in Knowledge Graphs: A Mechanistic Study of Where and Why It Fails,” arXiv:2606.24948v1. Public code repository snapshot: `5f776f151c49106c5c34204b3c0db00feb0a61e2`, timestamped by GitHub 2026-06-21 (two days before arXiv v1) with message “Add hop1/hop2 probes, updated PDF, new modal scripts; update README.” `external_source_manifest.json` records the two source paths, Git blob IDs, and SHA-256 hashes. The paper's FB15k-237 data source was not retrieved; dataset license and train/test edge overlap were not audited.

The audit found that the query-path builder makes relation chains from test adjacency on both hops, while model memory/training is initialized and fit from training triples. Separately, the paper defines set-valued answers, but the code scores each `(head, tail)` as a singleton row. The exact finite consequence is reproduced in `finite_counterexample.json`: for one query with two valid tails, choosing one valid tail scores 0.5 row accuracy versus 1.0 set-valued accuracy; random uniform-entity chance is 0.25 for a singleton but 0.5 for the two-answer set. This is an authored toy fixture, not benchmark data.

Reproduce from repository root:

```bash
python scripts/audit_hrr_compositional_protocol_semantics.py
sha256sum -c results/hrr_zero_shot_paper_source_audit_20261226_attempt001/SHA256SUMS
```

The source-level result does not establish that HRR cannot compose. It means the paper's reported near-chance figures cannot be adopted as a clean diagnosis of HRR compositional capacity without a corrected query construction and set-valued scorer. Paper claims and reported metrics remain unreproduced. The author scripts specify Modal A10G execution and one script estimates paid compute; it was not used.
