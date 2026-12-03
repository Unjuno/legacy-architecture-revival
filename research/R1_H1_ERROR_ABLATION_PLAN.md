# R1 H1 graph-error ablation protocol

Status: **registered in this commit before running the specified seeds**. Earlier graph-quality runs are context only and will not be pooled with this ablation.

## H

Under the fixed partial FAUSTUS Figure-8 DFA and Table-3 candidate proposer, quantify how distinct synthetic graph error types affect exact Double Elaboration detection, relative to the complete graph, on paired generated queries.

## T

Run exactly:

```bash
python experiments/faustus_minimal/representation_error_ablation.py --out results/faustus_representation_pilot/error_ablation_20261203 --seeds 1111 2222 3333
```

For each seed, use 100 queries (50 positive/50 negative). Evaluate the same query under five graph variants: complete; edge-drop only (`p=.25`); surviving-edge relabel only (`p=.15`); two random spurious links only; and combined drop+relabel+spurious using those rates. Use independent deterministic RNG streams per seed/query/variant. No tuning or seed replacement. Primary outcome is exact accuracy; also report positive recall, negative specificity, edge precision/recall, and per-seed values. Preserve per-query predictions.

## D

This is an ablation, not a pass/fail hypothesis test. Report paired accuracy differences from complete graph with query-bootstrap 95% intervals (10,000 replicates; fixed bootstrap seed 20261203). Do not change error rates based on results. A variant with undefined metrics remains UNCERTAIN.

## C

Synthetic graph and error processes may not model extraction failures. The complete graph is an oracle. Errors can be easier or harder than real extractor mistakes; mechanisms may interact non-additively.

## U

Bootstrap intervals are conditional on three generated seeds. No natural-language parser, learned extractor, real corpus, optimized graph baseline, or H2/H3 test is included. This only localizes sensitivity within the designed synthetic task.
