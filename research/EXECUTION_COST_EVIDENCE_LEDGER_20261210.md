# Execution-cost evidence ledger (2026-12-10)

Status: retrospective synthesis of already archived measurements; **no new timing or model run**. This ledger is a planning instrument, not a pooled benchmark. Values below retain each study's own timing boundary, host and decision rule.

## H / T / D / C / U

- **H:** Archived classical-architecture speed claims are workload-conditional; query reuse and whether structure is supplied determine if a reported executor advantage survives a complete request boundary.
- **T:** Extract the registered throughput/latency, quality, artifact, RSS, input and timing-boundary fields from the cited reports, without recomputing or combining samples.
- **D:** Treat each study only at its own registered scope. The program's ≥2× end-to-end target is met only when encoder/structure acquisition and answer path are included, the baseline is competent, quality is retained, and the study reports suitable uncertainty.
- **C:** Cross-study values may differ from host, backend, implementation, data shape and timer boundaries; a high ratio can be caused by a supplied structure or amortized graph work.
- **U:** This is a document audit. No measurements are normalized across studies, no raw timing samples are pooled, and no hardware-independent architecture effect is estimated.

## Evidence map

| Study | Decision / archived measurement | What the timed path covers | Boundary for program objective |
|---|---|---|---|
| R0 digits HDC | Exact archive reproduction PASS; recorded clean accuracy: distilled MLP 97.78%, distilled-MLP+HDC 96.07%; archived median batch-1 latency 7.19 vs 16.31 µs; state 23,848 vs 121,472 B | Existing measurements reproduced as records; no new timing in archive revalidation | HDC route loses on this split. Latencies are historical and no encoder is charged to teacher-feature HDC. Not evidence of a general HDC limit. |
| R24 FewRel | H1 +12.383 pp; same-feature C/B full-path ratio 1.051×; H3 FAIL_NARROW | Archived full-path route from its own protocol; current source replay reproduced scores but did not freshly time | Representation gain is not a speed win; 1.051× is below 2×. |
| R25 FewRel | Student −13.202 pp vs deployment teacher; archived cold-path speed ratio 26.262× | Deployment batching exposed teacher context divergence; RSS invalid/excluded | Speed alone does not pass when quality fails. Retain archived ratio as scoped, not current measurement. |
| R61 synthetic FAUSTUS-style | Marker/path executor 2.27 µs vs R-GCN 381.67 µs; 169.29×; 100% both; marker RSS 35.5 MB vs 261.1 MB | Complete request over **supplied typed facts/query**; no text acquisition. Encoder feature extraction for H1 took 287.98 s offline and is not per-request runtime | Narrow H3 PASS. Does not satisfy text-to-answer end-to-end objective. Backend is Python vs PyTorch CPU on one host. |
| R68 synthetic marker | 1.235–1.289× marker/MLP, both 100%; table 498 B vs MLP 24,998 B | JSON input, graph/query materialization, closure or per-query features, answers; eight queries/graph | H3 FAIL under 2× gate despite lower table/RSS. |
| R69 query density | Q=8: 1.123–1.304×; Q=32: 1.887–1.953×; Q=128: 3.647–3.793×; Q=256: 4.355–4.826×; all 100% | Same one-step known programs, closure amortized across each graph's batch; load separate | Conditional H3: all cells pass at Q≥128, not at Q≤32. Does not test newly learned programs or text extraction. |
| R70 fresh program family | At Q=128: marker vs MLP latency 0.320–0.356 vs 1.026–1.087 ms, lower speed CI 2.88–3.18×; at Q=256: 0.455–0.467 vs 1.876–1.912 ms, lower CI 4.07–4.23×. Quality 99.911–100% | JSON parse, graph/query conversion and route; supplied structured inputs; artifact load separate; teacher/extraction offline | Conditional H2/H3 PASS over three new one-step programs. Still omits natural language and structure acquisition; one CPU/backend. |
| R70 lifecycle diagnostic (corrected r3) | H3 teacher-fit vs direct-MLP-fit median break-even is 245,992 cluster requests at Q=128 / 122,688 at Q=256 (~31.49M / ~31.41M individual answers) when the whole three-seed extraction batch is conservatively charged per seed. H2 extraction/load-only median is 3 requests at Q=128 / 1 at Q=256 (384 / 256 individual answers); zero-extraction scenario is 0 requests | R3 uses archived `extraction_wall_seconds` for 16 synthetic probes compiling all three tables, charging the full 0.033–0.035 s batch conservatively to each seed. It omits raw-text knowledge acquisition, refresh costs and shared/data-generation costs | Corrects r2's missed extraction field, not registered H2/H3 serving decisions. Point scenarios have no CI; synthetic extractor timing is not semantic structure-acquisition cost. See [r3 correction](../results/r70_lifecycle_amortization_20261206_r3/README.md). |
| WiC HDC | H3 FAIL: HDC/MiniLM-local-feature MLP speed 1.38×; 4.69 pp accuracy advantage; RSS tied at 569,308 KiB | Full scored pair route on already computed local features; D requires MiniLM attention and is not light | Misses speed gate; one lexical sense task, not semantic inference. |
| R75 readiness | No scored result | Runner audit describes tokenization/encoder inclusion for B route; loading/training/offline construction excluded from per-request timer | Still NOT_RUN behind independent human semantic review. Any future cost comparison requires a dedicated timing replay and explicit amortization boundary. |

