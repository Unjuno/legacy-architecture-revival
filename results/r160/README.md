# R160 · Gap four at 10% flips — FAIL

[Plan](../../research/R160.md), frozen 5ba0f75. Synthetic four-state DFA development. All 1536 paired draws returned identical catalogue IDs, including the same 144 incorrect outputs. Dense replay verified the first eligible stop, questions, decisions, length-64 counts and sampled outputs for both routes. Zero regressions gives a per-block exact 95% upper limit of 0.718% on joint loss. Every build ratio lower limit exceeds 0.80, failing the registered time gate.

|Seed|Exact /512 both|Early|Mean calls|Fixed → gap mean build ms|Ratio [paired 95%]|Length-64 agreement both|
|---|---|---|---|---|---|---|
|16001|466|195|38.16|7.319 → 7.019|0.959 [0.925,0.993]|97.80%|
|16002|462|211|37.86|8.927 → 8.399|0.941 [0.898,0.990]|98.23%|
|16003|464|212|37.88|9.337 → 8.803|0.943 [0.912,0.974]|98.25%|

Only 618 draws stopped early. With a common mean execution time, projected savings fall from 3.97–5.70% for one batch to 0.96–1.25% for 100 and below 0.016% for 10000. Each batch executes 64 strings of length 64. Both routes reuse the same interpreter. These savings apply to construction with simulated answers. External answer latency, energy and RAM were unmeasured.

## Post hoc guaranteed preservation

After n answers (integer 24–39), each additional answer can reduce a lead over any competitor by at most one mismatch. A lead strictly greater than 40−n preserves the fixed winner for every continuation, including adversarial answers. Equality risks a tie. This certificate guarantees agreement with fixed 40 even if fixed 40 is wrong.

[Replay](certificate.json) found 1229 early certificates but none before question 35. Mean calls were 38.34, 38.25 and 38.26. The by_gap_stop field counts early certificates obtained no later than the gap policy's last call, including its full-length runs. No certificate timing claim. Keep fixed 40 for comparison. Next target the cost per adaptive step by replacing full vote accumulation with counting only columns separating the leaders. Verify identical ties and include indexing overhead.

## Reproduction

Use all archived inputs through R159. Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 for audit, Xeon Platinum 8573C, uncontrolled clock, integer CPU backend, one thread, batch one task, one alternating timing per route. Setup through R128 exclusions 3.756 s plus archived 0.301 s panel selection shared once. Audit us matrices give minimum, median and maximum for build, execution and total. Timing drift limits transfer across hosts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
tmp=$(mktemp -d)
cc -O3 -shared -fPIC $d/r129.c -o "$tmp/r160.so"
python $d/r160.py "$tmp/r160.so" "$tmp/run"
python scripts/check_r160.py "$tmp/run" > "$tmp/audit.json"
python scripts/r160_certificate.py "$tmp/run" | diff results/r160/certificate.json -
```
