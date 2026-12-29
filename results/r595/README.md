# R595 | When one demonstration suffices for collision rules

[Protocol](../../research/R595.md) · [source boundaries](../../research/FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md) · [measurements](report.json)

Norvig (1989), DOI 10.1207/s15516709cog1304_4, Tables 2–3 and Fig. 8, pp. 599–601. The existing marker_states.propose_collisions is the teacher. R594 early propagation stays fixed. The new collision_program.acquire observes one synthetic concept with ten distinct markers, two per known shape. It groups the teacher's emitted ordered shape pairs and collects distinct labels in first occurrence order. compile_table checks oriented keys and label types, skips empty joins, then uses combinations or Cartesian products. All outputs include both witness paths.

This is symbolic extraction of a knowledge base for a fixed executor. No learned generator, external API, weights, search, feedback or coefficient fitting. One query exposes every possible pair, with explicit labels and ordering. Under deterministic pair-local semantics with unique labels this identifies all productive rules. Hidden path conditions or context interactions would invalidate the inference. A single witness per type cannot distinguish a missing self-pair rule from one that never fires on the demonstration.

## Cold costs

Mean of per-tape medians in ms for 16 batches, including preparation, construction, edits, propagation, conversion of accepted items and proposal emission. Three randomized repetitions on each of 32 tapes per distribution. Fresh application state in a warm Python process. The extracted arm pays the entire probe each time. Synthetic fixture creation, reference verification, interpreter startup and instrumentation outside timed calls excluded. One pinned CPU, uncontrolled frequency, Python integers and objects. See meta.json for snapshot and runs.jsonl for nanoseconds in total, setup, edits, propagation, proposal and propagation thread CPU order. report.json gives raw minimum, median and maximum.

| Graph and phase | Stock | Known compiled | Extracted compiled | Extracted savings vs stock, paired 97.5% interval |
|---|---:|---:|---:|---|
| Triple copies, total | 6.096 | 4.770 | 5.019 | 17.38% [10.29, 24.48] |
| Setup | 0.141 | 0.161 | 0.197 | |
| Proposal | 1.993 | 0.640 | 0.644 | 68.01% [60.63, 75.38] |
| Dense, total | 34.914 | 29.775 | 29.139 | 10.97% [−7.54, 29.49] |
| Setup | 0.196 | 0.211 | 0.238 | |
| Proposal | 13.332 | 11.277 | 10.383 | 15.68% [−3.08, 34.44] |

PASS on both primary gates, with a narrow margin for total time. Dense direction UNCERTAIN. Fractional savings average paired seed ratios. Both compiled arms use identical five rules and six labels. The known arm removes the need for extraction and has lower observed setup cost in both settings. No evidence of a recurring benefit from extraction over known rules. Timing differences after setup between identical executors reflect variability. No break-even inferred.

## Coverage and downstream errors

All 1,024 versions matched stock ordered outputs. Independent replay checks acceptance and collision sets, while stock checks path and ordering details. An instrumented teacher saw one construction call and zero downstream calls. In the descriptive one-witness ablation (coverage.jsonl), restoring the two self-pairs fixed 246 of 512 triple-copy batches and 511 of 512 dense batches, regressed zero and left 266 and one unchanged respectively. Switching back reproduced every omission. Missing Double Elaboration and Reference Resolution counts were 2,060 and 884 of 9,032 total proposals on copies, 46,655 and 44,221 of 449,935 on dense graphs. This isolates coverage at fixed execution, with different demonstration sizes.

H06 and H08 have restricted mechanism evidence only. H09 has no demonstrated advantage over known compilation. Learned generation, H1–H3 teacher and lightweight comparisons, peak RAM, power, human maintenance, KODIAK acceptance and natural-language quality remain NOT_RUN here. Next test a learned slot decoder against symbolic extraction on held-out rule families with matched incomplete observations, tracking ambiguity separately.

## Reproduce from repository root

Use a fresh directory for collection. The other two commands replay or verify existing files.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r595.py results/new595
python scripts/r595.py results/new595 check
python scripts/r595_coverage.py results/new595
```