## Decision and next protocol requirements

The archives already support conditional classical-runtime advantages on structured, high-query-density inputs (R69/R70), and a narrow R61 graph-path result. R70's corrected r3 lifecycle diagnostic finds a ~31.4M individual-answer median for the teacher-fit-versus-MLP-fit scenario. It also finds only ~256–384 individual answers to amortize a conservatively charged table-extraction batch against teacher serving, but this extraction operates on 16 already structured probes and excludes the raw-text knowledge-acquisition path that matters to the program goal. R3 corrects r2's missed timing field; neither changes the registered serving result. Direct counterexamples remain: R68 misses 2×, R0 HDC trails the MLP in accuracy, size and archived latency, R24 has only 1.051×, and R25 fails retention despite its archived large ratio. These findings answer neither H1 nor historical cause.

The next language-level semantic study must report at least two distinct cost views: (1) online end-to-end request cost including parse/encoder, alignment, retrieval/knowledge lookup, reasoning and answer; and (2) amortized serving cost with explicit corpus/build/update frequency and break-even query count. Also record offline training/extraction/build cost, artifact size, isolated peak RSS, batch size, precision, backend, CPU model/clock policy, warmup, repeated per-request samples and clustered uncertainty. No cross-study speed ratio should be pooled or called architecture-intrinsic.

The current Natural Logic candidate is parked before test/FraCaS access. Its next data-free work may proceed only if it creates a prospective, reviewable cost protocol and independently checks support coverage; it must not treat a route-only projection as full-path cost. The primary FAUSTUS R75 runner remains blocked by the external requirement for 140 independent semantic decisions plus trigger review. Overall objective remains **ACTIVE / NOT COMPLETE**.

## Sources

- [R0 digits reproduction](../results/hdc_digits_reproduction_20261204/README.md)
- [FewRel train-only replay](../results/hdc_fewrel_train_reverification_20261208_r1/README.md)
- [R61 relation transfer](../results/r61_faustus_transfer_20261205_r1/README.md)
- [R68 report](../results/r68_classical_mlp_h3_20261206_r1/REPORT.md)
- [R69 report](../results/r69_query_density_20261206_r1/REPORT.md)
- [R70 report](../results/r70_new_program_20261206_r1/REPORT.md)
- [R70 lifecycle amortization diagnostic](../results/r70_lifecycle_amortization_20261206_r2/README.md)
- [R70 lifecycle extraction-cost correction](../results/r70_lifecycle_amortization_20261206_r3/README.md)
- [WiC attempt002](../results/wic_sense_context_20261210_attempt002/README.md)
- [R75 execution and cost scope audit](R75_H1_EXECUTION_AND_COST_SCOPE_AUDIT_20261208.md)
- [Current R75 runner implementation audit](R75_H1_RUNNER_IMPLEMENTATION.md)
