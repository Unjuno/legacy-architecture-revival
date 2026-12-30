# R624–625 | Which errors survive registration?

[R624 plan](../../research/R624.md) · [R625 diagnostic](../../research/R625.md) · [coverage records](report.json) · [probe records](../r625/report.json)

R624 uses 16 newly written synthetic forms, four per relation, with supplied directed endpoints and new graphs. Each of 12 seeds draws 12 stories and one ordering of forms within each relation. Each story tests a valid path and a one-relation mutation over identical endpoints. Only the registered keys vary across coverage levels. All students retain the eight R621 entries. All new labels come from the same 16-item teacher batch with Alice and Bob. The author arm substitutes correct labels for the registered subset. No student sees the gold relation field. The compiled MLP uses R623 settings and runs its vectorizer and network only on misses. The nearest arm uses character trigram Jaccard similarity.

| New forms registered | Exact % | Nearest % | Cached MLP % | Author % |
|---|---:|---:|---:|---:|
| 0/16 | 50.00 | 57.99 | 54.17 | 50.00 |
| 8/16 | 56.94 | 62.85 | 64.93 | 57.29 |
| 12/16 | 65.63 | 68.75 | 74.65 | 68.06 |
| 16/16 | 92.01 | 92.01 | 92.01 | 100.00 |

**H2 quality UNCERTAIN.** The direct teacher scored 92.36%. Full registration improved 21 answers and lost 22 against that teacher, leaving 245 unchanged. The paired difference was −0.35 pp (95% interval −5.45 to +4.76). A nearly identical mean hides substantial disagreement. The teacher labeled “H forms a segment of T” as parent instead of part. Correcting that single entry fixes 21 positive and two negative errors in the table. A missing link breaks an entire positive path, while predicting false by default already gets half the queries right. At 75% coverage, even correct registered labels leave the exact table behind the MLP. At full coverage the cached MLP matches the table. No H3 advantage is demonstrated.

The direct teacher median was 342.215 ms/story versus 8.92 µs exact and 8.45 µs cached MLP at full coverage. Offline load and warmup took 409 ms and the probe batch plus conversion took 859 ms. These single-pass timings include edge conversion and path execution, exclude story generation and independent checks, and use fixed arm order. Setup arrays record the subset, subset/table construction ns and combined control initialization ns. No isolated MLP training cost, memory gate or quality-qualified break-even is claimed. Each row includes labels and answers, with per-arm min, median and max microseconds in the report. Noisy timings cannot establish a mechanism-specific advantage.

## R625 | Voting did not remove systematic errors

After observing the fixed-name failure, we tried five independent nonce pairs per form, sharing the first batch with the one-vote control. For each prefix we reconstruct the bank and replay the same R624 queries. No probe names are selected using query accuracy.

| Votes | Perfect banks | Mean answer % | Median acquisition s (range) |
|---|---:|---:|---:|
| 1 | 1/12 | 91.41 | 0.854 (0.760–1.190) |
| 5 | 0/12 | 90.63 | 5.016 (3.911–6.086) |

**FAIL** for the preregistered 90% perfect-bank target. The exact 95% interval is 0–26.46%. All five-vote banks got the segment relation right but missed “H brought T into the world.” Relative to Alice/Bob this fixed 22 queries and broke 26 per seed. Thus additional votes did not reliably recover the inventory. The one-vote comparison is descriptive. Name choice and tokenization or quantized batch effects are confounded. Acquisition sums scoring and updates including the first prefix conversion, excluding synthetic name generation, model initialization (0.308 s), logging and evaluation. A more promising next test is to request independent labels only for forms with disagreement between name regimes, compared with an equal random review budget on new forms.

## Reproduce

Use the [R621 environment and pinned model](../r621/README.md), Python 3.12.14, SciPy 1.17.0 and the R18 requirements. Intel Xeon Platinum 8573C, clock uncontrolled, single CPU per process, quantized ONNX MiniLM with the R61 seed 17 head. Probe batches contain 16 facts. Direct evaluation uses one story per batch. Student networks use float64 TF-IDF. R625 collection overlapped CPU work on another core. The R624 checker regenerates stories, refits every control and verifies archived teacher answers from saved relation predictions. R625 re-reduces stored teacher votes and verifies transitions. Neither checker reruns ONNX. Use fresh directories for collection. The R625 checker uses the archived R624 baseline.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/check_r624.py results/r624
python scripts/check_r625.py results/r625
taskset -c 2 python scripts/r624.py results/new624 /tmp/r621model
python scripts/check_r624.py results/new624
taskset -c 3 python scripts/r625.py results/new625 /tmp/r621model
python scripts/check_r625.py results/new625
```
