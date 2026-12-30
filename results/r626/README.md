# R626–627 | Which rules merit review?

[R626 protocol](../../research/R626.md) · [R626 report](report.json) · [R627 protocol](../../research/R627.md) · [R627 paired outcomes](../r627/report.json)

The R61 MiniLM teacher supplied a relation for each of 16 newly authored phrases using Alice and Bob. It missed just “H is a subdivision of T.” We changed both names to synthetic identifiers in a second offline batch. Stable sorting a random order by disagreement selected two keys to receive correct author labels. This simulates a perfect reviewer. No reviewer was trained or timed. Each seed used 24 new stories with supplied endpoints, a valid path and a matched mutation. Only the resulting table reaches the standalone R621 path executor. All 576 answers per policy use the same graphs.

| Intervention | Answer accuracy % | Wrong entries corrected across 12 banks |
|---|---:|---:|
| Initial table | 91.49 | 0 |
| Uniform two, exact expectation | 92.56 | 1.5 expected |
| Uniform two, single draw per seed | 93.40 | 2 |
| Disagreement with R621 nearest trigrams | 96.35 | 4 |
| Disagreement with nonce predictions | 100 | 12 |
| Correct all shared errors only | 91.49 | 0 |
| Full author table | 100 | 12 |

**R626 PASS conditional on this inventory.** Targeted review gained 7.44 percentage points versus expected uniform review (95% paired seed interval 4.30 to 10.58). It fixed 49 answers and broke none relative to the initial table. Every seed exposed the same bad entry. Uniform review hits it with probability 2/16, independently explaining the exhaustive expectation. Seeds do not represent 12 distinct kinds of mistakes. The lexical comparator uses prior R621 knowledge. No evidence here supports automatic detection of stable teacher mistakes.

**R627 post-hoc ablation.** Replacing the selected labels directly with the second prediction achieved the same 100% on R626, as did replacing every label. Zero observed benefit from review, UNCERTAIN under the degenerate interval rule. On the older R624 wording, pairing each story seed with one R625 nonce seed instead gave 90.97% for either replacement policy and 100% with review. Review fixed 26 answers and broke none, a 9.03 point gain (5.14 to 12.91, descriptive PASS). R625 previously crossed each seed with all stories. This paired subset has a different weighting. The two inventories illustrate why comparing targeted and random review alone cannot identify the value of independent labels.

## Cost and reproduction

Intel Xeon Platinum 8573C, CPU 2, uncontrolled frequency, one thread, Python 3.12.14, SciPy 1.17.0 and [R18 requirements](../../experiments/r18_minilm_h1/requirements.txt). Same quantized ONNX MiniLM and seed 17 head as [R621](../r621/README.md). Initial load and warmup 0.527 s, first batch of 16 including input preparation 1.101 s, compilation 81.51 µs. Additional nonce batch median 1.090 s (0.836–1.459), plus compilation in probes.jsonl. Uniform selection saves that batch. Target policy median selection 18.03 µs, simulated update and binding 8.46 µs, 24 sequential stories 167.36 µs. No teacher calls during execution. Fixed order, one run per seed. These timings exclude evaluator work and real label acquisition. Equal review counts do not imply equal cost. No RAM, H2 or H3 gate here.

The report time matrices give minimum, median and maximum across seeds by selection, update and total execution in ns. Uniform scores follow lexicographic key combinations. R627 stores per-query correctness flags. Use fresh paths for acquisition and omit the first two Python commands to check archived results. R627 reads the archived inventories. Checks replay decisions from saved probes without requiring weights.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
taskset -c 2 python scripts/r626.py results/new626 /tmp/r621model
taskset -c 2 python scripts/review_r626.py results/new626 results/new626/rows.jsonl
python scripts/check_r626.py results/r626
python scripts/r627.py results/r627/report.json
```

Next isolate stable errors on multiple independent inventories and compare against a single-batch confidence ranking that avoids the nonce cost.
