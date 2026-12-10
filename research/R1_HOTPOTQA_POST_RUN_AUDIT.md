# R1 HotpotQA pilot post-run audit

Reviewed: 2026-12-03. This post-run note interprets the frozen [evidence-retrieval protocol](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md). It does not alter its task, thresholds, or method definitions. Raw numeric outputs and checksums are in [`results/hotpotqa_evidence_pilot_20261203/`](../results/hotpotqa_evidence_pilot_20261203/).

## Registered outcome

**UNCERTAIN** for the narrow HotpotQA supporting-document retrieval hypothesis. On 5,899 eligible bridge examples from the public distractor validation split:

- BM25 exact two-title accuracy: 31.90% (1,882/5,899); marker propagation: 36.26% (2,139/5,899).
- Paired accuracy difference: **+4.3567 pp**, 95% paired example-bootstrap CI **[+2.6615, +6.0519] pp**; bootstrap seed 314159, 10,000 resamples.
- Support-title micro F1 at two predictions: BM25 62.37% (7,359/11,798 correct titles); marker 54.09% (6,382/11,798).
- Median per-query latency: BM25 **0.315546 ms**, marker **0.881641 ms**; marker/BM25 latency ratio 2.79×. The paired speed ratio (BM25/marker) 95% bootstrap interval in the canonical run is approximately **[0.3563, 0.3582]**.
- P95 query latency: BM25 0.453740 ms; marker 1.304187 ms. Throughput over timed passes: 2,929.7 versus 1,063.4 queries/s.
- Marker query-title seeding failed on 2,018/5,899 examples (34.2%).

The preregistered accuracy threshold and confidence criterion were met, while the required no-slower latency condition was not. The frozen rule therefore yields **UNCERTAIN**, a measured quality/latency tradeoff. Do not present this result as H3 PASS, a speedup, or an architectural efficiency benefit. Because BM25 is a retrieval baseline and the target is evidence-document selection, this is not a comparison to a modern neural model or the project's full H3.

## Reproduction records and deviation

Two run directories are retained; they evaluate the identical pinned input with identical predictions and the same primary accuracy bootstrap result.

- `run_01/` is the initial run. A post-run code audit found the latency bootstrap was initialized with seed **314160** (`primary seed + 1`) while the frozen plan specified 314159. The difference affects only the secondary latency confidence interval; the decision uses observed median latency, and the H3 outcome remains UNCERTAIN. All run_01 outputs are retained, and the independent verifier reproduced its predictions and reported metrics using the seed recorded in its manifest.
- `run_02/` is the canonical reproducibility archive. Before this rerun, the runner was committed with code SHA in its manifest and the latency bootstrap corrected to the frozen seed 314159. The rerun used the same data, examples, algorithm, and threshold; it is not an independent confirmation or a new holdout. The independent verifier regenerated all 5,899 method predictions and the primary and latency statistics. `SHA256SUMS` checks passed.

No data payload was added to Git. The source was the creator's pinned CC BY-SA 4.0 dataset revision. Result files contain IDs, context indices, labels as indices, numeric predictions, timing, and operation counts, but no copied question, answer, or context text. The result directory includes attribution and license notice.

## Limits and next question

The pilot ranks supporting document titles only. It does not decode answers, score sentence-level support, extract relation triples, generalize beyond the public split, or use a teacher model. A title-seed miss rate of 34.2% indicates exact mention coverage is a primary limitation; the lower support-title F1 shows the exact-pair accuracy gain does not mean uniformly better evidence retrieval. Any follow-up using a learned entity linker must be separately preregistered, specify a licensed offline model and preprocessing costs, and use untouched data or a new grouped split. H1, H2, broad H3, and historical causation remain untested.
