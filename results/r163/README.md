# R163 · Whole-table shortlists — UNCERTAIN versus direct

[Plan](../../research/R163.md), frozen runner efb9f27. Three disjoint blocks of 256 synthetic languages, identical 24 observations with 5% independent flips. A bit-sliced minimum mismatch, D frozen R162 eight-corruption MLP, P full catalogue projection of D then minimum mismatch within 16. H ranks by observation mismatch directly. R samples 16 uniformly. P includes a catalogue search. Only D emits a table without search.

|Seed|A = H|D|P|P minus D pp [paired 95%]|P minus A pp [paired 95%]|
|---|---|---|---|---|---|
|16301|90|1|9|3.13 [−1.03,7.04]|−31.64 [−39.86,−22.36]|
|16302|129|2|21|7.42 [2.50,11.94]|−42.19 [−51.46,−31.59]|
|16303|102|0|13|5.08 [0.79,9.06]|−34.77 [−43.49,−24.92]|

The registered two-point improvement over D cleared the lower limit only in block two. Against A, P gained 19, lost 297 and left 452 unchanged. All P outputs passed canonical minimality versus 576/768 for D. Validity alone is a poor indicator of recovery.

|Proposal|Target included at 1 / 4 / 16|Selected at 1 / 4 / 16|
|---|---|---|
|P|3 / 21 / 54|3 / 17 / 43|
|H|321 / 488 / 636|321 / 321 / 321|
|R|0 / 0 / 0|0 / 0 / 0|

P omitted 714 targets. Even perfect reranking could recover only 11 more. H reuses the ranking criterion so reranking cannot improve its first choice. The 315 included but unselected targets motivate a fresh test of additional discriminating queries within the classical shortlist versus the same number of random queries. No free labels are assumed.

## Limits and costs

Post hoc [R153 distance transform](limit.json) over all 2^24 answer vectors gives 55.26% optimal expected exact recovery for a single draw uniform over 21013 eligible targets with independent 5% flips (77.99% noiseless). It grants knowledge of eligibility and maximizes likelihood per vector. The evaluated decoders search the broader catalogue. This limit excludes extra task-specific information and adaptive queries. Oracle inclusion counts condition on the true target and are not deployable rates.

Median acquisition through validation and execution of 64 length-64 strings, in µs across blocks: A 454–471, D 272–274, P 10021–11306, H 433–448, R 264–270. Timings include full sorting for P and H. No cost advantage for P. Setup through R128 exclusions 3.869 s, common archived R152 panel 0.301 s. H/P/R packed answers 224056 bytes and 42.4 ms setup, P projection arrays 16580144 bytes and 361.5 ms setup. D/P weights 55184 bytes loaded in 1.1–4.4 ms per block. Charge [R162](../r162/README.md) label and panel generation and one eight-corruption fit per model if rebuilding. No model calls after construction. Combined peak RSS 207784 KiB. Energy and per-arm peak unmeasured.

Dense checker replayed 3840 routes, independently scoring slot contributions and validating all prefix choices and outputs. Audit us matrices have min, median and max rows over acquisition, decoding, execution and total. Contrasts give gains, losses, difference and limits. Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, one CPU thread, batch one, rotated single timings, float32 network, float64 projection, integer DFA. Use prior inputs through R162.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
python experiments/faustus_minimal/dfa_reconstruction/r163.py "$tmp/run"
python scripts/check_r163.py "$tmp/run" > "$tmp/audit.json"
python scripts/r153.py --r163 | diff results/r163/limit.json -
```
