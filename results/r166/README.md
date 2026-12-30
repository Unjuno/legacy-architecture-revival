# R166 · Earlier adaptation requires refresh — PASS

[Plan](../../research/R166.md), frozen 43fc7d6. Synthetic development, 768 distinct languages, 28 calls with independent 5% flips. S and U start with 24 R152 questions. E and V start with twelve. S and E freeze sixteen candidates. U and V refresh before each adaptive question and choose globally after the last answer.

|Seed|S|U|E|V|V minus U pp [paired 95%]|
|---|---|---|---|---|---|
|16601|192|189|85|229|15.63 [10.55,20.70]|
|16602|188|191|58|230|15.23 [10.55,20.31]|
|16603|180|178|87|221|16.80 [12.11,21.88]|

V gained 135, lost 13 and left 620 unchanged against U. All lower limits exceed the five-point gate. Starting earlier reverses direction when freezing the shortlist (230/768 E versus 560 S). Only 232 targets entered the first sixteen after twelve questions. E recovered 230 of those. V recovered 451 initially excluded targets and 229 initially included ones. This result compares classical acquisition policies, with no implication for teacher speed or generative transfer.

## Exact post hoc constraint

For one uniform draw from 17941 eligible languages, enumerate all 4096 noisy transcripts of these first twelve questions. Given a transcript, a language with integer mismatch count d from 0 to 12 contributes joint probability 19^(12−d)/(17941 × 20^12). Sum these probabilities over retained eligible languages and transcripts. The actual full-catalogue top sixteen have expected inclusion 32.34%. Even granting knowledge of eligibility and maximizing this sum by keeping the sixteen closest eligible languages per transcript gives only 51.64%. This bounds expected exact recovery for any policy restricted to those sixteen after the prefix, even with perfect downstream selection. It assumes no additional side information at truncation. It does not bound refresh, different questions or wider lists. [Exact fractions and counts](limit.json) include a sampled scalar distance check in the reproduction script.

## Costs and replication

Median simulated acquisition through validation and 64 length-64 executions across blocks, ms: S 0.602–0.665, U 2.386–2.896, E 0.889–1.088, V 9.200–9.702. Keep S for low construction latency and V as the accuracy reference. Next test whether a bounded top-sixteen extraction can preserve every V transcript while avoiding repeated full sorting. Execution uses the same DFA interpreter.

Setup through R128 exclusions 3.933 s. Shared archived panel selection 0.301 s, packed codes 0.033 s (224056 bytes), contiguous copy for refresh 0.288 s (28623154 bytes). Combined peak RSS 190392 KiB. External latency, energy and per-arm peak unmeasured. Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, single CPU thread, integer online, batch one, rotated single timings. Independent dense replay checked all 3072 routes and executions. Audit us matrices give min, median and max for build, execution and total. Contrasts give mean, limits, gains and losses. Include archived inputs through R165b, including invalid R165 exclusions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
python experiments/faustus_minimal/dfa_reconstruction/r166.py "$tmp/run"
python scripts/check_r166.py "$tmp/run" > "$tmp/audit.json"
python scripts/r166_limit.py | diff results/r166/limit.json -
```
