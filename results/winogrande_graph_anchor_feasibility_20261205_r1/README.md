# WinoGrande train-only candidate-anchor feasibility

**PASS for lexical anchor coverage only.** This adaptive follow-up reads only `train_debiased.jsonl` from official WinoGrande v1.1. It ignores inline answer labels, does not fetch the separate label file, and does not request dev/test member ranges. It fits no model, produces no prediction, and makes no H1/H2/H3 or efficiency claim.

## Frozen question and criterion

R43 asks whether exact answer-option phrases can be anchored to sentence tokens for a local syntax/semantic graph, without external linking. The preregistered criterion in [`R43_WINOGRANDE_GRAPH_ANCHOR_FEASIBILITY.md`](../../research/R43_WINOGRANDE_GRAPH_ANCHOR_FEASIBILITY.md) requires both options present in at least 70% of rows and at least one present in at least 90%.

## Result

On 9,248 training rows:

- Both options appear as contiguous exact token spans in **8,688 (93.94%)**.
- Exactly one appears in **461 (4.98%)**.
- Neither appears in **99 (1.07%)**.
- Thus at least one appears in **9,149 (98.93%)**.
- No rows lacked sentence/option fields or option tokens.

Both preregistered source-feasibility thresholds pass. This supports the availability of direct lexical candidate-to-sentence anchors, but not correct entity resolution, syntactic/semantic role extraction, graph completeness, or answer reasoning. For the 99 neither-anchored rows, exact lexical linking alone would be insufficient; these rows cannot be silently discarded from any future scored evaluation.

Token lengths were overwhelmingly one token (17,994 option slots), with 474 two-token, 26 three-token, and 2 four-token slots. The original train member hash is in [`profile.json`](profile.json); no sentence, option, label, or qID is stored in the output.

## Reproduction and boundary

The pre-run script and plan were committed as `9df943b`. Reproduce from repository root:

```bash
python scripts/audit_winogrande_graph_anchors.py --output results/winogrande_graph_anchor_feasibility_20261205_r1/profile.json
(cd results/winogrande_graph_anchor_feasibility_20261205_r1 && sha256sum -c SHA256SUMS)
```

The script requests only the archive EOCD, central directory, and the exact compressed `train_debiased.jsonl` member. It does not request labels, dev, or test. The exact response ranges and ETag are recorded in the profile.

## Decision and next step

**Advance to train-only graph-schema design, not model evaluation.** The released binary QA format has no gold graph, coreference links, semantic roles, or proof paths. Next freeze an explicit graph builder for candidate-filled sentences, define the historical/source-grounded edge types, quantify parser/SRL coverage, and manually inspect a train-only anonymized graph audit without retaining sentence text. Include a graph-oracle diagnostic if an independently auditable annotation can be produced. Keep the 99 no-anchor cases in scope. Only after graph representation, runtime dependency plan, and an adequate lightweight baseline are fixed should dev access be considered. The overall research objective remains active.
