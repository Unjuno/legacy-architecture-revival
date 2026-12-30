# R6 RETE/TREAT update diagnostic r3

Status: **FAIL_NARROW_SCREEN** for the preregistered compound H3 gate. The accuracy/parity and speed sub-gates pass; both classical-style methods exceed the baseline's serialized retained-state size, and RETE-style also exceeds baseline process peak RSS. The result is limited to one synthetic positive-rule workload family on this Python/CPU setup.

## What was evaluated

Project-authored workloads with 16 three-condition binary rules, 120 initial facts, and 60 alternating insert/delete events (30 each), repeated across five seeds. Each method starts from the same JSON file. Timed path includes JSON decode, matcher construction/initial match, each update, full answer retrieval and canonical output serialization. A single discarded warm-up per method was used; three timed repetitions per seed were run with method order rotated. Oracle work is outside timed intervals. 2,700 update predictions were independently checked by direct all-WME scanning; all match sets agree exactly. Independent audit: `R6_INDEPENDENT_AUDIT_PASS`. The separately archived r2 predictions also independently audit 900/900.

- `rete_style`: retained all prefix beta memories and incrementally propagated matches.
- `treat_style`: retained only conflict sets and, after insertions, recomputed matching activations anchored on the inserted fact.
- `indexed_recompute`: retained working memory/indexes but reran each full indexed rule join after each update.

These are restricted research implementations, not complete OPS5 interpreters or source-faithful implementations. The positive conjunctive fragment has no negation, actions, conflict resolution, or firing.

## Results

| Method | Mean end-to-end | Speedup vs indexed recompute (95% seed-bootstrap CI) | Max serialized runtime state | Process peak RSS |
|---|---:|---:|---:|---:|
| RETE-style | 11.41 ms | 14.45× [13.87, 15.00] | 10,735 B (2.15× baseline) | 14,848 KiB (+128 KiB) |
| TREAT-style | 15.90 ms | 10.36× [9.77, 10.88] | 6,220 B (1.24× baseline) | 14,720 KiB (equal) |
| Indexed recompute | 164.36 ms | 1.00× | 4,997 B | 14,720 KiB |

All 5 seeds had speedups above 2×. Intervals use 20,000 paired seed-cluster bootstrap replicates (`random.Random(20261205)`); the three repeats were averaged within seed. The RSS figure is `resource.getrusage().ru_maxrss` from a fresh process per seed and method, in Linux KiB. Serialized bytes are the maximum canonical JSON encoding of rules, working memory, alpha indexes, and method-specific retained beta/conflict tuples across initialization and updates. `tracemalloc` means were 138,038 B (RETE-style), 134,046 B (TREAT-style), and 146,540 B (indexed recompute); this Python allocation measure is not RSS and does not negate the larger serialized persistent-state counts.

The preregistered decision requires at least 2× speed plus exact answers plus *both* retained-state bytes and process peak RSS no greater than baseline. Therefore both methods **FAIL_NARROW_SCREEN** as a compound efficiency result: the time gains do not compensate for failing the registered memory conjunction. This explicitly preserves the favorable latency finding without calling it an overall pass.

## Interpretation limits

- This supports only a narrow speed/space tradeoff in a generated positive relational-rule stream. The RETE/TREAT analogies are stated in the 1982 and 1987 papers, but the implementations omit major OPS5 semantics.
- No modern learned representation, knowledge extraction, language input, or H1/H2 transfer was evaluated. There is no evidence here that historical performance was limited by representation quality.
- The indexed recompute reference is a deliberately simple matcher, not a tuned database or modern production-rule engine. Python object overhead and this host's execution backend can explain much of the measured ratio.
- One synthetic family, one CPU environment, and five seed clusters do not establish broad generalization, throughput scaling, power efficiency, or a hardware-independent architecture advantage.
- No energy data were measured. No external or restricted dataset was used.

## Reproduction

From repository root:

```bash
python experiments/rete_treat/run_update_benchmark.py --out results/rete_treat_update_20261204_r3_reproduction --seeds 11 23 37 41 59
python scripts/verify_rete_treat_update.py results/rete_treat_update_20261204_r3_reproduction
python scripts/analyze_rete_treat_update.py results/rete_treat_update_20261204_r3_reproduction
```

The archived run records Python 3.12.14, Linux 6.18.64 x86_64, AMD EPYC 9V74 virtualized host (5 visible CPUs). See `config.json`, workload JSON, `raw_updates.jsonl`, `summary.json`, `memory_metrics.json`, `analysis.json`, `provenance.json`, `SHA256SUMS`, and `run.log`. Prior failed/contaminated attempts remain in the neighboring r1 and r2 directories.
