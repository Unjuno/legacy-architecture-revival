# ABD candidate screen attempt 001

**Outcome:** `PARKED_PENDING_EVALUATOR_AUDIT; NO PAYLOAD ACCESSED; NO EXPERIMENT`.

This archive records a source-only review of ABD, a finite first-order default-exception abduction benchmark. The initial H/T/D/C/U proposal and updated parked decision are in [the research screen](../../research/ABD_FINITE_WORLD_ABDUCTION_CANDIDATE_SCREEN_20261210.md). A subsequent code audit found a potential ABD-Partial scoring defect; see [the evaluator audit](../../research/ABD_PUBLIC_EVALUATOR_AUDIT_20261210.md).

## Frozen source identifiers

- KR paper PDF: <https://proceedings.kr.org/2026/79/kr2026-0079-batzoglou.pdf>
- KR proceedings metadata: <https://proceedings.kr.org/2026/79/>
- Official repository: <https://github.com/SerafimBatzoglou/concept-synth>
- Release tag: `abduction-v1.2`
- Tag object: `baea36cf23669e29d02d888e9aa4d506d37e59f7`
- Dereferenced release commit: `e3a11edc1d757fe7a2d5a1dbb8e564e1e48d324b`
- Release commit tree: `42330cc5594914ed414cba3fd0cfd3c8a936b89e`
- Commit was resolved by `git ls-remote` and inspected with metadata/source-only Git operations on 2026-12-10.

## Scope and access accounting

Inspected only release/root README and license, ABD README, provenance/release-contract docs, public code tree names, paper PDF text and proceedings metadata. No compressed/YAML/JSONL benchmark payload, prompt example, prediction, cache row, generated output, or model artifact was read or executed. The code was not installed; the checker was not run. No project performance result was produced.

The release and root README say data/code are MIT unless otherwise noted. Provenance describes normalized instances, holdouts, predictions and evaluation cache. Since those components coexist in the public release, confirmation-split and leakage eligibility need an independent audit before any payload access.

## Integrity

This archive intentionally contains no copied third-party data or code. Source identifiers and scope are recorded above. It is a research decision record, not a reproduction bundle or benchmark result.
